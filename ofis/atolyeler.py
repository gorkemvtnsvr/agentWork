"""Atölye kayıt defteri (ayarlar/atolyeler.json): Ajan Ofisi'nin açabildiği ekipler.

Her atölye ayrı bir klasördür: kendi CLAUDE.md'si, .claude/agents'ı, veri/olaylar'ı ve karar tahtası olabilir.
Arayüze yalnızca anahtar ve ad gider; klasör yolu dışarıdan alınmaz, yalnız bu dosyadan okunur.
Ana atölye (orumcek, agentWork'ün kendisi) dosya bozuk ya da eksik olsa da her zaman vardır.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
KAYIT = PROJE / "ayarlar" / "atolyeler.json"
ANA = "orumcek"
ANAHTAR_DESENI = re.compile(r"^[a-z]{2,20}$")


@dataclass(frozen=True)
class Atolye:
    anahtar: str
    ad: str
    ekip: str
    klasor: Path
    karar_tahtasi: bool = False
    girdi: bool = False

    @property
    def ana(self) -> bool:
        return self.klasor == PROJE

    @property
    def olaylar(self) -> Path:
        return self.klasor / "veri" / "olaylar"

    @property
    def durum(self) -> Path:
        return self.klasor / "veri" / "ofis"

    @property
    def tahta(self) -> Path:
        return self.klasor / "kararlar" / "tahta.json"

    @property
    def tanimlar(self) -> Path:
        return self.klasor / ".claude" / "agents"

    def ozet(self) -> dict:
        return {"anahtar": self.anahtar, "ad": self.ad, "ekip": self.ekip, "karar_tahtasi": self.karar_tahtasi}


VARSAYILAN = Atolye(ANA, "Örümcek Ofisi", "Asistan ekibi", PROJE)


def yukle(kayit: Path = KAYIT) -> dict[str, Atolye]:
    """Geçerli atölyeler (sıralı). Klasörü olmayan ya da biçimi bozuk kayıt atlanır."""
    try:
        ham = json.loads(kayit.read_text(encoding="utf-8")).get("atolyeler") or []
    except (OSError, ValueError, AttributeError):
        ham = []
    sonuc: dict[str, Atolye] = {}
    for k in ham if isinstance(ham, list) else []:
        if not isinstance(k, dict):
            continue
        anahtar = str(k.get("anahtar") or "")
        if not ANAHTAR_DESENI.fullmatch(anahtar) or anahtar in sonuc:
            continue
        klasor = (PROJE / str(k.get("klasor") or ".")).resolve()
        if anahtar == ANA:
            klasor = PROJE   # ana atölye her zaman agentWork'ün kendisi
        if not klasor.is_dir():
            continue
        sonuc[anahtar] = Atolye(anahtar, str(k.get("ad") or anahtar)[:40], str(k.get("ekip") or "")[:40], klasor,
                                bool(k.get("karar_tahtasi")), bool(k.get("girdi")) and klasor != PROJE)
    if ANA not in sonuc:
        sonuc = {ANA: VARSAYILAN, **sonuc}
    return sonuc
