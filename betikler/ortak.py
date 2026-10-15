"""Betiklerin ortak yardımcıları: yollar, .env, yaml, Google kimlik doğrulama."""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

import yaml
from dotenv import load_dotenv

KOK = Path(__file__).resolve().parent.parent
AYARLAR = KOK / "ayarlar"
VERI = KOK / "veri"
SIRLAR = KOK / "secrets"

load_dotenv(KOK / ".env")

# Anayasa: yalnızca okuma (posta) ve etkinlik ekleme (takvim). Gönderme/silme yetkisi YOK.
GOOGLE_KAPSAMLARI = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def bugun() -> str:
    return date.today().isoformat()


def ortam(ad: str, varsayilan: str | None = None) -> str | None:
    return os.getenv(ad, varsayilan)


def sir_oku(ad: str) -> str | None:
    """.env'deki değeri döner; değer secrets/ altındaki bir dosyanın yoluysa dosyanın içeriğini döner."""
    deger = ortam(ad)
    if not deger:
        return None
    yol = (KOK / deger).resolve()
    if yol.is_file() and SIRLAR.resolve() in yol.parents:  # yalnızca secrets/ içinden okunur
        return yol.read_text(encoding="utf-8").strip()
    return deger


def yaml_oku(dosya: str) -> dict:
    with open(AYARLAR / dosya, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def json_yaz(tur: str, veri, tarih: str | None = None) -> Path:
    """veri/<tur>/<tarih>.json dosyasına yazar ve yolu döner."""
    klasor = VERI / tur
    klasor.mkdir(parents=True, exist_ok=True)
    yol = klasor / f"{tarih or bugun()}.json"
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    return yol


def json_oku(yol: Path | str):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def olay_yaz(ajan: str, olay: str, ayrinti: str = "", klasor: Path | None = None) -> None:
    """Ajan hareketlerini veri/olaylar/<tarih>.jsonl'e ekler (masaüstü ofis uygulaması canlı izler).

    İçerik taşınmaz: mesaj, mail veya web metni buraya YAZILMAZ; yalnızca kim, ne yaptı, kısa etiket.
    klasor: başka bir atölyenin olay klasörü (ofis/atolyeler.py); verilmezse agentWork'ün kendisi.
    Günlük yazılamazsa asıl iş durmaz.
    """
    from datetime import datetime

    try:
        klasor = klasor or VERI / "olaylar"
        klasor.mkdir(parents=True, exist_ok=True)
        satir = {"zaman": datetime.now().isoformat(timespec="seconds"), "ajan": ajan, "olay": olay,
                 "ayrinti": ayrinti[:80]}
        with open(klasor / f"{bugun()}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(satir, ensure_ascii=False) + "\n")
    except OSError:
        pass


def google_kimlik(hesap: str):
    """Hesap başına token dosyası tutar; ilk seferde tarayıcıdan onay ister."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    guvenli_ad = hesap.replace("@", "_at_").replace(".", "_")
    token_yolu = SIRLAR / f"token_{guvenli_ad}.json"
    kimlik = None
    if token_yolu.exists():
        kimlik = Credentials.from_authorized_user_file(str(token_yolu), GOOGLE_KAPSAMLARI)
    if kimlik and kimlik.valid:
        return kimlik
    if kimlik and kimlik.expired and kimlik.refresh_token:
        kimlik.refresh(Request())
    else:
        istemci = KOK / ortam("GOOGLE_ISTEMCI_DOSYASI", "secrets/google_istemci.json")
        akis = InstalledAppFlow.from_client_secrets_file(str(istemci), GOOGLE_KAPSAMLARI)
        print(f"[{hesap}] için tarayıcıda onay ver (bu hesapla giriş yap).")
        kimlik = akis.run_local_server(port=0, login_hint=hesap)
    SIRLAR.mkdir(exist_ok=True)
    token_yolu.write_text(kimlik.to_json(), encoding="utf-8")
    return kimlik
