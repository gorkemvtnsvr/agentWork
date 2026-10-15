"""telegram_kapi.py: şifre özeti (Şef paneli), kimlik, oturum süresi, hız sınırı, acil kilit. Gerçek secrets/ ve veri/ kullanılmaz."""
import contextlib
import io
import sys
import unittest
from unittest import mock

import yardimci
import telegram_kapi as kapi

SIMDI = 1_800_000_000.0
PAROLA = "dogru-parola-12345"


class OzetTest(yardimci.GeciciVeriTest):
    @classmethod
    def setUpClass(cls):
        cls.kayit = kapi.ozet_olustur(PAROLA)   # scrypt pahalı: bir kez

    def test_ozet_bicimi_ve_parola_saklanmaz(self):
        parcalar = self.kayit.split("$")
        self.assertEqual(parcalar[0], "scrypt")
        self.assertEqual(len(parcalar), 6)
        self.assertNotIn(PAROLA, self.kayit)

    def test_dogru_ve_yanlis_parola(self):
        self.assertTrue(kapi.parola_dogru(PAROLA, self.kayit))
        self.assertFalse(kapi.parola_dogru(PAROLA + "x", self.kayit))
        self.assertFalse(kapi.parola_dogru("", self.kayit))
        self.assertFalse(kapi.parola_dogru(PAROLA.upper(), self.kayit))

    def test_tuz_rastgele(self):
        self.assertNotEqual(self.kayit, kapi.ozet_olustur(PAROLA))

    def test_bozuk_kayitlar_false(self):
        tur, n, r, p, tuz, ozet = self.kayit.split("$")
        for bozuk in ("", "abc", "scrypt$1$2", f"md5${n}${r}${p}${tuz}${ozet}", f"scrypt$x${r}${p}${tuz}${ozet}",
                      f"scrypt${n}${r}${p}$zz${ozet}", f"scrypt$3${r}${p}${tuz}${ozet}",   # n 2'nin kuvveti değil
                      f"scrypt$0${r}${p}${tuz}${ozet}", self.kayit + "$fazla"):
            with self.subTest(kayit=bozuk[:30]):
                self.assertFalse(kapi.parola_dogru(PAROLA, bozuk))

    def test_bozuk_beklenen_ozet_hex_degil_false(self):
        # özet alanı bozuksa (hex değil) istisna fırlatmadan False dönmeli
        tur, n, r, p, tuz, ozet = self.kayit.split("$")
        self.assertFalse(kapi.parola_dogru(PAROLA, f"scrypt${n}${r}${p}${tuz}$ZZZZ"))

    def test_asiri_bellek_isteyen_kayit_false(self):
        tur, n, r, p, tuz, ozet = self.kayit.split("$")
        self.assertFalse(kapi.parola_dogru(PAROLA, f"scrypt${2 ** 30}${r}${p}${tuz}${ozet}"))

    def test_dosya_yoksa_false_varsa_okur(self):
        dosya = self.veri / "parola.ozet"
        with mock.patch.object(kapi, "PAROLA_DOSYASI", dosya):
            self.assertFalse(kapi.parola_dogru(PAROLA))
            self.assertFalse(kapi.parola_kurulu())
            dosya.write_text(self.kayit + "\n", encoding="utf-8")
            self.assertTrue(kapi.parola_kurulu())
            self.assertTrue(kapi.parola_dogru(PAROLA))
            self.assertFalse(kapi.parola_dogru("baska"))
            dosya.write_text("bozuk icerik", encoding="utf-8")
            self.assertFalse(kapi.parola_dogru(PAROLA))


class YetkiliMiTest(unittest.TestCase):
    def setUp(self):
        y = mock.patch.dict("os.environ", {"TELEGRAM_CHAT_ID": "111"})
        y.start()
        self.addCleanup(y.stop)

    @staticmethod
    def msg(**ek):
        m = {"chat": {"id": 111, "type": "private"}, "from": {"id": 111, "is_bot": False}, "text": "x"}
        m.update(ek)
        return m

    def test_gorkem_ozel_sohbet(self):
        self.assertTrue(kapi.yetkili_mi(self.msg()))
        self.assertTrue(kapi.yetkili_mi(self.msg(chat={"id": "111", "type": "private"})))  # str/int farkı

    def test_grup_ve_kanal_reddedilir(self):
        for tur in ("group", "supergroup", "channel", None):
            with self.subTest(tur=tur):
                self.assertFalse(kapi.yetkili_mi(self.msg(chat={"id": 111, "type": tur})))

    def test_grup_negatif_kimlik(self):
        self.assertFalse(kapi.yetkili_mi(self.msg(chat={"id": -100111, "type": "supergroup"})))

    def test_yabanci_sohbet(self):
        self.assertFalse(kapi.yetkili_mi(self.msg(chat={"id": 222, "type": "private"})))

    def test_farkli_gonderen_reddedilir(self):
        self.assertFalse(kapi.yetkili_mi(self.msg(**{"from": {"id": 222, "is_bot": False}})))

    def test_gonderen_yoksa_reddedilir(self):
        m = self.msg()
        del m["from"]
        self.assertFalse(kapi.yetkili_mi(m))

    def test_bot_reddedilir(self):
        self.assertFalse(kapi.yetkili_mi(self.msg(**{"from": {"id": 111, "is_bot": True}})))

    def test_iletilmis_mesaj_reddedilir(self):
        for alan in ("forward_origin", "forward_from", "forward_from_chat", "forward_date"):
            with self.subTest(alan=alan):
                self.assertFalse(kapi.yetkili_mi(self.msg(**{alan: {"type": "user"} if alan != "forward_date" else 1})))

    def test_bos_mesaj_ve_eksik_alanlar(self):
        self.assertFalse(kapi.yetkili_mi({}))
        self.assertFalse(kapi.yetkili_mi({"chat": None, "from": None}))

    def test_env_yoksa_hicbir_sey_yetkili_degil(self):
        for deger in ("", None):
            with self.subTest(deger=deger):
                env = {"TELEGRAM_CHAT_ID": deger} if deger is not None else {}
                with mock.patch.dict("os.environ", env, clear=deger is None):
                    self.assertFalse(kapi.yetkili_mi({"chat": {"id": None, "type": "private"},
                                                      "from": {"id": None, "is_bot": False}}))
                    self.assertFalse(kapi.yetkili_mi({"chat": {"id": "", "type": "private"},
                                                      "from": {"id": "", "is_bot": False}}))


class OturumTest(unittest.TestCase):
    def test_otuz_dakika_siniri(self):
        d = {"oturum": True, "son_hareket": SIMDI}
        self.assertEqual(kapi.OTURUM_SURESI, 1800)
        self.assertTrue(kapi.oturum_acik(d, SIMDI + 1799))
        self.assertFalse(kapi.oturum_acik(d, SIMDI + 1800))
        self.assertFalse(kapi.oturum_acik(d, SIMDI + 1801))
        self.assertTrue(kapi.oturum_acik(d, SIMDI))

    def test_oturum_bayragi_yoksa_kapali(self):
        self.assertFalse(kapi.oturum_acik({"son_hareket": SIMDI}, SIMDI))
        self.assertFalse(kapi.oturum_acik({"oturum": False, "son_hareket": SIMDI}, SIMDI))
        self.assertFalse(kapi.oturum_acik({}, SIMDI))

    def test_son_hareket_yoksa_kapali(self):
        self.assertFalse(kapi.oturum_acik({"oturum": True}, SIMDI))

    def test_kilit_ve_sifre_bekleme(self):
        self.assertTrue(kapi.kilitli({"kilit_bitis": SIMDI + 10}, SIMDI))
        self.assertFalse(kapi.kilitli({"kilit_bitis": SIMDI}, SIMDI))
        self.assertFalse(kapi.kilitli({}, SIMDI))
        self.assertTrue(kapi.sifre_bekleniyor({"sifre_istendi": SIMDI - 299}, SIMDI))
        self.assertFalse(kapi.sifre_bekleniyor({"sifre_istendi": SIMDI - 300}, SIMDI))
        self.assertFalse(kapi.sifre_bekleniyor({}, SIMDI))

    def test_oturumu_kapat_yanlis_sayacini_ve_kilidi_korur(self):
        d = {"oturum": True, "son_hareket": SIMDI, "sohbet_kimligi": "abc", "sef_kimligi": "def", "mod": "sef",
             "sifre_istendi": SIMDI, "bekleyen": "x", "yanlis": 2, "kilit_bitis": SIMDI + 99, "acil_kilit": True,
             "mesajlar": [SIMDI], "kilit_bildirildi": True}
        sonuc = kapi.oturumu_kapat(d)
        self.assertIs(sonuc, d)
        for a in ("oturum", "son_hareket", "sohbet_kimligi", "sef_kimligi", "mod", "sifre_istendi", "bekleyen"):
            self.assertNotIn(a, d)
        self.assertEqual(d["yanlis"], 2)
        self.assertEqual(d["kilit_bitis"], SIMDI + 99)
        self.assertTrue(d["acil_kilit"])                    # kapatma acil kilidi ve hız sayacını silmez
        self.assertEqual(d["mesajlar"], [SIMDI])

    def test_oturumu_kapat_bos_durum(self):
        self.assertEqual(kapi.oturumu_kapat({}), {})


class HizSiniriTest(unittest.TestCase):
    def test_sinir_40(self):
        self.assertEqual(kapi.HIZ_SINIRI, 40)

    def test_kirk_mesaj_serbest_kirk_birinci_kilitler(self):
        d = {"oturum": True, "son_hareket": SIMDI, "sohbet_kimligi": "S", "sef_kimligi": "F", "mod": "sef"}
        for i in range(kapi.HIZ_SINIRI):
            self.assertFalse(kapi.hiz_asildi(d, SIMDI + i), f"{i + 1}. mesaj")
        self.assertTrue(kapi.oturum_acik(d, SIMDI + 40))
        self.assertTrue(kapi.hiz_asildi(d, SIMDI + 40))
        self.assertEqual(d["kilit_bitis"], SIMDI + 40 + kapi.KILIT_SURESI)
        self.assertEqual(d["mesajlar"], [])
        for a in ("oturum", "sohbet_kimligi", "sef_kimligi", "mod"):
            self.assertNotIn(a, d)
        self.assertTrue(kapi.kilitli(d, SIMDI + 41))
        self.assertTrue(kapi.kilitli(d, SIMDI + 40 + 3599))
        self.assertFalse(kapi.kilitli(d, SIMDI + 40 + 3601))

    def test_pencere_kayar_bir_saatten_eski_sayilmaz(self):
        d = {}
        for i in range(kapi.HIZ_SINIRI):
            kapi.hiz_asildi(d, SIMDI)
        self.assertFalse(kapi.hiz_asildi(d, SIMDI + 3600))      # tam 3600 sn: pencere dışı
        self.assertEqual(d["mesajlar"], [SIMDI + 3600])

    def test_pencere_icindeki_mesajlar_sayilir(self):
        d = {}
        for i in range(kapi.HIZ_SINIRI):
            kapi.hiz_asildi(d, SIMDI)
        self.assertTrue(kapi.hiz_asildi(d, SIMDI + 3599))

    def test_kilitten_sonra_sayac_sifirdan_baslar(self):
        d = {}
        for i in range(kapi.HIZ_SINIRI + 1):
            kapi.hiz_asildi(d, SIMDI + i)
        simdi = SIMDI + 3 * 3600
        self.assertFalse(kapi.kilitli(d, simdi))
        self.assertFalse(kapi.hiz_asildi(d, simdi))
        self.assertEqual(len(d["mesajlar"]), 1)

    def test_bos_durum(self):
        d = {}
        self.assertFalse(kapi.hiz_asildi(d, SIMDI))
        self.assertEqual(d["mesajlar"], [SIMDI])

    def test_siskin_kayit_kilitler_ve_sifirlanir(self):
        d = {"mesajlar": [SIMDI - 1] * 500}
        self.assertTrue(kapi.hiz_asildi(d, SIMDI))
        self.assertTrue(kapi.kilitli(d, SIMDI + 1))
        self.assertLessEqual(len(d["mesajlar"]), kapi.HIZ_SINIRI + 1)


class AcilKilitTest(yardimci.GeciciVeriTest):
    def test_acil_kilitle_oturumu_kapatir_ve_suresiz_kilitler(self):
        d = {"oturum": True, "son_hareket": SIMDI, "sohbet_kimligi": "S", "sef_kimligi": "F", "mod": "sef"}
        self.assertIs(kapi.acil_kilitle(d), d)
        self.assertTrue(d["acil_kilit"])
        for a in ("oturum", "sohbet_kimligi", "sef_kimligi", "mod", "son_hareket"):
            self.assertNotIn(a, d)
        self.assertTrue(kapi.kilitli(d, SIMDI))
        self.assertTrue(kapi.kilitli(d, SIMDI + 10 ** 9))       # süre dolmaz
        self.assertFalse(kapi.oturum_acik(d, SIMDI))

    def test_acil_kilit_yok_ve_kilit_bitis_gecmisse_kilitli_degil(self):
        self.assertFalse(kapi.kilitli({"acil_kilit": False, "kilit_bitis": SIMDI - 1}, SIMDI))

    def test_sure_dolsa_da_acil_kilit_acilmaz(self):
        self.assertTrue(kapi.kilitli({"acil_kilit": True, "kilit_bitis": SIMDI + 10}, SIMDI + 100))

    def test_kilit_ac_komutu_ikisini_de_temizler(self):
        dosya = self.veri / "telegram" / "oturum.json"
        with mock.patch.object(kapi, "DURUM_DOSYASI", dosya):
            kapi.durum_yaz({"acil_kilit": True, "kilit_bitis": SIMDI * 2, "yanlis": 2, "kilit_bildirildi": True})
            self.assertTrue(kapi.kilitli(kapi.durum_oku()))
            with mock.patch.object(sys, "argv", ["telegram_kapi.py", "kilit-ac"]), \
                    contextlib.redirect_stdout(io.StringIO()) as cikti:
                self.assertEqual(kapi.main(), 0)
            self.assertIn("Kilit kaldırıldı", cikti.getvalue())
            d = kapi.durum_oku()
            self.assertNotIn("acil_kilit", d)
            self.assertNotIn("kilit_bitis", d)
            self.assertEqual(d["yanlis"], 0)
            self.assertFalse(kapi.kilitli(d))

    def test_durum_komutu_kilidi_degistirmez(self):
        dosya = self.veri / "telegram" / "oturum.json"
        with mock.patch.object(kapi, "DURUM_DOSYASI", dosya):
            kapi.durum_yaz({"acil_kilit": True})
            with mock.patch.object(sys, "argv", ["telegram_kapi.py", "durum"]), \
                    contextlib.redirect_stdout(io.StringIO()) as cikti:
                kapi.main()
            self.assertIn("kilitli: True", cikti.getvalue())
            self.assertTrue(kapi.durum_oku()["acil_kilit"])


class OturumuTazeleTest(unittest.TestCase):
    def test_kapali_oturum_acilir_true(self):
        d = {}
        self.assertTrue(kapi.oturumu_tazele(d, SIMDI))
        self.assertTrue(d["oturum"])
        self.assertEqual(d["son_hareket"], SIMDI)
        self.assertTrue(kapi.oturum_acik(d, SIMDI + 1))

    def test_acik_oturumda_false_baglam_korunur(self):
        d = {"oturum": True, "son_hareket": SIMDI, "sohbet_kimligi": "S", "sef_kimligi": "F", "mod": "sef"}
        self.assertFalse(kapi.oturumu_tazele(d, SIMDI + 1799))
        self.assertEqual((d["sohbet_kimligi"], d["sef_kimligi"], d["mod"]), ("S", "F", "sef"))
        self.assertEqual(d["son_hareket"], SIMDI)               # süreyi çağıran uzatır

    def test_otuz_dakika_sonra_baglam_duser(self):
        d = {"oturum": True, "son_hareket": SIMDI, "sohbet_kimligi": "S", "sef_kimligi": "F", "mod": "sef"}
        self.assertTrue(kapi.oturumu_tazele(d, SIMDI + 1800))
        for a in ("sohbet_kimligi", "sef_kimligi", "mod"):
            self.assertNotIn(a, d)
        self.assertTrue(d["oturum"])
        self.assertEqual(d["son_hareket"], SIMDI + 1800)

    def test_oturum_bayragi_yok_ama_baglam_var_duser(self):
        d = {"sohbet_kimligi": "S", "mod": "sef"}
        self.assertTrue(kapi.oturumu_tazele(d, SIMDI))
        self.assertNotIn("sohbet_kimligi", d)
        self.assertNotIn("mod", d)

    def test_kilit_ve_hiz_sayaci_korunur(self):
        d = {"kilit_bitis": SIMDI + 99, "acil_kilit": True, "mesajlar": [SIMDI], "yanlis": 1}
        kapi.oturumu_tazele(d, SIMDI)
        self.assertEqual((d["kilit_bitis"], d["acil_kilit"], d["mesajlar"], d["yanlis"]),
                         (SIMDI + 99, True, [SIMDI], 1))


class SifreDeneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kayit = kapi.ozet_olustur(PAROLA)

    def dene(self, d, parola, simdi=SIMDI):
        return kapi.sifre_dene(d, parola, simdi, kayit=self.kayit)

    def test_dogru_sifre_oturum_acar_sayaci_sifirlar(self):
        d = {"yanlis": 2, "kilit_bitis": SIMDI - 5, "sifre_istendi": SIMDI - 3, "bekleyen": "merhaba"}
        self.assertEqual(self.dene(d, PAROLA), "acildi")
        self.assertTrue(d["oturum"])
        self.assertEqual(d["son_hareket"], SIMDI)
        self.assertEqual(d["yanlis"], 0)
        self.assertNotIn("kilit_bitis", d)
        self.assertNotIn("sifre_istendi", d)
        self.assertEqual(d["bekleyen"], "merhaba")   # dogru şifrede bekleyen korunur (çağıran işler)
        self.assertTrue(kapi.oturum_acik(d, SIMDI + 10))

    def test_yanlis_sifre_bekleyeni_siler(self):
        d = {"sifre_istendi": SIMDI, "bekleyen": "gizli komut"}
        self.assertEqual(self.dene(d, "yanlis"), "yanlis")
        self.assertEqual(d["yanlis"], 1)
        self.assertNotIn("bekleyen", d)
        self.assertNotIn("sifre_istendi", d)
        self.assertFalse(d.get("oturum"))

    def test_uc_yanlista_kilitlenir(self):
        d = {}
        self.assertEqual(self.dene(d, "a"), "yanlis")
        self.assertEqual(self.dene(d, "b"), "yanlis")
        self.assertEqual(d["yanlis"], 2)
        self.assertEqual(self.dene(d, "c"), "kilitlendi")
        self.assertEqual(d["yanlis"], 0)
        self.assertEqual(d["kilit_bitis"], SIMDI + 3600)
        self.assertTrue(kapi.kilitli(d, SIMDI + 3599))
        self.assertFalse(kapi.kilitli(d, SIMDI + 3601))
        self.assertFalse(d.get("oturum"))

    def test_iki_yanlis_arkasindan_dogru_sayaci_sifirlar(self):
        d = {}
        self.dene(d, "a")
        self.dene(d, "b")
        self.assertEqual(self.dene(d, PAROLA), "acildi")
        self.assertEqual(d["yanlis"], 0)
        self.assertEqual(self.dene(d, "c"), "yanlis")
        self.assertEqual(d["yanlis"], 1)

    def test_kapatma_sayaci_sifirlamaz_yani_kapat_ac_ile_hak_yenilenmez(self):
        d = {}
        self.dene(d, "a")
        self.dene(d, "b")
        kapi.oturumu_kapat(d)
        self.assertEqual(self.dene(d, "c"), "kilitlendi")

    def test_sifre_kurulu_degilse_dogru_sayilmaz(self):
        d = {}
        with mock.patch.object(kapi, "PAROLA_DOSYASI", yardimci.KOK / "veri" / "yok" / "yok.ozet"):
            self.assertEqual(kapi.sifre_dene(d, PAROLA, SIMDI), "yanlis")


class DurumDosyasiTest(yardimci.GeciciVeriTest):
    def test_yaz_oku_ve_bozuk_dosya(self):
        dosya = self.veri / "telegram" / "oturum.json"
        with mock.patch.object(kapi, "DURUM_DOSYASI", dosya):
            self.assertEqual(kapi.durum_oku(), {})
            kapi.durum_yaz({"yanlis": 1, "t": "Türkçe"})
            self.assertEqual(kapi.durum_oku(), {"yanlis": 1, "t": "Türkçe"})
            dosya.write_text("{bozuk", encoding="utf-8")
            self.assertEqual(kapi.durum_oku(), {})
            self.assertFalse(dosya.with_suffix(".tmp").exists())


if __name__ == "__main__":
    unittest.main()
