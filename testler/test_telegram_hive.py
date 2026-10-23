"""telegram_dinleyici.py Hive Mind köprüsü: hive_calistir, hive, hive_modu_ac, isle() yönlendirmesi.

Gerçek claude/Telegram yok: subprocess.run ve gonder/olay_yaz mock'lanır.
"""
import json
import subprocess
import unittest
from unittest import mock

import telegram_dinleyici as td


def tamamlanmis(stdout, kod=0):
    return subprocess.CompletedProcess([], kod, stdout=stdout, stderr="")


class HiveCalistirTest(unittest.TestCase):
    def calistir(self, metin="merhaba", onay=False, stdout='{"cevap": "c"}', **kw):
        sahte = mock.Mock(return_value=tamamlanmis(stdout), **kw)
        with mock.patch.object(td.subprocess, "run", sahte):
            sonuc = td.hive_calistir(metin, onay)
        return sonuc, sahte

    def test_metin_stdin_e_gider_komut_satirina_degil(self):
        tehlikeli = 'x"; rm -rf / & echo $(calc) --onayla'
        _, sahte = self.calistir(tehlikeli)
        self.assertEqual(sahte.call_args.kwargs["input"], tehlikeli)
        komut = sahte.call_args.args[0]
        self.assertFalse(any(tehlikeli in str(p) for p in komut))
        self.assertNotIn("--onayla", komut)           # metindeki bayrak komuta sızmaz
        self.assertIn("--json", komut)
        self.assertEqual(komut[1], str(td.HIVE_BETIGI))
        self.assertNotIn("shell", sahte.call_args.kwargs)

    def test_onay_bayragi_yalniz_onay_true(self):
        _, s1 = self.calistir(onay=False)
        _, s2 = self.calistir("", onay=True)
        self.assertNotIn("--onayla", s1.call_args.args[0])
        self.assertIn("--onayla", s2.call_args.args[0])
        self.assertIn("--json", s2.call_args.args[0])

    def test_calisma_dizini_hive_klasoru_ve_zaman_asimi(self):
        _, sahte = self.calistir()
        self.assertEqual(sahte.call_args.kwargs["cwd"], td.HIVE_BETIGI.parent.parent)
        self.assertEqual(sahte.call_args.kwargs["timeout"], td.OTURUM_ZAMAN_ASIMI + 60)
        self.assertTrue(sahte.call_args.kwargs["capture_output"])

    def test_gecerli_json_doner(self):
        sonuc, _ = self.calistir(stdout=json.dumps({"cevap": "Türkçe çğış", "sef_onerisi": None}, ensure_ascii=False))
        self.assertEqual(sonuc, {"cevap": "Türkçe çğış", "sef_onerisi": None})

    def test_bozuk_ve_bos_json_kullanici_mesaji(self):
        for cikti in ("", "   ", "{bozuk", "merhaba", "Traceback (most recent call last):"):
            with self.subTest(cikti=cikti):
                sonuc, _ = self.calistir(stdout=cikti)
                self.assertEqual(sonuc, {"cevap": "Hive Mind cevabı okunamadı."})

    def test_json_sozluk_degilse(self):
        for cikti in ("[1, 2]", '"yazı"', "5", "null", "true"):
            with self.subTest(cikti=cikti):
                sonuc, _ = self.calistir(stdout=cikti)
                self.assertEqual(sonuc, {"cevap": "Hive Mind cevabı okunamadı."})

    def test_zaman_asimi(self):
        with mock.patch.object(td.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 660)):
            self.assertEqual(td.hive_calistir("m"), {"cevap": "Hive Mind zaman aşımına uğradı."})

    def test_surec_baslatilamazsa(self):
        with mock.patch.object(td.subprocess, "run", side_effect=FileNotFoundError("python")):
            self.assertEqual(td.hive_calistir("m"), {"cevap": "Hive Mind cevabı okunamadı."})


class HiveGonderTest(unittest.TestCase):
    def setUp(self):
        self.gonderilen = []
        self.calistir = mock.Mock(return_value={"cevap": "C"})
        for y in (mock.patch.object(td, "gonder", side_effect=self.gonderilen.append),
                  mock.patch.object(td, "olay_yaz"), mock.patch.object(td, "hive_calistir", self.calistir)):
            y.start()
            self.addCleanup(y.stop)

    def test_once_bekleme_sonra_cevap(self):
        td.hive("selam")
        self.calistir.assert_called_once_with("selam", False)
        self.assertEqual(self.gonderilen, ["Hive Mind düşünüyor...", "C"])

    def test_onay_modunda_bekleme_metni_ve_bayrak(self):
        td.hive("", onay=True)
        self.calistir.assert_called_once_with("", True)
        self.assertIn("Plan yürütülüyor", self.gonderilen[0])

    def test_cevap_4000_karakterle_sinirli(self):
        self.calistir.return_value = {"cevap": "x" * 9000}
        td.hive("m")
        self.assertEqual(len(self.gonderilen[1]), 4000)

    def test_bos_veya_eksik_cevap(self):
        for sonuc in ({}, {"cevap": ""}, {"cevap": None}):
            with self.subTest(sonuc=sonuc):
                self.gonderilen.clear()
                self.calistir.return_value = sonuc
                td.hive("m")
                self.assertEqual(self.gonderilen[1], "Boş cevap.")

    def test_cevap_dize_degilse_dizeye_cevrilir(self):
        self.calistir.return_value = {"cevap": 123}
        td.hive("m")
        self.assertEqual(self.gonderilen[1], "123")

    def test_oneri_sozlukse_ikinci_mesaj(self):
        self.calistir.return_value = {"cevap": "C", "sef_onerisi": {"ekip": "demir", "istek": "durum nedir"}}
        td.hive("m")
        self.assertEqual(len(self.gonderilen), 3)
        self.assertIn("demir şefine sor", self.gonderilen[2])
        self.assertIn("durum nedir", self.gonderilen[2])
        self.assertIn("/onayla", self.gonderilen[2])

    def test_arastir_onerisi_ayri_metin(self):
        self.calistir.return_value = {"cevap": "C", "sef_onerisi": {"tur": "arastir", "ekip": "web", "istek": "robotlar"}}
        td.hive("m")
        self.assertEqual(len(self.gonderilen), 3)
        self.assertIn("Web araştırması → robotlar", self.gonderilen[2])
        self.assertIn("/onayla", self.gonderilen[2])
        self.assertNotIn("şefine sor", self.gonderilen[2])

    def test_plan_onerisi_adimlari_ve_eylem_uyarisi(self):
        oneri = {"tur": "plan", "id": 7, "ekip": "web", "istek": "Redüktör (2 adım)", "eylem": True,
                 "adimlar": [{"ekip_ad": "Web araştırması", "is_turu": "arastir", "yetki": "okur"},
                             {"ekip_ad": "Stark Tower", "is_turu": "tek_uzman", "yetki": "eylem"}]}
        self.calistir.return_value = {"cevap": "C", "sef_onerisi": oneri}
        td.hive("m")
        m = self.gonderilen[2]
        self.assertIn("Öneri #7 · Plan → Redüktör (2 adım)", m)
        self.assertIn("Stark Tower · tek_uzman (eylem)", m)
        self.assertIn("Dosya yazan", m)
        self.assertIn("/onayla", m)

    def test_sef_onerisi_tur_sef_veya_tursuz_eski_metin(self):
        for oneri in ({"tur": "sef", "ekip": "demir", "istek": "x"}, {"ekip": "demir", "istek": "x"}):
            with self.subTest(oneri=oneri):
                self.gonderilen.clear()
                self.calistir.return_value = {"cevap": "C", "sef_onerisi": oneri}
                td.hive("m")
                self.assertIn("demir şefine sor", self.gonderilen[2])
                self.assertNotIn("Web araştırması", self.gonderilen[2])

    def test_arastir_onerisi_istek_300_karakterle_sinirli(self):
        self.calistir.return_value = {"cevap": "C", "sef_onerisi": {"tur": "arastir", "istek": "z" * 1000}}
        td.hive("m")
        self.assertIn("z" * 300, self.gonderilen[2])
        self.assertNotIn("z" * 301, self.gonderilen[2])

    def test_oneri_istegi_300_karakterle_sinirli(self):
        self.calistir.return_value = {"cevap": "C", "sef_onerisi": {"ekip": "demir", "istek": "y" * 1000}}
        td.hive("m")
        self.assertIn("y" * 300, self.gonderilen[2])
        self.assertNotIn("y" * 301, self.gonderilen[2])

    def test_oneri_sozluk_degilse_mesaj_yok(self):
        for oneri in (None, "demir'e sor", ["demir"], 5, True, ""):
            with self.subTest(oneri=oneri):
                self.gonderilen.clear()
                self.calistir.return_value = {"cevap": "C", "sef_onerisi": oneri}
                td.hive("m")
                self.assertEqual(self.gonderilen, ["Hive Mind düşünüyor...", "C"])

    def test_oneri_alani_hic_yoksa_mesaj_yok(self):
        td.hive("m")
        self.assertEqual(len(self.gonderilen), 2)

    def test_zaman_asimi_mesaji_kullaniciya_ulasir(self):
        self.calistir.return_value = {"cevap": "Hive Mind zaman aşımına uğradı."}
        td.hive("m")
        self.assertEqual(self.gonderilen[1], "Hive Mind zaman aşımına uğradı.")

    def test_olaylar_yazilir(self):
        td.hive("m")
        self.assertEqual([c.args for c in td.olay_yaz.call_args_list], [("hive", "basladi"), ("hive", "bitti")])


class HiveModuAcTest(unittest.TestCase):
    def setUp(self):
        self.gonderilen = []
        self.hive = mock.Mock()
        for y in (mock.patch.object(td, "gonder", side_effect=self.gonderilen.append),
                  mock.patch.object(td, "hive", self.hive)):
            y.start()
            self.addCleanup(y.stop)

    def test_metinli(self):
        d = {}
        td.hive_modu_ac("selam", d)
        self.assertEqual(d["mod"], "hive")
        self.hive.assert_called_once_with("selam")

    def test_metinsiz_yalniz_modu_acar(self):
        d = {}
        td.hive_modu_ac("", d)
        self.assertEqual(d["mod"], "hive")
        self.hive.assert_not_called()
        self.assertIn("/bitir", self.gonderilen[0])


class HiveYonlendirmeTest(unittest.TestCase):
    """Gerçek isle; hive, kilitli_calistir ve diğer yollar taklit."""

    def setUp(self):
        self.gonderilen = []
        self.hive = mock.Mock()
        self.kc = mock.Mock(return_value={"result": "şef cevap", "session_id": "S1"})
        self.sohbet = mock.Mock()
        self.posta = mock.Mock()
        self.niyet = mock.Mock(return_value={"niyet": "sohbet"})
        for y in (mock.patch.object(td, "gonder", side_effect=self.gonderilen.append),
                  mock.patch.object(td, "olay_yaz"), mock.patch.object(td, "hive", self.hive),
                  mock.patch.object(td, "kilitli_calistir", self.kc), mock.patch.object(td, "sohbet", self.sohbet),
                  mock.patch.object(td, "posta", self.posta), mock.patch.object(td, "niyet_belirle", self.niyet),
                  mock.patch.object(td, "sosyal_incele", mock.Mock())):
            y.start()
            self.addCleanup(y.stop)

    def test_hive_komutu_modu_acar(self):
        d = {}
        td.isle("/hive bugün ne var", d)
        self.assertEqual(d["mod"], "hive")
        self.hive.assert_called_once_with("bugün ne var")
        self.kc.assert_not_called()
        self.niyet.assert_not_called()

    def test_hive_komutu_buyuk_harf_ve_metinsiz(self):
        d = {}
        td.isle("/HIVE", d)
        self.assertEqual(d["mod"], "hive")
        self.hive.assert_not_called()

    def test_onayla_hive_i_onayla_ile_cagirir(self):
        td.isle("/onayla", {})
        self.hive.assert_called_once_with("", onay=True)

    def test_onayla_govdesi_onaya_sizmaz(self):
        td.isle("/onayla her şeyi sil", {})
        self.hive.assert_called_once_with("", onay=True)

    def test_onayla_modu_degistirmez(self):
        d = {"mod": "sef"}
        td.isle("/onayla", d)
        self.assertEqual(d["mod"], "sef")

    def test_hive_modunda_duz_mesaj_hive_a_gider(self):
        d = {"mod": "hive"}
        td.isle("ekipler ne durumda", d)
        self.hive.assert_called_once_with("ekipler ne durumda")
        self.niyet.assert_not_called()
        self.sohbet.assert_not_called()
        self.posta.assert_not_called()
        self.kc.assert_not_called()

    def test_hive_modunda_duz_mesaj_onay_olmaz(self):
        td.isle("evet onayla", {"mod": "hive"})
        self.hive.assert_called_once_with("evet onayla")

    def test_hive_modunda_bitir_modu_kapatir(self):
        for metin in ("/bitir", "/BITIR"):
            with self.subTest(metin=metin):
                self.gonderilen.clear()
                d = {"mod": "hive", "sohbet_kimligi": "K1", "sef_kimligi": "S9"}
                td.isle(metin, d)
                self.assertNotIn("mod", d)
                self.assertEqual(d["sohbet_kimligi"], "K1")
                self.assertIn("Hive Mind modu kapandı", self.gonderilen[0])
        self.hive.assert_not_called()

    def test_bitirdikten_sonra_mesaj_ajanlara_gider(self):
        d = {}
        td.isle("/hive selam", d)
        td.isle("/bitir", d)
        self.hive.reset_mock()
        td.isle("web'de ara", d)
        self.hive.assert_not_called()
        self.sohbet.assert_called_once()

    def test_hive_modu_yokken_duz_mesaj_hive_a_gitmez(self):
        td.isle("ekipler ne durumda", {})
        self.hive.assert_not_called()
        self.niyet.assert_called_once()

    def test_hive_modunda_yardim_ve_durum_komutlari_calisir(self):
        td.isle("/yardim", {"mod": "hive"})
        self.assertIn("/hive", self.gonderilen[0])
        self.hive.assert_not_called()

    def test_hive_modunda_bilinmeyen_komut_hive_a_gitmez(self):
        td.isle("/bilinmeyen x", {"mod": "hive"})
        self.hive.assert_not_called()
        self.assertIn("Bilinmeyen komut", self.gonderilen[0])

    # --- şef modu davranışı bozulmamalı ---
    def test_sef_modunda_bitir_sef_modunu_kapatir(self):
        d = {"mod": "sef", "sef_kimligi": "S9", "sohbet_kimligi": "K1"}
        td.isle("/bitir", d)
        self.assertNotIn("mod", d)
        self.assertNotIn("sef_kimligi", d)
        self.assertEqual(d["sohbet_kimligi"], "K1")
        self.assertIn("Şef modu kapandı", self.gonderilen[0])
        self.hive.assert_not_called()

    def test_sef_modunda_duz_mesaj_sefe_gider_hive_e_degil(self):
        d = {"mod": "sef", "sef_kimligi": "S0"}
        td.isle("bu hafta ne yaptık", d)
        self.assertEqual(self.kc.call_args.args[0], "sef")
        self.hive.assert_not_called()

    def test_sefi_birak_hive_modunu_kapatmaz_sef_yolu_calisir(self):
        """'şefi bırak' yalnız şef modu içindir; hive modunda sef_modu_kapat çağrılır (mod silinir)."""
        d = {"mod": "hive"}
        td.isle("şefi bırak", d)
        self.assertNotIn("mod", d)
        self.hive.assert_not_called()

    def test_hive_modundan_sef_komutuyla_sefe_gecilir(self):
        d = {"mod": "hive"}
        td.isle("/sef selam", d)
        self.assertEqual(d["mod"], "sef")
        self.kc.assert_called_once()
        self.hive.assert_not_called()

    def test_sefi_cagir_hive_modunda_sefe_gecer(self):
        d = {"mod": "hive"}
        td.isle("şefi çağır", d)
        self.assertEqual(d["mod"], "sef")
        self.hive.assert_not_called()

    def test_sef_modundan_hive_e_gecilir_sef_kimligi_korunur(self):
        d = {"mod": "sef", "sef_kimligi": "S5"}
        td.isle("/hive", d)
        self.assertEqual(d["mod"], "hive")
        self.assertEqual(d["sef_kimligi"], "S5")

    def test_yardim_hive_komutlarini_icerir(self):
        self.assertIn("/hive", td.YARDIM)
        self.assertIn("/onayla", td.YARDIM)


if __name__ == "__main__":
    unittest.main()
