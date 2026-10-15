"""Ekip denetimi (0 token): tanımlı her ajan Ajan Ofisi'nde eksiksiz görünüyor mu?

  python ofis/ekip_denetle.py                  → Örümcek Ofisi; eksik varsa 1 ile çıkar
  python ofis/ekip_denetle.py --atolye demir   → Demir Atölye (robotik ekibi)

Uygulama açılışta ve atölye değişince Kopru.ekip_denetimi() ile aynı denetimi çalıştırır, eksikleri panelde gösterir.
Karşılaştırılan kaynaklar (yalnızca ADLAR okunur, ajan tanımlarının içeriği okunmaz):
  tanım : <atölye klasörü>/.claude/agents/<ajan>.md (+ şef: oturumun kendisi; + kod karakterleri, ör. temizlikçi)
  görsel: <sprite klasörü>/liste.json'da kare sayısı > 0 ve <sprite klasörü>/<ajan>/0.png var
  kart  : ofis.js → atölyenin ajan tablosu (ekip panelindeki kart: ad + iş tanımı)
  masa  : ofis.js → SAHNELER.<sahne>.konum (sahnedeki yeri)
Atölye klasörü ayarlar/atolyeler.json'daki "klasor" alanından okunur (agentWork'e göre); yoksa varsayılan kullanılır.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
PROJE = KOK.parent
SPRITE = KOK / "arayuz" / "sprite"
OFIS_JS = KOK / "arayuz" / "ofis.js"
ATOLYE_AYARI = PROJE / "ayarlar" / "atolyeler.json"
ANAHTAR = re.compile(r'"([a-z0-9\-]+)"\s*:')

# Atölye → ofis.js'teki bloklar ve görsel klasörü. Yeni atölye = yeni satır (+ ofis.js'te profil).
ATOLYELER = {
    "orumcek": {"klasor": ".", "kart": "const AJANLAR", "sahne": "atolye", "sprite": SPRITE,
                "yardimci": {"caylak"},          # eğitim sahnesindeki öğrenci: ajan değil, görsel
                "kod": {"temizlikci"}},          # model değil kod/kanca çalıştırır (.claude/agents'ta tanımı yok)
    "demir": {"klasor": "../demirAtolye", "kart": "const DEMIR_AJANLAR", "sahne": "demir", "sprite": SPRITE / "demir",
              "yardimci": set(), "kod": set()},
}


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


def _klasor(atolye: str) -> Path:
    """Atölyenin kök klasörü: ayarlar/atolyeler.json'daki göreli yol (yalnızca bu dosyadan; dışarıdan yol alınmaz)."""
    goreli = ATOLYELER[atolye]["klasor"]
    try:
        ayar = json.loads(ATOLYE_AYARI.read_text(encoding="utf-8"))
        for a in ayar.get("atolyeler", []):
            if isinstance(a, dict) and a.get("anahtar") == atolye and isinstance(a.get("klasor"), str):
                goreli = a["klasor"]
    except (OSError, ValueError, AttributeError):
        pass
    return (PROJE / goreli).resolve()


def kaynaklar(atolye: str = "orumcek") -> dict[str, set[str]]:
    p = ATOLYELER[atolye]
    tanimlar = _klasor(atolye) / ".claude" / "agents"
    tanim = {"sef"} | p["kod"] | ({y.stem for y in tanimlar.glob("*.md")} if tanimlar.is_dir() else set())
    sprite = p["sprite"]
    try:
        liste = json.loads((sprite / "liste.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        liste = {}
    if not isinstance(liste, dict):
        liste = {}
    gorsel = {ad for ad, n in liste.items() if isinstance(n, int) and n > 0 and (sprite / ad / "0.png").exists()}
    js = OFIS_JS.read_text(encoding="utf-8") if OFIS_JS.exists() else ""
    kart = _ust_anahtarlar(_blok(js, p["kart"]))
    masa = _ust_anahtarlar(_blok(_blok(_blok(js, "const SAHNELER"), f"{p['sahne']}:"), "konum:"))
    return {"tanim": tanim, "gorsel": gorsel - p["yardimci"], "kart": kart, "masa": masa}


def denetle(atolye: str = "orumcek") -> dict:
    if atolye not in ATOLYELER:
        return {"toplam": 0, "tam": 0, "eksikler": [], "fazla": [], "hata": True, "atolye": atolye}
    k = kaynaklar(atolye)
    eksikler = []
    for ajan in sorted(k["tanim"]):
        eksik = [ad for ad in ("gorsel", "kart", "masa") if ajan not in k[ad]]
        if eksik:
            eksikler.append({"ajan": ajan, "eksik": eksik})
    # Uygulamada olup tanımı silinmiş ajan (eski kalıntı)
    fazla = sorted((k["kart"] | k["masa"] | k["gorsel"]) - k["tanim"])
    return {"toplam": len(k["tanim"]), "tam": len(k["tanim"]) - len(eksikler), "eksikler": eksikler, "fazla": fazla,
            "atolye": atolye}


AD = {"gorsel": "karakter görseli", "kart": "ekip kartı", "masa": "masa (sahnedeki yer)"}


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description="Ajan Ofisi ekip denetimi")
    ayr.add_argument("--atolye", choices=sorted(ATOLYELER), default="orumcek")
    secim = ayr.parse_args(argv)
    s = denetle(secim.atolye)
    onek = "" if secim.atolye == "orumcek" else f"[{secim.atolye}] "
    print(f"{onek}Ekip denetimi: {s['tam']}/{s['toplam']} ajan uygulamada eksiksiz.")
    for e in s["eksikler"]:
        print(f"  EKSİK {e['ajan']}: " + ", ".join(AD[x] for x in e["eksik"]))
    for ad in s["fazla"]:
        print(f"  FAZLA {ad}: uygulamada var, .claude/agents/ altında tanımı yok")
    return 1 if s["eksikler"] or s["fazla"] else 0


if __name__ == "__main__":
    sys.exit(main())
