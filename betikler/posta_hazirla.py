"""Posta ajanlarına YALNIZCA ihtiyaç duydukları veriyi hazırlar (0 token).

Ajanlar büyük veri/posta/<tarih>.json dosyasını hiç okumaz; kodun süzdüğü küçük girdileri okur.
  eleme  : belirsiz mailler → veri/posta/<t>-eleme-girdi.json  (kısa özet, 600 karakter)
  analiz : persona + önemli + elemede önemli/etkinlik çıkan belirsizler
           → veri/posta/<t>-analiz-girdi.json  (tam gövde + o maillere ait aday etkinlikler)
Çıktı olarak girdideki mail sayısını basar; sabah rutini 0 ise ajanı hiç çağırmaz.
"""
from __future__ import annotations

import argparse
import sys

from ortak import VERI, bugun, json_oku, json_yaz

ELEME_OZET_SINIRI = 600
GECERLI_ETIKETLER = {"onemli", "etkinlik", "onemsiz"}


def posta_oku(t: str) -> list[dict]:
    yol = VERI / "posta" / f"{t}.json"
    return json_oku(yol)["mailler"] if yol.exists() else []


def eleme_girdisi(t: str) -> int:
    girdi = [{"id": m["id"], "kimden": m["kimden"], "konu": m["konu"], "ozet": m["govde"][:ELEME_OZET_SINIRI]}
             for m in posta_oku(t) if m["kova"] == "belirsiz"]
    json_yaz("posta", girdi, f"{t}-eleme-girdi")
    return len(girdi)


def eleme_sonucu(t: str, bilinen: set[str]) -> dict[str, str]:
    """Haiku'nun çıktısını doğrular: bilinmeyen id veya geçersiz etiket yok sayılır."""
    yol = VERI / "ajan" / "posta" / f"{t}-eleme.json"
    if not yol.exists():
        return {}
    try:
        liste = json_oku(yol)
    except ValueError:
        return {}
    return {e["id"]: e["etiket"] for e in liste if isinstance(e, dict)
            and e.get("id") in bilinen and e.get("etiket") in GECERLI_ETIKETLER}


def analiz_girdisi(t: str) -> int:
    mailler = posta_oku(t)
    etiketler = eleme_sonucu(t, {m["id"] for m in mailler if m["kova"] == "belirsiz"})
    # Orkestra eleme ile analizi aynı oturumda yürütür: eleme henüz yoksa belirsizler "bekliyor" işaretiyle
    # girer; posta-analist bunlardan yalnızca elemede önemli/etkinlik çıkanları işler.
    eleme_yok = not (VERI / "ajan" / "posta" / f"{t}-eleme.json").exists()
    for m in mailler:
        if eleme_yok and m["kova"] == "belirsiz":
            etiketler[m["id"]] = "bekliyor"
    secilen = [m for m in mailler if m["kova"] in ("persona", "onemli")
               or etiketler.get(m["id"]) in ("onemli", "etkinlik", "bekliyor")]
    kimlikler = {m["id"] for m in secilen}
    aday_yolu = VERI / "etkinlik" / f"{t}-aday.json"
    adaylar = [a for a in (json_oku(aday_yolu) if aday_yolu.exists() else []) if a.get("mail_id") in kimlikler]
    alanlar = ("hesap", "id", "kimden", "konu", "tarih", "kova", "govde", "link")
    girdi = {
        "mailler": [{**{k: m[k] for k in alanlar}, "eleme": etiketler.get(m["id"]),
                     "talimat": (m.get("talimat") or {}).get("sinif", "yok")} for m in secilen],
        "aday_etkinlikler": adaylar,
        "supheli_sayisi": sum(1 for m in mailler if m["kova"] == "supheli"),
    }
    json_yaz("posta", girdi, f"{t}-analiz-girdi")
    kesin = sum(1 for m in secilen if m["kova"] in ("persona", "onemli") or etiketler.get(m["id"]) != "bekliyor")
    return kesin, len(secilen) - kesin


def main() -> int:
    ap = argparse.ArgumentParser(description="Posta ajanları için süzülmüş girdi hazırla")
    ap.add_argument("adim", choices=["eleme", "analiz"])
    ap.add_argument("--tarih", default=bugun())
    arg = ap.parse_args()
    if arg.adim == "eleme":
        print(eleme_girdisi(arg.tarih))
    else:  # "kesin bekleyen": kesin = analist mutlaka çalışır; bekleyen = elemeye bağlı
        print(*analiz_girdisi(arg.tarih))
    return 0


if __name__ == "__main__":
    sys.exit(main())
