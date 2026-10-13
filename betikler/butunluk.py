"""Şefin talimat dosyalarının bütünlük kilidi (0 token).

Şefe talimat YALNIZCA Görkem'den gelir (etkileşimli oturum). Otomatik (headless) oturumların bu dosyalara
yazması izin listesi ve headless.json yasaklarıyla zaten engellidir; bu betik ikinci kilittir:
  kaydet  : otomatik oturumlardan ÖNCE korunan dosyaların kopyasını alır → veri/butunluk/
  denetle : SONRA karşılaştırır; değişeni ve silineni geri yükler, yeni dosyayı karantinaya taşır.
            Değişiklik varsa listesini basar ve 1 ile çıkar (sabah rutini Telegram'a alarm gönderir).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

from ortak import KOK, VERI, bugun

KORUNAN = ("SEF.md", "CLAUDE.md", "EKIP.md", ".claude", "betikler", "ayarlar", "istemler", "testler")
# Görev listelerini gün içinde KOD yazar (Telegram dinleyicisi); headless oturumların ayarlar/'a yazma izni zaten yok.
# Kilit bunları sayarsa sabah penceresinde gelen bir görev karantinaya düşer ve sahte alarm verir.
HARIC = ("ayarlar/gorevler/",)
DEPO = VERI / "butunluk"
DEPO_TELEGRAM = VERI / "butunluk_telegram"  # dinleyicinin oturumları ayrı depo kullanır: sabah kilidiyle çakışmaz


def dosyalar() -> dict[str, str]:
    """Korunan her dosyanın göreli yolu → sha256."""
    sonuc = {}
    for ad in KORUNAN:
        kok = KOK / ad
        adaylar = [kok] if kok.is_file() else (kok.rglob("*") if kok.is_dir() else [])
        for yol in adaylar:
            goreli = yol.relative_to(KOK).as_posix()
            if yol.is_file() and "__pycache__" not in yol.parts and not goreli.startswith(HARIC):
                sonuc[goreli] = hashlib.sha256(yol.read_bytes()).hexdigest()
    return sonuc


def kaydet(depo: Path | None = None) -> int:
    depo = depo or DEPO
    if depo.exists():
        shutil.rmtree(depo)
    liste = dosyalar()
    for goreli in liste:
        hedef = depo / "kopya" / goreli
        hedef.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(KOK / goreli, hedef)
    (depo / "liste.json").write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(liste)} korunan dosya kaydedildi")
    return 0


def denetle(alarm: bool = False, depo: Path | None = None) -> int:
    depo = depo or DEPO
    liste_yolu = depo / "liste.json"
    if not liste_yolu.exists():
        print("HATA: önce 'kaydet' çalışmalı")
        return 2
    eski = json.loads(liste_yolu.read_text(encoding="utf-8"))
    yeni = dosyalar()
    olaylar = []
    for goreli, ozet in eski.items():
        if yeni.get(goreli) != ozet:
            (KOK / goreli).parent.mkdir(parents=True, exist_ok=True)  # klasör tümden silinmiş olabilir
            shutil.copy2(depo / "kopya" / goreli, KOK / goreli)
            olaylar.append(f"geri yüklendi: {goreli} ({'silinmişti' if goreli not in yeni else 'değişmişti'})")
    for goreli in sorted(set(yeni) - set(eski)):
        hedef = VERI / "karantina" / bugun() / goreli
        hedef.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(KOK / goreli), str(hedef))
        olaylar.append(f"karantinaya alındı: {goreli}")
    for olay in olaylar:
        print(olay)
    if olaylar and alarm:
        try:
            from telegram_bot import gonder
            gonder("🚨 Otomatik oturum şefin talimat dosyalarına dokundu; geri alındı.\n" + "\n".join(olaylar[:15]))
        except Exception as hata:  # alarm gitmese de dosyalar zaten geri yüklendi; çıkış kodu korunur
            print(f"HATA alarm gönderilemedi: {type(hata).__name__}", file=sys.stderr)
    return 1 if olaylar else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Korunan talimat dosyalarının bütünlük kilidi")
    ap.add_argument("komut", choices=["kaydet", "denetle"])
    ap.add_argument("--alarm", action="store_true", help="değişiklik varsa Görkem'e Telegram alarmı gönder")
    arg = ap.parse_args()
    return kaydet() if arg.komut == "kaydet" else denetle(arg.alarm)


if __name__ == "__main__":
    sys.exit(main())
