"""Program takvimi Excel'inden Google Takvim'e etkinlik ekler (0 token).

Beklenen düzen: TARİH | SAAT | OTURUM | MODERATÖR sütunları (başlık satırından bulunur).
  - TARİH tek gün ("2026-11-05") ya da aralık ("12.10.2026 - 16.10.2026") olabilir.
    Aralık + saat → aralıktaki her hafta içi gün için ayrı etkinlik.
    Aralık + saat yok → aralığın başı ve sonu için tüm gün işaret etkinliği.
  - SAAT "20.00 - 22.15" (başlangıç-bitiş) ya da "18.00" (1 saat varsayılır) olabilir.
  - "Linki:" içeren satırdaki Meet linki tüm etkinliklerin konumu olur.
Anayasa: yalnızca ekler (takvim_ekle.ekle), aynı etkinlik iki kez eklenmez, geçmiş etkinlik eklenmez.

Kullanım: python betikler/excel_takvim.py "<dosya.xlsx>" [--deneme]
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import openpyxl

from guvenlik import _linkler_izinli, IZINLI_TOPLANTI_ALANLARI, metin_temizle
from ortak import json_yaz

TARIH_DESENI = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})")
SAAT_DESENI = re.compile(r"(\d{1,2})[.:](\d{2})")
LINK_DESENI = re.compile(r"https://meet\.google\.com/[\w-]+|https://[\w.-]*zoom\.us/\S+")


def tarihleri_coz(hucre) -> list[date]:
    if isinstance(hucre, datetime):
        return [hucre.date()]
    if isinstance(hucre, date):
        return [hucre]
    return [date(int(y), int(a), int(g)) for g, a, y in TARIH_DESENI.findall(str(hucre or ""))]


def saatleri_coz(hucre) -> list[tuple[int, int]]:
    return [(int(s), int(d)) for s, d in SAAT_DESENI.findall(str(hucre or ""))]


def etkinlikleri_cikar(dosya: Path) -> tuple[list[dict], str | None]:
    sayfa = openpyxl.load_workbook(dosya, data_only=True).active
    satirlar = [list(r) for r in sayfa.iter_rows(values_only=True)]
    baslik_satiri = next((i for i, r in enumerate(satirlar)
                          if any(str(c or "").strip().upper() == "TARİH" for c in r)), None)
    if baslik_satiri is None:
        raise SystemExit("HATA: Excel'de 'TARİH' başlıklı sütun bulunamadı.")
    sutun = {str(c).strip().upper(): j for j, c in enumerate(satirlar[baslik_satiri]) if c}
    eksik = {"TARİH", "SAAT", "OTURUM"} - set(sutun)
    if eksik:
        raise SystemExit(f"HATA: Excel'de eksik sütun(lar): {', '.join(sorted(eksik))}")
    link = None
    for r in satirlar:
        for c in r:
            bulunan = LINK_DESENI.search(str(c or ""))
            if bulunan and _linkler_izinli(bulunan.group(0), IZINLI_TOPLANTI_ALANLARI)[0]:
                link = bulunan.group(0)

    etkinlikler = []
    for r in satirlar[baslik_satiri + 1:]:
        oturum = metin_temizle(str(r[sutun["OTURUM"]] or ""))[:120]
        tarihler = tarihleri_coz(r[sutun["TARİH"]])
        if not oturum or not tarihler:
            continue
        saatler = saatleri_coz(r[sutun["SAAT"]])
        moderator = metin_temizle(str(r[sutun.get("MODERATÖR", -1)] or "")) if "MODERATÖR" in sutun else ""
        aciklama = "Software Persona YZ Mesleki Gelişim Programı" + (f"\nModeratör: {moderator}" if moderator else "") \
                   + "\nOturum saatinden 5 dk önce katılın; hesap adı 'İsim Soyisim' olmalı."
        if len(tarihler) == 2:
            gunler = [tarihler[0] + timedelta(days=i) for i in range((tarihler[1] - tarihler[0]).days + 1)]
        else:
            gunler = tarihler
        if saatler:
            gunler = [g for g in gunler if g.weekday() < 5] if len(tarihler) == 2 else gunler
            (bs, bd) = saatler[0]
            for g in gunler:
                bas = datetime(g.year, g.month, g.day, bs, bd)
                bit = datetime(g.year, g.month, g.day, *saatler[1]) if len(saatler) > 1 else \
                    min(bas + timedelta(hours=1), datetime(g.year, g.month, g.day, 23, 59))
                if bit <= bas:  # 23.59 gibi tek saatli teslimler
                    bas = bit - timedelta(minutes=30)
                etkinlikler.append({"baslik": oturum, "baslangic": bas.isoformat(), "bitis": bit.isoformat(),
                                    "konum": link or "", "aciklama": aciklama})
        else:  # saatsiz aralık: başlangıç ve bitiş için tüm gün işaretleri
            for g, ek in ((gunler[0], "başlıyor"), (gunler[-1], "bitiyor")):
                etkinlikler.append({"baslik": f"{oturum} {ek}", "baslangic": g.isoformat(),
                                    "bitis": (g + timedelta(days=1)).isoformat(), "konum": "", "aciklama": aciklama})
    return etkinlikler, link


def main() -> int:
    ap = argparse.ArgumentParser(description="Excel program takvimini Google Takvim'e ekle")
    ap.add_argument("dosya")
    ap.add_argument("--deneme", action="store_true", help="eklemeden yalnızca listele")
    arg = ap.parse_args()

    etkinlikler, link = etkinlikleri_cikar(Path(arg.dosya))
    bugun = datetime.now()
    gelecek = [e for e in etkinlikler if datetime.fromisoformat(e["bitis"]) > bugun]
    print(f"Excel'de {len(etkinlikler)} etkinlik; {len(etkinlikler) - len(gelecek)} tanesi geçmişte (atlanır). "
          f"Link: {link or '-'}")
    if arg.deneme:
        for e in gelecek:
            print(f"  [deneme] {e['baslangic'][:16].replace('T', ' ')} → {e['bitis'][11:16] or 'tüm gün'}  {e['baslik']}")
        return 0

    from takvim_ekle import ekle, servis_al
    servis = servis_al()
    eklenen = [s for e in gelecek if (s := ekle(servis, e))]
    json_yaz("etkinlik", {"kaynak": Path(arg.dosya).name, "eklenen": eklenen}, f"{bugun.date()}-excel")
    print(f"Eklenen: {len(eklenen)}, zaten vardı: {len(gelecek) - len(eklenen)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
