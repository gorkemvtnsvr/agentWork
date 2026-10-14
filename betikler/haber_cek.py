"""Haber kaynaklarını çeker, daha önce görülenleri eler (0 token).

Girdi : ayarlar/kaynaklar.yaml
Durum : veri/gorulen.db (sqlite; link özeti → ilk görülme tarihi)
Çıktı : veri/haber/<tarih>.json  [{kaynak, kategori, baslik, link, tarih, ozet, supheli}]
Web içeriği de güvenilmeyen veridir: temizlenir ve enjeksiyon kalıbı varsa işaretlenir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse

import feedparser
import requests

from guvenlik import html_temizle, metin_temizle, supheli_tespit
from ortak import VERI, bugun, json_yaz, ortam, yaml_oku

BASLIK = {"User-Agent": "Mozilla/5.0 (agentWork kisisel haber okuyucu)"}
ZAMAN_ASIMI = 20
PARALEL = 12   # aynı anda çekilen kaynak


def db_ac() -> sqlite3.Connection:
    VERI.mkdir(exist_ok=True)
    db = sqlite3.connect(VERI / "gorulen.db")
    db.execute("CREATE TABLE IF NOT EXISTS gorulen (ozet TEXT PRIMARY KEY, tarih TEXT)")
    return db


def ozetle(link: str) -> str:
    return hashlib.sha1(link.strip().rstrip("/").encode()).hexdigest()


def kisa(metin: str, sinir: int = 300) -> str:
    return metin_temizle(html_temizle(metin or ""))[:sinir]


def rss_cek(k: dict) -> list[dict]:
    yanit = requests.get(k["url"], headers=BASLIK, timeout=ZAMAN_ASIMI)
    yanit.raise_for_status()
    akis = feedparser.parse(yanit.content)
    return [{"baslik": kisa(g.get("title", ""), 200), "link": g.get("link", ""),
             "tarih": g.get("published", g.get("updated", "")), "ozet": kisa(g.get("summary", ""))}
            for g in akis.entries]


def sayfa_cek(k: dict) -> list[dict]:
    """RSS'i olmayan sayfalar: desene uyan linkleri yeni yazı sayar."""
    yanit = requests.get(k["url"], headers=BASLIK, timeout=ZAMAN_ASIMI)
    yanit.raise_for_status()
    ogeler, gorulen = [], set()
    for href, ic in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', yanit.text, re.S):
        if not re.search(k["desen"], href):
            continue
        link = urljoin(k["url"], href.split("#")[0])
        if urlparse(link).hostname != urlparse(k["url"]).hostname or link in gorulen:
            continue
        gorulen.add(link)
        ogeler.append({"baslik": kisa(ic, 200) or link.rsplit("/", 1)[-1].replace("-", " "),
                       "link": link, "tarih": "", "ozet": ""})
    return ogeler


def hf_cek(k: dict) -> list[dict]:
    yanit = requests.get(k["url"], headers=BASLIK, timeout=ZAMAN_ASIMI)
    yanit.raise_for_status()
    return [{"baslik": kisa(p.get("title") or p.get("paper", {}).get("title", ""), 200),
             "link": f"https://huggingface.co/papers/{p.get('paper', {}).get('id', '')}",
             "tarih": p.get("publishedAt", ""), "ozet": kisa(p.get("paper", {}).get("summary", ""))}
            for p in yanit.json()]


HF_KIMLIK = re.compile(r"^\w[\w.-]*/\w[\w.-]*$")   # her parça harf/rakamla başlar: "../x" geçmez


def hf_trend_cek(k: dict) -> list[dict]:
    """Hugging Face trend modelleri (API, JSON). Kimliği "sahip/ad" biçiminde olmayan kayıt atlanır."""
    yanit = requests.get(k["url"], headers=BASLIK, timeout=ZAMAN_ASIMI)
    yanit.raise_for_status()
    ogeler = []
    for m in yanit.json():
        kimlik = str(m.get("id") or "")
        if not HF_KIMLIK.match(kimlik):
            continue
        tur = m.get("pipeline_tag") or "model"
        ogeler.append({"baslik": kisa(f"{kimlik} ({tur}, {m.get('likes', 0)} beğeni)", 200),
                       "link": f"https://huggingface.co/{kimlik}", "tarih": m.get("createdAt", ""),
                       "ozet": kisa(", ".join(str(e) for e in (m.get("tags") or [])[:8]))})
    return ogeler


KAGGLE_REF = re.compile(r"^\w[\w.-]*(/\w[\w.-]*)?$")


KAGGLE_DOSYASI = Path.home() / ".kaggle" / "kaggle.json"   # Kaggle'ın indirdiği standart kimlik dosyası


def kaggle_kimligi() -> tuple[str, str]:
    """Önce .env (KAGGLE_USERNAME / KAGGLE_KEY), yoksa ~/.kaggle/kaggle.json. Değerler hiçbir yere yazılmaz."""
    kullanici, anahtar = ortam("KAGGLE_USERNAME"), ortam("KAGGLE_KEY")
    if (not kullanici or not anahtar) and KAGGLE_DOSYASI.exists():
        try:
            d = json.loads(KAGGLE_DOSYASI.read_text(encoding="utf-8"))
            kullanici, anahtar = str(d.get("username") or ""), str(d.get("key") or "")
        except (OSError, ValueError, AttributeError):
            kullanici = anahtar = ""
    return kullanici or "", anahtar or ""


def kaggle_cek(k: dict) -> list[dict]:
    """Kaggle API (salt okuma: yalnızca liste). k["alan"]: "yarisma" ya da "veri".
    Kimlik: yeni tek token (.env KAGGLE_API_TOKEN, Bearer) ya da eski çift (kaggle_kimligi(), basic auth).
    Hiçbir değer çıktıya ya da hata mesajına yazılmaz."""
    token = (ortam("KAGGLE_API_TOKEN") or "").strip()
    if token:
        istek = {"headers": {**BASLIK, "Authorization": f"Bearer {token}"}}
    else:
        kullanici, anahtar = kaggle_kimligi()
        if not kullanici or not anahtar:
            raise RuntimeError("Kaggle kimliği yok (.env KAGGLE_API_TOKEN ya da ~/.kaggle/kaggle.json)")
        istek = {"headers": BASLIK, "auth": (kullanici, anahtar)}
    try:
        yanit = requests.get(k["url"], timeout=ZAMAN_ASIMI, **istek)
    except requests.RequestException as hata:
        # İstisna metni başlığı (token'ı) taşıyabilir: sabit metin, zincir bastırılır (anayasa md. 6)
        raise RuntimeError(f"Kaggle isteği başarısız ({type(hata).__name__})") from None
    if yanit.status_code != 200:
        raise RuntimeError(f"Kaggle HTTP {yanit.status_code}")
    alan = "competitions" if k.get("alan") == "yarisma" else "datasets"
    ogeler = []
    for o in yanit.json():
        ref = str(o.get("ref") or "").rstrip("/").rsplit(f"/{alan}/", 1)[-1]
        if not KAGGLE_REF.match(ref):
            continue
        ek = o.get("deadline") or o.get("lastUpdated") or ""
        ogeler.append({"baslik": kisa(o.get("title", ""), 200), "link": f"https://www.kaggle.com/{alan}/{ref}",
                       "tarih": str(ek), "ozet": kisa(o.get("description") or o.get("subtitle") or "")})
    return ogeler


CEKICILER = {"rss": rss_cek, "sayfa": sayfa_cek, "hf_api": hf_cek, "hf_trend": hf_trend_cek, "kaggle": kaggle_cek}


def main() -> int:
    ap = argparse.ArgumentParser(description="Haber kaynaklarını çek")
    ap.add_argument("--deneme", action="store_true", help="görülenlere ekleme, dosya yazma")
    ap.add_argument("--kaynak", help="yalnızca adı bu metni içeren kaynaklar")
    arg = ap.parse_args()

    ayar = yaml_oku("kaynaklar.yaml")
    varsayilan = int(ayar.get("varsayilan_sinir", 10))
    db = db_ac()
    yeni, hatalar = [], []
    kaynaklar = [k for k in ayar.get("kaynaklar", []) if not arg.kaynak or arg.kaynak.lower() in k["ad"].lower()]

    def cek(k: dict):
        try:
            return CEKICILER[k["tur"]](k), None
        except Exception as hata:
            return [], f"{k['ad']}: {type(hata).__name__}: {str(hata)[:120]}"

    # Kaynaklar paralel çekilir (ağ beklemesi üst üste biner: ~90 sn → ~45 sn). sqlite ve görülen kaydı
    # ana iş parçacığında, kaynak sırasıyla işlenir; sonuç sırayla çekmeyle aynıdır.
    with ThreadPoolExecutor(max_workers=PARALEL) as havuz:
        sonuclar = list(havuz.map(cek, kaynaklar))
    for k, (ogeler, hata) in zip(kaynaklar, sonuclar):
        if hata:
            hatalar.append(hata)
            continue
        sayac = 0
        for o in ogeler:
            if not o["link"] or sayac >= int(k.get("sinir", varsayilan)):
                continue
            anahtar = ozetle(o["link"])
            if db.execute("SELECT 1 FROM gorulen WHERE ozet=?", (anahtar,)).fetchone():
                continue
            if not arg.deneme:
                db.execute("INSERT INTO gorulen VALUES (?, ?)", (anahtar, bugun()))
            o.update(kaynak=k["ad"], kategori=k["kategori"],
                     supheli=bool(supheli_tespit(o["baslik"], o["ozet"])["enjeksiyon"]))
            yeni.append(o)
            sayac += 1
    db.commit()

    print(f"{len(yeni)} yeni öğe → {dict(Counter(o['kategori'] for o in yeni))}")
    for h in hatalar:
        print("HATA", h, file=sys.stderr)
    if not arg.deneme:
        print("Yazıldı:", json_yaz("haber", {"hatalar": hatalar, "ogeler": yeni}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
