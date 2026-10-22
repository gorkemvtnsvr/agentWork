"""Hugging Face Space'leriyle toplu görsel üretimi (ofis arka planları, karakter sprite sayfaları). 0 token.

Görkem 2026-10-16: Higgsfield kredisi bitince Hugging Face. Varsayılan Space `mcp-tools/Qwen-Image` (ZeroGPU,
ücretsiz günlük kota). Anahtar gerekmez; `.env`'de HF_TOKEN varsa kota için kullanılır, hiçbir yere yazdırılmaz.
Kota dolarsa betik durur; kalan görseller ertesi gün `--yalniz` ile üretilir. Satın alım yapmaz.

  python betikler/gorsel_uret.py <istem.json> --deneme     → plan, istek göndermez
  python betikler/gorsel_uret.py <istem.json> [--yalniz AD]

istem.json: {"klasor": "ofis/varliklar/ham/mansion", "space": "<isteğe bağlı>", "olumsuz": "<isteğe bağlı>",
             "gorseller": [{"ad": "wolverine", "istem": "...", "oran": "1:1"}, ...]}
Çıktı: <klasor>/<ad>.png (varsa üzerine yazmaz, <ad>_2.png ... diye yeni ad alır).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image

from ortak import KOK, ortam

VARSAYILAN_SPACE = "mcp-tools/Qwen-Image"
VARSAYILAN_OLUMSUZ = "text, letters, words, logos, watermark, blurry, low resolution, photorealistic"
ORANLAR = {"1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"}
AD_DESENI = re.compile(r"^[a-z0-9\-]{1,40}$")
SPACE_DESENI = re.compile(r"^[A-Za-z0-9\-_.]+/[A-Za-z0-9\-_.]+$")


def plan_oku(yol: Path) -> tuple[Path, str, str, list[dict]]:
    plan = json.loads(yol.read_text(encoding="utf-8"))
    klasor = (KOK / plan["klasor"]).resolve()
    if KOK.resolve() not in klasor.parents:
        sys.exit("klasor agentWork içinde olmalı")
    space = str(plan.get("space") or VARSAYILAN_SPACE)
    if not SPACE_DESENI.fullmatch(space):
        sys.exit(f"geçersiz space: {space!r}")
    gorseller = []
    for g in plan["gorseller"]:
        if not AD_DESENI.fullmatch(str(g.get("ad", ""))):
            sys.exit(f"geçersiz ad: {g.get('ad')!r}")
        oran = str(g.get("oran", "1:1"))
        if oran not in ORANLAR:
            sys.exit(f"{g['ad']}: oran {sorted(ORANLAR)} içinden olmalı")
        gorseller.append({"ad": g["ad"], "istem": str(g["istem"])[:1500], "oran": oran})
    return klasor, space, str(plan.get("olumsuz") or VARSAYILAN_OLUMSUZ), gorseller


def bos_ad(klasor: Path, ad: str) -> Path:
    yol, n = klasor / f"{ad}.png", 2
    while yol.exists():
        yol, n = klasor / f"{ad}_{n}.png", n + 1
    return yol


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("plan", type=Path)
    ap.add_argument("--deneme", action="store_true", help="istek göndermeden planı göster")
    ap.add_argument("--yalniz", help="yalnız bu adlı görsel(ler), virgülle")
    a = ap.parse_args()

    klasor, space, olumsuz, gorseller = plan_oku(a.plan)
    if a.yalniz:
        secim = set(a.yalniz.split(","))
        gorseller = [g for g in gorseller if g["ad"] in secim]
    print(f"{space} · {len(gorseller)} görsel → {klasor.relative_to(KOK)}")
    for g in gorseller:
        print(f"  {g['ad']} {g['oran']}")
    if a.deneme:
        return 0

    from gradio_client import Client   # yalnız gerçek turda gerekir
    istemci = Client(space, token=(ortam("HF_TOKEN") or "").strip() or None, verbose=False)
    klasor.mkdir(parents=True, exist_ok=True)
    hata = 0
    for g in gorseller:
        try:
            dosya, tohum = istemci.predict(prompt=g["istem"], randomize_seed=True, aspect_ratio=g["oran"],
                                           negative_prompt=olumsuz, api_name="/generate_image")
        except Exception as e:  # noqa: BLE001 — Space hataları tek tip değil
            print(f"HATA {g['ad']}: {str(e)[:300]}")
            hata += 1
            if "quota" in str(e).lower():   # günlük kota doldu: sonrakiler de reddedilir
                print("Kota doldu; kalanlar için yarın --yalniz ile çalıştır.")
                break
            continue
        yol = bos_ad(klasor, g["ad"])
        with Image.open(dosya) as resim:   # Space webp de dönebilir; hep PNG kaydedilir
            resim.save(yol, "PNG")
        print(f"tamam {yol.relative_to(KOK)} · {str(tohum)[:60]}")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
