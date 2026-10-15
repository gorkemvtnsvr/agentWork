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

X_AKTOR = "kaitoeasyapi~twitter-x-data-tweet-scraper-pay-per-result-cheapest"   # 1000 tweet ~0,18 $
# (apidojo~tweet-scraper ücretsiz Apify planında API çağrısına yalnız noResults döndürüyor: 2026-10-14)
X_TAKIP_AKTOR = "kaitoeasyapi~premium-x-follower-scraper-following-data"        # 1000 hesap ~0,1 $
CEVRE_ONBELLEK = VERI / "sosyal" / "cevre.json"   # çevre hesaplarının takip listesi; haftada bir tazelenir
CEVRE_GUN, CEVRE_GRUP = 7, 20                     # önbellek ömrü; bir X sorgusundaki en fazla from: sayısı
LINKEDIN_AKTOR = "harvestapi~linkedin-post-search"  # gönderi başına ~0,002 $ (çerezsiz)
ZAMAN_ASIMI = 240     # sn (Apify senkron çalıştırma)
GORULEN = VERI / "sosyal_gorulen.json"
GORULEN_SINIRI = 3000
METIN_SINIRI = 1200        # günlük çekimde gönderi başına (sabah raporu token'ı)
TAM_METIN_SINIRI = 8000    # tek gönderi incelemesinde: Görkem gönderinin tamamını konuşmak istiyor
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


def _oge(platform: str, kaynak: str, yazar: str, metin: str, link: str, tarih: str, etkilesim: int,
         sinir: int = METIN_SINIRI) -> dict:
    metin = metin_temizle(str(metin or ""))[:sinir]
    supheli = bool(supheli_tespit("", metin)["enjeksiyon"])
    # Şüpheli gönderinin metni modele hiç gitmez (bayrak yetmez; savunma kodda)
    return {"platform": platform, "kaynak": kaynak, "yazar": metin_temizle(str(yazar or ""))[:80],
            "metin": "[gizlendi: şüpheli içerik]" if supheli else metin, "link": str(link or "")[:300],
            "tarih": str(tarih or "")[:25], "etkilesim": _sayi(etkilesim), "supheli": supheli}


def x_oge(o: dict, kaynak: str, sinir: int = METIN_SINIRI) -> dict | None:
    if o.get("isRetweet") or o.get("retweeted_tweet") or o.get("noResults") or o.get("type") not in (None, "tweet"):
        return None
    yazar = _ilk(o, "author.userName", "author.screen_name", "user.screen_name")
    return _oge("x", kaynak, f"@{yazar}" if yazar else "", _ilk(o, "fullText", "text"),
                _ilk(o, "url", "twitterUrl"), _ilk(o, "createdAt"),
                _sayi(_ilk(o, "likeCount", varsayilan=0)) + _sayi(_ilk(o, "retweetCount", varsayilan=0)), sinir)


def li_oge(o: dict, kaynak: str, sinir: int = METIN_SINIRI) -> dict | None:
    metin = _ilk(o, "content", "text", "commentary")
    if not metin:
        return None
    tepki = _ilk(o, "engagement.likes", "engagement.reactions", "numLikes", varsayilan=0)
    yorum = _ilk(o, "engagement.comments", "numComments", varsayilan=0)
    return _oge("linkedin", kaynak, _ilk(o, "author.name", "authorName", "author.title"), metin,
                _ilk(o, "linkedinUrl", "url", "postUrl", "shareUrl"),
                _ilk(o, "postedAt.date", "postedAt", "postedDate"),
                _sayi(tepki) + _sayi(yorum), sinir)


# --- günlük çekim ---------------------------------------------------------------------------------
def cevre_hesaplari(x: dict, tavan: float) -> list[str]:
    """kaynaklar.yaml > x.cevre: o hesaplar ve takip ettikleri (Görkem 2026-10-14). Takip listesi haftada bir
    çekilir (veri/sosyal/cevre.json); takipteki hesaplar ve cevre_haric çıkarılır. Tweet'leri ilgi süzgecinden geçer."""
    kaynak = [str(h).lstrip("@") for h in x.get("cevre") or [] if X_HESAP.match(str(h))]
    if not kaynak:
        return []
    try:
        d = json.loads(CEVRE_ONBELLEK.read_text(encoding="utf-8"))
        taze = d["kaynak"] == kaynak and date.today() - date.fromisoformat(d["tarih"]) < timedelta(days=CEVRE_GUN)
        liste = [h for h in d["hesaplar"] if X_HESAP.match(str(h))] if taze else None
    except (OSError, ValueError, KeyError, TypeError):
        liste = None
    if liste is None:
        ham = apify(X_TAKIP_AKTOR, {"user_names": kaynak, "getFollowers": False, "getFollowing": True,
                                    "maxFollowings": int(x.get("cevre_sinir", 200))}, tavan)
        liste = list(dict.fromkeys(str(o.get("screen_name")) for o in ham
                                   if X_HESAP.match(str(o.get("screen_name") or ""))))
        CEVRE_ONBELLEK.parent.mkdir(parents=True, exist_ok=True)
        CEVRE_ONBELLEK.write_text(json.dumps({"tarih": date.today().isoformat(), "kaynak": kaynak, "hesaplar": liste},
                                             ensure_ascii=False), encoding="utf-8")
    haric = {str(h).lstrip("@").lower() for h in (x.get("cevre_haric") or []) + (x.get("hesaplar") or [])}
    return [h for h in dict.fromkeys(kaynak + liste) if h.lower() not in haric]


def _from_sorgusu(hesaplar: list[str], dun: str) -> str:
    return "(" + " OR ".join(f"from:{h.lstrip('@')}" for h in hesaplar) + \
           f") -filter:replies -filter:nativeretweets since:{dun}"


def x_girdileri(ayar: dict, dun: str, cevre: list[str] | None = None) -> list[tuple[str, dict]]:
    x = ayar.get("x") or {}
    hesaplar = [h for h in x.get("hesaplar") or [] if X_HESAP.match(str(h))]
    isler = []
    if hesaplar:   # tek sorgu: hepsinin kendi tweet'leri, yanıt ve retweet yok
        isler.append(("x: takip", {"searchTerms": [_from_sorgusu(hesaplar, dun)],
                                   "maxItems": int(x.get("hesaplar_sinir", 40)), "queryType": "Latest"}))
    cevre = cevre or []
    for i in range(0, len(cevre), CEVRE_GRUP):   # adında "takip" yok: ilgi süzgecinden geçer
        isler.append((f"x: çevre {i // CEVRE_GRUP + 1}",
                      {"searchTerms": [_from_sorgusu(cevre[i:i + CEVRE_GRUP], dun)],
                       "maxItems": int(x.get("cevre_grup_sinir", 20)), "queryType": "Top"}))
    for arama in x.get("aramalar") or []:
        isler.append((f"x: {arama[:40]}", {"searchTerms": [f"{arama} since:{dun}"],
                                           "maxItems": int(x.get("arama_sinir", 5)), "queryType": "Top"}))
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


def gunluk(deneme: bool = False, tumu: bool = False) -> int:
    """Günün dosyası üzerine yazılmaz: yeni gönderiler mevcutlara eklenir (gün içi ikinci tur ilkini silmesin).
    tumu=True: görülen listesi yok sayılır (kaybolan bir günü yeniden çekmek için; bağlantıya göre tekilleştirir)."""
    kaynaklar = yaml_oku("kaynaklar.yaml")
    ayar, tavan = kaynaklar.get("sosyal") or {}, float(kaynaklar.get("sosyal_tavan_usd", 0.06))
    dun = (date.today() - timedelta(days=1)).isoformat()
    hatalar, cevre = [], []
    if not deneme:
        try:
            cevre = cevre_hesaplari(ayar.get("x") or {}, tavan)
        except RuntimeError as hata:
            hatalar.append(f"x: çevre listesi: {hata}")
    isler = [(X_AKTOR, ad, g, x_oge) for ad, g in x_girdileri(ayar, dun, cevre)] + \
            [(LINKEDIN_AKTOR, ad, g, li_oge) for ad, g in li_girdileri(ayar)]
    if deneme:
        for aktor, ad, girdi, _ in isler:
            print(f"{ad} → {aktor}: {json.dumps(girdi, ensure_ascii=False)[:300]}")
        return 0
    gorulen = _gorulen()
    gorulen_eski = set(gorulen)
    gunluk_dosya = VERI / "sosyal" / f"{bugun()}.json"
    try:
        onceki = json.loads(gunluk_dosya.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        onceki = {}
    eski = [o for o in (onceki.get("ogeler") or []) if isinstance(o, dict) and o.get("link")]
    gorulen_kume = {o["link"] for o in eski} if tumu else set(gorulen) | {o["link"] for o in eski}
    ogeler, elenen, atlanan = [], 0, 0
    for aktor, ad, girdi, cevir in isler:
        try:
            ham = apify(aktor, girdi, tavan)
        except RuntimeError as hata:
            hatalar.append(f"{ad}: {hata}")
            continue
        for o in ham:
            oge = cevir(o, ad)
            if not oge or not oge["link"]:   # retweet, boş sonuç ya da tanınmayan tip: sessizce kaybolmasın
                atlanan += 1
                continue
            if oge["link"] in gorulen_kume:
                continue
            gorulen_kume.add(oge["link"])
            if oge["link"] not in gorulen_eski:   # --tumu: zaten görülen bağlantı ikinci kez yazılmasın
                gorulen.append(oge["link"])
            if ilgili(oge, ayar):
                ogeler.append(oge)
            else:
                elenen += 1
    # Önce gün dosyası, sonra "görülen" listesi: yazma ya da ekran hatası gönderiyi kaybettirmesin
    # "yeni": bu turda eklenen; rutin sosyal-izci'yi yalnız yeni gönderi varsa çağırır (gün içi ikinci tur)
    yol = json_yaz("sosyal", {"hatalar": hatalar, "yeni": len(ogeler), "ogeler": eski + ogeler})
    GORULEN.write_text(json.dumps(gorulen[-GORULEN_SINIRI:], ensure_ascii=False), encoding="utf-8")
    print(f"{len(ogeler)} yeni gönderi → x {sum(o['platform'] == 'x' for o in ogeler)}, "
          f"linkedin {sum(o['platform'] == 'linkedin' for o in ogeler)} · süzgeçte elenen {elenen} · atlanan {atlanan} · "
          f"günde toplam {len(eski) + len(ogeler)}")
    for h in hatalar:
        print("HATA", h, file=sys.stderr)
    print("Yazıldı:", yol)
    return 0


# --- tek hedef inceleme (Telegram /incele, Şef paneli) -----------------------------------------------
def incele(hedef: str, sinir: int = 10) -> dict:
    """Bir X/LinkedIn hesabı ya da gönderisi. Yalnız tanınan biçimler kabul edilir (serbest metin Apify'a gitmez)."""
    hedef = str(hedef or "").strip()
    tavan = float(yaml_oku("kaynaklar.yaml").get("sosyal_tavan_usd", 0.06))
    hafta = (date.today() - timedelta(days=7)).isoformat()
    x = X_LINK.match(hedef)
    if x and x.group(2):                                    # tek tweet
        ham = apify(X_AKTOR, {"tweetIDs": [x.group(2).rsplit("/", 1)[-1]], "maxItems": 1}, tavan)
        cevir, platform = x_oge, "x"
    elif x or X_HESAP.match(hedef):                        # hesap: son 7 günün kendi tweet'leri
        ad = (x.group(1) if x else hedef).lstrip("@")
        girdi = {"searchTerms": [f"from:{ad} -filter:replies since:{hafta}"], "maxItems": sinir, "queryType": "Latest"}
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
    tek = bool(x and x.group(2)) or bool(re.search(r"/(posts|feed/update)/", hedef))
    ogeler = [o for o in (cevir(h, "incele", TAM_METIN_SINIRI if tek else METIN_SINIRI) for h in ham) if o]
    return {"platform": platform, "hedef": hedef[:200], "ogeler": ogeler[:sinir]}


def main() -> int:
    ap = argparse.ArgumentParser(description="X ve LinkedIn'den belirlenen hesap ve aramaları çek (Apify)")
    ap.add_argument("--deneme", action="store_true", help="Apify'a gitme; istek gövdelerini göster")
    ap.add_argument("--incele", metavar="HEDEF", help="tek hesap ya da gönderi")
    ap.add_argument("--tumu", action="store_true", help="görülen listesini yok say (kaybolan günü yeniden çek)")
    a = ap.parse_args()
    if a.incele:
        try:
            print(json.dumps(incele(a.incele), ensure_ascii=False, indent=1))
        except RuntimeError as hata:
            print(f"HATA {hata}", file=sys.stderr)
            return 1
        return 0
    return gunluk(a.deneme, a.tumu)


if __name__ == "__main__":
    sys.exit(main())
