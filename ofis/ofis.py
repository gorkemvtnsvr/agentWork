"""Ajan Ofisi: ajanların canlı hareketlerini piksel-art ofiste gösteren masaüstü uygulaması.

  python ofis/ofis.py            → pencere açılır, veri/olaylar/<bugün>.jsonl canlı izlenir
  ofis/arayuz/index.html?demo=1  → tarayıcıda örnek olaylarla (geliştirme)

Uygulama yalnızca OKUR: olay günlüğü kim/ne yaptı bilgisini taşır, mail/web/mesaj içeriği taşımaz.
Arayüze açılan tek köprü `olaylar()`; dosya yolu dışarıdan alınmaz.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import webview

KOK = Path(__file__).resolve().parent
OLAYLAR = KOK.parent / "veri" / "olaylar"
TARIH_KALIBI = "%Y-%m-%d"


class Kopru:
    """JavaScript'in çağırabildiği tek nesne (pywebview js_api)."""

    def olaylar(self, tarih: str | None = None, ofset: int = 0) -> dict:
        bugun = date.today().isoformat()
        if not isinstance(tarih, str) or tarih != bugun:  # yalnızca bugünün dosyası; yol dışarıdan gelmez
            tarih, ofset = bugun, 0
        yol = OLAYLAR / f"{tarih}.jsonl"
        satirlar = yol.read_text(encoding="utf-8").splitlines() if yol.exists() else []
        try:
            ofset = max(0, min(int(ofset or 0), len(satirlar)))
        except (TypeError, ValueError):
            ofset = 0
        yeni = []
        for satir in satirlar[ofset:]:
            try:
                o = json.loads(satir)
            except ValueError:
                continue
            yeni.append({k: str(o.get(k, ""))[:80] for k in ("zaman", "ajan", "olay", "ayrinti")})
        return {"tarih": tarih, "ofset": len(satirlar), "olaylar": yeni}


def main() -> int:
    webview.create_window("Ajan Ofisi", str(KOK / "arayuz" / "index.html"), js_api=Kopru(),
                          width=1360, height=800, min_size=(960, 600), background_color="#1b1d26")
    webview.start()
    return 0


if __name__ == "__main__":
    sys.exit(main())
