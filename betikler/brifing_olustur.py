"""Günlük brifingi ajan çıktılarından KODLA birleştirir (0 token).

Brifingi model yazmaz. Böylece mail kaynaklı bir enjeksiyon Telegram mesajını ele geçiremez.
Çıktılar:
  veri/rapor/<tarih>-telegram.md      → telegram_bot.py gonder --dosya
  $VAULT_PATH/Asistan/Günlük/<tarih>.md
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from guvenlik import LINK, adresler, metin_temizle, supheli_tespit
from ortak import AYARLAR, VERI, bugun, json_oku, ortam

TELEGRAM_SINIRI = 3500


def oku(yol: Path, varsayilan=None):
    if not yol.exists():
        return varsayilan
    return json_oku(yol) if yol.suffix == ".json" else yol.read_text(encoding="utf-8").strip()


def guvenli_metin(metin: str, sinir: int) -> str:
    """Mailden türemiş ajan metnini Telegram'a hazırlar: talimat kalıbı varsa gizler, linkleri alan adına indirger."""
    metin = metin_temizle(metin)
    if supheli_tespit(metin, "")["enjeksiyon"]:
        return "[gizlendi: şüpheli içerik]"
    metin = LINK.sub(lambda m: f"(link: {urlparse(m.group(0) if '://' in m.group(0) else 'https://' + m.group(0)).hostname})",
                     metin)
    return metin[:sinir]


def ozet_suz(metin: str, sinir: int) -> str:
    """Web ajanlarının özetleri: linkler korunur, talimat kalıbı içeren satır gizlenir."""
    satirlar = [("[gizlendi: şüpheli içerik]" if supheli_tespit(s, "")["enjeksiyon"] else s)
                for s in metin_temizle(metin).splitlines()]
    return "\n".join(satirlar)[:sinir]


def gorevler(tarih: str) -> list[str]:
    satirlar = []
    for yol in (AYARLAR / "gunluk_gorevler.md", AYARLAR / "gorevler" / f"{tarih}.md"):
        metin = oku(yol, "")
        satirlar += [re.sub(r"^- \[.\]\s*", "", s).strip() for s in metin.splitlines() if s.startswith("- [")]
    return satirlar


def main() -> int:
    ap = argparse.ArgumentParser(description="Günlük brifingi oluştur")
    ap.add_argument("--tarih", default=bugun())
    arg = ap.parse_args()
    t = arg.tarih

    posta = oku(VERI / "posta" / f"{t}.json", {"ozet": {}, "mailler": [], "hatalar": []})
    aksiyonlar = sorted(oku(VERI / "ajan" / "posta" / f"{t}-aksiyonlar.json", []) or [], key=lambda a: a.get("oncelik", 3))
    takvim = oku(VERI / "etkinlik" / f"{t}-sonuc.json", {}) or {}
    haber = oku(VERI / "ajan" / "web" / f"{t}-haber-ozet.md", "")
    sosyal = oku(VERI / "ajan" / "web" / f"{t}-sosyal-ozet.md", "")
    haber_ham = oku(VERI / "haber" / f"{t}.json", {}) or {}
    supheliler = [m for m in posta["mailler"] if m["kova"] == "supheli"]
    ozet = posta.get("ozet", {})

    b = [f"☀️ {t} Günlük Brifing", ""]
    b.append("📌 Yapılacaklar")
    for a in aksiyonlar:
        son = f" (son: {guvenli_metin(str(a['son_tarih']), 30)})" if a.get("son_tarih") else ""
        isaret = {1: "🔴", 2: "🟡"}.get(a.get("oncelik"), "⚪")
        b.append(f"{isaret} {guvenli_metin(str(a.get('is', '')), 160)}{son}")
    b += [f"▫️ {g}" for g in gorevler(t)]

    eklenen, bekleyen = takvim.get("eklenen", []), takvim.get("onay_bekleyen", [])
    if eklenen or bekleyen:
        b += ["", "📅 Takvim"]
        b += [f"✅ eklendi: {e['baslik'][:100]} — {e['baslangic'][:16].replace('T', ' ')}" for e in eklenen]
        b += [f"❓ [{e['no']}] {e['baslik'][:100]} — {e['baslangic'][:16].replace('T', ' ')}" for e in bekleyen]
        if bekleyen:
            b.append("Eklemek için cevapla: ekle <no> (örn. ekle 1 2)")

    b += ["", f"📧 Posta: {sum(ozet.values())} yeni · persona {ozet.get('persona', 0)} · önemli {ozet.get('onemli', 0)}"
              f" · belirsiz {ozet.get('belirsiz', 0)} · gereksiz {ozet.get('gereksiz', 0)}"]
    for m in supheliler[:5]:  # savunma derinliği: veride ne olursa olsun saldırgan metni taşınmaz
        kimden = ", ".join(adresler(m.get("kimden", "")))[:60] or "(adres yok)"
        konu = m.get("konu", "")
        konu = "[gizlendi]" if supheli_tespit(konu, "")["enjeksiyon"] else konu[:60]
        b.append(f"⚠️ şüpheli: {kimden} — {konu} ({m.get('neden', '').split(':')[0][:60]})")
    if posta.get("hatalar"):
        b.append("❗ okunamayan hesap: " + "; ".join(h.split(":")[0] for h in posta["hatalar"]))

    if haber:
        b += ["", "🤖 Gündem", ozet_suz(haber, 1200)]
    elif haber_ham.get("ogeler") == []:
        b += ["", "🤖 Gündem: yeni haber yok"]
    if sosyal:
        b += ["", "👥 Sosyal", ozet_suz(sosyal, 600)]
    haftalik = oku(VERI / "ajan" / "web" / f"{t}-haftalik-ozet.md", "")
    if haftalik:
        b += ["", "🗓️ Haftalık değerlendirme", ozet_suz(haftalik, 1200)]

    telegram = "\n".join(b)[:TELEGRAM_SINIRI]
    rapor = VERI / "rapor"
    rapor.mkdir(parents=True, exist_ok=True)
    (rapor / f"{t}-telegram.md").write_text(telegram, encoding="utf-8")

    kasa = ortam("VAULT_PATH")
    if kasa:
        gunluk = Path(kasa) / "Asistan" / "Günlük"
        gunluk.mkdir(parents=True, exist_ok=True)
        baglantilar = "\n".join(f"- [[{ad}]]" for ad in (f"Mailler/{t}-persona", f"Araştırma/{t}",
                                                         f"Araştırma/{t}-sosyal", f"Tasarruf/{t}"))
        (gunluk / f"{t}.md").write_text(
            f"---\ntarih: {t}\ntur: gunluk-brifing\n---\n\n{telegram}\n\n## Detaylı notlar\n{baglantilar}\n",
            encoding="utf-8")
    print(telegram)
    return 0


if __name__ == "__main__":
    sys.exit(main())
