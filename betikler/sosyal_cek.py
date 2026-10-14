"""X ve LinkedIn'den yalnız belirlenen hesapları ve aramaları çeker (0 token; Apify, salt okuma).

  python betikler/sosyal_cek.py               → veri/sosyal/<tarih>.json (günlük; sabah rutini çağırır)
  python betikler/sosyal_cek.py --deneme      → Apify'a gitmez, yalnız istek gövdelerini gösterir
  python betikler/sosyal_cek.py --incele HEDEF → tek hesap ya da gönderi (Telegram /incele ve Şef paneli)

Kaynaklar ayarlar/kaynaklar.yaml > sosyal (Görkem 2026-10-14). Görkem'in hesabına bağlanılmaz (çerez yok);
yalnız herkese açık içerik okunur. Paylaşım, beğeni, takip yok (anayasa md. 3).
Her Apify çağrısına harcama tavanı (maxTotalChargeUsd) verilir. Token .env'deki APIFY_TOKEN; hiçbir yere yazılmaz.
Gönderi metni güvenilmeyen veridir: temizlenir, enjeksiyon kalıbı varsa işaretlenir (supheli).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta

import requests

from guvenlik import metin_temizle, supheli_tespit
from ortak import VERI, bugun, json_yaz, ortam, yaml_oku

X_AKTOR = "apidojo~tweet-scraper"                 # tweet başına ~0,0004 $
LINKEDIN_AKTOR = "harvestapi~linkedin-post-search"  # gönderi başına ~0,002 $ (çerezsiz)
ZAMAN_ASIMI = 240     # sn (Apify senkron çalıştırma)
GORULEN = VERI / "sosyal_gorulen.json"
GORULEN_SINIRI = 3000
X_HESAP = re.compile(r"^@?([A-Za-z0-9_]{1,15})$")
X_LINK = re.compile(r"^https?://(?:www\.)?(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})(/status/\d+)?/?(?:\?.*)?$")
LI_LINK = re.compile(r"^https?://(?:[a-z]{2,3}\.)?linkedin\.com/(in|company|posts|feed/update)/[^\s]+$")


def _ilk(o: dict, *anahtarlar, varsayilan=""):
    for a in anahtarlar:
        d = o
        for parca in a.split("."):
            d = d.get(parca) if isinstance(d, dict) else None
        if d not in (None, "", [], {}):
            return d
    return varsayilan


def apify(aktor: str, girdi: dict, tavan: float) -> list[dict]:
    token = (ortam("APIFY_TOKEN") or "").strip()
    if not token:
        raise RuntimeError(".env'de APIFY_TOKEN yok")
    try:
        yanit = requests.post(f"https://api.apify.com/v2/acts/{aktor}/run-sync-get-dataset-items",
                              params={"timeout": ZAMAN_ASIMI - 20, "maxTotalChargeUsd": tavan},
                              headers={"Authorization": f"Bearer {token}"}, json=girdi, timeout=ZAMAN_ASIMI)
    except requests.RequestException as hata:   # metin başlığı/token taşımaz ama yine de sabit
        raise RuntimeError(f"Apify isteği başarısız ({type(hata).__name__})") from None
    if yanit.status_code >= 400:
        raise RuntimeError(f"Apify HTTP {yanit.status_code}")
    try:
        veri = yanit.json()
    except ValueError:
        raise RuntimeError("Apify yanıtı JSON değil") from None
    return [o for o in veri if isinstance(o, dict)] if isinstance(veri, list) else []


# --- normalleştirme ---------------------------------------------------------------------------------
def _sayi(deger) -> int:
    try:
        return int(deger or 0)
    except (TypeError, ValueError):
        return 0


def _oge(platform: str, kaynak: str, yazar: str, metin: str, link: str, tarih: str, etkilesim: int) -> dict:
    metin = metin_temizle(str(metin or ""))[:1200]
    supheli = bool(supheli_tespit("", metin)["enjeksiyon"])
    # Şüpheli gönderinin metni modele hiç gitmez (bayrak yetmez; savunma kodda)
    return {"platform": platform, "kaynak": kaynak, "yazar": metin_temizle(str(yazar or ""))[:80],
            "metin": "[gizlendi: şüpheli içerik]" if supheli else metin, "link": str(link or "")[:300],
            "tarih": str(tarih or "")[:25], "etkilesim": _sayi(etkilesim), "supheli": supheli}


def x_oge(o: dict, kaynak: str) -> dict | None:
    if o.get("isRetweet") or o.get("noResults"):
        return None
    yazar = _ilk(o, "author.userName", "author.screen_name", "user.screen_name")
    return _oge("x", kaynak, f"@{yazar}" if yazar else "", _ilk(o, "fullText", "text"),
                _ilk(o, "url", "twitterUrl"), _ilk(o, "createdAt"),
                _sayi(_ilk(o, "likeCount", varsayilan=0)) + _sayi(_ilk(o, "retweetCount", varsayilan=0)))


def li_oge(o: dict, kaynak: str) -> dict | None:
    metin = _ilk(o, "content", "text", "commentary")
    if not metin:
        return None
    tepki = _ilk(o, "engagement.likes", "engagement.reactions", "numLikes", varsayilan=0)
    yorum = _ilk(o, "engagement.comments", "numComments", varsayilan=0)
    return _oge("linkedin", kaynak, _ilk(o, "author.name", "authorName", "author.title"), metin,
                _ilk(o, "linkedinUrl", "url", "postUrl", "shareUrl"),
                _ilk(o, "postedAt.date", "postedAt", "postedDate"),
                _sayi(tepki) + _sayi(yorum))


# --- günlük çekim ---------------------------------------------------------------------------------
def x_girdileri(ayar: dict, dun: str) -> list[tuple[str, dict]]:
    x = ayar.get("x") or {}
    hesaplar = [h for h in x.get("hesaplar") or [] if X_HESAP.match(str(h))]
    isler = []
    if hesaplar:   # tek sorgu: hepsinin kendi tweet'leri, yanıt ve retweet yok
        sorgu = "(" + " OR ".join(f"from:{h.lstrip('@')}" for h in hesaplar) + \
                f") -filter:replies -filter:nativeretweets since:{dun}"
        isler.append(("x: takip", {"searchTerms": [sorgu], "maxItems": int(x.get("hesaplar_sinir", 40)), "sort": "Latest"}))
    for arama in x.get("aramalar") or []:
        isler.append((f"x: {arama[:40]}", {"searchTerms": [f"{arama} since:{dun}"],
                                           "maxItems": int(x.get("arama_sinir", 5)), "sort": "Top"}))
    return isler


def li_girdileri(ayar: dict) -> list[tuple[str, dict]]:
    li = ayar.get("linkedin") or {}
    sayfalar = [s["url"] for s in li.get("sayfalar") or [] if isinstance(s, dict) and LI_LINK.match(str(s.get("url")))]
    isler = []
    if sayfalar:
        isler.append(("linkedin: takip", {"authorUrls": sayfalar, "maxPosts": int(li.get("sirket_sinir", 2)) * len(sayfalar),
                                          "postedLimit": "24h", "sortBy": "date"}))
    aramalar = [str(a) for a in li.get("aramalar") or []]
    if aramalar:
        isler.append(("linkedin: arama", {"searchQueries": aramalar, "maxPosts": int(li.get("arama_sinir", 4)),
                                          "postedLimit": "24h", "sortBy": "relevance"}))
    return isler


def ilgili(oge: dict, ayar: dict) -> bool:
    """Arama sonuçları için 0 token süzgeç: en az bir ilgi kelimesi, hiç hariç kelime yok. Takip hesapları süzülmez."""
    if "takip" in oge["kaynak"]:
        return True
    metin = oge["metin"].lower()
    ilgi = [str(k).lower() for k in ayar.get("ilgi_kelimeleri") or []]
    haric = [str(k).lower() for k in ayar.get("haric_kelimeler") or []]
    return (not ilgi or any(k in metin for k in ilgi)) and not any(k in metin for k in haric)


def _gorulen() -> list[str]:
    try:
        g = json.loads(GORULEN.read_text(encoding="utf-8"))
        return g if isinstance(g, list) else []
    except (OSError, ValueError):
        return []


def gunluk(deneme: bool = False) -> int:
    kaynaklar = yaml_oku("kaynaklar.yaml")
    ayar, tavan = kaynaklar.get("sosyal") or {}, float(kaynaklar.get("sosyal_tavan_usd", 0.06))
    dun = (date.today() - timedelta(days=1)).isoformat()
    isler = [(X_AKTOR, ad, g, x_oge) for ad, g in x_girdileri(ayar, dun)] + \
            [(LINKEDIN_AKTOR, ad, g, li_oge) for ad, g in li_girdileri(ayar)]
    if deneme:
        for aktor, ad, girdi, _ in isler:
            print(f"{ad} → {aktor}: {json.dumps(girdi, ensure_ascii=False)[:300]}")
        return 0
    gorulen = _gorulen()
    gorulen_kume, ogeler, hatalar, elenen = set(gorulen), [], [], 0
    for aktor, ad, girdi, cevir in isler:
        try:
            ham = apify(aktor, girdi, tavan)
        except RuntimeError as hata:
            hatalar.append(f"{ad}: {hata}")
            continue
        for o in ham:
            oge = cevir(o, ad)
            if not oge or not oge["link"] or oge["link"] in gorulen_kume:
                continue
            gorulen_kume.add(oge["link"])
            gorulen.append(oge["link"])
            if ilgili(oge, ayar):
                ogeler.append(oge)
            else:
                elenen += 1
    GORULEN.write_text(json.dumps(gorulen[-GORULEN_SINIRI:], ensure_ascii=False), encoding="utf-8")
    print(f"{len(ogeler)} yeni gönderi → x {sum(o['platform'] == 'x' for o in ogeler)}, "
          f"linkedin {sum(o['platform'] == 'linkedin' for o in ogeler)} · süzgeçte elenen {elenen}")
    for h in hatalar:
        print("HATA", h, file=sys.stderr)
    print("Yazıldı:", json_yaz("sosyal", {"hatalar": hatalar, "ogeler": ogeler}))
    return 0


# --- tek hedef inceleme (Telegram /incele, Şef paneli) -----------------------------------------------
def incele(hedef: str, sinir: int = 10) -> dict:
    """Bir X/LinkedIn hesabı ya da gönderisi. Yalnız tanınan biçimler kabul edilir (serbest metin Apify'a gitmez)."""
    hedef = str(hedef or "").strip()
    tavan = float(yaml_oku("kaynaklar.yaml").get("sosyal_tavan_usd", 0.06))
    hafta = (date.today() - timedelta(days=7)).isoformat()
    x = X_LINK.match(hedef)
    if x and x.group(2):                                    # tek tweet
        ham, cevir, platform = apify(X_AKTOR, {"startUrls": [hedef], "maxItems": 1}, tavan), x_oge, "x"
    elif x or X_HESAP.match(hedef):                        # hesap: son 7 günün kendi tweet'leri
        ad = (x.group(1) if x else hedef).lstrip("@")
        girdi = {"searchTerms": [f"from:{ad} -filter:replies since:{hafta}"], "maxItems": sinir, "sort": "Latest"}
        ham, cevir, platform = apify(X_AKTOR, girdi, tavan), x_oge, "x"
    elif LI_LINK.match(hedef):
        if re.search(r"/(posts|feed/update)/", hedef):     # tek gönderi (çerezsiz, gönderi başına ~0,002 $)
            ham = apify("supreme_coder~linkedin-post", {"urls": [hedef], "limitPerSource": 1}, tavan)
        else:                                               # kişi ya da şirket sayfası: son hafta
            ham = apify(LINKEDIN_AKTOR, {"authorUrls": [hedef.split("?")[0]], "maxPosts": sinir,
                                         "postedLimit": "week", "sortBy": "date"}, tavan)
        cevir, platform = li_oge, "linkedin"
    else:
        return {"hata": "Tanınmayan hedef. X kullanıcı adı (@ad), x.com bağlantısı ya da linkedin.com bağlantısı gönder."}
    ogeler = [o for o in (cevir(h, "incele") for h in ham) if o]
    return {"platform": platform, "hedef": hedef[:200], "ogeler": ogeler[:sinir]}


def main() -> int:
    ap = argparse.ArgumentParser(description="X ve LinkedIn'den belirlenen hesap ve aramaları çek (Apify)")
    ap.add_argument("--deneme", action="store_true", help="Apify'a gitme; istek gövdelerini göster")
    ap.add_argument("--incele", metavar="HEDEF", help="tek hesap ya da gönderi")
    a = ap.parse_args()
    if a.incele:
        try:
            print(json.dumps(incele(a.incele), ensure_ascii=False, indent=1))
        except RuntimeError as hata:
            print(f"HATA {hata}", file=sys.stderr)
            return 1
        return 0
    return gunluk(a.deneme)


if __name__ == "__main__":
    sys.exit(main())
