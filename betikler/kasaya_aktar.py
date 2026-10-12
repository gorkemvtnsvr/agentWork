"""Ajanların proje içine yazdığı kasa notlarını Obsidian'a taşır (0 token).

Otomatik (headless) oturumların Obsidian kasasına doğrudan erişimi YOKTUR.
Ajanlar notlarını veri/ajan/<bolme>/kasa/<Klasör>/<dosya>.md yoluna yazar. Bu betik
SABİT bir eşlemeyle kopyalar:
  posta bölmesi → yalnızca Asistan/Mailler/
  web bölmesi   → yalnızca Asistan/Araştırma/ ve Asistan/Dersler/
Böylece bir bölme diğerinin klasörüne yazamaz, kasada başka bir yere dosya bırakamaz.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from ortak import VERI, ortam

IZINLI_KLASORLER = {"posta": {"Mailler"}, "web": {"Araştırma", "Dersler"}}
GUVENLI_AD = re.compile(r"^[\wçğıöşüÇĞİÖŞÜ .-]{1,120}\.md$")


def main() -> int:
    kasa = ortam("VAULT_PATH")
    if not kasa:
        print("VAULT_PATH tanımlı değil, atlandı.")
        return 0
    hedef_kok = Path(kasa) / "Asistan"
    aktarilan = reddedilen = 0
    for bolme, klasorler in IZINLI_KLASORLER.items():
        kaynak_kok = VERI / "ajan" / bolme / "kasa"
        if not kaynak_kok.exists():
            continue
        for dosya in kaynak_kok.rglob("*"):
            if dosya.is_symlink() or any(p.is_symlink() for p in dosya.parents if kaynak_kok in p.parents):
                print(f"Reddedildi ({bolme}): sembolik bağlantı {dosya.name}")
                reddedilen += 1
                continue
            if not dosya.is_file():
                continue
            goreli = dosya.relative_to(kaynak_kok).parts
            if len(goreli) != 2 or goreli[0] not in klasorler or not GUVENLI_AD.match(goreli[1]):
                print(f"Reddedildi ({bolme}): {'/'.join(goreli)}")
                reddedilen += 1
                continue
            hedef = hedef_kok / goreli[0] / goreli[1]
            hedef.parent.mkdir(parents=True, exist_ok=True)
            if bolme == "web":  # haftalık sentez kasayı okuyamaz; proje içi arşiv kopyası tutulur
                arsiv = VERI / "ajan" / "web" / "arsiv" / goreli[0]
                arsiv.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dosya, arsiv / goreli[1])
            shutil.move(str(dosya), hedef)
            aktarilan += 1
    print(f"Kasaya aktarılan: {aktarilan}, reddedilen: {reddedilen}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
