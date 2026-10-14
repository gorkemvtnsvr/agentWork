"""Claude Code kancası (0 token): alt ajan başlayınca/bitince veri/olaylar'a satır ekler.

.claude/settings.json → hooks.SubagentStart / SubagentStop; temizlikçi için PreCompact ve SessionStart(compact). Hem etkileşimli oturumda hem sabah rutininin
headless oturumlarında çalışır; böylece ofis uygulaması tüm ajanları görür.
Girdi stdin'den JSON gelir; yalnızca ajan türü ve olay adı kullanılır, içerik okunmaz/yazılmaz.
Ne olursa olsun 0 ile çıkar: kanca hatası asıl işi durdurmaz.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # kanca proje kökünden çağrılır

OLAY = {"SubagentStart": "basladi", "SubagentStop": "bitti"}


def temizlik_olayi(veri: dict) -> str | None:
    """Temizlikçi (kod, 0 token): bağlam eşiğe gelince compact başlar → masaları toplar; compact biter → döner."""
    ad = veri.get("hook_event_name", "")
    if ad == "PreCompact":
        return "basladi"
    if ad == "SessionStart" and veri.get("source") == "compact":
        return "bitti"
    return None


def main() -> int:
    try:
        from ortak import olay_yaz

        veri = json.loads(sys.stdin.read().lstrip("﻿") or "{}")   # PowerShell boruları BOM ekleyebilir
        temizlik = temizlik_olayi(veri)
        if temizlik:
            olay_yaz("temizlikci", temizlik, "otomatik" if veri.get("trigger") == "auto" else "")
            return 0
        olay = OLAY.get(veri.get("hook_event_name", ""))
        if olay:
            ajan = str(veri.get("agent_type") or veri.get("subagent_type") or "sef")
            ajan = re.sub(r"[^a-z0-9\-]", "", ajan.lower())[:40] or "sef"
            olay_yaz(ajan, olay)
    except Exception:  # noqa: BLE001 — kanca asla oturumu bozmamalı
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
