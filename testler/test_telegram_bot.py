import time
import unittest
from datetime import datetime
from unittest import mock

import yardimci
import telegram_bot as tb

ORTAM = {"TELEGRAM_BOT_TOKEN": "sahte:token", "TELEGRAM_CHAT_ID": "111"}


def guncelleme(no, sohbet, metin):
    return {"update_id": no, "message": {"chat": {"id": sohbet}, "text": metin}}


class GonderTest(unittest.TestCase):
    def _gonder(self, metin):
        with mock.patch.dict("os.environ", ORTAM), mock.patch.object(tb.requests, "post") as post:
            post.return_value.json.return_value = {"result": {}}
            tb.gonder(metin)
        return post.call_args_list

    def test_kisa_mesaj_tek_parca(self):
        cagrilar = self._gonder("merhaba")
        self.assertEqual(len(cagrilar), 1)
        self.assertEqual(cagrilar[0].kwargs["json"]["chat_id"], "111")

    def test_uzun_mesaj_bolunur_ve_kayip_yok(self):
        metin = "a" * 9000
        cagrilar = self._gonder(metin)
        parcalar = [c.kwargs["json"]["text"] for c in cagrilar]
        self.assertEqual(len(parcalar), 3)
        self.assertTrue(all(len(p) <= 4096 for p in parcalar))
        self.assertEqual("".join(parcalar), metin)

    def test_tam_sinirda(self):
        self.assertEqual(len(self._gonder("a" * 4000)), 1)
        self.assertEqual(len(self._gonder("a" * 4001)), 2)

    def test_bos_metin_bir_cagri(self):
        self.assertEqual(len(self._gonder("")), 1)

    def test_yalniz_env_chat_id(self):
        for c in self._gonder("x" * 5000):
            self.assertEqual(c.kwargs["json"]["chat_id"], "111")

    def test_chat_id_yoksa_gonderilmez(self):
        with mock.patch.dict("os.environ", {"TELEGRAM_CHAT_ID": ""}), mock.patch.object(tb.requests, "post") as post:
            with self.assertRaises(SystemExit):
                tb.gonder("x")
        post.assert_not_called()

    def test_emoji_telegram_utf16_siniri(self):
        """Telegram sınırı UTF-16 birimiyle sayılır; 4000 emoji = 8000 birim > 4096."""
        parcalar = [c.kwargs["json"]["text"] for c in self._gonder("😀" * 4000)]
        for p in parcalar:
            self.assertLessEqual(len(p.encode("utf-16-le")) // 2, 4096)

    # --- brifing bölümleri: U+2063 satırı ile ayrı mesajlar
    AYRAC = "⁣"

    def _api_gonder(self, metin):
        with mock.patch.dict("os.environ", ORTAM), mock.patch.object(tb, "_api") as api:
            tb.gonder(metin)
        return [c.kwargs["text"] for c in api.call_args_list], api

    def test_bolumler_ayri_mesaj(self):
        metin = f"bir\niki\n{self.AYRAC}\nüç\n{self.AYRAC}\ndört"
        parcalar, api = self._api_gonder(metin)
        self.assertEqual(parcalar, ["bir\niki", "üç", "dört"])
        for c in api.call_args_list:
            self.assertEqual(c.args[0], "sendMessage")
            self.assertEqual(c.kwargs["chat_id"], "111")
            self.assertNotIn(self.AYRAC, c.kwargs["text"])

    def test_ayrac_olmayan_metin_tek_mesaj(self):
        self.assertEqual(self._api_gonder("tek\nbölüm")[0], ["tek\nbölüm"])

    def test_bos_bolumler_atlanir(self):
        parcalar, _ = self._api_gonder(f"{self.AYRAC}\n\n{self.AYRAC}\nA\n{self.AYRAC}\n{self.AYRAC}\n  \n{self.AYRAC}\nB\n")
        self.assertEqual(parcalar, ["A", "B"])

    def test_uzun_bolum_kendi_icinde_bolunur_ve_siniri_korur(self):
        uzun = "\n".join(["x" * 100] * 80)  # ~8100 karakter
        parcalar, _ = self._api_gonder(f"kısa\n{self.AYRAC}\n{uzun}")
        self.assertEqual(parcalar[0], "kısa")
        self.assertGreaterEqual(len(parcalar), 3)
        for p in parcalar:
            self.assertLessEqual(len(p.encode("utf-16-le")) // 2, 4096)
        self.assertEqual("".join(parcalar[1:]).replace("\n", ""), uzun.replace("\n", ""))

    def test_ayrac_satir_ici_ise_bolunmez(self):
        # yalnızca TEK BAŞINA satır olan U+2063 ayırıcıdır
        parcalar, _ = self._api_gonder(f"a{self.AYRAC}b")
        self.assertEqual(len(parcalar), 1)

    def test_yalniz_ayrac_en_az_bir_cagri(self):
        parcalar, _ = self._api_gonder(self.AYRAC)
        self.assertEqual(len(parcalar), 1)

    def test_gercek_brifing_ayraci_ile_uyumlu(self):
        import brifing_olustur as bo
        self.assertEqual(bo.PARCA, self.AYRAC)


class MesajiBolTest(unittest.TestCase):
    def boy(self, s):
        return len(s.encode("utf-16-le")) // 2

    def test_kisa_ve_bos(self):
        self.assertEqual(tb.mesaji_bol("merhaba"), ["merhaba"])
        self.assertEqual(tb.mesaji_bol(""), [""])

    def test_emoji_utf16_siniri_ve_kayipsiz(self):
        metin = "😀" * 4000
        p = tb.mesaji_bol(metin)
        self.assertTrue(all(self.boy(x) <= 4096 for x in p))
        self.assertEqual("".join(p), metin)

    def test_satir_sonundan_boler(self):
        metin = "\n".join(f"satır {i:04d} " + "x" * 90 for i in range(200))
        p = tb.mesaji_bol(metin)
        self.assertGreater(len(p), 1)
        self.assertEqual("".join(p), metin)
        for x in p[:-1]:
            self.assertTrue(x.endswith("\n"))
            self.assertLessEqual(self.boy(x), 4096)

    def test_tek_uzun_satir(self):
        metin = "a" * 9000
        p = tb.mesaji_bol(metin)
        self.assertEqual("".join(p), metin)
        self.assertTrue(all(self.boy(x) <= 4096 for x in p))

    def test_karisik_uzun_satir_emoji(self):
        metin = "başlık\n" + "é😀" * 3000 + "\nson"
        p = tb.mesaji_bol(metin)
        self.assertEqual("".join(p), metin)
        self.assertTrue(all(self.boy(x) <= 4096 and x for x in p))

    def test_vekil_cift_bolunmez(self):
        for x in tb.mesaji_bol("😀" * 5000):
            x.encode("utf-16-le")  # yarım vekil çifti olsaydı UnicodeEncodeError verirdi


class ToplaTest(yardimci.GeciciVeriTest):
    def _topla(self, guncellemeler):
        ayar = self.veri / "ayarlar"
        gonderilen = []
        with mock.patch.dict("os.environ", ORTAM), \
                mock.patch.object(tb, "VERI", self.veri), mock.patch.object(tb, "AYARLAR", ayar), \
                mock.patch.object(tb, "_api", return_value=guncellemeler), \
                mock.patch.object(tb, "gonder", side_effect=gonderilen.append), \
                mock.patch.object(tb.subprocess, "run") as calistir, \
                mock.patch("builtins.print"):
            tb.topla()
        return ayar, gonderilen, calistir

    def _gorev_dosyasi(self, ayar):
        dosyalar = list((ayar / "gorevler").glob("*.md")) if (ayar / "gorevler").exists() else []
        return dosyalar[0].read_text(encoding="utf-8") if dosyalar else ""

    def test_yabanci_chat_yok_sayilir(self):
        ayar, gonderilen, calistir = self._topla([guncelleme(5, 999, "ekle 1"), guncelleme(6, 999, "Yeni görev")])
        self.assertEqual(self._gorev_dosyasi(ayar), "")
        calistir.assert_not_called()
        self.assertEqual(gonderilen, [])
        self.assertEqual((self.veri / "telegram_ofset.txt").read_text(), "7")  # ofset yine ilerler

    def test_gorkemden_gorev_eklenir(self):
        ayar, gonderilen, _ = self._topla([guncelleme(1, 111, "- Rapor yaz\n• Mail at"), guncelleme(2, 999, "Saldırgan görevi")])
        icerik = self._gorev_dosyasi(ayar)
        self.assertIn("- [ ] Rapor yaz", icerik)
        self.assertIn("- [ ] Mail at", icerik)
        self.assertNotIn("Saldırgan", icerik)
        self.assertEqual(len(gonderilen), 1)

    def test_yok_ve_komutlar_atlanir(self):
        ayar, _, _ = self._topla([guncelleme(1, 111, "yok"), guncelleme(2, 111, "/start"), guncelleme(3, 111, "-")])
        self.assertEqual(self._gorev_dosyasi(ayar), "")

    def test_ekle_onayi_yalniz_gorkemden(self):
        _, _, calistir = self._topla([guncelleme(1, 111, "ekle 1 3")])
        self.assertEqual(calistir.call_args.args[0][-3:], ["--onayla", "1", "3"])
        calistir.reset_mock()
        _, _, calistir = self._topla([guncelleme(1, 222, "ekle 1 3")])
        calistir.assert_not_called()

    def test_ekle_enjeksiyonu_sadece_rakam(self):
        _, _, calistir = self._topla([guncelleme(1, 111, "ekle 1; calc.exe")])
        calistir.assert_not_called()  # tam eşleşme değil → komut olarak çalışmaz

    def test_chat_id_tur_farki(self):
        ayar, _, _ = self._topla([guncelleme(1, "111", "Metin görevi")])
        self.assertIn("Metin görevi", self._gorev_dosyasi(ayar))

    def test_mesajsiz_guncelleme(self):
        self._topla([{"update_id": 9, "edited_message": {"chat": {"id": 111}, "text": "x"}}])


def guncelleme_t(no, sohbet, metin, tarih):
    return {"update_id": no, "message": {"chat": {"id": sohbet}, "text": metin, "date": tarih}}


class DinleyiciVeAksamTest(yardimci.GeciciVeriTest):
    """topla: dinleyici aktifken atlar; akşam sorusundan önceki mesaj görev sayılmaz; gorev_tarihi."""

    def _gorev_dosyasi(self, ayar):
        dosyalar = list((ayar / "gorevler").glob("*.md")) if (ayar / "gorevler").exists() else []
        return dosyalar[0].read_text(encoding="utf-8") if dosyalar else ""

    def _veri_yaz(self, ad, icerik):
        yol = self.veri / "telegram" / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(str(icerik), encoding="utf-8")

    def _topla_api(self, guncellemeler):
        ayar = self.veri / "ayarlar"
        gonderilen = []
        with mock.patch.dict("os.environ", ORTAM),                 mock.patch.object(tb, "VERI", self.veri), mock.patch.object(tb, "AYARLAR", ayar),                 mock.patch.object(tb, "_api", return_value=guncellemeler) as api,                 mock.patch.object(tb, "gonder", side_effect=gonderilen.append),                 mock.patch.object(tb.subprocess, "run"), mock.patch("builtins.print"):
            kod = tb.topla()
        return ayar, api, kod

    # --- dinleyici nabzı
    def test_dinleyici_aktifken_topla_atlar(self):
        self._veri_yaz("dinleyici.nabiz", time.time())
        ayar, api, kod = self._topla_api([guncelleme(1, 111, "Görev")])
        self.assertEqual(kod, 0)
        api.assert_not_called()                 # getUpdates yok: 409 çakışması olmaz
        self.assertFalse((self.veri / "telegram_ofset.txt").exists())
        self.assertEqual(self._gorev_dosyasi(ayar), "")

    def test_eski_veya_bozuk_nabiz_aktif_sayilmaz(self):
        with mock.patch.object(tb, "VERI", self.veri):
            self.assertFalse(tb.dinleyici_aktif())                      # dosya yok
            self._veri_yaz("dinleyici.nabiz", time.time() - tb.NABIZ_SINIRI - 1)
            self.assertFalse(tb.dinleyici_aktif())
            self._veri_yaz("dinleyici.nabiz", "bozuk")
            self.assertFalse(tb.dinleyici_aktif())
            self._veri_yaz("dinleyici.nabiz", time.time() - 10)
            self.assertTrue(tb.dinleyici_aktif())
        self._veri_yaz("dinleyici.nabiz", "bozuk")
        ayar, api, _ = self._topla_api([guncelleme(1, 111, "Görev")])
        api.assert_called_once()
        self.assertIn("Görev", self._gorev_dosyasi(ayar))

    # --- akşam sorusu zamanı
    def test_soruden_onceki_mesaj_gorev_degil(self):
        soru = time.time() - 600
        self._veri_yaz("aksam_sorusu.txt", soru)
        ayar, _, _ = self._topla_api([guncelleme_t(1, 111, "Gün içi sohbet", soru - 50),
                                      guncelleme_t(2, 111, "Gerçek görev", soru + 50),
                                      guncelleme_t(3, 111, "Tam sınır", soru)])
        metin = self._gorev_dosyasi(ayar)
        self.assertNotIn("Gün içi sohbet", metin)
        self.assertIn("- [ ] Gerçek görev", metin)
        self.assertIn("- [ ] Tam sınır", metin)

    def test_hedef_dosya_sorunun_ertesi_gunu(self):
        soru = time.time() - 600
        self._veri_yaz("aksam_sorusu.txt", soru)
        ayar, _, _ = self._topla_api([guncelleme_t(1, 111, "Görev", soru + 5)])
        dosya = list((ayar / "gorevler").glob("*.md"))
        self.assertEqual([d.stem for d in dosya], [tb.gorev_tarihi(soru)])

    def test_soru_yoksa_tarih_filtresi_uygulanmaz(self):
        ayar, _, _ = self._topla_api([guncelleme_t(1, 111, "Tarihsiz görev", 1)])
        self.assertIn("Tarihsiz görev", self._gorev_dosyasi(ayar))

    def test_pencere_disi_soru_yok_sayilir(self):
        with mock.patch.object(tb, "VERI", self.veri):
            self._veri_yaz("aksam_sorusu.txt", time.time() - tb.AKSAM_PENCERESI - 1)
            self.assertIsNone(tb.aksam_sorusu_zamani())
            self._veri_yaz("aksam_sorusu.txt", "bozuk")
            self.assertIsNone(tb.aksam_sorusu_zamani())
            self._veri_yaz("aksam_sorusu.txt", time.time() - 60)
            self.assertIsNotNone(tb.aksam_sorusu_zamani())
            tb.aksam_sorusunu_kapat()
            self.assertIsNone(tb.aksam_sorusu_zamani())
            tb.aksam_sorusunu_kapat()           # ikinci kez hata vermez

    def test_sor_komutu_bayragi_yazar(self):
        with mock.patch.dict("os.environ", ORTAM), mock.patch.object(tb, "VERI", self.veri),                 mock.patch.object(tb, "gonder") as gonder, mock.patch("sys.argv", ["bot", "sor"]):
            self.assertEqual(tb.main(), 0)
        gonder.assert_called_once()
        with mock.patch.object(tb, "VERI", self.veri):
            self.assertLess(time.time() - tb.aksam_sorusu_zamani(), 5)


class GorevTarihiTest(unittest.TestCase):
    def test_soru_zamani_ertesi_gun(self):
        t = datetime(2026, 10, 13, 21, 0).timestamp()
        self.assertEqual(tb.gorev_tarihi(t), "2026-10-14")

    def test_gece_yarisina_yakin_soru(self):
        self.assertEqual(tb.gorev_tarihi(datetime(2026, 10, 13, 23, 59).timestamp()), "2026-10-14")

    def test_ay_ve_yil_sonu(self):
        self.assertEqual(tb.gorev_tarihi(datetime(2026, 10, 31, 21, 0).timestamp()), "2026-11-01")
        self.assertEqual(tb.gorev_tarihi(datetime(2026, 12, 31, 21, 0).timestamp()), "2027-01-01")

    def test_soru_yoksa_ogleden_once_bugun_sonra_yarin(self):
        class Sahte(datetime):
            simdi = None

            @classmethod
            def now(cls, tz=None):
                return cls.simdi

        with mock.patch.object(tb, "datetime", Sahte):
            for saat, dakika, beklenen in ((0, 5, "2026-10-13"), (11, 59, "2026-10-13"), (12, 0, "2026-10-14"),
                                           (21, 0, "2026-10-14")):
                with self.subTest(saat=saat, dakika=dakika):
                    Sahte.simdi = datetime(2026, 10, 13, saat, dakika)
                    self.assertEqual(tb.gorev_tarihi(), beklenen)
                    self.assertEqual(tb.gorev_tarihi(None), beklenen)


if __name__ == "__main__":
    unittest.main()
