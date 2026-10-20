"""Telegram köprüsü (0 token).

  gonder "metin"      → Görkem'e mesaj (yalnızca .env'deki TELEGRAM_CHAT_ID)
  gonder --dosya yol  → dosya içeriğini mesaj olarak gönder
  sor                 → akşam sorusu: "Yarın için ekstra görev?"
  topla               → gelen cevapları ayarlar/gorevler/<tarih>.md dosyasına ekle
                        (telegram_dinleyici.py çalışıyorsa atlanır: mesajları o işler)

Anayasa: başka bir chat_id'ye asla gönderilmez; başka chat'lerden gelen mesajlar yok sayılır.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

from ortak import AYARLAR, VERI, ortam

SINIR = 4000  # Telegram tek mesaj sınırı 4096
NABIZ_SINIRI = 180  # dinleyicinin nabzı bundan eskiyse çalışmıyor sayılır (sn)
AKSAM_PENCERESI = 12 * 3600  # akşam sorusundan sonra görev cevabı kabul süresi (sn)


def _api(metot: str, zaman_asimi: int = 30, **param):
    token = ortam("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("HATA: .env içinde TELEGRAM_BOT_TOKEN yok.")
    try:
        yanit = requests.post(f"https://api.telegram.org/bot{token}/{metot}", json=param, timeout=zaman_asimi)
        yanit.raise_for_status()
    except requests.RequestException as hata:
        # Anayasa md. 6: istisna metinleri istek URL'sini (dolayısıyla token'ı) taşır ve kayıtlara düşer.
        # Aynı tür korunur (yakalayan kod bozulmaz); token maskelenir, URL'li hata zinciri bastırılır.
        raise type(hata)(str(hata).replace(token, "<GIZLI>")) from None
    return yanit.json()["result"]


def _aksam_bayragi() -> Path:
    return VERI / "telegram" / "aksam_sorusu.txt"


def nabiz_dosyasi() -> Path:
    return VERI / "telegram" / "dinleyici.nabiz"


def dinleyici_aktif() -> bool:
    """İki istemci aynı anda getUpdates yaparsa Telegram 409 verir; dinleyici çalışıyorsa topla susar."""
    try:
        return time.time() - float(nabiz_dosyasi().read_text()) < NABIZ_SINIRI
    except (OSError, ValueError):
        return False


def aksam_sorusu_zamani() -> float | None:
    """Son akşam sorusunun zamanı (pencere içindeyse); yoksa None."""
    try:
        zaman = float(_aksam_bayragi().read_text())
    except (OSError, ValueError):
        return None
    return zaman if time.time() - zaman < AKSAM_PENCERESI else None


def aksam_sorusunu_kapat() -> None:
    _aksam_bayragi().unlink(missing_ok=True)


def gorev_tarihi(soru_zamani: float | None = None) -> str:
    """Akşam sorusu "yarın" içindir: sorunun sorulduğu günün ertesi. Soru yoksa öğleden önce bugün, sonra yarın."""
    if soru_zamani is not None:
        return (datetime.fromtimestamp(soru_zamani).date() + timedelta(days=1)).isoformat()
    simdi = datetime.now()
    return (simdi.date() + timedelta(days=0 if simdi.hour < 12 else 1)).isoformat()


def gorev_yaz(gorevler: list[str], tarih: str) -> Path:
    hedef = AYARLAR / "gorevler" / f"{tarih}.md"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    if not hedef.exists():
        hedef.write_text(f"# {tarih} ek görevler\n\n", encoding="utf-8")
    with open(hedef, "a", encoding="utf-8") as f:
        f.writelines(f"- [ ] {g}\n" for g in gorevler)
    return hedef


def gorev_satirlari(metin: str) -> list[str]:
    return [s.strip("-• ").strip() for s in metin.splitlines() if s.strip("-• ").strip()]


def takvim_onayi_mi(metin: str) -> bool:
    return bool(re.fullmatch(r"ekle(\s+\d+)+", metin.strip().lower()))


def takvim_onayla(metin: str) -> list[str]:
    """Yalnızca rakamlar takvim_ekle.py'ye geçer; komut enjeksiyonu yapılamaz."""
    numaralar = re.findall(r"\d+", metin)
    subprocess.run([sys.executable, str(Path(__file__).with_name("takvim_ekle.py")), "--onayla", *numaralar],
                   check=False)
    return numaralar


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
    """Son okunandan sonraki mesajları al, yalnızca Görkem'in chat'inden gelenleri kaydet.

    Dinleyici çalışıyorsa hiçbir şey yapmaz (mesajları o işler). Akşam sorusu sorulduysa yalnızca
    sorudan SONRA yazılan mesajlar görev sayılır; gün içindeki sohbet mesajları göreve dönüşmez.
    """
    if dinleyici_aktif():
        print("dinleyici çalışıyor; topla atlandı")
        return 0
    sohbet = str(ortam("TELEGRAM_CHAT_ID"))
    ofset_dosyasi = VERI / "telegram_ofset.txt"
    ofset = int(ofset_dosyasi.read_text()) if ofset_dosyasi.exists() else 0
    guncellemeler = _api("getUpdates", offset=ofset, timeout=0)
    soru = aksam_sorusu_zamani()
    tarih = gorev_tarihi(soru)
    hedef = AYARLAR / "gorevler" / f"{tarih}.md"
    yeni = []
    for g in guncellemeler:
        ofset = g["update_id"] + 1
        mesaj = g.get("message") or {}
        if str(mesaj.get("chat", {}).get("id")) != sohbet:
            continue  # yabancı chat: yok say
        metin = (mesaj.get("text") or "").strip()
        if takvim_onayi_mi(metin):  # takvim onayı: "ekle 1 3"
            numaralar = takvim_onayla(metin)
            gonder(f"📅 Onaylanan etkinlikler işlendi: {' '.join(numaralar)}")
            continue
        if not metin or metin.startswith("/") or metin.lower() in ("yok", "hayır", "hayir", "-"):
            continue
        if soru is not None and float(mesaj.get("date", 0)) < soru:
            continue  # akşam sorusundan önce yazılmış: görev cevabı değil
        yeni += gorev_satirlari(metin)
    VERI.mkdir(exist_ok=True)
    ofset_dosyasi.write_text(str(ofset))
    if yeni:
        gorev_yaz(yeni, tarih)
        gonder(f"✅ {len(yeni)} görev {tarih} listesine eklendi.")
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
    gr = alt.add_parser("gorev", help="Hive Mind köprüsü: stdin'deki tek görevi listeye ekler")
    gr.add_argument("--gun", choices=("bugun", "yarin"), default="yarin")
    arg = ap.parse_args()

    if arg.komut == "gorev":
        sys.stdin.reconfigure(encoding="utf-8")
        satir = re.sub(r"[\x00-\x1f\x7f​-‏‪-‮⁦-⁩﻿]", " ", sys.stdin.read())
        satir = " ".join(satir.split())[:200]
        if not satir:
            print("boş görev")
            return 1
        tarih = date.today() if arg.gun == "bugun" else date.today() + timedelta(days=1)
        print(gorev_yaz([satir], tarih.isoformat()).name)
        return 0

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
        bayrak = _aksam_bayragi()
        bayrak.parent.mkdir(parents=True, exist_ok=True)
        bayrak.write_text(str(time.time()))
    elif arg.komut == "topla":
        return topla()
    return 0


if __name__ == "__main__":
    sys.exit(main())
