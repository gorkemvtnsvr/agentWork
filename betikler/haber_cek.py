"""Haber kaynaklarını çeker, daha önce görülenleri eler (0 token).

Girdi : ayarlar/kaynaklar.yaml
Durum : veri/gorulen.db (sqlite; link özeti → ilk görülme tarihi)
Çıktı : veri/haber/<tarih>.json  [{kaynak, kategori, baslik, link, tarih, ozet, supheli}]
Web içeriği de güvenilmeyen veridir: temizlenir ve enjeksiyon kalıbı varsa işaretlenir.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sqlite3
import sys
from collections import Counter
from urllib.parse import urljoin, urlparse

import feedparser
import requests

from guvenlik import html_temizle, metin_temizle, supheli_tespit
from ortak import VERI, bugun, json_yaz, ortam, yaml_oku

BASLIK = {"User-Agent": "Mozilla/5.0 (agentWork kisisel haber okuyucu)"}
ZAMAN_ASIMI = 20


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


def kaggle_cek(k: dict) -> list[dict]:
    """Kaggle API (salt okuma: yalnızca liste). k["alan"]: "yarisma" ya da "veri".
    Kimlik .env'deki KAGGLE_USERNAME / KAGGLE_KEY; hiçbir çıktıya ya da hata mesajına yazılmaz."""
    kullanici, anahtar = ortam("KAGGLE_USERNAME"), ortam("KAGGLE_KEY")
    if not kullanici or not anahtar:
        raise RuntimeError(".env'de KAGGLE_USERNAME / KAGGLE_KEY yok")
    yanit = requests.get(k["url"], headers=BASLIK, timeout=ZAMAN_ASIMI, auth=(kullanici, anahtar))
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
    for k in ayar.get("kaynaklar", []):
        if arg.kaynak and arg.kaynak.lower() not in k["ad"].lower():
            continue
        try:
            ogeler = CEKICILER[k["tur"]](k)
        except Exception as hata:
            hatalar.append(f"{k['ad']}: {type(hata).__name__}: {str(hata)[:120]}")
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
