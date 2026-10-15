"""Web kaynaklı günlük özetleri diğer atölyelere kopyalar (0 token).

Demir Atölye (robotik ekibi) agentWork'ü okuyamaz (kendi .claude/settings.json'u engeller). Aday projeleri
günlük gündemden bulabilmesi için bu betik SABİT bir listeyle yalnızca web bölmesinin çıktılarını kopyalar:
  veri/ajan/web/<tarih>-haber-ozet.md, veri/ajan/web/<tarih>-sosyal-ozet.md,
  veri/ajan/web/kasa/Araştırma/<tarih>*.md
→ <atölye>/girdiler/<tarih>/   (ayarlar/atolyeler.json'da girdi: true olan atölyeler)
Mail, takvim, brifing ve posta bölmesinin hiçbir dosyası kopyalanmaz. kasaya_aktar.py'den ÖNCE çalışır
(o, kasa dosyalarını arşive taşır).

  python betikler/atolyeye_aktar.py [--tarih YYYY-AA-GG]
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from ortak import KOK, VERI, bugun

sys.path.insert(0, str(KOK / "ofis"))
from atolyeler import yukle  # noqa: E402

WEB = VERI / "ajan" / "web"
EN_BUYUK = 300_000   # bayt; daha büyük dosya kopyalanmaz
TARIH_DESENI = re.compile(r"^\d{4}-\d{2}-\d{2}$")
GUVENLI_AD = re.compile(r"^[\wçğıöşüÇĞİÖŞÜ .-]{1,120}\.md$")


def kaynaklar(tarih: str) -> list[Path]:
    adaylar = [WEB / f"{tarih}-haber-ozet.md", WEB / f"{tarih}-sosyal-ozet.md"]
    arastirma = WEB / "kasa" / "Araştırma"
    if arastirma.is_dir():
        adaylar += sorted(arastirma.glob(f"{tarih}*.md"))
    return [y for y in adaylar
            if y.is_file() and not y.is_symlink() and GUVENLI_AD.fullmatch(y.name) and y.stat().st_size <= EN_BUYUK]


def main(arglar: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarih", default=bugun())
    a = ap.parse_args(arglar)
    if not TARIH_DESENI.fullmatch(a.tarih):
        print("Geçersiz tarih.")
        return 1
    dosyalar = kaynaklar(a.tarih)
    hedefler = [t for t in yukle().values() if t.girdi]
    if not dosyalar or not hedefler:
        print(f"Aktarılacak yok (dosya {len(dosyalar)}, atölye {len(hedefler)}).")
        return 0
    for t in hedefler:
        klasor = t.klasor / "girdiler" / a.tarih
        klasor.mkdir(parents=True, exist_ok=True)
        for y in dosyalar:
            shutil.copyfile(y, klasor / y.name)
        print(f"{t.anahtar}: {len(dosyalar)} dosya → girdiler/{a.tarih}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
