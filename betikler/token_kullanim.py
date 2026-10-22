"""Claude Code oturum kayıtlarından token kullanımını çıkarır (0 token).

Kaynak: ~/.claude/projects/<proje-klasörü>/**/*.jsonl  (ana oturumlar + alt ajan kayıtları)
Çıktı : veri/kullanim/<tarih>.json
  toplam, model bazında, oturum/ajan bazında, araç çağrısı sayıları, en pahalı 10 mesaj.
tasarruf-denetcisi ajanı bu özeti okur; ham kayıtlara bakmaz (token tasarrufu).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ortak import KOK, bugun, json_yaz

ALANLAR = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def proje_klasoru() -> Path:
    ad = str(KOK).replace(":", "-").replace("\\", "-").replace("/", "-")
    return Path.home() / ".claude" / "projects" / ad


def satirlar(dosya: Path):
    with open(dosya, encoding="utf-8", errors="replace") as f:
        for satir in f:
            try:
                yield json.loads(satir)
            except json.JSONDecodeError:
                continue


def ajan_rolu(dosya: Path) -> str:
    """Alt ajanın rolü yanındaki .meta.json'dan okunur (agentType); yoksa "?"."""
    try:
        return str(json.loads(dosya.with_suffix(".meta.json").read_text(encoding="utf-8")).get("agentType") or "?")
    except (OSError, ValueError, AttributeError):
        return "?"


def main() -> int:
    ap = argparse.ArgumentParser(description="Token kullanım özeti")
    ap.add_argument("--tarih", default=bugun(), help="YYYY-AA-GG (UTC zaman damgasına göre)")
    arg = ap.parse_args()

    klasor = proje_klasoru()
    if not klasor.exists():
        print(f"Kayıt klasörü yok: {klasor}")
        return 0

    mesajlar: dict[str, dict] = {}  # mesaj id → son kayıt (akış tekrarlarını tekilleştir)
    araclar: Counter = Counter()
    for dosya in klasor.rglob("*.jsonl"):
        kaynak = "alt-ajan:" + ajan_rolu(dosya) + ":" + dosya.stem[6:14] if "subagents" in dosya.parts \
            else "oturum:" + dosya.stem[:8]
        for k in satirlar(dosya):
            if k.get("type") != "assistant" or not str(k.get("timestamp", "")).startswith(arg.tarih):
                continue
            m = k.get("message") or {}
            for parca in m.get("content") or []:
                if isinstance(parca, dict) and parca.get("type") == "tool_use":
                    araclar[f"{kaynak} → {parca.get('name')}"] += 1
            if m.get("usage"):
                mesajlar[m.get("id") or f"{dosya}:{len(mesajlar)}"] = {
                    "kaynak": kaynak, "model": m.get("model", "?"), "usage": m["usage"]}

    toplam: Counter = Counter()
    model_bazli: dict = defaultdict(Counter)
    kaynak_bazli: dict = defaultdict(Counter)
    rol_bazli: dict = defaultdict(Counter)  # alt ajanlar rol başına (tur bütçesi ölçümü)
    pahali = []
    for mid, v in mesajlar.items():
        u = {a: int(v["usage"].get(a) or 0) for a in ALANLAR}
        toplam.update(u)
        model_bazli[v["model"]].update(u)
        kaynak_bazli[v["kaynak"]].update(u)
        kaynak_bazli[v["kaynak"]]["mesaj"] += 1
        if v["kaynak"].startswith("alt-ajan:"):
            rol = v["kaynak"].split(":", 1)[1].rsplit(":", 1)[0]
            rol_bazli[rol].update(u)
            rol_bazli[rol]["mesaj"] += 1
        pahali.append((u["input_tokens"] + u["cache_creation_input_tokens"] + u["output_tokens"], v["kaynak"], mid))

    ozet = {
        "tarih": arg.tarih,
        "mesaj_sayisi": len(mesajlar),
        "toplam": dict(toplam),
        "onbellek_isabet_orani": round(toplam["cache_read_input_tokens"] /
                                       max(1, sum(toplam[a] for a in ALANLAR if a != "output_tokens")), 3),
        "model_bazli": {k: dict(v) for k, v in model_bazli.items()},
        "kaynak_bazli": {k: dict(v) for k, v in sorted(kaynak_bazli.items(), key=lambda x: -x[1]["output_tokens"])},
        "rol_bazli": {k: dict(v) for k, v in sorted(rol_bazli.items(), key=lambda x: -x[1]["cache_read_input_tokens"])},
        "arac_cagrilari": dict(araclar.most_common(30)),
        "en_pahali_10": [{"token": t, "kaynak": s, "mesaj": m} for t, s, m in sorted(pahali, reverse=True)[:10]],
    }
    if not mesajlar:
        print(f"{arg.tarih} için kayıt yok.")
        return 0
    print(f"{len(mesajlar)} mesaj, toplam: {dict(toplam)}")
    print("Yazıldı:", json_yaz("kullanim", ozet, arg.tarih))
    return 0


if __name__ == "__main__":
    sys.exit(main())
