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

PAROLA = "dogru-parola-12345"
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
    """Kapı durumu, parola özeti, akşam bayrağı ve görev klasörü geçici dizinde; tüm dış etkiler mock."""

    @classmethod
    def setUpClass(cls):
        cls.kayit = kapi.ozet_olustur(PAROLA)

    def setUp(self):
        super().setUp()
        self.ayarlar = self.veri / "ayarlar"
        self.durum_dosyasi = self.veri / "telegram" / "oturum.json"
        self.parola_dosyasi = self.veri / "parola.ozet"
        self.parola_dosyasi.write_text(self.kayit, encoding="utf-8")
        self.gonderilen = []
        self.isle = mock.Mock()
        self.api = mock.Mock()
        self.onay = mock.Mock(return_value=["1", "3"])
        yamalar = [
            mock.patch.dict("os.environ", ORTAM),
            mock.patch.object(kapi, "DURUM_DOSYASI", self.durum_dosyasi),
            mock.patch.object(kapi, "PAROLA_DOSYASI", self.parola_dosyasi),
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


class MesajIsleSifresizTest(MesajTemel):
    def test_ekle_n_sifresiz_ve_oturum_kapaliyken(self):
        self.assertTrue(td.mesaj_isle(self.mesaj("ekle 1 3")))
        self.onay.assert_called_once_with("ekle 1 3")
        self.assertIn("1 3", self.gonderilen[0])
        self.isle.assert_not_called()
        self.assertIsNone(self.durum())            # şifre istenmedi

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
        self.assertIn("Oturum kapalı", self.gonderilen[0])   # kapıya düştü, şifre istendi
        self.isle.assert_not_called()

    def test_soru_ani_dahil_komut_degil(self):
        soru = time.time() - 100
        self.aksam_sorusu(soru)
        td.mesaj_isle(self.mesaj("/durum", tarih=soru + 5))
        self.assertEqual(self.gorev_dosyalari(), [])       # / ile başlayan görev olmaz
        self.assertIn("Oturum kapalı", self.gonderilen[0])

    def test_soru_ani_tam_sinirda_gorev_sayilir(self):
        soru = time.time() - 100
        self.aksam_sorusu(soru)
        td.mesaj_isle(self.mesaj("Tam sınır", tarih=soru))
        self.assertIn("Tam sınır", self.gorev_metni())

    def test_pencere_disi_soru_yok_sayilir(self):
        self.aksam_sorusu(time.time() - tb.AKSAM_PENCERESI - 60)
        td.mesaj_isle(self.mesaj("Geç kalan"))
        self.assertEqual(self.gorev_dosyalari(), [])
        self.assertIn("Oturum kapalı", self.gonderilen[0])


class MesajIsleSifreBekleniyorTest(MesajTemel):
    def test_sifre_beklenirken_aksam_cevabi_dosyaya_yazilmaz(self):
        soru = time.time() - 200
        bayrak = self.aksam_sorusu(soru)
        self.durum_yaz(sifre_istendi=time.time() - 10, bekleyen="merhaba")
        td.mesaj_isle(self.mesaj("yanlis-sifre-denemesi", tarih=soru + 100))
        self.assertEqual(self.gorev_dosyalari(), [])
        self.assertNotIn("yanlis-sifre-denemesi", self.gorev_metni())
        self.assertTrue(bayrak.exists())                    # akşam bayrağı tüketilmedi
        self.assertEqual(self.durum()["yanlis"], 1)        # şifre denemesi sayıldı
        self.assertIn("Yanlış şifre", self.gonderilen[0])

    def test_sifre_beklenirken_dogru_sifre_gorev_dosyasina_dusmez(self):
        soru = time.time() - 200
        self.aksam_sorusu(soru)
        self.durum_yaz(sifre_istendi=time.time() - 10, bekleyen="/durum")
        td.mesaj_isle(self.mesaj(PAROLA, tarih=soru + 100))
        self.assertEqual(self.gorev_dosyalari(), [])
        self.assertNotIn(PAROLA, self.gorev_metni())
        self.assertTrue(self.durum()["oturum"])
        self.api.assert_called_once()                       # şifre mesajı sohbetten silinmeye çalışıldı
        self.assertEqual(self.api.call_args.args[0], "deleteMessage")

    def test_sifre_istegi_suresi_dolmussa_aksam_cevabi_gecerli(self):
        soru = time.time() - 1000
        self.aksam_sorusu(soru)
        self.durum_yaz(sifre_istendi=time.time() - kapi.SIFRE_BEKLEME - 5)
        td.mesaj_isle(self.mesaj("Gerçek görev", tarih=soru + 100))
        self.assertIn("Gerçek görev", self.gorev_metni())


class MesajIsleKapiTest(MesajTemel):
    def test_kapali_oturumda_mesaj_beklemeye_alinir_ve_sifre_istenir(self):
        td.mesaj_isle(self.mesaj("posta özetle"))
        d = self.durum()
        self.assertEqual(d["bekleyen"], "posta özetle")
        self.assertIn("sifre_istendi", d)
        self.assertNotIn("oturum", d)
        self.assertEqual(self.gonderilen, ["Oturum kapalı. Şifreni yaz (mesajın beklemede)."])
        self.isle.assert_not_called()

    def test_bekleyen_2000_karakterle_sinirli(self):
        td.mesaj_isle(self.mesaj("x" * 5000))
        self.assertEqual(len(self.durum()["bekleyen"]), 2000)

    def test_sifre_kurulu_degilse(self):
        self.parola_dosyasi.unlink()
        td.mesaj_isle(self.mesaj("selam"))
        self.assertIn("Şifre henüz belirlenmedi", self.gonderilen[0])
        self.isle.assert_not_called()
        self.assertNotIn("bekleyen", self.durum())

    def test_dogru_sifrede_bekleyen_islenir(self):
        td.mesaj_isle(self.mesaj("/durum"))
        self.gonderilen.clear()
        td.mesaj_isle(self.mesaj(PAROLA))
        self.isle.assert_called_once()
        self.assertEqual(self.isle.call_args.args[0], "/durum")
        d = self.durum()
        self.assertTrue(d["oturum"])
        self.assertNotIn("bekleyen", d)
        self.assertEqual(d["yanlis"], 0)
        self.assertIn("Oturum açıldı", self.gonderilen[0])
        self.assertEqual(self.api.call_args.args[0], "deleteMessage")
        self.assertEqual(self.api.call_args.kwargs["message_id"], 77)

    def test_yanlis_sifre_bekleyeni_siler_ve_isleme_almaz(self):
        td.mesaj_isle(self.mesaj("gizli komut"))
        td.mesaj_isle(self.mesaj("yanlis"))
        d = self.durum()
        self.assertNotIn("bekleyen", d)
        self.assertEqual(d["yanlis"], 1)
        self.assertIn("Kalan hak: 2", self.gonderilen[-1])
        self.isle.assert_not_called()
        # şifre isteği düştü: sıradaki mesaj yeniden şifre ister, yeni bekleyen olur
        td.mesaj_isle(self.mesaj("bir daha"))
        self.assertEqual(self.durum()["bekleyen"], "bir daha")

    def test_uc_yanlis_kilitler_ve_dogru_sifre_de_acmaz(self):
        # her yanlıştan sonra şifre isteği düşer: sıradaki mesaj yeniden şifre ister (deneme = istek + yanlış)
        for deneme in ("a", "b", "c"):
            td.mesaj_isle(self.mesaj("istek"))
            td.mesaj_isle(self.mesaj(deneme))
        self.assertIn("ALARM", self.gonderilen[-1])
        self.assertTrue(kapi.kilitli(self.durum()))
        self.gonderilen.clear()
        td.mesaj_isle(self.mesaj(PAROLA))
        td.mesaj_isle(self.mesaj("/durum"))
        self.assertFalse(self.durum().get("oturum"))
        self.assertEqual(len(self.gonderilen), 1)           # kilit bildirimi yalnızca bir kez
        self.assertIn("Kapı kilitli", self.gonderilen[0])
        self.isle.assert_not_called()

    def test_kilit_varken_ekle_n_ve_aksam_cevabi_calisir(self):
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

    def test_otuz_dakika_gecince_yeniden_sifre(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 1801)
        td.mesaj_isle(self.mesaj("/durum"))
        self.isle.assert_not_called()
        self.assertIn("Oturum kapalı", self.gonderilen[0])
        self.assertNotIn("oturum", self.durum())

    def test_isle_istisna_atsa_durum_yine_yazilir(self):
        self.durum_yaz(oturum=True, son_hareket=time.time() - 60, yanlis=1)
        self.isle.side_effect = RuntimeError("ajan çöktü")
        with self.assertRaises(RuntimeError):
            td.mesaj_isle(self.mesaj("selam"))
        self.assertEqual(self.durum()["yanlis"], 1)


class HatKapaliykenTest(MesajTemel):
    def test_sifresiz_olmayan_mesaj_false_doner_kapiya_dokunmaz(self):
        self.assertIs(td.mesaj_isle(self.mesaj("merhaba"), hat_kapaliyken=True), False)
        self.assertIs(td.mesaj_isle(self.mesaj("/durum"), hat_kapaliyken=True), False)
        self.assertIsNone(self.durum())
        self.assertEqual(self.gonderilen, [])
        self.isle.assert_not_called()

    def test_kayitli_durum_degismez(self):
        onceki = {"yanlis": 1, "sifre_istendi": time.time() - 5, "bekleyen": "eski"}
        self.durum_yaz(**onceki)
        ham = self.durum_dosyasi.read_bytes()
        self.assertIs(td.mesaj_isle(self.mesaj(PAROLA), hat_kapaliyken=True), False)
        self.assertIs(td.mesaj_isle(self.mesaj("yanlis"), hat_kapaliyken=True), False)
        self.assertEqual(self.durum_dosyasi.read_bytes(), ham)    # ne sayaç ne oturum ne bekleyen
        self.assertEqual(self.gonderilen, [])

    def test_sifre_ayni_mesaj_yanlis_sayilmaz(self):
        td.mesaj_isle(self.mesaj("kuyrukta bekleyen"), hat_kapaliyken=True)
        self.assertIsNone(self.durum())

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
