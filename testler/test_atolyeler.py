"""Çok atölyeli Ajan Ofisi (2026-10-15): atolyeler.yukle, Kopru atölye yöntemleri, Sohbet(atolye), olay_yaz(klasor),
atolyeye_aktar, sabah_rutini.ps1 adımı, ekip_denetle(atolye).

Hiçbir test gerçek demirAtolye/ ya da veri/ klasörüne yazmaz: atölyeler geçici dizine yönlendirilir.
"""
import io
import json
import os
import re
import sys
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest import mock

import yardimci
from test_ofis import ofis   # pywebview'siz yüklenmiş ofis.py

sys.path.insert(0, str(yardimci.KOK / "ofis"))
import atolyeler  # noqa: E402
import ekip_denetle  # noqa: E402
import atolyeye_aktar as ata  # noqa: E402
import ortak  # noqa: E402
import sef_paneli  # noqa: E402


def kayit_yaz(yol: Path, atolyeler_listesi, ham=None) -> Path:
    yol.write_text(ham if ham is not None else json.dumps({"atolyeler": atolyeler_listesi}), encoding="utf-8")
    return yol


class YukleTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        self.kayit = self.veri / "atolyeler.json"
        self.klasor = self.veri / "demir"
        self.klasor.mkdir()
        # klasör yolları PROJE'ye göre çözülür; mutlak yol verilirse olduğu gibi kalır
        self.girdi = {"anahtar": "demir", "ad": "Demir", "ekip": "Robotik", "klasor": str(self.klasor),
                      "karar_tahtasi": True, "girdi": True}

    def test_gecerli_kayit(self):
        s = atolyeler.yukle(kayit_yaz(self.kayit, [self.girdi]))
        self.assertEqual(list(s), ["orumcek", "demir"])
        d = s["demir"]
        self.assertEqual((d.ad, d.ekip, d.klasor), ("Demir", "Robotik", self.klasor.resolve()))
        self.assertTrue(d.karar_tahtasi)
        self.assertTrue(d.girdi)
        self.assertFalse(d.ana)

    def test_bozuk_json_yalniz_ana(self):
        for ham in ("{bozuk", "", "[]", "null", '"x"', "5"):
            with self.subTest(ham=ham):
                s = atolyeler.yukle(kayit_yaz(self.kayit, None, ham))
                self.assertEqual(list(s), ["orumcek"])
                self.assertEqual(s["orumcek"].klasor, atolyeler.PROJE)

    def test_dosya_yoksa_yalniz_ana(self):
        self.assertEqual(list(atolyeler.yukle(self.veri / "yok.json")), ["orumcek"])

    def test_atolyeler_alani_liste_degilse(self):
        for ham in ('{"atolyeler": "x"}', '{"atolyeler": {"a": 1}}', '{"atolyeler": 5}', '{"atolyeler": null}'):
            with self.subTest(ham=ham):
                self.assertEqual(list(atolyeler.yukle(kayit_yaz(self.kayit, None, ham))), ["orumcek"])

    def test_gecersiz_anahtarlar_atlanir(self):
        kotu = ["", "A", "Demir", "d", "demir1", "de mir", "../x", "demir/x", "x" * 21, None, 5, "çay"]
        liste = [{**self.girdi, "anahtar": k} for k in kotu] + ["metin", 5, None, ["x"]]
        self.assertEqual(list(atolyeler.yukle(kayit_yaz(self.kayit, liste))), ["orumcek"])

    def test_anahtar_sonunda_satir_sonu_reddedilir(self):
        # HATA atolyeler.py ANAHTAR_DESENI: `$` sondaki satır sonunu kabul eder ("demir" + LF geçerli sayılır)
        s = atolyeler.yukle(kayit_yaz(self.kayit, [{**self.girdi, "anahtar": "demir" + chr(10)}]))
        self.assertEqual(list(s), ["orumcek"])

    def test_anahtar_sinirlari_gecerli(self):
        for k in ("ab", "a" * 20):
            with self.subTest(k=k):
                self.assertIn(k, atolyeler.yukle(kayit_yaz(self.kayit, [{**self.girdi, "anahtar": k}])))

    def test_olmayan_klasor_atlanir(self):
        liste = [{**self.girdi, "klasor": str(self.veri / "yok")}]
        self.assertEqual(list(atolyeler.yukle(kayit_yaz(self.kayit, liste))), ["orumcek"])

    def test_klasor_dosyaysa_atlanir(self):
        (self.veri / "dosya").write_text("x", encoding="utf-8")
        liste = [{**self.girdi, "klasor": str(self.veri / "dosya")}]
        self.assertEqual(list(atolyeler.yukle(kayit_yaz(self.kayit, liste))), ["orumcek"])

    def test_tekrar_eden_anahtar_ilki_kalir(self):
        ikinci = self.veri / "ikinci"
        ikinci.mkdir()
        liste = [self.girdi, {**self.girdi, "ad": "Ikinci", "klasor": str(ikinci)}]
        s = atolyeler.yukle(kayit_yaz(self.kayit, liste))
        self.assertEqual(s["demir"].ad, "Demir")
        self.assertEqual(s["demir"].klasor, self.klasor.resolve())

    def test_ana_atolye_eksikse_basa_eklenir(self):
        s = atolyeler.yukle(kayit_yaz(self.kayit, [self.girdi]))
        self.assertEqual(next(iter(s)), "orumcek")
        self.assertIs(s["orumcek"], atolyeler.VARSAYILAN)

    def test_ana_atolye_hep_proje(self):
        # kayıt ana atölyeye başka klasör ve girdi:true yazsa da
        liste = [{"anahtar": "orumcek", "ad": "Sahte", "ekip": "x", "klasor": str(self.klasor),
                  "karar_tahtasi": False, "girdi": True}]
        s = atolyeler.yukle(kayit_yaz(self.kayit, liste))
        self.assertEqual(s["orumcek"].klasor, atolyeler.PROJE)
        self.assertTrue(s["orumcek"].ana)

    def test_ana_atolye_girdisi_hep_false(self):
        liste = [{"anahtar": "orumcek", "ad": "Ö", "klasor": ".", "girdi": True}]
        self.assertFalse(atolyeler.yukle(kayit_yaz(self.kayit, liste))["orumcek"].girdi)

    def test_baska_anahtar_projeyi_gosterirse_girdi_false(self):
        # klasör agentWork'ün kendisi ise (örn. "." ) girdi kapatılır: agentWork'e girdi kopyalanmaz
        liste = [{**self.girdi, "klasor": "."}]
        d = atolyeler.yukle(kayit_yaz(self.kayit, liste))["demir"]
        self.assertFalse(d.girdi)

    def test_ana_klasoru_eksikse_bile_vardir(self):
        liste = [{"anahtar": "orumcek", "ad": "Ö", "klasor": "../olmayan_klasor_xyz"}]
        s = atolyeler.yukle(kayit_yaz(self.kayit, liste))
        self.assertEqual(s["orumcek"].klasor, atolyeler.PROJE)   # klasor yok sayılır, ana her zaman PROJE

    def test_ad_ve_ekip_40_karakterle_sinirlanir(self):
        s = atolyeler.yukle(kayit_yaz(self.kayit, [{**self.girdi, "ad": "a" * 90, "ekip": "b" * 90}]))
        self.assertEqual(len(s["demir"].ad), 40)
        self.assertEqual(len(s["demir"].ekip), 40)

    def test_bos_ad_anahtara_duser(self):
        s = atolyeler.yukle(kayit_yaz(self.kayit, [{**self.girdi, "ad": ""}]))
        self.assertEqual(s["demir"].ad, "demir")

    def test_ozet_klasor_sizdirmaz(self):
        o = atolyeler.yukle(kayit_yaz(self.kayit, [self.girdi]))["demir"].ozet()
        self.assertEqual(set(o), {"anahtar", "ad", "ekip", "karar_tahtasi"})
        self.assertNotIn(str(self.klasor), json.dumps(o))

    def test_yollar(self):
        d = atolyeler.yukle(kayit_yaz(self.kayit, [self.girdi]))["demir"]
        k = self.klasor.resolve()
        self.assertEqual(d.olaylar, k / "veri" / "olaylar")
        self.assertEqual(d.durum, k / "veri" / "ofis")
        self.assertEqual(d.tahta, k / "kararlar" / "tahta.json")
        self.assertEqual(d.tanimlar, k / ".claude" / "agents")

    def test_gercek_kayit_gecerli(self):
        s = atolyeler.yukle()
        self.assertEqual(next(iter(s)), "orumcek")
        self.assertFalse(s["orumcek"].girdi)
        self.assertFalse(s["orumcek"].karar_tahtasi)


def atolye_kur(klasor: Path, karar_tahtasi=True, girdi=True, anahtar="demir"):
    klasor.mkdir(parents=True, exist_ok=True)
    return atolyeler.Atolye(anahtar, "Demir Atölye", "Robotik ekibi", klasor.resolve(), karar_tahtasi, girdi)


class KopruAtolyeTest(yardimci.GeciciVeriTest):
    """Kopru: atolyeler, atolye_sec, karar tahtası, olaylar, sef_akis, egitim, ekip_denetimi (hepsi geçici dizinde)."""

    def setUp(self):
        super().setUp()
        self.demir = atolye_kur(self.veri / "demirAtolye")
        self.duz = atolye_kur(self.veri / "duzAtolye", karar_tahtasi=False, anahtar="duz")
        self.ana_olaylar = self.veri / "ana_olaylar"
        y = mock.patch.object(ofis, "OLAYLAR", self.ana_olaylar)
        y.start()
        self.addCleanup(y.stop)
        self.kopru = ofis.Kopru()
        self.kopru._atolyeler = {"orumcek": atolyeler.VARSAYILAN, "demir": self.demir, "duz": self.duz}
        # gerçek veri/olaylar'a yazılmasın: ofis.olay_yaz ana klasörü geçici dizine çevirir
        self.gercek_olay_yaz = ofis.olay_yaz
        y2 = mock.patch.object(ofis, "olay_yaz", self._olay_yaz)
        y2.start()
        self.addCleanup(y2.stop)
        self.yazilan_olaylar = []

    def _olay_yaz(self, ajan, olay, ayrinti="", klasor=None):
        self.yazilan_olaylar.append((ajan, olay, ayrinti, klasor))
        self.gercek_olay_yaz(ajan, olay, ayrinti, klasor=klasor or self.ana_olaylar)

    def ac(self):
        self.kopru._kapi.acik = True

    # --- atolyeler / atolye_sec -------------------------------------------------------------------
    def test_atolyeler_listesi(self):
        s = self.kopru.atolyeler()
        self.assertEqual(s["aktif"], "orumcek")
        self.assertEqual([a["anahtar"] for a in s["liste"]], ["orumcek", "demir", "duz"])
        self.assertNotIn(str(self.veri), json.dumps(s))

    def test_atolye_sec_gecerli(self):
        self.assertEqual(self.kopru.atolye_sec("demir"), {"aktif": "demir"})
        self.assertEqual(self.kopru.atolyeler()["aktif"], "demir")

    def test_atolye_sec_gecersiz_degistirmez(self):
        for kotu in ("yok", "", "../demir", "DEMIR", None, 5, ["demir"], {"demir": 1}, True):
            with self.subTest(kotu=kotu):
                self.assertEqual(self.kopru.atolye_sec(kotu), {"hata": "Atölye bulunamadı."})
                self.assertEqual(self.kopru._aktif, "orumcek")

    def test_atolye_sec_ses_olayini_yonlendirir(self):
        self.kopru.atolye_sec("demir")
        self.kopru._ses.olay("sef", "dinliyor")
        self.assertTrue((self.demir.olaylar / f"{date.today().isoformat()}.jsonl").exists())
        self.assertFalse(self.ana_olaylar.exists())

    def test_atolye_sec_ana_donunce_ses_olayi_varsayilan(self):
        self.kopru.atolye_sec("demir")
        self.kopru.atolye_sec("orumcek")
        self.assertIs(self.kopru._ses.olay, ofis.olay_yaz)

    def test_sohbetler_atolye_basina_ayri(self):
        ana = self.kopru._sohbet
        self.kopru.atolye_sec("demir")
        d = self.kopru._sohbet
        self.assertIsNot(ana, d)
        self.assertIs(self.kopru._sohbet, d)       # ikinci erişimde aynı nesne
        self.kopru.atolye_sec("orumcek")
        self.assertIs(self.kopru._sohbet, ana)
        self.assertEqual(d.klasor, self.demir.klasor)

    # --- karar tahtası ----------------------------------------------------------------------------
    def tahta_yaz(self, tahta):
        self.demir.tahta.parent.mkdir(parents=True, exist_ok=True)
        self.demir.tahta.write_text(json.dumps(tahta, ensure_ascii=False), encoding="utf-8")

    def tahta_oku(self):
        return json.loads(self.demir.tahta.read_text(encoding="utf-8"))

    def test_tahta_atolyede_yoksa_hata(self):
        self.kopru.atolye_sec("duz")
        self.assertEqual(self.kopru.karar_tahtasi(), {"hata": "Bu atölyede karar tahtası yok."})
        self.ac()
        self.assertEqual(self.kopru.karar_tahtasi_yaz("b", ["m"]), {"hata": "Bu atölyede karar tahtası yok."})
        self.assertFalse(self.duz.tahta.exists())

    def test_ana_atolyede_tahta_yok(self):
        self.assertIn("hata", self.kopru.karar_tahtasi())
        self.ac()
        self.assertIn("hata", self.kopru.karar_tahtasi_yaz("b", ["m"]))

    def test_tahta_okuma(self):
        self.tahta_yaz({"tarih": "2026-10-15", "baslik": "Gün", "kararlar": [
            {"metin": "A", "proje": "p", "yazan": "gorkem"}, {"metin": "B", "yazan": "baska"}, "C"]})
        self.kopru.atolye_sec("demir")
        t = self.kopru.karar_tahtasi()
        self.assertEqual(t["atolye"], "demir")
        self.assertEqual([k["yazan"] for k in t["kararlar"]], ["gorkem", "sef", "sef"])   # bilinmeyen yazan -> sef
        self.assertEqual(t["baslik"], "Gün")

    def test_tahta_dosya_yoksa_bos(self):
        self.kopru.atolye_sec("demir")
        t = self.kopru.karar_tahtasi()
        self.assertEqual(t["kararlar"], [])
        self.assertEqual(t["baslik"], "")

    def test_tahta_oku_bozuk_dosya(self):
        for ham in ("{bozuk", "", "[]", "null", "5", '{"kararlar": "x"}', '{"kararlar": [5, null, [], {}]}',
                    '{"kararlar": [{"metin": ""}, {"metin": "   "}]}', '{"baslik": 5, "tarih": [1]}'):
            with self.subTest(ham=ham):
                self.demir.tahta.parent.mkdir(parents=True, exist_ok=True)
                self.demir.tahta.write_text(ham, encoding="utf-8")
                t = ofis.tahta_oku(self.demir.tahta)
                self.assertEqual(set(t), {"tarih", "baslik", "kararlar", "guncelleme"})
                self.assertIsInstance(t["kararlar"], list)
                self.assertEqual(t["kararlar"], [])

    def test_tahta_oku_sinirlari(self):
        self.tahta_yaz({"baslik": "b" * 100, "kararlar": [{"metin": f"m{i}" + "x" * 200, "proje": "p" * 100}
                                                          for i in range(20)]})
        t = ofis.tahta_oku(self.demir.tahta)
        self.assertEqual(len(t["kararlar"]), ofis.TAHTA_MADDE)
        self.assertEqual(len(t["baslik"]), ofis.TAHTA_BASLIK)
        self.assertEqual(len(t["kararlar"][0]["metin"]), ofis.TAHTA_KARAKTER)
        self.assertEqual(len(t["kararlar"][0]["proje"]), ofis.TAHTA_PROJE)

    def test_yaz_kapi_kapaliyken_reddeder(self):
        self.kopru.atolye_sec("demir")
        sonuc = self.kopru.karar_tahtasi_yaz("b", ["madde"])
        self.assertEqual(sonuc, {"hata": "Panel kilitli.", "kilitli": True})
        self.assertFalse(self.demir.tahta.exists())

    def test_yaz_temel(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("Gün sonu", ["Bir", {"metin": "İki", "proje": "el"}])
        self.assertEqual(s["atolye"], "demir")
        self.assertEqual([(k["metin"], k["proje"], k["yazan"]) for k in s["kararlar"]],
                         [("Bir", "", "gorkem"), ("İki", "el", "gorkem")])
        disk = self.tahta_oku()
        self.assertEqual(disk["kaynak"], "gorkem")
        self.assertEqual(disk["tarih"], date.today().isoformat())
        self.assertEqual(disk["baslik"], "Gün sonu")

    def test_yaz_olay_atolye_klasorune(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        self.kopru.karar_tahtasi_yaz("b", ["m"])
        self.assertIn(("sef", "tahta_guncellendi", "gorkem", self.demir.olaylar), self.yazilan_olaylar)
        self.assertTrue((self.demir.olaylar / f"{date.today().isoformat()}.jsonl").exists())

    def test_yaz_madde_siniri(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        self.assertNotIn("hata", self.kopru.karar_tahtasi_yaz("b", [f"m{i}" for i in range(8)]))
        sonuc = self.kopru.karar_tahtasi_yaz("b", [f"m{i}" for i in range(9)])
        self.assertIn("hata", sonuc)
        self.assertEqual(len(self.tahta_oku()["kararlar"]), 8)   # reddedilen yazma eskisini bozmadı

    def test_yaz_bos_metin_atlanir_ve_sinira_sayilmaz(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        girdi = ["a", "", "   ", None, {"metin": ""}, {"proje": "x"}, 5, "b"] + ["\u200b"] * 20
        s = self.kopru.karar_tahtasi_yaz("b", girdi)
        self.assertNotIn("hata", s)
        # 5 sayısı str'e çevrilir ("5" metin) -> a, 5?, b
        self.assertEqual([k["metin"] for k in s["kararlar"]][:1], ["a"])
        self.assertNotIn("", [k["metin"] for k in s["kararlar"]])

    def test_yaz_110_karakter_siniri(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("b", ["x" * 300])
        self.assertEqual(len(s["kararlar"][0]["metin"]), 110)

    def test_yaz_gorunmez_ve_kontrol_karakter_temizligi(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("ba\u200bşlık\x00", ["a\u200bb\u202ec\x07d\r\ne\ufeff", "x\u2066y\u2069z"])
        m = [k["metin"] for k in s["kararlar"]]
        self.assertEqual(m, ["a b c d e", "x y z"])
        self.assertEqual(s["baslik"], "ba şlık")
        disk = json.dumps(self.tahta_oku(), ensure_ascii=False)
        for k in ("\u200b", "\u202e", "\x00", "\x07", "\ufeff", "\\r", "\\n"):
            self.assertNotIn(k, disk)

    def test_yaz_sef_iddiasi_eski_maddeyle_birebirse_korunur(self):
        self.tahta_yaz({"kararlar": [{"metin": "Şef kararı", "proje": "p", "yazan": "sef"}]})
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("b", [{"metin": "Şef kararı", "proje": "p", "yazan": "sef"}])
        self.assertEqual(s["kararlar"][0]["yazan"], "sef")

    def test_yaz_sef_iddiasi_degisen_metinde_gorkem_olur(self):
        self.tahta_yaz({"kararlar": [{"metin": "Şef kararı", "proje": "p", "yazan": "sef"}]})
        self.ac()
        self.kopru.atolye_sec("demir")
        for yeni in ({"metin": "Şef kararı!", "proje": "p"}, {"metin": "Şef kararı", "proje": "q"},
                     {"metin": "Uydurma", "proje": ""}):
            with self.subTest(yeni=yeni):
                s = self.kopru.karar_tahtasi_yaz("b", [{**yeni, "yazan": "sef"}])
                self.assertEqual(s["kararlar"][0]["yazan"], "gorkem")

    def test_yaz_sef_iddiasi_yeni_dosyada_gorkem(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("b", [{"metin": "m", "yazan": "sef"}, {"metin": "n", "yazan": "x"}])
        self.assertEqual([k["yazan"] for k in s["kararlar"]], ["gorkem", "gorkem"])

    def test_yaz_gorkem_maddesi_sef_olamaz(self):
        self.tahta_yaz({"kararlar": [{"metin": "G", "proje": "", "yazan": "gorkem"}]})
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("b", [{"metin": "G", "yazan": "sef"}])
        self.assertEqual(s["kararlar"][0]["yazan"], "gorkem")

    def test_yaz_gorunmez_karakterle_sef_maddesi_taklidi(self):
        # eski Şef maddesine görünmez karakter eklenerek 'sef' sahiplenilemez ... temizlik sonrası eşitse zaten aynı metin
        self.tahta_yaz({"kararlar": [{"metin": "Şef kararı", "proje": "", "yazan": "sef"}]})
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.karar_tahtasi_yaz("b", [{"metin": "Şef\u200b kararı", "yazan": "sef"}])
        # "Şef  kararı" -> boşluklar teke iner -> "Şef kararı": birebir aynı metin, sef korunabilir
        self.assertEqual(s["kararlar"][0]["metin"], "Şef kararı")

    def test_yaz_bos_baslik_eskisini_korur(self):
        self.tahta_yaz({"baslik": "Eski", "kararlar": []})
        self.ac()
        self.kopru.atolye_sec("demir")
        self.assertEqual(self.kopru.karar_tahtasi_yaz("", ["m"])["baslik"], "Eski")
        self.assertEqual(self.kopru.karar_tahtasi_yaz("  \u200b ", ["m"])["baslik"], "Eski")

    def test_yaz_baslik_hic_yoksa_kararlar(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        self.assertEqual(self.kopru.karar_tahtasi_yaz("", ["m"])["baslik"], "Kararlar")

    def test_yaz_gecersiz_tur(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        for kotu in ("metin", {"metin": "x"}, None, 5):
            with self.subTest(kotu=kotu):
                self.assertEqual(self.kopru.karar_tahtasi_yaz("b", kotu), {"hata": "Kararlar liste olmalı."})
        self.assertFalse(self.demir.tahta.exists())

    def test_yaz_baslik_sayi_cokertmez(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        for kotu in (5, None, ["x"], {"a": 1}):
            with self.subTest(kotu=kotu):
                self.assertNotIn("hata", self.kopru.karar_tahtasi_yaz(kotu, ["m"]))

    def test_yaz_yazilamazsa_hata(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        with mock.patch.object(ofis, "_json_yaz", side_effect=OSError("dolu")):
            self.assertEqual(self.kopru.karar_tahtasi_yaz("b", ["m"]), {"hata": "Tahta yazılamadı."})

    def test_yaz_gercek_demir_tahtasina_dokunmaz(self):
        gercek = atolyeler.PROJE.parent / "demirAtolye" / "kararlar" / "tahta.json"
        once = gercek.read_bytes() if gercek.exists() else None
        self.ac()
        self.kopru.atolye_sec("demir")
        self.kopru.karar_tahtasi_yaz("b", ["m"])
        self.assertEqual(gercek.read_bytes() if gercek.exists() else None, once)

    # --- olaylar / sef_akis / egitim / ekip_denetimi ---------------------------------------------
    def olay_dosyasi(self, klasor, ajan):
        klasor.mkdir(parents=True, exist_ok=True)
        (klasor / f"{date.today().isoformat()}.jsonl").write_text(
            json.dumps({"zaman": "t", "ajan": ajan, "olay": "basladi", "ayrinti": ""}) + "\n", encoding="utf-8")

    def test_olaylar_aktif_atolyenin_klasorunden(self):
        self.olay_dosyasi(self.ana_olaylar, "ana-ajan")
        self.olay_dosyasi(self.demir.olaylar, "demir-ajan")
        s = self.kopru.olaylar()
        self.assertEqual([o["ajan"] for o in s["olaylar"]], ["ana-ajan"])
        self.assertEqual(s["atolye"], "orumcek")
        self.kopru.atolye_sec("demir")
        s = self.kopru.olaylar()
        self.assertEqual([o["ajan"] for o in s["olaylar"]], ["demir-ajan"])
        self.assertEqual(s["atolye"], "demir")

    def test_olaylar_atolye_klasoru_yoksa_bos(self):
        self.kopru.atolye_sec("duz")
        s = self.kopru.olaylar()
        self.assertEqual((s["olaylar"], s["ofset"], s["atolye"]), ([], 0, "duz"))

    def test_olaylar_yol_enjeksiyonu_atolyede_de_calisir(self):
        self.olay_dosyasi(self.demir.olaylar, "d")
        self.kopru.atolye_sec("demir")
        for kotu in ("../disari", "2020-01-01", None, ["x"]):
            with self.subTest(t=kotu):
                self.assertEqual(self.kopru.olaylar(kotu, 0)["tarih"], date.today().isoformat())

    def test_sef_akis_atolye_alani(self):
        self.ac()
        self.kopru.atolye_sec("demir")
        s = self.kopru.sef_akis(0)
        self.assertEqual(s["atolye"], "demir")

    def test_sef_akis_kapiyken_atolye_alani_yok_hata(self):
        self.assertEqual(self.kopru.sef_akis(0), {"hata": "Panel kilitli.", "kilitli": True})

    def test_egitim_ana_disinda_bos(self):
        egitim = self.veri / "egitim"
        egitim.mkdir()
        (egitim / "caylak.md").write_text("x", encoding="utf-8")
        with mock.patch.object(ofis, "EGITIM", egitim):
            self.assertEqual(self.kopru.egitim(), {"ogrenci": "caylak"})
            self.kopru.atolye_sec("demir")
            self.assertEqual(self.kopru.egitim(), {"ogrenci": ""})
            self.kopru.atolye_sec("orumcek")
            self.assertEqual(self.kopru.egitim(), {"ogrenci": "caylak"})

    def test_ekip_denetimi_aktif_atolyeyle(self):
        with mock.patch.object(ofis, "denetle", return_value={"x": 1}) as d:
            self.kopru.ekip_denetimi()
            self.kopru.atolye_sec("demir")
            self.kopru.ekip_denetimi()
        self.assertEqual([c.kwargs for c in d.call_args_list], [{"atolye": "orumcek"}, {"atolye": "demir"}])

    def test_ekip_denetimi_oserror(self):
        with mock.patch.object(ofis, "denetle", side_effect=OSError):
            self.assertTrue(self.kopru.ekip_denetimi()["hata"])


class OlayYazKlasorTest(yardimci.GeciciVeriTest):
    def test_klasor_verilirse_oraya_yazar(self):
        hedef = self.veri / "bir" / "olaylar"
        ortak.olay_yaz("sef", "olay", "ayr", klasor=hedef)
        satir = json.loads((hedef / f"{ortak.bugun()}.jsonl").read_text(encoding="utf-8").strip())
        self.assertEqual((satir["ajan"], satir["olay"], satir["ayrinti"]), ("sef", "olay", "ayr"))

    def test_klasor_verilmezse_varsayilan(self):
        with mock.patch.object(ortak, "VERI", self.veri):
            ortak.olay_yaz("a", "b")
        self.assertTrue((self.veri / "olaylar" / f"{ortak.bugun()}.jsonl").exists())

    def test_ayrinti_80_karakter(self):
        ortak.olay_yaz("a", "b", "x" * 200, klasor=self.veri)
        satir = json.loads((self.veri / f"{ortak.bugun()}.jsonl").read_text(encoding="utf-8").strip())
        self.assertEqual(len(satir["ayrinti"]), 80)

    def test_yazilamazsa_sessiz(self):
        dosya = self.veri / "dosya"
        dosya.write_text("x", encoding="utf-8")
        ortak.olay_yaz("a", "b", klasor=dosya / "alt")   # klasör oluşturulamaz -> OSError yutulur


class SohbetAtolyeTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        self.demir = atolye_kur(self.veri / "demirAtolye")

    def test_ana_atolye_eski_yollar(self):
        for s in (sef_paneli.Sohbet(), sef_paneli.Sohbet(atolyeler.VARSAYILAN)):
            self.assertEqual(s.klasor, sef_paneli.PROJE)
            self.assertEqual(s.sohbet_klasoru, sef_paneli.SOHBETLER)
            self.assertEqual(s.aktif_dosyasi, sef_paneli.AKTIF_DOSYASI)
            self.assertEqual(s.oturum_dosyasi, sef_paneli.OTURUM_DOSYASI)
            self.assertEqual(s.gecmis_dosyasi, sef_paneli.GECMIS_DOSYASI)
            self.assertEqual(s.dokumler, sef_paneli.CLAUDE_DOKUMLERI)
            self.assertEqual(s.istem, sef_paneli.PANEL_ISTEMI)
            self.assertIs(s.olay, sef_paneli.olay_yaz)

    def test_diger_atolye_yollari(self):
        s = sef_paneli.Sohbet(self.demir)
        k = self.demir.klasor
        self.assertEqual(s.klasor, k)
        self.assertEqual(s.sohbet_klasoru, k / "veri" / "ofis" / "sohbetler")
        self.assertEqual(s.aktif_dosyasi, k / "veri" / "ofis" / "sef_aktif.json")
        self.assertEqual(s.oturum_dosyasi, k / "veri" / "ofis" / "sef_oturum.json")
        self.assertEqual(s.gecmis_dosyasi, k / "veri" / "ofis" / "sef_gecmis.json")
        self.assertEqual(s.dokumler, sef_paneli.claude_dokumleri(k))
        self.assertNotEqual(s.dokumler, sef_paneli.CLAUDE_DOKUMLERI)
        self.assertIn("Demir Atölye", s.istem)
        self.assertNotEqual(s.istem, sef_paneli.PANEL_ISTEMI)

    def test_claude_dokumleri_ad_kurali(self):
        d = sef_paneli.claude_dokumleri(Path("C:/Users/x/Desktop/demirAtolye"))
        self.assertEqual(d.name, "C--Users-x-Desktop-demirAtolye")
        self.assertEqual(sef_paneli.claude_dokumleri(sef_paneli.PROJE), sef_paneli.CLAUDE_DOKUMLERI)

    def test_olay_atolye_klasorune(self):
        s = sef_paneli.Sohbet(self.demir)
        s.olay("sef", "panel_dusunuyor")
        self.assertTrue((self.demir.olaylar / f"{ortak.bugun()}.jsonl").exists())

    def test_komut_append_system_prompt_atolye_istemi(self):
        s = sef_paneli.Sohbet(self.demir)
        komut = s._komut()
        self.assertEqual(komut[komut.index("--append-system-prompt") + 1], s.istem)
        self.assertIn("--permission-mode", komut)
        s.oturum = "0" * 8 + "-0000-0000-0000-" + "0" * 12
        self.assertIn("--resume", s._komut())

    def test_popen_cwd_atolye_klasoru(self):
        s = sef_paneli.Sohbet(self.demir)
        proc = mock.MagicMock()
        proc.stdout = iter([])
        with mock.patch.object(sef_paneli.subprocess, "Popen", return_value=proc) as p:
            list(s._surec_satirlari("merhaba"))
        self.assertEqual(p.call_args.kwargs["cwd"], self.demir.klasor)
        self.assertNotIn("shell", p.call_args.kwargs)
        proc.stdin.write.assert_called_once_with("merhaba")

    def test_popen_cwd_ana_proje(self):
        s = sef_paneli.Sohbet()
        proc = mock.MagicMock()
        proc.stdout = iter([])
        with mock.patch.object(sef_paneli.subprocess, "Popen", return_value=proc) as p:
            list(s._surec_satirlari("x"))
        self.assertEqual(p.call_args.kwargs["cwd"], sef_paneli.PROJE)

    def test_sohbet_dosyalari_atolye_icinde(self):
        s = sef_paneli.Sohbet(self.demir)
        s._gecmise_ekle("gorkem", "selam")
        self.assertTrue(any((self.demir.klasor / "veri" / "ofis" / "sohbetler").glob("*.json")))
        self.assertTrue((self.demir.klasor / "veri" / "ofis" / "sef_aktif.json").exists())

    def test_iki_atolye_sohbeti_karismaz(self):
        a = sef_paneli.Sohbet(self.demir)
        a._gecmise_ekle("gorkem", "demir mesajı")
        b = sef_paneli.Sohbet(atolye_kur(self.veri / "baska", anahtar="baska"))
        self.assertEqual(b.gecmis(), [])
        self.assertEqual(len(a.gecmis()), 1)

    def test_sil_dokum_atolye_dokumunde(self):
        s = sef_paneli.Sohbet(self.demir)
        s.dokumler = self.veri / "dokum"
        oturum = "11111111-1111-1111-1111-111111111111"
        s.dokumler.mkdir()
        (s.dokumler / f"{oturum}.jsonl").write_text("x", encoding="utf-8")
        s._gecmise_ekle("gorkem", "x")
        s._oturum_kaydet(oturum)
        s.sil(s.aktif)
        self.assertFalse((s.dokumler / f"{oturum}.jsonl").exists())


class AtolyeyeAktarTest(yardimci.GeciciVeriTest):
    T = "2026-10-15"

    def setUp(self):
        super().setUp()
        self.web = self.veri / "web"
        (self.web / "kasa" / "Araştırma").mkdir(parents=True)
        self.demir = atolye_kur(self.veri / "demirAtolye")
        self.diger = atolye_kur(self.veri / "kapaliAtolye", girdi=False, anahtar="kapali")
        self.ana = atolyeler.VARSAYILAN
        self.atolyeler = {"orumcek": self.ana, "demir": self.demir, "kapali": self.diger}

    def dosya(self, goreli, icerik="# not", klasor=None):
        yol = (klasor or self.web) / goreli
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(icerik, encoding="utf-8")
        return yol

    def calistir(self, *arglar):
        with mock.patch.object(ata, "WEB", self.web), mock.patch.object(ata, "yukle", return_value=self.atolyeler), \
                redirect_stdout(io.StringIO()) as c:
            kod = ata.main(list(arglar) or ["--tarih", self.T])
        return kod, c.getvalue()

    def hedef(self, atolye=None):
        return (atolye or self.demir).klasor / "girdiler" / self.T

    def test_uc_kaynak_kopyalanir(self):
        self.dosya(f"{self.T}-haber-ozet.md")
        self.dosya(f"{self.T}-sosyal-ozet.md")
        self.dosya(f"kasa/Araştırma/{self.T}.md")
        self.dosya(f"kasa/Araştırma/{self.T}-robotik haftası.md")
        kod, _ = self.calistir()
        self.assertEqual(kod, 0)
        self.assertEqual(sorted(p.name for p in self.hedef().iterdir()),
                         sorted([f"{self.T}-haber-ozet.md", f"{self.T}-sosyal-ozet.md", f"{self.T}.md",
                                 f"{self.T}-robotik haftası.md"]))
        self.assertEqual((self.hedef() / f"{self.T}.md").read_text(encoding="utf-8"), "# not")

    def test_baska_tarih_kopyalanmaz(self):
        self.dosya("2026-10-14-haber-ozet.md")
        self.dosya("kasa/Araştırma/2026-10-14.md")
        self.calistir()
        self.assertFalse((self.demir.klasor / "girdiler").exists())

    def test_posta_dosyasi_asla_kopyalanmaz(self):
        posta = self.veri / "posta"
        self.dosya(f"{self.T}-ozet.md", "gizli", klasor=posta)
        self.dosya(f"{self.T}-etkinlik.json", "{}", klasor=posta)
        self.dosya(f"kasa/Mailler/{self.T}-persona.md", "gizli", klasor=posta)
        # web alanına yanlışlıkla konmuş ilgisiz adlar da kopyalanmaz (sabit liste)
        self.dosya(f"{self.T}-brifing.md")
        self.dosya(f"{self.T}-posta-ozet.md")
        self.dosya(f"kasa/Mailler/{self.T}-x.md")
        self.dosya(f"kasa/Dersler/{self.T}.md")
        self.dosya(f"{self.T}-haber-ozet.md")
        self.calistir()
        self.assertEqual([p.name for p in self.hedef().iterdir()], [f"{self.T}-haber-ozet.md"])

    def test_iki_atolyeden_girdi_false_kopyalanmaz(self):
        self.dosya(f"{self.T}-haber-ozet.md")
        self.calistir()
        self.assertTrue(self.hedef().exists())
        self.assertFalse((self.diger.klasor / "girdiler").exists())
        self.assertFalse((self.ana.klasor / "girdiler" / self.T).exists())

    def test_ana_atolyeye_girdi_kopyalanmaz(self):
        # girdi:true bile olsa yukle() ana atölyeyi girdi=False yapar; betik de tek tek filtreler
        self.assertFalse(atolyeler.yukle()["orumcek"].girdi)

    def test_buyuk_dosya_atlanir(self):
        self.dosya(f"{self.T}-haber-ozet.md", "x" * (ata.EN_BUYUK + 1))
        self.dosya(f"{self.T}-sosyal-ozet.md", "x" * ata.EN_BUYUK)
        self.calistir()
        self.assertEqual([p.name for p in self.hedef().iterdir()], [f"{self.T}-sosyal-ozet.md"])

    def test_sembolik_bag_atlanir(self):
        gercek = self.dosya("gercek.md", "gizli")
        try:
            os.symlink(gercek, self.web / f"{self.T}-haber-ozet.md")
        except (OSError, NotImplementedError):
            self.skipTest("sembolik bağ oluşturulamadı (yetki)")
        self.dosya(f"{self.T}-sosyal-ozet.md")
        self.calistir()
        self.assertEqual([p.name for p in self.hedef().iterdir()], [f"{self.T}-sosyal-ozet.md"])

    def test_guvensiz_ad_atlanir(self):
        for ad in (f"{self.T};calc.md", f"{self.T}&x.md", f"{self.T}$x.md", f"{self.T}`x`.md", f"{self.T}%x.md",
                   f"{self.T}'x.md", f"{self.T}x.txt", f"{self.T}x.md.exe"):
            try:
                self.dosya(f"kasa/Araştırma/{ad}")
            except OSError:
                pass
        self.dosya(f"kasa/Araştırma/{self.T}.md")
        self.calistir()
        self.assertEqual([p.name for p in self.hedef().iterdir()], [f"{self.T}.md"])

    def test_cok_uzun_ad_atlanir(self):
        self.dosya(f"kasa/Araştırma/{self.T}" + "a" * 130 + ".md")
        self.calistir()
        self.assertFalse((self.demir.klasor / "girdiler").exists())

    def test_gecersiz_tarih_1_doner_ve_yazmaz(self):
        self.dosya(f"{self.T}-haber-ozet.md")
        for t in ("../x", "2026-10-1", "20261015", "2026/10/15", "", "abc", "2026-10-15/..", "..\\.."):
            with self.subTest(t=t):
                kod, cikti = self.calistir("--tarih", t)
                self.assertEqual(kod, 1)
                self.assertIn("Geçersiz", cikti)
        self.assertFalse((self.demir.klasor / "girdiler").exists())
        self.assertFalse((self.veri / "girdiler").exists())

    def test_tarih_sonunda_satir_sonu_reddedilir(self):
        # HATA atolyeye_aktar.py TARIH_DESENI: `$` sondaki satır sonunu kabul eder (tarih + LF geçerli sayılır)
        self.dosya(f"{self.T}-haber-ozet.md")
        kod, _ = self.calistir("--tarih", self.T + chr(10))
        self.assertEqual(kod, 1)

    def test_dosya_yoksa_0(self):
        kod, cikti = self.calistir()
        self.assertEqual(kod, 0)
        self.assertIn("Aktarılacak yok", cikti)
        self.assertFalse((self.demir.klasor / "girdiler").exists())

    def test_hedef_atolye_yoksa_0(self):
        self.dosya(f"{self.T}-haber-ozet.md")
        self.atolyeler = {"orumcek": self.ana, "kapali": self.diger}
        kod, cikti = self.calistir()
        self.assertEqual(kod, 0)
        self.assertIn("Aktarılacak yok", cikti)

    def test_tekrar_calistirma_ustune_yazar(self):
        d = self.dosya(f"{self.T}-haber-ozet.md", "bir")
        self.calistir()
        d.write_text("iki", encoding="utf-8")
        self.calistir()
        self.assertEqual((self.hedef() / d.name).read_text(encoding="utf-8"), "iki")
        self.assertEqual(len(list(self.hedef().iterdir())), 1)

    def test_kasa_klasoru_yoksa_cokmez(self):
        import shutil
        shutil.rmtree(self.web / "kasa")
        self.dosya(f"{self.T}-haber-ozet.md")
        self.assertEqual(self.calistir()[0], 0)

    def test_alt_klasordeki_dosya_kopyalanmaz(self):
        self.dosya(f"kasa/Araştırma/alt/{self.T}.md")
        self.calistir()
        self.assertFalse((self.demir.klasor / "girdiler").exists())

    def test_varsayilan_tarih_bugun(self):
        self.dosya(f"{date.today().isoformat()}-haber-ozet.md")
        with mock.patch.object(ata, "WEB", self.web), mock.patch.object(ata, "yukle", return_value=self.atolyeler), \
                mock.patch.object(ata, "bugun", return_value=date.today().isoformat()), redirect_stdout(io.StringIO()):
            self.assertEqual(ata.main([]), 0)
        self.assertTrue((self.demir.klasor / "girdiler" / date.today().isoformat()).exists())


class SabahRutiniAktarAdimiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.satirlar = (yardimci.BETIKLER / "sabah_rutini.ps1").read_text(encoding="utf-8-sig").splitlines()

    def indeks(self, parca):
        for i, s in enumerate(self.satirlar):
            if parca in s and not s.lstrip().startswith("#"):
                return i
        self.fail(f"{parca!r} bulunamadı")

    def test_adim_var_ve_kosullu(self):
        s = self.satirlar[self.indeks("atolyeye_aktar.py")]
        self.assertRegex(s, r'^if \(\$Arastirma -or \$Sosyal\) \{ Adim "atolyeye_aktar" \{ python betikler\\atolyeye_aktar\.py \} \}$')

    def test_kasaya_aktardan_once(self):
        self.assertLess(self.indeks("atolyeye_aktar.py"), self.indeks('Adim "kasaya_aktar"'))

    def test_takvim_ekle_den_sonra(self):
        self.assertGreater(self.indeks("atolyeye_aktar.py"), self.indeks('Adim "takvim_ekle"'))

    def test_posta_kosuluna_bagli_degil(self):
        self.assertNotIn("$Posta", self.satirlar[self.indeks("atolyeye_aktar.py")])

    def test_degiskenler_tanimli(self):
        metin = "\n".join(self.satirlar)
        for d in ("$Arastirma", "$Sosyal"):
            self.assertRegex(metin, re.escape(d) + r"\s*=")

    def test_betik_dosyasi_var(self):
        self.assertTrue((yardimci.BETIKLER / "atolyeye_aktar.py").is_file())


class EkipDenetleAtolyeTest(yardimci.GeciciVeriTest):
    def test_bilinmeyen_atolye(self):
        s = ekip_denetle.denetle("yok")
        self.assertTrue(s["hata"])
        self.assertEqual((s["toplam"], s["tam"]), (0, 0))
        self.assertEqual(s["atolye"], "yok")

    def test_bilinmeyen_atolye_tur_sorunu(self):
        for kotu in ("../demir", "", "ORUMCEK"):
            with self.subTest(kotu=kotu):
                self.assertTrue(ekip_denetle.denetle(kotu)["hata"])

    def test_orumcek_varsayilan_ve_eksiksiz(self):
        s = ekip_denetle.denetle()
        self.assertEqual(s, ekip_denetle.denetle("orumcek"))
        self.assertEqual(s["atolye"], "orumcek")
        self.assertEqual(s["eksikler"], [])
        self.assertEqual(s["fazla"], [])
        self.assertEqual(s["tam"], s["toplam"])
        self.assertGreater(s["toplam"], 0)

    def test_orumcek_cikti_anahtarlari_eski_gibi(self):
        self.assertEqual(set(ekip_denetle.denetle()), {"toplam", "tam", "eksikler", "fazla", "atolye"})

    def test_demir_tanimlari_atolye_klasorunden(self):
        klasor = self.veri / "demirAtolye"
        (klasor / ".claude" / "agents").mkdir(parents=True)
        for ad in ("sef", "mekanik-donanim", "olmayanajan"):
            (klasor / ".claude" / "agents" / f"{ad}.md").write_text("x", encoding="utf-8")
        ayar = kayit_yaz(self.veri / "ayar.json", [{"anahtar": "demir", "klasor": str(klasor)}])
        with mock.patch.object(ekip_denetle, "ATOLYE_AYARI", ayar):
            k = ekip_denetle.kaynaklar("demir")
        self.assertEqual(k["tanim"], {"sef", "mekanik-donanim", "olmayanajan"})
        with mock.patch.object(ekip_denetle, "ATOLYE_AYARI", ayar):
            s = ekip_denetle.denetle("demir")
        self.assertEqual(s["atolye"], "demir")
        self.assertEqual(s["toplam"], 3)
        eksik_ajanlar = {e["ajan"] for e in s["eksikler"]}
        self.assertIn("olmayanajan", eksik_ajanlar)
        self.assertIn("olmayanajan", {e["ajan"] for e in s["eksikler"] if "kart" in e["eksik"]})

    def test_ayar_bozuksa_varsayilan_klasor(self):
        ayar = self.veri / "bozuk.json"
        ayar.write_text("{bozuk", encoding="utf-8")
        with mock.patch.object(ekip_denetle, "ATOLYE_AYARI", ayar):
            self.assertEqual(ekip_denetle._klasor("demir"), (ekip_denetle.PROJE / "../demirAtolye").resolve())
            self.assertEqual(ekip_denetle._klasor("orumcek"), ekip_denetle.PROJE.resolve())

    def test_klasor_yoksa_tanim_bos_cokmez(self):
        ayar = kayit_yaz(self.veri / "ayar.json", [{"anahtar": "demir", "klasor": str(self.veri / "yok")}])
        with mock.patch.object(ekip_denetle, "ATOLYE_AYARI", ayar):
            s = ekip_denetle.denetle("demir")
        self.assertEqual(s["toplam"], 1)   # yalnız "sef"

    def test_main_atolye_secenegi(self):
        with redirect_stdout(io.StringIO()) as c:
            kod = ekip_denetle.main([])
        self.assertEqual(kod, 0)
        self.assertTrue(c.getvalue().startswith("Ekip denetimi:"))
        with mock.patch.object(ekip_denetle, "denetle", return_value={"tam": 1, "toplam": 1, "eksikler": [],
                                                                     "fazla": []}), redirect_stdout(io.StringIO()) as c:
            ekip_denetle.main(["--atolye", "demir"])
        self.assertTrue(c.getvalue().startswith("[demir] Ekip denetimi:"))

    def test_main_gecersiz_atolye_reddedilir(self):
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), mock.patch("sys.stderr", io.StringIO()):
            ekip_denetle.main(["--atolye", "yok"])


def galeri_yaz(yol: Path, zirhlar, **ek) -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps({**ek, "zirhlar": zirhlar}, ensure_ascii=False), encoding="utf-8")
    return yol


class GaleriOkuTest(yardimci.GeciciVeriTest):
    """ofis.galeri_oku: zirhlar.json'u biçime zorlar."""

    def setUp(self):
        super().setUp()
        self.yol = self.veri / "zirhlar.json"

    def oku(self, zirhlar):
        return ofis.galeri_oku(galeri_yaz(self.yol, zirhlar))

    def test_gecerli(self):
        s = self.oku([{"anahtar": "mark1", "ad": "Mark I", "sahip": "elektronik"}, {"anahtar": "mark2", "ad": "Mark II"}])
        self.assertEqual(s, [{"anahtar": "mark1", "ad": "Mark I", "sahip": "elektronik", "yedek": False, "yer": None},
                             {"anahtar": "mark2", "ad": "Mark II", "sahip": None, "yedek": False, "yer": None}])

    def test_dosya_yok_ve_bozuk_json(self):
        self.assertEqual(ofis.galeri_oku(self.veri / "yok.json"), [])
        for ham in ("{bozuk", "", "[]", "null", "5", '"x"', '{"zirhlar": "x"}', '{"zirhlar": {"a": 1}}',
                    '{"zirhlar": null}', "{}"):
            with self.subTest(ham=ham):
                self.yol.write_text(ham, encoding="utf-8")
                self.assertEqual(ofis.galeri_oku(self.yol), [])

    def test_liste_ogeleri_dict_degilse_atlanir(self):
        self.assertEqual([z["anahtar"] for z in self.oku(["metin", 5, None, ["x"], {"anahtar": "mark1"}])], ["mark1"])

    def test_gecersiz_anahtar_atlanir(self):
        kotu = ["", "a", "A", "Mark1", "-ab", "a b", "../x", "x/y", "a\\b", "x" * 31, None, [], {}, "çay", "ab\n", "ab\x00"]
        s = self.oku([{"anahtar": k, "ad": "x"} for k in kotu] + [{"ad": "anahtarsız"}])
        self.assertEqual(s, [])

    def test_anahtar_sinirlari(self):
        for k in ("ab", "a" * 30, "a-", "a1", "9z"):
            with self.subTest(k=k):
                self.assertEqual([z["anahtar"] for z in self.oku([{"anahtar": k}])], [k])

    def test_sayisal_anahtar_reddedilir(self):
        # HATA ofis.py ZIRH_DESENI/galeri_oku: str(55) desene uyar, anahtar int olarak (55) kabul edilir
        self.assertEqual(self.oku([{"anahtar": 55}, {"anahtar": 100}]), [])

    def test_tekrar_eden_anahtar_ilki_kalir(self):
        s = self.oku([{"anahtar": "mark1", "ad": "Birinci", "sahip": "a-b"}, {"anahtar": "mark1", "ad": "Ikinci"}])
        self.assertEqual(len(s), 1)
        self.assertEqual((s[0]["ad"], s[0]["sahip"]), ("Birinci", "a-b"))

    def test_ayni_sahibe_ikinci_zirh_verilmez(self):
        s = self.oku([{"anahtar": "z1", "sahip": "proje-izci"}, {"anahtar": "z2", "sahip": "proje-izci"},
                      {"anahtar": "z3", "sahip": "elektronik"}])
        self.assertEqual([z["sahip"] for z in s], ["proje-izci", None, "elektronik"])

    def test_gecersiz_sahip_none_olur(self):
        for sahip in ("../x", "A", "a", "x" * 41, "", 5, ["x"], {"a": 1}, "ab\n", "sef elektronik"):
            with self.subTest(sahip=sahip):
                self.assertIsNone(self.oku([{"anahtar": "z1", "sahip": sahip}])[0]["sahip"])

    def test_sahip_sinirlari(self):
        for sahip in ("ab", "a" * 40, "a-b-c"):
            with self.subTest(sahip=sahip):
                self.assertEqual(self.oku([{"anahtar": "z1", "sahip": sahip}])[0]["sahip"], sahip)

    def test_gecersiz_sahip_ayni_sahibi_tuketmez(self):
        s = self.oku([{"anahtar": "z1", "sahip": "../x"}, {"anahtar": "z2", "sahip": "elektronik"},
                      {"anahtar": "z3", "sahip": "elektronik"}])
        self.assertEqual([z["sahip"] for z in s], [None, "elektronik", None])

    def test_ad_30_karakterle_sinirlanir(self):
        self.assertEqual(self.oku([{"anahtar": "z1", "ad": "a" * 90}])[0]["ad"], "a" * 30)

    def test_ad_gorunmez_ve_kontrol_karakter_temizligi(self):
        s = self.oku([{"anahtar": "z1", "ad": "Ma\u200brk\u202e\x00 I\r\nI\ufeff"}])
        self.assertEqual(s[0]["ad"], "Ma rk I I")
        self.assertNotIn("\u200b", json.dumps(s, ensure_ascii=False))

    def test_ad_yoksa_bossa_anahtara_duser(self):
        for ad in (None, "", "   ", "\u200b\u200b", 0):
            with self.subTest(ad=ad):
                self.assertEqual(self.oku([{"anahtar": "z1", "ad": ad}])[0]["ad"], "z1")
        self.assertEqual(self.oku([{"anahtar": "z1"}])[0]["ad"], "z1")

    def test_ad_sayi_ve_liste_cokertmez(self):
        for ad in (5, ["x"], {"a": 1}, True):
            with self.subTest(ad=ad):
                self.assertIsInstance(self.oku([{"anahtar": "z1", "ad": ad}])[0]["ad"], str)

    def test_cikti_yalniz_bes_alan(self):
        s = self.oku([{"anahtar": "z1", "ad": "x", "sahip": "ab", "gizli": "sızmasın", "yol": "C:/x"}])
        self.assertEqual(set(s[0]), {"anahtar", "ad", "sahip", "yedek", "yer"})

    def test_yedek_yalniz_tam_true(self):
        for v, beklenen in ((True, True), (False, False), (None, False), (1, False), ("true", False), ("evet", False),
                            ([True], False), ({"a": 1}, False), (0, False)):
            with self.subTest(v=v):
                self.assertIs(self.oku([{"anahtar": "z1", "yedek": v}])[0]["yedek"], beklenen)
        self.assertIs(self.oku([{"anahtar": "z1"}])[0]["yedek"], False)

    def test_yer_dogrulamasi(self):
        for v in ("vitrin", "platform"):
            with self.subTest(v=v):
                self.assertEqual(self.oku([{"anahtar": "z1", "yer": v}])[0]["yer"], v)
        for v in ("Vitrin", "raf", "", " vitrin", "vitrin\n", None, 5, ["vitrin"], {"a": 1}, True):
            with self.subTest(v=v):
                self.assertIsNone(self.oku([{"anahtar": "z1", "yer": v}])[0]["yer"])
        self.assertIsNone(self.oku([{"anahtar": "z1"}])[0]["yer"])

    def test_yer_sahibi_olsa_da_korunur(self):
        # giyilen yedeğin vitrini sırası kaymadan boş kalsın diye yer korunur (QC 2026-10-15)
        for v in ("vitrin", "platform"):
            with self.subTest(v=v):
                self.assertEqual(self.oku([{"anahtar": "z1", "sahip": "elektronik", "yer": v}])[0]["yer"], v)

    def test_yer_sahipsiz_sayilan_zirhta_korunur(self):
        # geçersiz sahip -> sahipsiz sayılır, geçerli yer korunur
        self.assertEqual(self.oku([{"anahtar": "z1", "sahip": "../x", "yer": "vitrin"}])[0]["yer"], "vitrin")
        # aynı sahibe ikinci zırh verilmez -> sahipsiz kalır, yeri korunur
        s = self.oku([{"anahtar": "z1", "sahip": "ab"}, {"anahtar": "z2", "sahip": "ab", "yer": "platform"}])
        self.assertEqual([(z["sahip"], z["yer"]) for z in s], [("ab", None), (None, "platform")])

    def test_yedek_ve_yer_birlikte_sirayi_korur(self):
        s = self.oku([{"anahtar": "zz", "yedek": True, "yer": "platform"}, {"anahtar": "aa"},
                      {"anahtar": "mm", "yedek": True, "yer": "vitrin"}])
        self.assertEqual([(z["anahtar"], z["yedek"], z["yer"]) for z in s],
                         [("zz", True, "platform"), ("aa", False, None), ("mm", True, "vitrin")])

    def test_sira_korunur(self):
        self.assertEqual([z["anahtar"] for z in self.oku([{"anahtar": k} for k in ("zz", "aa", "mm")])], ["zz", "aa", "mm"])

    def test_gercek_galeri_kaydi(self):
        self.assertEqual(set(ofis.GALERILER), {"demir"})
        self.assertEqual(ofis.GALERILER["demir"], ofis.KOK / "arayuz" / "sprite" / "demir" / "zirhlar.json")
        if ofis.GALERILER["demir"].exists():   # yalnız okunur
            s = ofis.galeri_oku(ofis.GALERILER["demir"])
            self.assertGreater(len(s), 0)
            sahipler = [z["sahip"] for z in s if z["sahip"]]
            self.assertEqual(len(sahipler), len(set(sahipler)))


class ZirhKopruTest(yardimci.GeciciVeriTest):
    """Kopru.zirhlar / zirh_ata (galeri ve atölye klasörleri geçici dizinde)."""

    def setUp(self):
        super().setUp()
        self.gercek = ofis.GALERILER["demir"]
        self.gercek_once = self.gercek.read_bytes() if self.gercek.exists() else None
        self.addCleanup(self.gercek_dokunulmadi)
        self.galeri = self.veri / "sprite" / "zirhlar.json"
        y = mock.patch.dict(ofis.GALERILER, {"demir": self.galeri})
        y.start()
        self.addCleanup(y.stop)
        self.demir = atolye_kur(self.veri / "demirAtolye")
        self.duz = atolye_kur(self.veri / "duzAtolye", karar_tahtasi=False, anahtar="duz")
        self.ana_olaylar = self.veri / "ana_olaylar"
        y2 = mock.patch.object(ofis, "OLAYLAR", self.ana_olaylar)
        y2.start()
        self.addCleanup(y2.stop)
        self.kopru = ofis.Kopru()
        self.kopru._atolyeler = {"orumcek": atolyeler.VARSAYILAN, "demir": self.demir, "duz": self.duz}
        self.kopru.atolye_sec("demir")
        for ad in ("proje-izci", "elektronik", "mekanik-donanim"):
            self.tanim(ad)

    def gercek_dokunulmadi(self):
        sonra = self.gercek.read_bytes() if self.gercek.exists() else None
        self.assertEqual(sonra, self.gercek_once, "gerçek zirhlar.json değişti")

    def tanim(self, ad):
        yol = self.demir.tanimlar / f"{ad}.md"
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text("x", encoding="utf-8")

    def galeri_kur(self, zirhlar=None, **ek):
        zirhlar = zirhlar if zirhlar is not None else [{"anahtar": "mark1", "ad": "Mark I", "sahip": None, "yedek": True},
                                                       {"anahtar": "mark2", "ad": "Mark II", "sahip": None, "yedek": True}]
        return galeri_yaz(self.galeri, zirhlar, **ek)

    def disk(self):
        return json.loads(self.galeri.read_text(encoding="utf-8"))

    def olaylar(self):
        d = self.demir.olaylar / f"{date.today().isoformat()}.jsonl"
        return [json.loads(s) for s in d.read_text(encoding="utf-8").splitlines()] if d.exists() else []

    # --- zirhlar ---
    def test_zirhlar_demirde(self):
        self.galeri_kur()
        s = self.kopru.zirhlar()
        self.assertEqual(s["atolye"], "demir")
        self.assertEqual([z["anahtar"] for z in s["zirhlar"]], ["mark1", "mark2"])

    def test_zirhlar_galeri_dosyasi_yoksa_bos(self):
        self.assertEqual(self.kopru.zirhlar(), {"atolye": "demir", "zirhlar": []})

    def test_zirhlar_demir_disinda_hata(self):
        self.galeri_kur()
        for anahtar in ("orumcek", "duz"):
            with self.subTest(a=anahtar):
                self.kopru.atolye_sec(anahtar)
                self.assertEqual(self.kopru.zirhlar(), {"hata": "Bu atölyede zırh galerisi yok."})

    def test_zirhlar_klasor_sizdirmaz(self):
        self.galeri_kur()
        self.assertNotIn(str(self.veri), json.dumps(self.kopru.zirhlar()))

    # --- zirh_ata ---
    def test_ata_demir_disinda_hata_ve_yazmaz(self):
        self.galeri_kur()
        once = self.galeri.read_bytes()
        for anahtar in ("orumcek", "duz"):
            with self.subTest(a=anahtar):
                self.kopru.atolye_sec(anahtar)
                self.assertEqual(self.kopru.zirh_ata("elektronik"), {"hata": "Bu atölyede zırh galerisi yok."})
        self.assertEqual(self.galeri.read_bytes(), once)
        self.assertEqual(self.olaylar(), [])

    def test_ata_gecersiz_ajan_adi(self):
        self.galeri_kur()
        once = self.galeri.read_bytes()
        (self.demir.klasor / ".claude" / "x.md").parent.mkdir(parents=True, exist_ok=True)
        (self.demir.klasor / ".claude" / "x.md").write_text("x", encoding="utf-8")
        kotu = ["../x", "..\\x", "../../.claude/x", "", "A", "Elektronik", "a", "x" * 41, "elektronik.md",
                "elektronik\n", "elektronik\x00", "elek tronik", "/elektronik", None, 5, ["elektronik"],
                {"a": 1}, True, b"elektronik"]
        for k in kotu:
            with self.subTest(k=k):
                self.assertEqual(self.kopru.zirh_ata(k), {"hata": "Ajan bulunamadı."})
        self.assertEqual(self.galeri.read_bytes(), once)
        self.assertEqual(self.olaylar(), [])

    def test_ata_tanim_dosyasi_yok(self):
        self.galeri_kur()
        self.assertEqual(self.kopru.zirh_ata("olmayan-ajan"), {"hata": "Ajan bulunamadı."})
        self.assertEqual(self.disk()["zirhlar"][0]["sahip"], None)
        self.assertEqual(self.olaylar(), [])

    def test_ata_tanim_klasorse_reddedilir(self):
        self.galeri_kur()
        (self.demir.tanimlar / "klasor-ajan.md").mkdir()
        self.assertEqual(self.kopru.zirh_ata("klasor-ajan"), {"hata": "Ajan bulunamadı."})

    def test_ata_tanim_klasoru_hic_yoksa(self):
        self.galeri_kur()
        self.kopru._atolyeler["demir"] = atolye_kur(self.veri / "bosAtolye", anahtar="demir")
        self.assertEqual(self.kopru.zirh_ata("elektronik"), {"hata": "Ajan bulunamadı."})

    def test_ata_tanim_icerigi_okunmaz(self):
        self.galeri_kur()
        with mock.patch.object(Path, "read_text", side_effect=lambda *a, **k: self.fail("içerik okundu")) as _, \
                mock.patch.object(ofis, "galeri_oku", return_value=[{"anahtar": "z", "ad": "z", "sahip": None, "yedek": True, "yer": None}]), \
                mock.patch.object(ofis, "_json_oku", return_value={}), mock.patch.object(ofis, "_json_yaz"), \
                mock.patch.object(ofis, "olay_yaz"):
            self.assertTrue(self.kopru.zirh_ata("elektronik")["yeni"])

    def test_ata_ilk_bos_zirh_atanir_ve_yazilir(self):
        self.galeri_kur([{"anahtar": "mark1", "ad": "Mark I", "sahip": "proje-izci"},
                         {"anahtar": "mark2", "ad": "Mark II", "sahip": None, "yedek": True},
                         {"anahtar": "mark3", "ad": "Mark III", "sahip": None, "yedek": True}])
        self.assertEqual(self.kopru.zirh_ata("elektronik"), {"zirh": "mark2", "ad": "Mark II", "yeni": True})
        z = self.disk()["zirhlar"]
        self.assertEqual([x["sahip"] for x in z], ["proje-izci", "elektronik", None])
        self.assertFalse(self.galeri.with_suffix(".tmp").exists())

    def test_ata_diger_galeri_alanlari_korunur(self):
        self.galeri_kur(surum=3, aciklama="not")
        self.kopru.zirh_ata("elektronik")
        d = self.disk()
        self.assertEqual((d["surum"], d["aciklama"]), (3, "not"))

    def test_ata_dosyadaki_gecersiz_oge_yazimda_temizlenir(self):
        self.galeri_kur(["ham", {"anahtar": "../x"}, {"anahtar": "mark1", "ad": "M\u200b1", "yedek": True}])
        self.kopru.zirh_ata("elektronik")
        self.assertEqual(self.disk()["zirhlar"], [{"anahtar": "mark1", "ad": "M 1", "sahip": "elektronik",
                                                    "yedek": True, "yer": None}])

    def test_ata_zaten_zirhli_yeni_false_ve_yazmaz(self):
        self.galeri_kur([{"anahtar": "mark1", "ad": "Mark I", "sahip": "elektronik"},
                         {"anahtar": "mark2", "ad": "Mark II", "sahip": None, "yedek": True}])
        once = self.galeri.read_bytes()
        for _ in range(2):
            self.assertEqual(self.kopru.zirh_ata("elektronik"), {"zirh": "mark1", "ad": "Mark I", "yeni": False})
        self.assertEqual(self.galeri.read_bytes(), once)
        self.assertEqual(self.olaylar(), [])

    def test_ata_zaten_zirhli_olsa_bile_bos_yok_demez(self):
        self.galeri_kur([{"anahtar": "mark1", "ad": "Mark I", "sahip": "elektronik"}])
        self.assertFalse(self.kopru.zirh_ata("elektronik")["yeni"])

    def test_ata_olay_atolye_olay_klasorune(self):
        self.galeri_kur()
        self.kopru.zirh_ata("elektronik")
        o = self.olaylar()
        self.assertEqual(len(o), 1)
        self.assertEqual((o[0]["ajan"], o[0]["olay"], o[0]["ayrinti"]), ("elektronik", "zirh_giydi", "mark1"))
        self.assertFalse(self.ana_olaylar.exists())

    def test_ata_olay_aktif_atolye_ne_olursa_olsun_demir_klasorune(self):
        # aktif=demir iken olay, atölyenin kendi klasörüne gider (ana veri/olaylar'a değil)
        self.galeri_kur()
        with mock.patch.object(ofis, "olay_yaz") as o:
            self.kopru.zirh_ata("elektronik")
        o.assert_called_once_with("elektronik", "zirh_giydi", "mark1", klasor=self.demir.olaylar)

    def test_ata_iki_ajan_iki_farkli_zirh(self):
        self.galeri_kur()
        a = self.kopru.zirh_ata("elektronik")
        b = self.kopru.zirh_ata("proje-izci")
        self.assertEqual((a["zirh"], b["zirh"]), ("mark1", "mark2"))
        self.assertEqual([x["sahip"] for x in self.disk()["zirhlar"]], ["elektronik", "proje-izci"])
        self.assertEqual(len(self.olaylar()), 2)

    def test_ata_bos_zirh_kalmazsa_bos_yok(self):
        self.galeri_kur()
        self.kopru.zirh_ata("elektronik")
        self.kopru.zirh_ata("proje-izci")
        once = self.galeri.read_bytes()
        self.assertEqual(self.kopru.zirh_ata("mekanik-donanim"), {"hata": "Galeride boş zırh kalmadı.", "bos_yok": True})
        self.assertEqual(self.galeri.read_bytes(), once)
        self.assertEqual(len(self.olaylar()), 2)

    def test_ata_dekor_yedek_olmayan_zirh_verilmez(self):
        self.galeri_kur([{"anahtar": "dekor1", "ad": "Dekor", "sahip": None},
                         {"anahtar": "dekor2", "ad": "Dekor 2", "sahip": None, "yedek": False, "yer": "vitrin"}])
        once = self.galeri.read_bytes()
        self.assertEqual(self.kopru.zirh_ata("elektronik"), {"hata": "Galeride boş zırh kalmadı.", "bos_yok": True})
        self.assertEqual(self.galeri.read_bytes(), once)
        self.assertEqual(self.olaylar(), [])

    def test_ata_yedek_yalniz_tam_true_dekor_sayilir(self):
        # "true", 1, "evet" yedek değildir
        self.galeri_kur([{"anahtar": "z1", "yedek": v} for v in ("true", 1, "evet", [True], None)])
        self.assertTrue(self.kopru.zirh_ata("elektronik").get("bos_yok"))

    def test_ata_dekor_atlanir_ilk_yedek_verilir(self):
        self.galeri_kur([{"anahtar": "dekor1", "ad": "D1", "sahip": None},
                         {"anahtar": "yedek1", "ad": "Y1", "sahip": None, "yedek": True},
                         {"anahtar": "yedek2", "ad": "Y2", "sahip": None, "yedek": True}])
        self.assertEqual(self.kopru.zirh_ata("elektronik"), {"zirh": "yedek1", "ad": "Y1", "yeni": True})
        self.assertEqual([x["sahip"] for x in self.disk()["zirhlar"]], [None, "elektronik", None])
        self.assertEqual(self.olaylar()[0]["ayrinti"], "yedek1")

    def test_ata_yedek_sirasi_korunur(self):
        self.galeri_kur([{"anahtar": k, "ad": k, "sahip": None, "yedek": True} for k in ("zz", "aa", "mm")])
        sonuc = [self.kopru.zirh_ata(a)["zirh"] for a in ("elektronik", "proje-izci", "mekanik-donanim")]
        self.assertEqual(sonuc, ["zz", "aa", "mm"])
        self.assertFalse(self.kopru.zirh_ata("elektronik")["yeni"])

    def test_ata_sahipli_yedek_zirh_verilmez(self):
        self.galeri_kur([{"anahtar": "mark1", "ad": "M1", "sahip": "proje-izci", "yedek": True},
                         {"anahtar": "mark2", "ad": "M2", "sahip": None, "yedek": True}])
        self.assertEqual(self.kopru.zirh_ata("elektronik")["zirh"], "mark2")

    def test_ata_yer_alani_dosyada_korunur(self):
        self.galeri_kur([{"anahtar": "dekor1", "ad": "D", "sahip": None, "yer": "vitrin"},
                         {"anahtar": "mark1", "ad": "M1", "sahip": None, "yedek": True, "yer": "platform"},
                         {"anahtar": "mark2", "ad": "M2", "sahip": None, "yedek": True, "yer": "vitrin"}])
        self.assertEqual(self.kopru.zirh_ata("elektronik")["zirh"], "mark1")
        yer = {z["anahtar"]: z["yer"] for z in self.disk()["zirhlar"]}
        self.assertEqual(yer, {"dekor1": "vitrin", "mark1": "platform", "mark2": "vitrin"})
        # zirhlar() yeri giyildikten sonra da gösterir (vitrin sırası kaymaz)
        g = {z["anahtar"]: (z["sahip"], z["yer"]) for z in self.kopru.zirhlar()["zirhlar"]}
        self.assertEqual(g, {"dekor1": (None, "vitrin"), "mark1": ("elektronik", "platform"), "mark2": (None, "vitrin")})

    def test_ata_galeri_yoksa_veya_bossa_bos_yok(self):
        self.assertTrue(self.kopru.zirh_ata("elektronik").get("bos_yok"))   # dosya yok
        self.assertFalse(self.galeri.exists())                              # yoktan dosya yaratılmaz
        self.galeri_kur([])
        self.assertTrue(self.kopru.zirh_ata("elektronik").get("bos_yok"))

    def test_ata_bozuk_galeri_uzerine_yazilmaz(self):
        self.galeri.parent.mkdir(parents=True)
        self.galeri.write_text("{bozuk", encoding="utf-8")
        self.assertTrue(self.kopru.zirh_ata("elektronik").get("bos_yok"))
        self.assertEqual(self.galeri.read_text(encoding="utf-8"), "{bozuk")

    def test_ata_yazilamazsa_hata_ve_olay_yok(self):
        self.galeri_kur()
        once = self.galeri.read_bytes()
        with mock.patch.object(ofis, "_json_yaz", side_effect=OSError("dolu")):
            self.assertEqual(self.kopru.zirh_ata("elektronik"), {"hata": "Galeri yazılamadı."})
        self.assertEqual(self.galeri.read_bytes(), once)
        self.assertEqual(self.olaylar(), [])

    def test_ata_kapi_gerektirmez_ve_panel_kilitliyken_calisir(self):
        # Kasıtlı: zırh atama salt görsel eşleme; kapı kapalıyken de çalışır (kapı kapalıysa ofis yine de açılır)
        self.galeri_kur()
        self.assertFalse(self.kopru._kapi.acik)
        self.assertTrue(self.kopru.zirh_ata("elektronik")["yeni"])

    def test_ata_yol_enjeksiyonu_gercek_dosyaya_ulasmaz(self):
        self.galeri_kur()
        gercek = ofis.PROJE / "CLAUDE"
        self.assertEqual(self.kopru.zirh_ata("../../agentWork/CLAUDE"), {"hata": "Ajan bulunamadı."})
        self.assertFalse(gercek.with_suffix(".md.tmp").exists())


try:
    from test_ofis import sprite as sprite_modul   # numpy/PIL yoksa None
    from PIL import Image, ImageDraw
except ImportError:
    sprite_modul = None


def sayfa_ciz(yol: Path, kutular, boyut=768, kirinti=False):
    """Beyaz zeminde kalın koyu çizgili, içi renkli dikdörtgenler: sentetik 'karakter sayfası'."""
    g = Image.new("RGB", (boyut, boyut), (255, 255, 255))
    c = ImageDraw.Draw(g)
    for x0, y0, x1, y1 in kutular:
        c.rectangle((x0, y0, x1, y1), outline=(0, 0, 0), width=6, fill=(210, 120, 60))
    if kirinti:
        c.rectangle((700, 700, 705, 705), outline=(0, 0, 0), width=6, fill=(0, 0, 0))
    yol.parent.mkdir(parents=True, exist_ok=True)
    g.save(yol)
    return yol


IKI_SATIR = [(20 + 180 * i, 50, 140 + 180 * i, 200) for i in range(4)] + \
            [(20 + 180 * i, 350, 140 + 180 * i, 500) for i in range(4)]


@unittest.skipIf(sprite_modul is None, "numpy/PIL yok")
class SpriteHazirlaTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        self.ham = self.veri / "ham"
        self.cikti = self.veri / "cikti"
        self.gercek_demir = sprite_modul.CIKTI / "demir" / "zirhlar.json"
        self.once = self.gercek_demir.read_bytes() if self.gercek_demir.exists() else None
        self.addCleanup(lambda: self.assertEqual(
            self.gercek_demir.read_bytes() if self.gercek_demir.exists() else None, self.once))

    def calistir(self, ham=None, cikti=None):
        with redirect_stdout(io.StringIO()) as c:
            sprite_modul.spritelari_hazirla(ham or self.ham, cikti or self.cikti)
        return c.getvalue()

    def liste(self, cikti=None):
        return json.loads(((cikti or self.cikti) / "liste.json").read_text(encoding="utf-8"))

    def test_kareler_bolunur_ve_liste_yazilir(self):
        sayfa_ciz(self.ham / "mark1.png", IKI_SATIR[:4])
        cikti = self.calistir()
        self.assertIn("mark1: 4 kare", cikti)
        self.assertEqual(self.liste(), {"mark1": 4})
        pngler = sorted(p.name for p in (self.cikti / "mark1").glob("*.png"))
        self.assertEqual(pngler, ["0.png", "1.png", "2.png", "3.png"])

    def test_kareler_ayni_tuvalde_ve_hedef_boyda(self):
        sayfa_ciz(self.ham / "mark1.png", IKI_SATIR[:3])
        self.calistir()
        boyutlar = {Image.open(p).size for p in (self.cikti / "mark1").glob("*.png")}
        self.assertEqual(len(boyutlar), 1)
        self.assertEqual(boyutlar.pop()[1], sprite_modul.HEDEF_BOY + 2)
        self.assertEqual(Image.open(self.cikti / "mark1" / "0.png").mode, "RGBA")

    def test_kare_bulunamazsa_atlanir_liste_yine_yazilir(self):
        self.ham.mkdir()
        Image.new("RGB", (768, 768), (255, 255, 255)).save(self.ham / "bos.png")
        sayfa_ciz(self.ham / "mark2.png", IKI_SATIR[:2])
        cikti = self.calistir()
        self.assertIn("bos: kare bulunamadı", cikti)
        self.assertFalse((self.cikti / "bos").exists())
        self.assertEqual(self.liste(), {"mark2": 2})

    def test_hic_png_yoksa_bos_liste(self):
        self.ham.mkdir()
        self.calistir()
        self.assertEqual(self.liste(), {})

    def test_ham_klasoru_yoksa_cokmez_bos_liste(self):
        self.calistir()
        self.assertEqual(self.liste(), {})

    def test_en_fazla_kare(self):
        sayfa_ciz(self.ham / "mark1.png", IKI_SATIR)
        self.calistir()
        self.assertEqual(self.liste(), {"mark1": sprite_modul.EN_FAZLA_KARE})

    def test_disla_demir_rescue(self):
        self.assertEqual(sprite_modul.DISLA["rescue"], (5, 6, 7))
        sayfa_ciz(self.ham / "rescue.png", IKI_SATIR)
        self.calistir()
        self.assertEqual(self.liste(), {"rescue": 5})   # 8 kare - 3 elenen

    def test_kenara_kesik_ve_kirinti_elenir(self):
        sayfa_ciz(self.ham / "mark1.png", [(0, 50, 120, 200), (200, 50, 320, 200), (400, 50, 520, 200)], kirinti=True)
        self.calistir()
        self.assertEqual(self.liste(), {"mark1": 2})   # soldaki kenara kesik, köşedeki küçük parça kırıntı

    def test_yeniden_calistirma_eski_kareleri_siler(self):
        sayfa_ciz(self.ham / "mark1.png", IKI_SATIR[:4])
        self.calistir()
        sayfa_ciz(self.ham / "mark1.png", IKI_SATIR[:2])
        self.calistir()
        self.assertEqual(sorted(p.name for p in (self.cikti / "mark1").glob("*.png")), ["0.png", "1.png"])
        self.assertEqual(self.liste(), {"mark1": 2})

    def test_png_olmayan_dosya_yok_sayilir(self):
        self.ham.mkdir()
        (self.ham / "not.txt").write_text("x", encoding="utf-8")
        (self.ham / "alt").mkdir()
        self.calistir()
        self.assertEqual(self.liste(), {})

    def test_liste_sirali(self):
        for ad in ("zz", "aa"):
            sayfa_ciz(self.ham / f"{ad}.png", IKI_SATIR[:2])
        self.calistir()
        self.assertEqual(list(self.liste()), ["aa", "zz"])

    def test_demir_eslemeleri(self):
        self.assertEqual(sprite_modul.ATOLYE_SPRITELARI, ("demir", "mansion"))
        self.assertEqual(sprite_modul.ARKA_PLANLAR["demir/genis.png"], "arka_plan_demir.png")
        self.assertEqual(sprite_modul.ARKA_PLANLAR["atolye/genis.png"], "arka_plan_atolye.png")

    def test_arka_plan_demir_1600x900(self):
        kok = self.veri / "ofis"
        (kok / "varliklar" / "demir").mkdir(parents=True)
        (kok / "arayuz").mkdir()
        Image.new("RGB", (400, 225), (10, 20, 30)).save(kok / "varliklar" / "demir" / "genis.png")
        with mock.patch.object(sprite_modul, "KOK", kok):
            sprite_modul.arka_plani_hazirla()
        self.assertEqual(Image.open(kok / "arayuz" / "arka_plan_demir.png").size, (1600, 900))
        self.assertFalse((kok / "arayuz" / "arka_plan_atolye.png").exists())   # ham yoksa atlanır

    def test_main_demir_alt_klasoru_ayri_cikti_ve_liste(self):
        sayfa_ciz(self.ham / "ana-ajan.png", IKI_SATIR[:2])
        sayfa_ciz(self.ham / "demir" / "mark1.png", IKI_SATIR[:3])
        with mock.patch.object(sprite_modul, "HAM", self.ham), mock.patch.object(sprite_modul, "CIKTI", self.cikti), \
                mock.patch.object(sprite_modul, "ikonlari_hazirla"), mock.patch.object(sprite_modul, "arka_plani_hazirla"), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(sprite_modul.main(), 0)
        self.assertEqual(self.liste(), {"ana-ajan": 2})
        self.assertEqual(self.liste(self.cikti / "demir"), {"mark1": 3})
        self.assertTrue((self.cikti / "demir" / "mark1" / "0.png").is_file())
        self.assertFalse((self.cikti / "demir" / "zirhlar.json").exists())   # galeriyi betik yazmaz

    def test_main_demir_ham_klasoru_yoksa_atlanir(self):
        sayfa_ciz(self.ham / "ana-ajan.png", IKI_SATIR[:2])
        with mock.patch.object(sprite_modul, "HAM", self.ham), mock.patch.object(sprite_modul, "CIKTI", self.cikti), \
                mock.patch.object(sprite_modul, "ikonlari_hazirla"), mock.patch.object(sprite_modul, "arka_plani_hazirla"), \
                redirect_stdout(io.StringIO()):
            sprite_modul.main()
        self.assertFalse((self.cikti / "demir").exists())


if __name__ == "__main__":
    unittest.main()
