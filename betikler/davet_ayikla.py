"""Maillerdeki .ics davetlerini ve toplantı linklerini kodla ayıklar (0 token).

Girdi : veri/posta/<tarih>.json
Çıktı : veri/etkinlik/<tarih>-aday.json
  .ics'ten gelenler "kesin" sayılır (saat bilgisi var).
  Sadece link olup saati olmayanlar "saat_belirsiz" işaretlenir; posta-analist tamamlar.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone

from ortak import VERI, bugun, json_oku, json_yaz, ortam

LINK_DESENI = re.compile(
    r"https://(?:[\w.-]*zoom\.us/j/\S+|teams\.microsoft\.com/l/meetup-join/\S+|meet\.google\.com/[\w-]+)"
)


def ics_satirlari(metin: str) -> list[str]:
    """RFC 5545: boşlukla başlayan satırlar bir öncekinin devamıdır."""
    satirlar: list[str] = []
    for s in metin.replace("\r\n", "\n").split("\n"):
        if s.startswith((" ", "\t")) and satirlar:
            satirlar[-1] += s[1:]
        else:
            satirlar.append(s)
    return satirlar


def ics_zaman(anahtar: str, deger: str) -> tuple[str, str | None]:
    """(ISO zaman, saat dilimi) döner. Tüm gün etkinlikler 'YYYY-AA-GG'."""
    dilim = None
    m = re.search(r"TZID=([^;:]+)", anahtar)
    if m:
        dilim = m.group(1)
    if re.fullmatch(r"\d{8}", deger):
        return f"{deger[:4]}-{deger[4:6]}-{deger[6:]}", None
    zaman = datetime.strptime(deger.rstrip("Z"), "%Y%m%dT%H%M%S")
    if deger.endswith("Z"):
        return zaman.replace(tzinfo=timezone.utc).isoformat(), "UTC"
    return zaman.isoformat(), dilim or ortam("SAAT_DILIMI", "Europe/Istanbul")


def ics_coz(metin: str) -> list[dict]:
    etkinlikler, mevcut = [], None
    for satir in ics_satirlari(metin):
        if satir == "BEGIN:VEVENT":
            mevcut = {}
        elif satir == "END:VEVENT" and mevcut is not None:
            etkinlikler.append(mevcut)
            mevcut = None
        elif mevcut is not None and ":" in satir:
            anahtar, deger = satir.split(":", 1)
            ad = anahtar.split(";")[0]
            if ad in ("DTSTART", "DTEND"):
                try:
                    mevcut[ad] = ics_zaman(anahtar, deger.strip())
                except ValueError:
                    pass  # bozuk tarih: bu alanı atla, betik düşmesin
            elif ad in ("SUMMARY", "LOCATION", "UID", "DESCRIPTION"):
                mevcut[ad] = deger.replace("\\n", "\n").replace("\\,", ",").strip()
    return etkinlikler


def main() -> int:
    ap = argparse.ArgumentParser(description="Maillerden etkinlik adaylarını ayıkla")
    ap.add_argument("--tarih", default=bugun())
    arg = ap.parse_args()

    kaynak = VERI / "posta" / f"{arg.tarih}.json"
    if not kaynak.exists():
        print("Posta verisi yok, atlandı.")
        return 0

    adaylar = []
    for mail in json_oku(kaynak)["mailler"]:
        if mail["kova"] not in ("persona", "onemli"):
            continue  # şüpheli/gereksiz/belirsiz maillerden etkinlik çıkarılmaz
        for e in ics_coz(mail.get("ics") or ""):
            if "DTSTART" not in e:
                continue
            baslangic, dilim = e["DTSTART"]
            bitis = e.get("DTEND", (None, None))[0]
            adaylar.append({
                "baslik": e.get("SUMMARY") or mail["konu"],
                "baslangic": baslangic, "bitis": bitis, "saat_dilimi": dilim,
                "konum": e.get("LOCATION", ""), "ical_uid": e.get("UID"),
                "aciklama": f"Kaynak mail: {mail['konu']}\n{mail['link']}",
                "mail_id": mail["id"], "hesap": mail["hesap"], "durum": "kesin", "kaynak_kova": mail["kova"],
            })
        if not mail.get("ics"):
            linkler = sorted(set(LINK_DESENI.findall(mail.get("govde") or "")))
            if linkler:
                adaylar.append({
                    "baslik": mail["konu"], "baslangic": None, "bitis": None,
                    "konum": linkler[0], "ical_uid": None,
                    "aciklama": f"Kaynak mail: {mail['konu']}\n{mail['link']}",
                    "mail_id": mail["id"], "hesap": mail["hesap"], "durum": "saat_belirsiz", "kaynak_kova": mail["kova"],
                })

    print(f"{len(adaylar)} etkinlik adayı bulundu.")
    print("Yazıldı:", json_yaz("etkinlik", adaylar, f"{arg.tarih}-aday"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
