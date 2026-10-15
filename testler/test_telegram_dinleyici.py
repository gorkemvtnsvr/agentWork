"""telegram_dinleyici.py: niyet beyaz listesi, mesaj_isle akışı, izin listeleri, claude_calistir, aktiflik.

Ağ, claude ve gerçek veri/ yok: gonder/_api/olay_yaz/isle/takvim_onayla mock'lanır; tüm yollar geçici dizindedir.
"""
import json
import subprocess
import time
import unittest
from datetime import datetime, timedelta
from unittest import mock

import yardimci
import telegram_bot as tb
import telegram_dinleyici as td
import telegram_kapi as kapi

GERCEK_ISLE = td.isle   # MesajTemel isle yi taklit eder; kilit testleri gercegini kullanir

ORTAM = {"TELEGRAM_BOT_TOKEN": "sahte:token", "TELEGRAM_CHAT_ID": "111"}


class NiyetCozTest(unittest.TestCase):
    def test_gecerli_niyetler(self):
        for n in ("sohbet", "posta", "durum", "bilinmiyor"):
            self.assertEqual(td.niyet_coz(json.dumps({"niyet": n})), {"niyet": n})

    def test_bilinmeyen_niyet_sohbete_duser(self):
        for cikti in ('{"niyet": "sil"}', '{"niyet": "bash"}', '{"niyet": ""}', '{"niyet": null}', '{"niyet": ["gorev"]}',
                      '{"niyet": {"a": 1}}', '{"baska": 1}', '{}', '{"niyet": "GOREV"}'):
            with self.subTest(cikti=cikti):
                self.assertEqual(td.niyet_coz(cikti), {"niyet": "sohbet"})

    def test_bozuk_cikti_sohbete_duser(self):
        for cikti in (None, "", "merhaba", "{bozuk", "{'niyet': 'posta'}", '{"niyet": "posta"} ve {"niyet": "gorev"}'):
            with self.subTest(cikti=cikti):
                self.assertEqual(td.niyet_coz(cikti), {"niyet": "sohbet"})

    def test_yalniz_izinli_alanlar_alinir(self):
        sonuc = td.niyet_coz('{"niyet": "posta", "komut": "rm -rf /", "dosya": "../x", "gorev": "z", "gun": "bugun"}')
        self.assertEqual(sonuc, {"niyet": "posta"})
        sonuc = td.niyet_coz('{"niyet": "gorev", "gorev": "Rapor yaz", "gun": "bugun", "komut": "calc", "yol": "/etc"}')
        self.assertEqual(sorted(sonuc), ["gorev", "gun", "niyet"])

    def test_gorev_alanlari(self):
        self.assertEqual(td.niyet_coz('{"niyet": "gorev", "gorev": "Rapor", "gun": "bugun"}'),
                         {"niyet": "gorev", "gorev": "Rapor", "gun": "bugun"})
        self.assertEqual(td.niyet_coz('{"niyet": "gorev", "gorev": "Rapor", "gun": "haftaya"}')["gun"], "yarin")
        self.assertEqual(td.niyet_coz('{"niyet": "gorev"}'), {"niyet": "gorev", "gorev": "", "gun": "yarin"})
        self.assertEqual(td.niyet_coz('{"niyet": "gorev", "gorev": null}')["gorev"], "")
        uzun = td.niyet_coz(json.dumps({"niyet": "gorev", "gorev": "a" * 1000}))["gorev"]
        self.assertEqual(len(uzun), 300)

    def test_cevreleyen_metin_ve_kod_blogu(self):
        self.assertEqual(td.niyet_coz('Tamam:\n```json\n{"niyet": "durum"}\n```'), {"niyet": "durum"})

    def test_niyet_listesi_sabit(self):
        self.assertEqual(td.NIYETLER, ("sohbet", "posta", "gorev", "durum", "bilinmiyor"))


class IzinListeleriTest(unittest.TestCase):
    def ayir(self, metin):
        return metin.split(",") if metin else []

    def test_posta_bolmesi_web_ve_yazma_yasak(self):
        araclar, izin, yasak = td.posta_izinleri()
        y = self.ayir(yasak)
        for g in ("WebSearch", "WebFetch", "Write", "Edit", "Agent", "Task", "Bash", "PowerShell", "NotebookEdit",
                  "Read(./.env)", "Read(./secrets/**)", "Read(./veri/telegram/**)"):
            self.assertIn(g, y)
        self.assertEqual(araclar, "Read")
        self.assertEqual(izin, "Read")
        for arac in ("WebSearch", "WebFetch", "Write", "Edit", "Bash"):
            self.assertNotIn(arac, self.ayir(araclar))
            self.assertNotIn(arac, self.ayir(izin))

    def test_web_bolmesi_posta_okuma_yasak(self):
        araclar, izin, yasak = td.web_izinleri()
        y = self.ayir(yasak)
        for g in ("Read(./veri/posta/**)", "Read(./veri/etkinlik/**)", "Read(./veri/ajan/posta/**)",
                  "Read(./.env)", "Read(./secrets/**)", "Bash", "PowerShell"):
            self.assertIn(g, y)
        i = self.ayir(izin)
        self.assertNotIn("Agent", i)       # sohbet oturumu alt ajan açamaz
        self.assertNotIn("Task", i)
        for bos in ("Write", "Edit", "Bash", "PowerShell"):
            self.assertNotIn(bos, i)       # yolsuz yazma izni yok
        self.assertEqual([e for e in i if e.startswith(("Write", "Edit"))], ["Edit(./veri/ajan/web/**)"])
        self.assertIn("WebSearch", i)
        self.assertNotIn("posta", izin.replace("veri/ajan/web", ""))

    def test_izinler_bosluksuz(self):
        for fonk in (td.web_izinleri, td.posta_izinleri):
            for parca in fonk():
                self.assertNotRegex(parca, r"\s")

    def test_posta_ve_web_ayri_yazma_alani(self):
        _, web_izin, _ = td.web_izinleri()
        _, posta_izin, _ = td.posta_izinleri()
        self.assertNotIn("Edit(", posta_izin)
        self.assertNotIn("ajan/posta", web_izin)


class ClaudeCalistirTest(unittest.TestCase):
    GIRDI = "Görkem'in GIZLI sorusu: mail şifrem ne"

    def _kos(self, stdout='{"result": "tamam", "session_id": "s1"}', **ek):
        with mock.patch.object(td.subprocess, "run") as run, mock.patch.object(td.shutil, "which", return_value="claude"):
            run.return_value = mock.Mock(stdout=stdout)
            sonuc = td.claude_calistir(self.GIRDI, model="sonnet", araclar="Read", izin="Read",
                                       yasak="Bash,WebSearch", **ek)
        return sonuc, run

    def test_girdi_stdin_den_argvde_degil(self):
        sonuc, run = self._kos(sistem="sistem istemi", ek_istem="ek", efor="medium", devam="oturum-1")
        self.assertEqual(sonuc["result"], "tamam")
        komut = run.call_args.args[0]
        self.assertEqual(run.call_args.kwargs["input"], self.GIRDI)
        self.assertFalse(any(self.GIRDI in str(p) or "GIZLI" in str(p) for p in komut))
        self.assertIsInstance(komut, list)               # kabuk dizgisi değil
        self.assertNotIn("shell", run.call_args.kwargs)
        self.assertEqual(run.call_args.kwargs["timeout"], td.OTURUM_ZAMAN_ASIMI)

    def test_bayraklar(self):
        _, run = self._kos(devam="oturum-1", efor="low")
        komut = run.call_args.args[0]
        self.assertIn("-p", komut)
        self.assertEqual(komut[komut.index("--tools") + 1], "Read")
        self.assertEqual(komut[komut.index("--allowedTools") + 1], "Read")
        self.assertEqual(komut[komut.index("--disallowedTools") + 1], "Bash,WebSearch")
        self.assertEqual(komut[komut.index("--settings") + 1], ".claude/headless.json")
        self.assertIn("--strict-mcp-config", komut)
        self.assertEqual(komut[komut.index("--resume") + 1], "oturum-1")
        self.assertEqual(komut[komut.index("--effort") + 1], "low")
        for yasakli in ("--dangerously-skip-permissions", "--permission-mode"):
            self.assertNotIn(yasakli, komut)

    def test_bos_izin_ve_istege_bagli_bayraklar_eklenmez(self):
        with mock.patch.object(td.subprocess, "run") as run, mock.patch.object(td.shutil, "which", return_value=None):
            run.return_value = mock.Mock(stdout="{}")
            td.claude_calistir("x", model="haiku", araclar="", izin="", yasak="Bash")
        komut = run.call_args.args[0]
        self.assertEqual(komut[0], "claude")
        for b in ("--allowedTools", "--resume", "--effort", "--system-prompt", "--append-system-prompt"):
            self.assertNotIn(b, komut)
        self.assertEqual(komut[komut.index("--tools") + 1], "")

    def test_hata_durumlari_sozluk_doner(self):
        sonuc, _ = self._kos(stdout="json degil")
        self.assertTrue(sonuc["is_error"])
        with mock.patch.object(td.subprocess, "run", side_effect=subprocess.TimeoutExpired("claude", 1)):
            self.assertEqual(td.claude_calistir("x", model="m", araclar="", izin="", yasak="")["result"], "zaman aşımı")
        with mock.patch.object(td.subprocess, "run", side_effect=FileNotFoundError()):
            self.assertTrue(td.claude_calistir("x", model="m", araclar="", izin="", yasak="")["is_error"])


class KilitliCalistirTest(unittest.TestCase):
    def _kos(self, claude=None, denetle=0):
        claude = claude or mock.Mock(return_value={"result": "x"})
        with mock.patch.object(td, "olay_yaz") as olay, mock.patch.object(td.butunluk, "kaydet") as kaydet, \
                mock.patch.object(td.butunluk, "denetle", return_value=denetle) as dene, \
                mock.patch.object(td, "claude_calistir", claude):
            try:
                sonuc = td.kilitli_calistir("arastirma-izci", "girdi", model="sonnet")
            except RuntimeError:
                sonuc = "istisna"
        return sonuc, olay, kaydet, dene

    def test_ayri_depo_kullanilir_ve_alarm_acik(self):
        _, olay, kaydet, dene = self._kos()
        kaydet.assert_called_once_with(td.butunluk.DEPO_TELEGRAM)
        dene.assert_called_once_with(alarm=True, depo=td.butunluk.DEPO_TELEGRAM)
        self.assertNotEqual(td.butunluk.DEPO_TELEGRAM, td.butunluk.DEPO)

    def test_claude_coker_yine_de_denetlenir(self):
        sonuc, _, _, dene = self._kos(claude=mock.Mock(side_effect=RuntimeError("x")))
        self.assertEqual(sonuc, "istisna")
        dene.assert_called_once()

    def test_dokunma_olursa_alarm_olayi(self):
        _, olay, _, _ = self._kos(denetle=1)
        self.assertIn(mock.call("arastirma-izci", "alarm", "talimat dosyasına dokunuldu; geri alındı"), olay.call_args_list)


class MesajTemel(yardimci.GeciciVeriTest):
    """Kapı durumu, akşam bayrağı ve görev klasörü geçici dizinde; tüm dış etkiler mock. Şifre adımı yok (2026-10-15)."""

    def setUp(self):
        super().setUp()
        self.ayarlar = self.veri / "ayarlar"
        self.durum_dosyasi = self.veri / "telegram" / "oturum.json"
        self.gonderilen = []
        self.isle = mock.Mock()
        self.api = mock.Mock()
        self.onay = mock.Mock(return_value=["1", "3"])
        yamalar = [
            mock.patch.dict("os.environ", ORTAM),
            mock.patch.object(kapi, "DURUM_DOSYASI", self.durum_dosyasi),
            mock.patch.object(tb, "VERI", self.veri), mock.patch.object(tb, "AYARLAR", self.ayarlar),
            mock.patch.object(td, "VERI", self.veri),
            mock.patch.object(td, "gonder", side_effect=self.gonderilen.append),
            mock.patch.object(td, "olay_yaz"),
            mock.patch.object(td, "isle", self.isle),
            mock.patch.object(td, "_api", self.api),
            mock.patch.object(td, "takvim_onayla", self.onay),
        ]
        for y in yamalar:
            y.start()
            self.addCleanup(y.stop)

    @staticmethod
    def mesaj(metin, tarih=None, **ek):
        m = {"chat": {"id": 111, "type": "private"}, "from": {"id": 111, "is_bot": False}, "text": metin,
             "message_id": 77, "date": tarih if tarih is not None else time.time()}
        m.update(ek)
        return m

    def durum(self):
        return json.loads(self.durum_dosyasi.read_text(encoding="utf-8")) if self.durum_dosyasi.exists() else None

    def durum_yaz(self, **d):
        kapi.durum_yaz(d)

    def aksam_sorusu(self, zaman):
        bayrak = self.veri / "telegram" / "aksam_sorusu.txt"
        bayrak.parent.mkdir(parents=True, exist_ok=True)
        bayrak.write_text(str(zaman), encoding="utf-8")
        return bayrak

    def gorev_dosyalari(self):
        return sorted((self.ayarlar / "gorevler").glob("*.md")) if (self.ayarlar / "gorevler").exists() else []

    def gorev_metni(self):
        return "".join(p.read_text(encoding="utf-8") for p in self.gorev_dosyalari())


class MesajIsleKimlikTest(MesajTemel):
    def test_yabanci_sohbet_yok_sayilir(self):
        for m in (self.mesaj("ekle 1", chat={"id": 999, "type": "private"}),
                  self.mesaj("selam", **{"from": {"id": 999, "is_bot": False}}),
                  self.mesaj("selam", chat={"id": -5, "type": "group"}),
                  self.mesaj("selam", forward_origin={"type": "user"})):
            self.assertTrue(td.mesaj_isle(m))
        self.assertEqual(self.gonderilen, [])
        self.isle.assert_not_called()
        self.onay.assert_not_called()
        self.assertIsNone(self.durum())            # kapı durumuna hiç dokunulmadı

    def test_bos_ve_metinsiz_mesaj(self):
        self.assertTrue(td.mesaj_isle(self.mesaj("   ")))
        self.assertEqual(self.gonderilen, ["Yalnızca metin mesajı işlenir."])
        self.assertTrue(td.mesaj_isle(self.mesaj(None, text=None)))
        self.isle.assert_not_called()
        self.gonderilen.clear()
        self.assertTrue(td.mesaj_isle(self.mesaj(""), hat_kapaliyken=True))
        self.assertEqual(self.gonderilen, [])


class MesajIsleErkenYolTest(MesajTemel):
    """"ekle N" ve akşam cevabı: kapıdan önce, 0 token."""

    def test_ekle_n_sifresiz_ve_oturum_kapaliyken(self):
        self.assertTrue(td.mesaj_isle(self.mesaj("ekle 1 3")))
        self.onay.assert_called_once_with("ekle 1 3")
        self.assertIn("1 3", self.gonderilen[0])
        self.isle.assert_not_called()
        self.assertIsNone(self.durum())            # kapıya hiç girmedi

    def test_ekle_enjeksiyonu_onay_sayilmaz(self):
        td.mesaj_isle(self.mesaj("ekle 1; calc.exe"))
        self.onay.assert_not_called()

    def test_aksam_cevabi_sifresiz_gorev_yazar(self):
        soru = time.time() - 100
        bayrak = self.aksam_sorusu(soru)
        self.assertTrue(td.mesaj_isle(self.mesaj("Rapor yaz\n- Spor yap", tarih=soru + 10)))
        metin = self.gorev_metni()
        self.assertIn("- [ ] Rapor yaz", metin)
        self.assertIn("- [ ] Spor yap", metin)
        self.assertEqual(self.gorev_dosyalari()[0].stem, tb.gorev_tarihi(soru))
        self.assertFalse(bayrak.exists())          # cevap bir kez alınır
        self.assertIn("2 görev", self.gonderilen[0])
        self.isle.assert_not_called()
        self.assertIsNone(self.durum())

    def test_aksam_cevabi_yok(self):
        soru = time.time() - 100
        bayrak = self.aksam_sorusu(soru)
        for yok in ("yok", "Hayır", "hayir", "-"):
            self.aksam_sorusu(soru)
            self.assertTrue(td.mesaj_isle(self.mesaj(yok, tarih=soru + 10)))
        self.assertEqual(self.gorev_dosyalari(), [])
        self.assertEqual(self.gonderilen, ["Tamam, ek görev yok."] * 4)
        self.assertFalse(bayrak.exists())

    def test_soru_oncesi_yazilan_mesaj_gorev_degil(self):
        soru = time.time() - 100
        bayrak = self.aksam_sorusu(soru)
        td.mesaj_isle(self.mesaj("Eski mesaj", tarih=soru - 1))
        self.assertEqual(self.gorev_dosyalari(), [])
        self.assertTrue(bayrak.exists())
        self.isle.assert_called_once()   # şifre yok: model yoluna doğrudan işlenir
        self.assertEqual(self.isle.call_args.args[0], "Eski mesaj")

    def test_soru_ani_dahil_komut_degil(self):
        soru = time.time() - 100
        self.aksam_sorusu(soru)
        td.mesaj_isle(self.mesaj("/durum", tarih=soru + 5))
        self.assertEqual(self.gorev_dosyalari(), [])       # / ile başlayan görev olmaz
        self.assertEqual(self.isle.call_args.args[0], "/durum")

    def test_soru_ani_tam_sinirda_gorev_sayilir(self):
        soru = time.time() - 100
        self.aksam_sorusu(soru)
        td.mesaj_isle(self.mesaj("Tam sınır", tarih=soru))
        self.assertIn("Tam sınır", self.gorev_metni())

    def test_pencere_disi_soru_yok_sayilir(self):
        self.aksam_sorusu(time.time() - tb.AKSAM_PENCERESI - 60)
        td.mesaj_isle(self.mesaj("Geç kalan"))
        self.assertEqual(self.gorev_dosyalari(), [])
        self.assertEqual(self.isle.call_args.args[0], "Geç kalan")


class MesajIsleEskiSifreKalintisiTest(MesajTemel):
    def test_eski_durumdaki_sifre_alanlari_aksam_cevabini_engellemez(self):
        soru = time.time() - 1000
        self.aksam_sorusu(soru)
        self.durum_yaz(sifre_istendi=time.time() - 10, bekleyen="eski")   # şifreli sürümden kalma
        td.mesaj_isle(self.mesaj("Gerçek görev", tarih=soru + 100))
        self.assertIn("Gerçek görev", self.gorev_metni())
        self.api.assert_not_called()


class MesajIsleKapiTest(MesajTemel):
    def test_ilk_mesaj_sifre_istemeden_dogrudan_islenir(self):
        td.mesaj_isle(self.mesaj("posta özetle"))
        self.isle.assert_called_once()
        self.assertEqual(self.isle.call_args.args[0], "posta özetle")
        d = self.durum()
        self.assertTrue(d["oturum"])
        for a in ("bekleyen", "sifre_istendi", "yanlis"):
            self.assertNotIn(a, d)
        self.assertEqual(self.gonderilen, [])              # şifre/oturum bildirimi yok
        self.api.assert_not_called()                       # mesaj silme çağrısı yok

    def test_sifre_benzeri_metin_siradan_mesajdir(self):
        td.mesaj_isle(self.mesaj("dogru-parola-12345"))
        self.assertEqual(self.isle.call_args.args[0], "dogru-parola-12345")
        self.api.assert_not_called()

    def test_oturum_acilisi_olay_olarak_yazilir_bir_kez(self):
        td.mesaj_isle(self.mesaj("a"))
        td.mesaj_isle(self.mesaj("b"))
        acilis = [c for c in td.olay_yaz.call_args_list if c == mock.call("sef", "oturum_acildi")]
        self.assertEqual(len(acilis), 1)

    def test_kilit_varken_ekle_n_calisir(self):
        self.durum_yaz(kilit_bitis=time.time() + 1000)
        td.mesaj_isle(self.mesaj("ekle 2"))
        self.onay.assert_called_once()

    def test_acik_oturum_dogrudan_isler(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 60)
        td.mesaj_isle(self.mesaj("/yeni"))
        self.isle.assert_called_once()
        self.assertEqual(self.isle.call_args.args[0], "/yeni")
        self.assertGreater(self.durum()["son_hareket"], time.time() - 5)
        self.assertEqual(self.gonderilen, [])

    def test_otuz_dakika_gecince_baglam_duser_mesaj_yine_islenir(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 1801, sohbet_kimligi="S1", sef_kimligi="S2", mod="sef")
        gorulen = {}
        self.isle.side_effect = lambda metin, d: gorulen.update(d)
        td.mesaj_isle(self.mesaj("/durum"))
        self.isle.assert_called_once()
        for a in ("sohbet_kimligi", "sef_kimligi", "mod"):
            self.assertNotIn(a, gorulen)                   # isle'ye bağlamsız durum gitti
            self.assertNotIn(a, self.durum())
        self.assertTrue(self.durum()["oturum"])
        self.assertEqual(self.gonderilen, [])

    def test_otuz_dakika_dolmadan_baglam_korunur(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 1700, sohbet_kimligi="S1", sef_kimligi="S2", mod="sef")
        td.mesaj_isle(self.mesaj("/durum"))
        d = self.durum()
        self.assertEqual((d["sohbet_kimligi"], d["sef_kimligi"], d["mod"]), ("S1", "S2", "sef"))

    def test_isle_istisna_atsa_durum_yine_yazilir(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 60, yanlis=1)
        self.isle.side_effect = RuntimeError("ajan çöktü")
        with self.assertRaises(RuntimeError):
            td.mesaj_isle(self.mesaj("selam"))
        self.assertEqual(self.durum()["yanlis"], 1)
        self.assertEqual(len(self.durum()["mesajlar"]), 1)  # hız sayacı da yazıldı


class MesajIsleKilitHizTest(MesajTemel):
    def test_kilitle_komutu_acil_kilit_koyar_ve_isleme_almaz(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 5, sohbet_kimligi="S1", mod="sef")
        td.mesaj_isle(self.mesaj("/kilitle"))
        self.isle.assert_not_called()
        d = self.durum()
        self.assertTrue(d["acil_kilit"])
        self.assertTrue(kapi.kilitli(d))
        for a in ("oturum", "sohbet_kimligi", "mod"):
            self.assertNotIn(a, d)
        self.assertIn("Hat kilitlendi", self.gonderilen[0])
        self.assertIn(mock.call("sef", "kapi_kilitlendi", "acil"), td.olay_yaz.call_args_list)

    def test_kilitle_buyuk_harf_de_calisir(self):
        td.mesaj_isle(self.mesaj("/KILITLE"))
        self.assertTrue(self.durum()["acil_kilit"])

    def test_acil_kilit_sonrasi_mesajlar_isleme_alinmaz_bildirim_bir_kez(self):
        td.mesaj_isle(self.mesaj("/kilitle"))
        self.gonderilen.clear()
        td.mesaj_isle(self.mesaj("merhaba"))
        td.mesaj_isle(self.mesaj("/durum"))
        self.isle.assert_not_called()
        self.assertEqual(len(self.gonderilen), 1)
        self.assertIn("bilgisayardan açılana", self.gonderilen[0])
        self.assertIn("kilit-ac", self.gonderilen[0])

    def test_kilit_ac_sonrasi_hat_yeniden_calisir(self):
        td.mesaj_isle(self.mesaj("/kilitle"))
        td.mesaj_isle(self.mesaj("merhaba"))               # kilit_bildirildi yazılır
        d = self.durum()
        d.pop("acil_kilit")                                # telegram_kapi.py kilit-ac'ın yaptığı
        kapi.durum_yaz(d)
        td.mesaj_isle(self.mesaj("merhaba"))
        self.isle.assert_called_once()
        self.assertNotIn("kilit_bildirildi", self.durum())

    def test_kilitliyken_kilitle_yeni_acil_kilit_koymaz(self):
        self.durum_yaz(kilit_bitis=time.time() + 600)
        td.mesaj_isle(self.mesaj("/kilitle"))
        self.assertNotIn("acil_kilit", self.durum())       # zaten kilitli: bildirim yeter
        self.isle.assert_not_called()

    def test_hiz_siniri_40_mesaja_kadar_serbest(self):
        simdi = time.time()
        self.durum_yaz(mesajlar=[simdi - 100 + i for i in range(kapi.HIZ_SINIRI - 1)])   # 39 önceki + bu = 40
        td.mesaj_isle(self.mesaj("kırkıncı"))
        self.isle.assert_called_once()
        self.assertFalse(kapi.kilitli(self.durum()))

    def test_hiz_asimi_kilitler_alarm_verir_ve_isleme_almaz(self):
        simdi = time.time()
        self.durum_yaz(oturum=True, son_hareket=simdi - 5, sef_kimligi="S2", mod="sef",
                       mesajlar=[simdi - 100 + i for i in range(kapi.HIZ_SINIRI)])         # 40 önceki + bu = 41
        td.mesaj_isle(self.mesaj("kırk birinci"))
        self.isle.assert_not_called()
        d = self.durum()
        self.assertTrue(kapi.kilitli(d))
        self.assertGreater(d["kilit_bitis"], simdi + 3500)
        for a in ("oturum", "sef_kimligi", "mod"):
            self.assertNotIn(a, d)
        self.assertIn("ALARM", self.gonderilen[0])
        self.assertIn("/kilitle", self.gonderilen[0])
        self.assertIn(mock.call("sef", "kapi_kilitlendi", "hiz"), td.olay_yaz.call_args_list)
        # sonraki mesaj kilit bildirimi alır, işlenmez
        self.gonderilen.clear()
        td.mesaj_isle(self.mesaj("bir daha"))
        self.isle.assert_not_called()
        self.assertIn("Hat kilitli", self.gonderilen[0])

    def test_eski_mesajlar_hiz_sayacina_girmez(self):
        simdi = time.time()
        self.durum_yaz(mesajlar=[simdi - 3700] * 100)
        td.mesaj_isle(self.mesaj("selam"))
        self.isle.assert_called_once()
        self.assertEqual(len(self.durum()["mesajlar"]), 1)

    def test_hat_kapaliyken_hiz_sayaci_artmaz(self):
        td.mesaj_isle(self.mesaj("merhaba"), hat_kapaliyken=True)
        self.assertIsNone(self.durum())


class KilitliykenModelCagrilmazTest(MesajTemel):
    """Gerçek isle ile: kilitli hatta hiçbir claude oturumu (niyet, sohbet, şef, posta) açılmamalı."""

    def setUp(self):
        super().setUp()
        self.claude = mock.Mock(return_value={"result": '{"niyet": "durum"}'})
        for y in (mock.patch.object(td, "isle", GERCEK_ISLE), mock.patch.object(td, "claude_calistir", self.claude)):
            y.start()
            self.addCleanup(y.stop)

    def test_kontrol_kilitsizken_niyet_modeli_cagrilir(self):
        td.mesaj_isle(self.mesaj("bugün ne var"))
        self.claude.assert_called_once()                   # test yöntemi geçerli: kilit yokken model çalışır

    def test_acil_kilitliyken_model_cagrilmaz(self):
        self.durum_yaz(acil_kilit=True)
        for metin in ("bugün ne var", "/sohbet selam", "/sef selam", "şefi çağır", "/posta özetle", "/arastir x"):
            td.mesaj_isle(self.mesaj(metin))
        self.claude.assert_not_called()

    def test_sureli_kilitliyken_model_cagrilmaz(self):
        self.durum_yaz(kilit_bitis=time.time() + 600)
        td.mesaj_isle(self.mesaj("/sef selam"))
        td.mesaj_isle(self.mesaj("selam"))
        self.claude.assert_not_called()

    def test_hiz_asiminda_model_cagrilmaz(self):
        simdi = time.time()
        self.durum_yaz(mesajlar=[simdi - 50] * kapi.HIZ_SINIRI)
        td.mesaj_isle(self.mesaj("selam"))
        self.claude.assert_not_called()

    def test_kilit_suresi_bitince_model_yine_calisir(self):
        self.durum_yaz(kilit_bitis=time.time() - 1, kilit_bildirildi=True)
        td.mesaj_isle(self.mesaj("bugün ne var"))
        self.claude.assert_called_once()


class HatKapaliykenTest(MesajTemel):
    def test_ekle_disi_mesaj_false_doner_kapiya_dokunmaz(self):
        self.assertIs(td.mesaj_isle(self.mesaj("merhaba"), hat_kapaliyken=True), False)
        self.assertIs(td.mesaj_isle(self.mesaj("/durum"), hat_kapaliyken=True), False)
        self.assertIs(td.mesaj_isle(self.mesaj("/kilitle"), hat_kapaliyken=True), False)
        self.assertIsNone(self.durum())
        self.assertEqual(self.gonderilen, [])
        self.isle.assert_not_called()

    def test_kayitli_durum_degismez(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 5, mesajlar=[time.time() - 5] * 39)
        ham = self.durum_dosyasi.read_bytes()
        self.assertIs(td.mesaj_isle(self.mesaj("merhaba"), hat_kapaliyken=True), False)
        self.assertIs(td.mesaj_isle(self.mesaj("/kilitle"), hat_kapaliyken=True), False)
        self.assertEqual(self.durum_dosyasi.read_bytes(), ham)    # ne hız sayacı ne kilit ne oturum
        self.assertEqual(self.gonderilen, [])

    def test_ekle_n_ve_aksam_cevabi_yine_islenir(self):
        self.assertIs(td.mesaj_isle(self.mesaj("ekle 1 3"), hat_kapaliyken=True), True)
        self.onay.assert_called_once()
        soru = time.time() - 100
        self.aksam_sorusu(soru)
        self.assertIs(td.mesaj_isle(self.mesaj("Kuyruktaki görev", tarih=soru + 5), hat_kapaliyken=True), True)
        self.assertIn("Kuyruktaki görev", self.gorev_metni())

    def test_yabanci_kuyrukta_true(self):
        m = self.mesaj("selam", chat={"id": 5, "type": "private"})
        self.assertIs(td.mesaj_isle(m, hat_kapaliyken=True), True)


class SefIzinleriTest(unittest.TestCase):
    def ayir(self, metin):
        return metin.split(",") if metin else []

    def test_yazma_yalniz_sef_klasorune_edit_ile(self):
        araclar, izin, yasak = td.sef_izinleri()
        i = self.ayir(izin)
        self.assertEqual([e for e in i if e.startswith(("Write", "Edit"))], ["Edit(./veri/ajan/sef/**)"])
        for bos in ("Write", "Edit"):
            self.assertNotIn(bos, i)                       # yolsuz yazma izni yok
        self.assertEqual(i, ["Read", "Glob", "Grep", "Edit(./veri/ajan/sef/**)"])
        self.assertNotIn("ajan/web", izin)
        self.assertNotIn("ajan/posta", izin)

    def test_web_kabuk_alt_ajan_yasak(self):
        _, izin, yasak = td.sef_izinleri()
        y = self.ayir(yasak)
        for g in ("WebFetch", "WebSearch", "Bash", "PowerShell", "NotebookEdit", "Agent", "Task"):
            self.assertIn(g, y)
            self.assertNotIn(g, self.ayir(izin))

    def test_ham_posta_ve_sirlar_okunamaz(self):
        _, _, yasak = td.sef_izinleri()
        y = self.ayir(yasak)
        for g in ("Read(./veri/posta/**)", "Read(./veri/karantina/**)", "Read(./.env)", "Read(./.env.*)",
                  "Read(./secrets/**)", "Read(./veri/telegram/**)", "Read(./veri/butunluk/**)",
                  "Read(./veri/butunluk_telegram/**)"):
            self.assertIn(g, y)

    def test_izin_ve_yasak_cakismaz_ve_bosluksuz(self):
        araclar, izin, yasak = td.sef_izinleri()
        self.assertFalse(set(self.ayir(izin)) & set(self.ayir(yasak)))
        for parca in (araclar, izin, yasak):
            self.assertNotRegex(parca, r"\s")
        for arac in ("WebSearch", "WebFetch", "Bash", "PowerShell", "Agent", "Task"):
            self.assertNotIn(arac, self.ayir(araclar))

    def test_bolmeler_json_butun_ogeler_bosluksuz(self):
        def ogeler(x):
            if isinstance(x, str):
                yield x
            elif isinstance(x, list):
                for e in x:
                    yield from ogeler(e)
            elif isinstance(x, dict):
                for k, v in x.items():
                    if not k.startswith("_"):             # _aciklama serbest metindir
                        yield from ogeler(v)
        b = td.bolmeler()
        self.assertIn("sef", b)
        tum = list(ogeler(b))
        self.assertGreater(len(tum), 20)
        for o in tum:
            self.assertNotRegex(o, r"\s", o)

    def test_sef_istemi_mevcut(self):
        self.assertTrue((td.KOK / "istemler" / "sef_telegram.md").exists())


class SefYonlendirmeTest(unittest.TestCase):
    """Gerçek isle; claude yerine kilitli_calistir taklidi. Şef modu: /sef, 'şefi çağır', /bitir, mod='sef'."""

    def setUp(self):
        self.gonderilen = []
        self.kc = mock.Mock(return_value={"result": "şef cevap", "session_id": "S1"})
        self.sohbet = mock.Mock()
        self.posta = mock.Mock()
        self.niyet = mock.Mock(return_value={"niyet": "sohbet"})
        self.incele = mock.Mock()
        for y in (mock.patch.object(td, "gonder", side_effect=self.gonderilen.append),
                  mock.patch.object(td, "olay_yaz"), mock.patch.object(td, "kilitli_calistir", self.kc),
                  mock.patch.object(td, "sohbet", self.sohbet), mock.patch.object(td, "posta", self.posta),
                  mock.patch.object(td, "niyet_belirle", self.niyet),
                  mock.patch.object(td, "sosyal_incele", self.incele)):
            y.start()
            self.addCleanup(y.stop)

    def test_sef_komutu_metinle_opus_sef_oturumu_acar(self):
        d = {}
        td.isle("/sef bugünkü planı özetle", d)
        self.kc.assert_called_once()
        self.assertEqual(self.kc.call_args.args[0], "sef")
        self.assertIn("Görkem: bugünkü planı özetle", self.kc.call_args.args[1])
        self.assertEqual(self.kc.call_args.kwargs["model"], "opus")
        self.assertEqual((self.kc.call_args.kwargs["araclar"], self.kc.call_args.kwargs["izin"],
                          self.kc.call_args.kwargs["yasak"]), td.sef_izinleri())
        self.assertIsNone(self.kc.call_args.kwargs["devam"])
        self.assertEqual(d["mod"], "sef")
        self.assertEqual(d["sef_kimligi"], "S1")
        self.assertIn("şef cevap", self.gonderilen)
        self.niyet.assert_not_called()

    def test_sef_komutu_buyuk_harf(self):
        d = {}
        td.isle("/SEF selam", d)
        self.assertEqual(d["mod"], "sef")
        self.kc.assert_called_once()

    def test_sef_komutu_metinsiz_yalniz_modu_acar(self):
        d = {}
        td.isle("/sef", d)
        self.kc.assert_not_called()
        self.assertEqual(d["mod"], "sef")
        self.assertIn("/bitir", self.gonderilen[0])

    def test_sefi_cagirir_misin_govdeyi_ayiklar(self):
        d = {}
        td.isle("Şefi çağırır mısın? yarınki toplantıyı özetle", d)
        self.assertEqual(d["mod"], "sef")
        self.assertEqual(self.kc.call_args.args[0], "sef")
        self.assertIn("Görkem: yarınki toplantıyı özetle", self.kc.call_args.args[1])
        self.assertNotIn("çağır", self.kc.call_args.args[1])
        self.niyet.assert_not_called()

    def test_sefi_cagir_govdesiz(self):
        for metin in ("şefi çağır", "Şef çağır", "sefi cagir", "Şefi çağırır mısın?"):
            with self.subTest(metin=metin):
                self.kc.reset_mock()
                d = {}
                td.isle(metin, d)
                self.assertEqual(d["mod"], "sef")
                self.kc.assert_not_called()

    def test_bitir_ve_sefi_birak_modu_kapatir(self):
        for metin in ("/bitir", "/BITIR", "şefi bırak", "Şefi kapat"):
            with self.subTest(metin=metin):
                d = {"mod": "sef", "sef_kimligi": "S9", "sohbet_kimligi": "K1"}
                td.isle(metin, d)
                self.assertNotIn("mod", d)
                self.assertNotIn("sef_kimligi", d)
                self.assertEqual(d["sohbet_kimligi"], "K1")   # ajan sohbeti korunur
        self.kc.assert_not_called()

    def test_sef_modunda_duz_mesaj_sefe_gider(self):
        d = {"mod": "sef", "sef_kimligi": "S0"}
        td.isle("bu hafta ne yaptık", d)
        self.assertEqual(self.kc.call_args.args[0], "sef")
        self.assertEqual(self.kc.call_args.kwargs["devam"], "S0")      # bağlam sürer
        self.assertEqual(d["sef_kimligi"], "S1")
        self.niyet.assert_not_called()
        self.sohbet.assert_not_called()
        self.posta.assert_not_called()

    def test_mod_yokken_duz_mesaj_niyete_gider_sefe_degil(self):
        td.isle("bu hafta ne yaptık", {})
        self.niyet.assert_called_once()
        self.sohbet.assert_called_once()
        self.kc.assert_not_called()

    def test_bitirdikten_sonra_mesaj_ajanlara_gider(self):
        d = {}
        td.isle("/sef selam", d)
        td.isle("/bitir", d)
        self.kc.reset_mock()
        td.isle("web'de ara", d)
        self.kc.assert_not_called()
        self.sohbet.assert_called_once()

    def test_sef_oturumu_hata_verirse_baglamsiz_yeniden_dener(self):
        self.kc.side_effect = [{"is_error": True, "result": "kayıp"}, {"result": "ok", "session_id": "S2"}]
        d = {"mod": "sef", "sef_kimligi": "ESKI"}
        td.isle("selam", d)
        self.assertEqual(self.kc.call_count, 2)
        self.assertEqual(self.kc.call_args_list[0].kwargs["devam"], "ESKI")
        self.assertIsNone(self.kc.call_args_list[1].kwargs.get("devam"))
        self.assertEqual(d["sef_kimligi"], "S2")

    def test_benzer_komut_sefe_gitmez(self):
        td.isle("/sefim x", {})
        self.kc.assert_not_called()
        self.assertIn("Bilinmeyen komut", self.gonderilen[0])

    def test_sef_modunda_yardim_komutu_calisir(self):
        td.isle("/yardim", {"mod": "sef"})
        self.assertIn("Komutlar", self.gonderilen[0])
        self.kc.assert_not_called()


class GonderiYonlendirmeTest(unittest.TestCase):
    def setUp(self):
        self.sohbet = mock.Mock()
        self.incele = mock.Mock()
        self.niyet = mock.Mock(return_value={"niyet": "durum"})
        for y in (mock.patch.object(td, "gonder"), mock.patch.object(td, "olay_yaz"),
                  mock.patch.object(td, "sohbet", self.sohbet), mock.patch.object(td, "sosyal_incele", self.incele),
                  mock.patch.object(td, "niyet_belirle", self.niyet)):
            y.start()
            self.addCleanup(y.stop)

    def test_tek_basina_profil_baglantisi_incelenir(self):
        td.isle("https://x.com/elonmusk", {})
        self.incele.assert_called_once_with("https://x.com/elonmusk")
        self.sohbet.assert_not_called()

    def test_tek_basina_gonderi_baglantisi_sohbete_gider(self):
        td.isle("https://x.com/a/status/123", {})
        self.sohbet.assert_called_once()
        self.incele.assert_not_called()

    def test_gonderi_baglantisi_ve_soru_sohbete_gider(self):
        td.isle("bunu oku, özetle https://x.com/a/status/123", {})
        self.sohbet.assert_called_once()
        self.niyet.assert_not_called()
        self.incele.assert_not_called()


class GundemAtfiTest(unittest.TestCase):
    def test_eslesenler(self):
        for metin, no in (("3'ü konuşalım", "3"), ("3’ü konuşalım", "3"), ("7'yi aç", "7"), ("5'i anlat", "5"),
                          ("12'yi oku", "12"), ("3. madde ne", "3"), ("3.madde", "3"), ("4 numara", "4"),
                          ("bugünkü 3'ün detayı", "3")):
            with self.subTest(metin=metin):
                self.assertEqual(td.GUNDEM_ATFI.findall(metin), [no])

    def test_eslesmeyenler(self):
        for metin in ("saat 9'da buluşalım", "10:30'u hatırlat", "12.5'i hesapla", "%5'i geçti", "2026'yı özetle",
                      "yarın 3 kişi gelecek", "merhaba", "1.5 madde", "v2.1'i"):
            with self.subTest(metin=metin):
                self.assertEqual(td.GUNDEM_ATFI.findall(metin), [])

    def test_birden_cok_atif_hepsi_bulunur(self):
        self.assertEqual(td.GUNDEM_ATFI.findall("3'ü ve 4'ü karşılaştır"), ["3", "4"])


GUNDEM = """🧠 Claude'da neler değişti

1. Birinci madde.
Kaynak: https://x.com/ab/status/111 https://github.com/o/r/releases/tag/v1

2. İkinci madde: üç gönderi.
Kaynak: https://x.com/c/status/221 https://x.com/c/status/222 https://www.linkedin.com/posts/c-1_abc
Kaynak: https://x.com/c/status/223

3. Üçüncü: yalnızca haber ve profil.
Kaynak: https://example.com/haber https://x.com/profil

4. Dördüncü.
Kaynak: https://linkedin.com/feed/update/urn:li:activity:99
"""


class GonderiBaglantilariTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        (self.veri / "gundem").mkdir()
        self.dosya = self.veri / "gundem" / "2026-10-15.md"
        self.dosya.write_text(GUNDEM, encoding="utf-8")
        for y in (mock.patch.object(td, "VERI", self.veri), mock.patch.object(td, "bugun", return_value="2026-10-15")):
            y.start()
            self.addCleanup(y.stop)

    def test_mesajdaki_tek_gonderi_baglantisi(self):
        self.assertEqual(td.gonderi_baglantilari("bunu oku https://x.com/a/status/123 özetle"),
                         ["https://x.com/a/status/123"])

    def test_en_fazla_iki_ve_tekrarsiz(self):
        m = "https://x.com/a/status/1 https://x.com/a/status/2 https://x.com/a/status/3"
        self.assertEqual(td.gonderi_baglantilari(m), ["https://x.com/a/status/1", "https://x.com/a/status/2"])
        m = "https://x.com/a/status/1 https://x.com/a/status/1 https://x.com/a/status/2"
        self.assertEqual(td.gonderi_baglantilari(m), ["https://x.com/a/status/1", "https://x.com/a/status/2"])
        self.assertEqual(td.EN_FAZLA_GONDERI, 2)

    def test_profil_baglantisi_gonderi_sayilmaz(self):
        for m in ("https://x.com/elonmusk", "https://linkedin.com/in/biri", "https://twitter.com/a/likes"):
            with self.subTest(m=m):
                self.assertEqual(td.gonderi_baglantilari(m), [])

    def test_linkedin_gonderi_bicimleri(self):
        self.assertEqual(td.gonderi_baglantilari("https://www.linkedin.com/posts/biri_abc-123"),
                         ["https://www.linkedin.com/posts/biri_abc-123"])
        self.assertEqual(td.gonderi_baglantilari("https://www.linkedin.com/feed/update/urn:li:activity:5"),
                         ["https://www.linkedin.com/feed/update/urn:li:activity:5"])

    def test_sondaki_noktalama_kirpilir(self):
        self.assertEqual(td.gonderi_baglantilari("(bak: https://x.com/a/status/9)."), ["https://x.com/a/status/9"])
        self.assertEqual(td.gonderi_baglantilari("https://x.com/a/status/9?"), ["https://x.com/a/status/9"])

    def test_sosyal_olmayan_baglanti_yok_sayilir(self):
        self.assertEqual(td.gonderi_baglantilari("https://example.com/status/123 ve https://github.com/x/status/1"), [])

    def test_gundem_atfi_maddenin_sosyal_gonderilerini_verir(self):
        self.assertEqual(td.gonderi_baglantilari("1'i konuşalım"), ["https://x.com/ab/status/111"])  # github elenir

    def test_gundem_atfi_en_fazla_iki(self):
        self.assertEqual(td.gonderi_baglantilari("2'yi konuşalım"),
                         ["https://x.com/c/status/221", "https://x.com/c/status/222"])

    def test_gundem_maddesinde_gonderi_yoksa_bos(self):
        self.assertEqual(td.gonderi_baglantilari("3'ü konuşalım"), [])   # haber + profil: gönderi değil

    def test_gundem_linkedin_feed_update(self):
        self.assertEqual(td.gonderi_baglantilari("4. madde ne"), ["https://linkedin.com/feed/update/urn:li:activity:99"])

    def test_olmayan_madde_ve_olmayan_dosya(self):
        self.assertEqual(td.gonderi_baglantilari("9'u konuşalım"), [])
        self.dosya.unlink()
        self.assertEqual(td.gonderi_baglantilari("1'i konuşalım"), [])

    def test_mesajdaki_baglanti_atiftan_once_gelir(self):
        self.assertEqual(td.gonderi_baglantilari("1'i değil şunu oku https://x.com/z/status/77"),
                         ["https://x.com/z/status/77"])

    def test_saat_ifadesi_gundem_atfi_degil(self):
        self.assertEqual(td.gonderi_baglantilari("saat 1'de hatırlat"), [])

    def test_yalniz_ilk_atif_kullanilir(self):
        self.assertEqual(td.gonderi_baglantilari("1'i ve 2'yi oku"), ["https://x.com/ab/status/111"])

    def test_gundem_kaynaklari_madde_siniri(self):
        self.assertEqual(td.gundem_kaynaklari(1), ["https://x.com/ab/status/111", "https://github.com/o/r/releases/tag/v1"])
        self.assertEqual(len(td.gundem_kaynaklari(2)), 4)       # 'Kaynak:' satırları birleşir; kırpma gonderi_baglantilari'nda


class AktiflikTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        y = mock.patch.object(td, "VERI", self.veri)
        y.start()
        self.addCleanup(y.stop)
        self.dosya = self.veri / "telegram" / "aktiflik.json"

    def yaz(self, icerik):
        self.dosya.parent.mkdir(parents=True, exist_ok=True)
        self.dosya.write_text(icerik, encoding="utf-8")

    def test_dosya_yoksa_sifir(self):
        self.assertEqual(td.aktiflik_bitisi(), 0.0)

    def test_bozuk_dosyalar_sifir(self):
        for icerik in ("", "{bozuk", "[]", "[1]", "null", "5", '{"baska": 1}', '{"bitis": null}', '{"bitis": "abc"}',
                       '{"bitis": [1]}', '{"bitis": {}}'):
            with self.subTest(icerik=icerik):
                self.yaz(icerik)
                self.assertEqual(td.aktiflik_bitisi(), 0.0)

    def test_gecerli_deger(self):
        self.yaz('{"bitis": 1800000000.5}')
        self.assertEqual(td.aktiflik_bitisi(), 1800000000.5)
        self.yaz('{"bitis": "1800000000"}')
        self.assertEqual(td.aktiflik_bitisi(), 1800000000.0)

    def test_yaz_oku_gidis_donus(self):
        td.aktiflik_yaz(12345.0)
        self.assertEqual(td.aktiflik_bitisi(), 12345.0)
        self.assertTrue(self.dosya.exists())

    def test_gercek_veri_klasorune_yazilmadi(self):
        self.assertTrue(str(td.aktiflik_dosyasi()).startswith(str(self.veri)))


if __name__ == "__main__":
    unittest.main()
