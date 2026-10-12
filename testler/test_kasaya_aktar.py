import io
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

import yardimci
import kasaya_aktar as ka


class KasayaAktarTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        self.kasa = self.veri / "SAHTE_KASA"
        self.kasa.mkdir()
        self.veri_k = self.veri / "veri"
        self.veri_k.mkdir()

    def dosya(self, goreli, icerik="# not"):
        yol = self.veri_k / "ajan" / goreli
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(icerik, encoding="utf-8")
        return yol

    def calistir(self, kasa="VARSAYILAN"):
        deger = str(self.kasa) if kasa == "VARSAYILAN" else kasa
        with mock.patch.object(ka, "VERI", self.veri_k), \
                mock.patch.object(ka, "ortam", side_effect=lambda a, d=None: deger if a == "VAULT_PATH" else d), \
                redirect_stdout(io.StringIO()) as c:
            kod = ka.main()
        self.assertEqual(kod, 0)
        return c.getvalue()

    def hedefte(self, *parca):
        return (self.kasa / "Asistan" / Path_(*parca)).exists()

    def test_gecerli_aktarimlar(self):
        self.dosya("posta/kasa/Mailler/2026-10-12-persona.md")
        self.dosya("web/kasa/Araştırma/2026-10-12.md")
        self.dosya("web/kasa/Dersler/ders 1.md")
        cikti = self.calistir()
        self.assertIn("aktarılan: 3, reddedilen: 0", cikti)
        self.assertTrue(self.hedefte("Mailler", "2026-10-12-persona.md"))
        self.assertTrue(self.hedefte("Araştırma", "2026-10-12.md"))
        self.assertTrue(self.hedefte("Dersler", "ders 1.md"))
        self.assertFalse(list((self.veri_k / "ajan" / "posta" / "kasa").rglob("*.md")))  # kaynak taşındı

    def test_web_arsive_kopyalanir_posta_kopyalanmaz(self):
        self.dosya("posta/kasa/Mailler/m.md")
        self.dosya("web/kasa/Araştırma/a.md", "içerik")
        self.calistir()
        self.assertEqual((self.veri_k / "ajan" / "web" / "arsiv" / "Araştırma" / "a.md").read_text(encoding="utf-8"), "içerik")
        self.assertFalse((self.veri_k / "ajan" / "posta" / "arsiv").exists())
        self.assertFalse((self.veri_k / "ajan" / "web" / "arsiv" / "Mailler").exists())

    def test_bolme_disi_klasor_reddedilir(self):
        self.dosya("posta/kasa/Araştırma/x.md")
        self.dosya("posta/kasa/Dersler/x.md")
        self.dosya("web/kasa/Mailler/y.md")
        cikti = self.calistir()
        self.assertIn("aktarılan: 0, reddedilen: 3", cikti)
        self.assertFalse((self.kasa / "Asistan").exists())

    def test_derinlik_uzanti_ve_kokte_dosya(self):
        self.dosya("posta/kasa/Mailler/alt/derin.md")
        self.dosya("posta/kasa/Mailler/a.txt")
        self.dosya("posta/kasa/Mailler/a.md.exe")
        self.dosya("posta/kasa/Mailler/a.ps1")
        self.dosya("posta/kasa/kok.md")
        self.dosya("web/kasa/Dersler/.gizli")
        cikti = self.calistir()
        self.assertIn("aktarılan: 0, reddedilen: 6", cikti)
        self.assertFalse((self.kasa / "Asistan").exists())

    def test_tehlikeli_adlar(self):
        for ad in ("..md", "a/../b.md", "a b;calc.md", "a$(x).md", "a&b.md", "a`b.md"):
            if os.sep in ad or "/" in ad:
                continue
            try:
                self.dosya(f"posta/kasa/Mailler/{ad}")
            except OSError:
                continue
        self.calistir()
        hedef = self.kasa / "Asistan" / "Mailler"
        for ad in ("a b;calc.md", "a$(x).md", "a&b.md", "a`b.md"):
            self.assertFalse((hedef / ad).exists(), ad)

    def test_nokta_nokta_kacisi_kasa_disina_yazmaz(self):
        """Kaynak ağacında '..' içeren yol oluşturulsa bile kasa dışına dosya bırakılmamalı."""
        self.dosya("posta/kasa/Mailler/ok.md")
        (self.veri_k / "ajan" / "posta" / "kasa" / "Mailler" / "..md").write_text("x", encoding="utf-8")
        self.calistir()
        disarida = [p for p in self.veri.rglob("*") if p.is_file() and self.kasa not in p.parents and self.veri_k not in p.parents]
        self.assertEqual(disarida, [])

    def test_sembolik_baglanti_sizdirmaz(self):
        sir = self.veri / "gizli.txt"
        sir.write_text("GIZLI_ICERIK", encoding="utf-8")
        yol = self.veri_k / "ajan" / "posta" / "kasa" / "Mailler"
        yol.mkdir(parents=True)
        try:
            (yol / "link.md").symlink_to(sir)
        except (OSError, NotImplementedError):
            self.skipTest("sembolik bağlantı oluşturulamadı (yetki yok)")
        self.calistir()
        self.assertFalse((self.kasa / "Asistan" / "Mailler" / "link.md").exists()
                         and "GIZLI_ICERIK" in (self.kasa / "Asistan" / "Mailler" / "link.md").read_text(encoding="utf-8"))

    def test_vault_yoksa_atlanir(self):
        self.dosya("posta/kasa/Mailler/m.md")
        self.assertIn("atlandı", self.calistir(kasa=""))
        self.assertTrue((self.veri_k / "ajan" / "posta" / "kasa" / "Mailler" / "m.md").exists())

    def test_kaynak_klasor_yoksa_cokmez(self):
        self.assertIn("aktarılan: 0", self.calistir())

    def test_ustune_yazma(self):
        self.dosya("posta/kasa/Mailler/m.md", "yeni")
        hedef = self.kasa / "Asistan" / "Mailler"
        hedef.mkdir(parents=True)
        (hedef / "m.md").write_text("eski", encoding="utf-8")
        self.calistir()
        self.assertEqual((hedef / "m.md").read_text(encoding="utf-8"), "yeni")

    def test_yalniz_sabit_eslem(self):
        self.assertEqual(ka.IZINLI_KLASORLER, {"posta": {"Mailler"}, "web": {"Araştırma", "Dersler"}})


from pathlib import Path as Path_  # noqa: E402

if __name__ == "__main__":
    unittest.main()
