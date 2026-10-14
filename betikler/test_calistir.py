"""Testleri çalıştırır, yalnızca ÖZETİ ve hataları basar (tasarruf planı Ö-2, 0 token).

Kullanım:
  python betikler/test_calistir.py                   # tüm paket
  python betikler/test_calistir.py guvenlik mail_cek # yalnızca testler/test_guvenlik.py, test_mail_cek.py
Çıktı: tek satır özet + her hata için en fazla 15 satır. Geçen testler listelenmez.
"""
from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HATA_SATIR_SINIRI = 15


def main() -> int:
    sys.path.insert(0, str(KOK / "testler"))
    sys.path.insert(0, str(KOK / "betikler"))
    yukleyici = unittest.TestLoader()
    if len(sys.argv) > 1:
        paket = unittest.TestSuite(yukleyici.loadTestsFromName(f"test_{m}") for m in sys.argv[1:])
    else:
        paket = yukleyici.discover(str(KOK / "testler"))
    sonuc = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(paket)

    kalan = len(sonuc.failures) + len(sonuc.errors)
    print(f"TEST: {sonuc.testsRun} çalıştı, {sonuc.testsRun - kalan - len(sonuc.skipped)} geçti, "
          f"{kalan} kaldı, {len(sonuc.skipped)} atlandı")
    for tur, liste in (("BAŞARISIZ", sonuc.failures), ("HATA", sonuc.errors)):
        for test, iz in liste:
            satirlar = iz.strip().splitlines()
            print(f"\n[{tur}] {test.id()}")
            print("\n".join(satirlar[-HATA_SATIR_SINIRI:]))
    return 1 if kalan else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # cp1254 konsolda emoji çökertmesin
    sys.exit(main())
