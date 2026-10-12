import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path
from unittest import mock

import openpyxl

import yardimci
import excel_takvim as et

MEET = "https://meet.google.com/abc-defg-hij"


def xlsx(satirlar, ekstra=()):
    """Geçici xlsx üretir: (ekstra metin satırları) + başlık satırı + satırlar."""
    kitap = openpyxl.Workbook()
    sayfa = kitap.active
    for m in ekstra:
        sayfa.append([m])
    sayfa.append(["TARİH", "SAAT", "OTURUM", "MODERATÖR"])
    for s in satirlar:
        sayfa.append(list(s))
    d = tempfile.TemporaryDirectory()
    yol = Path(d.name) / "p.xlsx"
    kitap.save(yol)
    return d, yol


class EtkinlikCikarTest(unittest.TestCase):
    def cikar(self, satirlar, ekstra=()):
        d, yol = xlsx(satirlar, ekstra)
        self.addCleanup(d.cleanup)
        return et.etkinlikleri_cikar(yol)

    def test_tek_gun_tek_saat_bir_saat(self):
        e, _ = self.cikar([("05.11.2026", "18.00", "Oturum A", "Ali")])
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["baslangic"], "2026-11-05T18:00:00")
        self.assertEqual(e[0]["bitis"], "2026-11-05T19:00:00")
        self.assertIn("Moderatör: Ali", e[0]["aciklama"])

    def test_tek_gun_saat_araligi(self):
        e, _ = self.cikar([("05.11.2026", "20.00 - 22.15", "Oturum", None)])
        self.assertEqual((e[0]["baslangic"], e[0]["bitis"]), ("2026-11-05T20:00:00", "2026-11-05T22:15:00"))

    def test_aralik_saat_yalniz_hafta_ici(self):
        # 09.10.2026 Cuma ... 18.10.2026 Pazar: Cuma + Pzt-Cuma = 6 hafta içi gün
        e, _ = self.cikar([("09.10.2026 - 18.10.2026", "20.00 - 22.00", "Haftalık", None)])
        self.assertEqual([x["baslangic"][:10] for x in e],
                         ["2026-10-09", "2026-10-12", "2026-10-13", "2026-10-14", "2026-10-15", "2026-10-16"])
        for x in e:
            self.assertLess(datetime.fromisoformat(x["baslangic"]).weekday(), 5)
            self.assertTrue(x["baslangic"].endswith("T20:00:00") and x["bitis"].endswith("T22:00:00"))

    def test_saatsiz_aralik_basliyor_bitiyor_tum_gun(self):
        e, _ = self.cikar([("12.10.2026 - 16.10.2026", "", "Proje", None)])
        self.assertEqual([x["baslik"] for x in e], ["Proje başlıyor", "Proje bitiyor"])
        self.assertEqual((e[0]["baslangic"], e[0]["bitis"]), ("2026-10-12", "2026-10-13"))
        self.assertEqual((e[1]["baslangic"], e[1]["bitis"]), ("2026-10-16", "2026-10-17"))

    def test_23_59_tek_saat_bitis_buyuk(self):
        e, _ = self.cikar([("16.10.2026", "23.59", "Teslim", None)])
        bas, bit = (datetime.fromisoformat(e[0][k]) for k in ("baslangic", "bitis"))
        self.assertGreater(bit, bas)
        self.assertEqual(bit, datetime(2026, 10, 16, 23, 59))

    def test_meet_linki_konum_olur(self):
        e, link = self.cikar([("05.11.2026", "18.00", "O", None)], ekstra=[f"Linki: {MEET}"])
        self.assertEqual(link, MEET)
        self.assertEqual(e[0]["konum"], MEET)

    def test_izinsiz_alan_konum_olmaz(self):
        for kotu in ("https://evil.com/meet.google.com/x", "https://evil-zoom.us/j/1",
                     "https://meet.google.com.evil.com/abc"):
            with self.subTest(kotu=kotu):
                e, link = self.cikar([("05.11.2026", "18.00", "O", None)], ekstra=[f"Linki: {kotu}"])
                self.assertIsNone(link)
                self.assertEqual(e[0]["konum"], "")

    def test_oturumsuz_veya_tarihsiz_satir_atlanir(self):
        e, _ = self.cikar([("05.11.2026", "18.00", "", None), ("belli degil", "18.00", "X", None)])
        self.assertEqual(e, [])


class MainTest(unittest.TestCase):
    def calistir(self, argv):
        d, yol = xlsx([("05.11.2099", "18.00", "O", None)])
        self.addCleanup(d.cleanup)
        cikti = io.StringIO()
        with mock.patch("sys.argv", ["x", str(yol)] + argv), redirect_stdout(cikti), \
                mock.patch("takvim_ekle.servis_al") as servis, mock.patch("takvim_ekle.ekle") as ekle, \
                mock.patch.object(et, "json_yaz") as yaz:
            sonuc = et.main()
        return sonuc, cikti.getvalue(), servis, ekle, yaz

    def test_deneme_servis_ekle_ve_yazma_yok(self):
        sonuc, cikti, servis, ekle, yaz = self.calistir(["--deneme"])
        self.assertEqual(sonuc, 0)
        servis.assert_not_called()
        ekle.assert_not_called()
        yaz.assert_not_called()
        self.assertIn("[deneme]", cikti)

    def test_deneme_olmadan_yalniz_sahte_servis(self):
        # Gerçek takvime erişilmez: servis ve ekle sahte
        sonuc, _, servis, ekle, _ = self.calistir([])
        self.assertEqual(sonuc, 0)
        servis.assert_called_once()
        self.assertEqual(ekle.call_count, 1)


if __name__ == "__main__":
    unittest.main()
