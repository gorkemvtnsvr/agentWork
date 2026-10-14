"""Ekip denetimi (0 token): tanımlı her ajan Ajan Ofisi'nde eksiksiz görünüyor mu?

  python ofis/ekip_denetle.py   → rapor yazar; eksik varsa 1 ile çıkar

Uygulama açılışta Kopru.ekip_denetimi() ile aynı denetimi çalıştırır ve eksikleri panelde gösterir.
Karşılaştırılan kaynaklar (yalnızca ADLAR okunur, ajan tanımlarının içeriği okunmaz):
  tanım : .claude/agents/<ajan>.md (+ şef: oturumun kendisi; + temizlikçi: kanca ile çalışan kod karakteri)
  görsel: ofis/arayuz/sprite/liste.json'da kare sayısı > 0 ve sprite/<ajan>/0.png var
  kart  : ofis.js → AJANLAR (ekip panelindeki kart: ad + iş tanımı)
  masa  : ofis.js → SAHNELER.atolye.konum (sahnedeki yeri)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
PROJE = KOK.parent
TANIMLAR = PROJE / ".claude" / "agents"
SPRITE = KOK / "arayuz" / "sprite"
OFIS_JS = KOK / "arayuz" / "ofis.js"
SAHNE = "atolye"
YARDIMCI = {"caylak"}   # eğitim sahnesindeki öğrenci: ajan değil, görsel
KOD_KARAKTERLERI = {"temizlikci"}   # model değil kod/kanca çalıştırır (.claude/agents'ta tanımı yok)
ANAHTAR = re.compile(r'"([a-z0-9\-]+)"\s*:')


def _blok(metin: str, baslangic: str) -> str:
    """`baslangic`tan sonraki ilk { ... } bloğu (iç içe süslü parantez sayılır)."""
    i = metin.find(baslangic)
    if i < 0:
        return ""
    i = metin.find("{", i)
    derinlik = 0
    for j in range(i, len(metin)):
        derinlik += {"{": 1, "}": -1}.get(metin[j], 0)
        if derinlik == 0:
            return metin[i + 1:j]
    return ""


def _ust_anahtarlar(blok: str) -> set[str]:
    """Bloğun yalnızca en üst düzeydeki anahtarları (iç nesnelerdeki anahtarlar sayılmaz)."""
    duz, derinlik = [], 0
    for k in blok:
        if k in "{[":
            derinlik += 1
        elif k in "}]":
            derinlik -= 1
        elif derinlik == 0:
            duz.append(k)
    return set(ANAHTAR.findall("".join(duz)))


def kaynaklar() -> dict[str, set[str]]:
    tanim = {"sef"} | KOD_KARAKTERLERI | ({y.stem for y in TANIMLAR.glob("*.md")} if TANIMLAR.is_dir() else set())
    try:
        liste = json.loads((SPRITE / "liste.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        liste = {}
    gorsel = {ad for ad, n in liste.items() if isinstance(n, int) and n > 0 and (SPRITE / ad / "0.png").exists()}
    js = OFIS_JS.read_text(encoding="utf-8") if OFIS_JS.exists() else ""
    kart = _ust_anahtarlar(_blok(js, "const AJANLAR"))
    masa = _ust_anahtarlar(_blok(_blok(_blok(js, "const SAHNELER"), f"{SAHNE}:"), "konum:"))
    return {"tanim": tanim, "gorsel": gorsel - YARDIMCI, "kart": kart, "masa": masa}


def denetle() -> dict:
    k = kaynaklar()
    eksikler = []
    for ajan in sorted(k["tanim"]):
        eksik = [ad for ad in ("gorsel", "kart", "masa") if ajan not in k[ad]]
        if eksik:
            eksikler.append({"ajan": ajan, "eksik": eksik})
    # Uygulamada olup tanımı silinmiş ajan (eski kalıntı)
    fazla = sorted((k["kart"] | k["masa"] | k["gorsel"]) - k["tanim"])
    return {"toplam": len(k["tanim"]), "tam": len(k["tanim"]) - len(eksikler), "eksikler": eksikler, "fazla": fazla}


AD = {"gorsel": "karakter görseli", "kart": "ekip kartı", "masa": "masa (sahnedeki yer)"}


def main() -> int:
    s = denetle()
    print(f"Ekip denetimi: {s['tam']}/{s['toplam']} ajan uygulamada eksiksiz.")
    for e in s["eksikler"]:
        print(f"  EKSİK {e['ajan']}: " + ", ".join(AD[x] for x in e["eksik"]))
    for ad in s["fazla"]:
        print(f"  FAZLA {ad}: uygulamada var, .claude/agents/ altında tanımı yok")
    return 1 if s["eksikler"] or s["fazla"] else 0


if __name__ == "__main__":
    sys.exit(main())
