"""Telegram köprüsü (0 token).

  gonder "metin"      → Görkem'e mesaj (yalnızca .env'deki TELEGRAM_CHAT_ID)
  gonder --dosya yol  → dosya içeriğini mesaj olarak gönder
  sor                 → akşam sorusu: "Yarın için ekstra görev?"
  topla               → gelen cevapları ayarlar/gorevler/<yarın>.md dosyasına ekle

Anayasa: başka bir chat_id'ye asla gönderilmez; başka chat'lerden gelen mesajlar yok sayılır.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import requests

from ortak import AYARLAR, VERI, ortam

SINIR = 4000  # Telegram tek mesaj sınırı 4096


def _api(metot: str, **param):
    token = ortam("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("HATA: .env içinde TELEGRAM_BOT_TOKEN yok.")
    yanit = requests.post(f"https://api.telegram.org/bot{token}/{metot}", json=param, timeout=30)
    yanit.raise_for_status()
    return yanit.json()["result"]


def mesaji_bol(metin: str) -> list[str]:
    """Telegram sınırını UTF-16 birimiyle sayar (emoji = 2); mümkünse satır sonundan böler."""
    def boy(s: str) -> int:
        return len(s.encode("utf-16-le")) // 2

    parcalar, mevcut = [], ""
    for satir in metin.splitlines(keepends=True):
        while boy(satir) > SINIR:  # tek satır sınırdan uzunsa karakter karakter kes
            kes = SINIR
            while boy(satir[:kes]) > SINIR:
                kes -= 1
            if mevcut:
                parcalar.append(mevcut)
                mevcut = ""
            parcalar.append(satir[:kes])
            satir = satir[kes:]
        if boy(mevcut + satir) > SINIR:
            parcalar.append(mevcut)
            mevcut = ""
        mevcut += satir
    if mevcut or not parcalar:
        parcalar.append(mevcut)
    return parcalar


def gonder(metin: str) -> None:
    sohbet = ortam("TELEGRAM_CHAT_ID")
    if not sohbet:
        raise SystemExit("HATA: .env içinde TELEGRAM_CHAT_ID yok.")
    # Brifing bölümleri görünmez ayırıcı (U+2063) satırıyla ayrı mesajlara bölünür
    bolumler = [b.strip("\n") for b in re.split(r"(?m)^⁣$", metin)]
    parcalar = [p for b in bolumler if b.strip() for p in mesaji_bol(b)]
    for parca in parcalar or [""]:
        _api("sendMessage", chat_id=sohbet, text=parca, disable_web_page_preview=True)


def topla() -> int:
    """Son okunandan sonraki mesajları al, yalnızca Görkem'in chat'inden gelenleri kaydet."""
    sohbet = str(ortam("TELEGRAM_CHAT_ID"))
    ofset_dosyasi = VERI / "telegram_ofset.txt"
    ofset = int(ofset_dosyasi.read_text()) if ofset_dosyasi.exists() else 0
    guncellemeler = _api("getUpdates", offset=ofset, timeout=0)
    yarin = (date.today() + timedelta(days=1)).isoformat()
    hedef = AYARLAR / "gorevler" / f"{yarin}.md"
    yeni = []
    for g in guncellemeler:
        ofset = g["update_id"] + 1
        mesaj = g.get("message") or {}
        if str(mesaj.get("chat", {}).get("id")) != sohbet:
            continue  # yabancı chat: yok say
        metin = (mesaj.get("text") or "").strip()
        if re.fullmatch(r"ekle(\s+\d+)+", metin.lower()):  # takvim onayı: "ekle 1 3"
            numaralar = re.findall(r"\d+", metin)
            subprocess.run([sys.executable, str(Path(__file__).with_name("takvim_ekle.py")), "--onayla", *numaralar],
                           check=False)
            gonder(f"📅 Onaylanan etkinlikler işlendi: {' '.join(numaralar)}")
            continue
        if not metin or metin.startswith("/") or metin.lower() in ("yok", "hayır", "hayir", "-"):
            continue
        yeni += [s.strip("-• ").strip() for s in metin.splitlines() if s.strip()]
    VERI.mkdir(exist_ok=True)
    ofset_dosyasi.write_text(str(ofset))
    if yeni:
        hedef.parent.mkdir(parents=True, exist_ok=True)
        if not hedef.exists():
            hedef.write_text(f"# {yarin} ek görevler\n\n", encoding="utf-8")
        with open(hedef, "a", encoding="utf-8") as f:
            f.writelines(f"- [ ] {g}\n" for g in yeni)
        gonder(f"✅ {len(yeni)} görev yarının listesine eklendi.")
    print(f"{len(yeni)} yeni görev → {hedef if yeni else '-'}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Telegram köprüsü")
    alt = ap.add_subparsers(dest="komut", required=True)
    g = alt.add_parser("gonder")
    g.add_argument("metin", nargs="?")
    g.add_argument("--dosya")
    alt.add_parser("sor")
    alt.add_parser("topla")
    alt.add_parser("kimlik", help="bota yazan chat'lerin id'sini göster (kurulum için)")
    arg = ap.parse_args()

    if arg.komut == "kimlik":
        for g in _api("getUpdates", timeout=0):
            sohbet = (g.get("message") or {}).get("chat", {})
            print(f"chat_id={sohbet.get('id')}  ad={sohbet.get('first_name')}  kullanici=@{sohbet.get('username')}")
        return 0
    if arg.komut == "gonder":
        metin = Path(arg.dosya).read_text(encoding="utf-8") if arg.dosya else (arg.metin or "")
        gonder(metin)
    elif arg.komut == "sor":
        gonder("🌙 Yarın için ekstra görevin var mı?\nHer satıra bir görev yaz. Yoksa \"yok\" yazman yeterli.")
    elif arg.komut == "topla":
        return topla()
    return 0


if __name__ == "__main__":
    sys.exit(main())
