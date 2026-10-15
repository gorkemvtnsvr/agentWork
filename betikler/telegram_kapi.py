"""Telegram güvenlik kapısı (0 token): kimlik + oturum + hız sınırı + kilit. Şef paneli şifresi de burada.

Katmanlar (hepsi kodda; modelin iyi niyetine güvenilmez):
  1. Hesap  : mesaj yalnızca .env'deki TELEGRAM_CHAT_ID'den, özel sohbetten ve aynı kullanıcıdan gelirse işlenir.
  2. Şifre  : Telegram'da YOK (Görkem 2026-10-15). Şifre yalnızca Şef panelinin açılışında sorulur; şifrenin kendisi
              saklanmaz, yalnızca scrypt özeti secrets/telegram_parola.ozet dosyasındadır.
  3. Oturum : ilk mesajla açılır; 30 dakika hareketsizlikte sohbet/şef bağlamı sıfırlanır. /cikis ile elle.
  4. Hız    : saatte HIZ_SINIRI mesaj; aşılırsa 1 saat kilit ve Görkem'e alarm.
  5. Kilit  : /kilitle ile acil kilit (yalnızca bilgisayardan: kilit-ac). Panelde 3 yanlış şifrede 1 saat kilit.
  Asıl koruma arka uçtadır: Telegram oturumları bölme izin listeleriyle çalışır, korumalı dosyalara yazamaz
  (.claude/headless.json + butunluk.py), web gören oturum mail görmez.

Kurulum (Görkem kendi terminalinde çalıştırır; şifre ekrana yazılmaz):
  python betikler/telegram_kapi.py parola
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import hmac
import json
import os
import sys
import time
from pathlib import Path

from ortak import SIRLAR, VERI, ortam

PAROLA_DOSYASI = SIRLAR / "telegram_parola.ozet"
DURUM_DOSYASI = VERI / "telegram" / "oturum.json"
OTURUM_SURESI = 30 * 60      # hareketsizlik sınırı (sn)
SIFRE_BEKLEME = 5 * 60       # şifre istendikten sonra bu süre içinde gelmezse istek düşer
YANLIS_SINIRI = 3
KILIT_SURESI = 60 * 60
HIZ_SINIRI = 40              # Telegram: saatte en fazla bu kadar mesaj işlenir
EN_KISA_PAROLA = 10
SCRYPT = {"n": 2 ** 15, "r": 8, "p": 1}


# --- şifre özeti -------------------------------------------------------------------------------
def _ozet(parola: str, tuz: bytes, n: int, r: int, p: int) -> bytes:
    return hashlib.scrypt(parola.encode("utf-8"), salt=tuz, n=n, r=r, p=p, maxmem=128 * 1024 * 1024, dklen=32)


def ozet_olustur(parola: str) -> str:
    tuz = os.urandom(16)
    return f"scrypt${SCRYPT['n']}${SCRYPT['r']}${SCRYPT['p']}${tuz.hex()}${_ozet(parola, tuz, **SCRYPT).hex()}"


def parola_dogru(parola: str, kayit: str | None = None) -> bool:
    """Sabit zamanlı karşılaştırma. Özet dosyası yoksa ya da bozuksa her zaman yanlış."""
    if kayit is None:
        if not PAROLA_DOSYASI.exists():
            return False
        kayit = PAROLA_DOSYASI.read_text(encoding="utf-8").strip()
    try:
        tur, n, r, p, tuz, beklenen = kayit.split("$")
        if tur != "scrypt":
            return False
        hesap = _ozet(parola, bytes.fromhex(tuz), int(n), int(r), int(p))
        return hmac.compare_digest(hesap, bytes.fromhex(beklenen))
    except (ValueError, MemoryError):
        return False


def parola_kurulu() -> bool:
    return PAROLA_DOSYASI.exists()


# --- kimlik ------------------------------------------------------------------------------------
def yetkili_mi(mesaj: dict) -> bool:
    """Yalnızca Görkem'in özel sohbeti; grup, kanal, iletilmiş ya da bot mesajı kabul edilmez."""
    beklenen = str(ortam("TELEGRAM_CHAT_ID") or "")
    sohbet = mesaj.get("chat") or {}
    gonderen = mesaj.get("from") or {}
    iletilmis = any(k in mesaj for k in ("forward_origin", "forward_from", "forward_from_chat", "forward_date"))
    return bool(beklenen) and str(sohbet.get("id")) == beklenen and sohbet.get("type") == "private" \
        and str(gonderen.get("id")) == beklenen and not gonderen.get("is_bot") and not iletilmis


# --- oturum durumu ------------------------------------------------------------------------------
def durum_oku() -> dict:
    try:
        return json.loads(DURUM_DOSYASI.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def durum_yaz(durum: dict) -> None:
    DURUM_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
    gecici = DURUM_DOSYASI.with_suffix(".tmp")
    gecici.write_text(json.dumps(durum, ensure_ascii=False, indent=1), encoding="utf-8")
    gecici.replace(DURUM_DOSYASI)


def oturum_acik(durum: dict, simdi: float | None = None) -> bool:
    simdi = time.time() if simdi is None else simdi
    return bool(durum.get("oturum")) and simdi - float(durum.get("son_hareket", 0)) < OTURUM_SURESI


def kilitli(durum: dict, simdi: float | None = None) -> bool:
    simdi = time.time() if simdi is None else simdi
    return bool(durum.get("acil_kilit")) or simdi < float(durum.get("kilit_bitis", 0))


def acil_kilitle(durum: dict) -> dict:
    """Telegram /kilitle: hat yalnızca bilgisayardan (kilit-ac) açılır. Hesabın ele geçtiğinden şüphelenirsen."""
    oturumu_kapat(durum)
    durum["acil_kilit"] = True
    return durum


def hiz_asildi(durum: dict, simdi: float | None = None) -> bool:
    """Şifresiz Telegram'ın arka uç koruması: saatte HIZ_SINIRI mesaj. Aşılırsa 1 saat kilit (çağıran alarm verir).
    Hesap ele geçse bile model/Apify harcaması ve veri sızdırma hızı sınırlı kalır."""
    simdi = time.time() if simdi is None else simdi
    son_saat = [t for t in durum.get("mesajlar", []) if simdi - float(t) < 3600]
    son_saat.append(simdi)
    durum["mesajlar"] = son_saat[-HIZ_SINIRI - 1:]
    if len(son_saat) > HIZ_SINIRI:
        durum.update(kilit_bitis=simdi + KILIT_SURESI, mesajlar=[])
        oturumu_kapat(durum)
        return True
    return False


def oturumu_tazele(durum: dict, simdi: float | None = None) -> bool:
    """Şifre yok: ilk mesaj oturumu açar. 30 dk hareketsizlikte sohbet/şef bağlamı sıfırlanır. Yeni açıldıysa True."""
    simdi = time.time() if simdi is None else simdi
    if oturum_acik(durum, simdi):
        return False
    oturumu_kapat(durum)
    durum.update(oturum=True, son_hareket=simdi)
    return True


def sifre_bekleniyor(durum: dict, simdi: float | None = None) -> bool:
    simdi = time.time() if simdi is None else simdi
    return simdi - float(durum.get("sifre_istendi", 0)) < SIFRE_BEKLEME


def oturumu_kapat(durum: dict) -> dict:
    """Oturum, sohbet ve şef bağlamı birlikte kapanır; yanlış sayacı ve kilit korunur."""
    for anahtar in ("oturum", "son_hareket", "sohbet_kimligi", "sef_kimligi", "mod", "sifre_istendi", "bekleyen"):
        durum.pop(anahtar, None)
    return durum


def sifre_dene(durum: dict, parola: str, simdi: float | None = None, kayit: str | None = None) -> str:
    """Sonuç: 'acildi' | 'yanlis' | 'kilitlendi'. Durumu yerinde günceller."""
    simdi = time.time() if simdi is None else simdi
    durum.pop("sifre_istendi", None)
    if parola_dogru(parola, kayit):
        durum.update(oturum=True, son_hareket=simdi, yanlis=0)
        durum.pop("kilit_bitis", None)
        return "acildi"
    durum["yanlis"] = int(durum.get("yanlis", 0)) + 1
    durum.pop("bekleyen", None)  # şifresi bilinmeyen birinin mesajı asla işlenmez
    if durum["yanlis"] >= YANLIS_SINIRI:
        durum.update(kilit_bitis=simdi + KILIT_SURESI, yanlis=0)
        return "kilitlendi"
    return "yanlis"


# --- kurulum -----------------------------------------------------------------------------------
def parola_belirle() -> int:
    if not sys.stdin.isatty():
        print("HATA: şifre yalnızca etkileşimli terminalde belirlenir (ekrana yazılmaz).")
        return 2
    parola = getpass.getpass("Yeni Telegram şifresi: ")
    if len(parola) < EN_KISA_PAROLA:
        print(f"HATA: şifre en az {EN_KISA_PAROLA} karakter olmalı.")
        return 2
    if getpass.getpass("Tekrar: ") != parola:
        print("HATA: şifreler aynı değil.")
        return 2
    SIRLAR.mkdir(exist_ok=True)
    PAROLA_DOSYASI.write_text(ozet_olustur(parola), encoding="utf-8")
    durum = oturumu_kapat(durum_oku())  # şifre değişince açık oturum düşer
    durum_yaz(durum)
    print(f"Şifre özeti kaydedildi: {PAROLA_DOSYASI.relative_to(SIRLAR.parent).as_posix()} (şifre saklanmadı)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Telegram güvenlik kapısı")
    ap.add_argument("komut", choices=["parola", "durum", "kilit-ac"])
    arg = ap.parse_args()
    if arg.komut == "parola":
        return parola_belirle()
    durum = durum_oku()
    if arg.komut == "kilit-ac":  # yalnızca bilgisayar başında: Telegram'dan kilit açılamaz
        durum.pop("kilit_bitis", None)
        durum.pop("acil_kilit", None)
        durum["yanlis"] = 0
        durum_yaz(durum)
        print("Kilit kaldırıldı.")
        return 0
    print(f"şifre kurulu: {parola_kurulu()} · oturum açık: {oturum_acik(durum)} · kilitli: {kilitli(durum)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
