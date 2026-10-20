"""Etkinlikleri doğrulayıp Google Takvim'e ekler (0 token).

Anayasa: YALNIZCA ekler. Silme veya güncelleme kodu bilerek yoktur.
Onay kuralı (Görkem onayladı):
  - Kimliği doğrulanmış Software Persona mailinden gelen etkinlik → otomatik eklenir.
  - Diğer maillerden gelen etkinlik → veri/etkinlik/onay_bekleyen.json'a girer,
    Telegram'da numarasıyla sorulur; "ekle 1 3" cevabı gelince eklenir.
Güvenlik: Kaynak mailin kovası LLM'in iddiasından değil, veri/posta/*.json'dan okunur.
          Her etkinlik guvenlik.etkinlik_dogrula'dan geçmek zorundadır.

Kullanım:
  python takvim_ekle.py [veri/ajan/posta/<tarih>-etkinlik.json] [--deneme]
  python takvim_ekle.py --onayla 1 3
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from guvenlik import etkinlik_dogrula, hive_etkinlik_dogrula
from ortak import VERI, bugun, json_oku, json_yaz, ortam, yaml_oku

ONAY_DOSYASI = VERI / "etkinlik" / "onay_bekleyen.json"


def anahtar_uret(e: dict) -> str:
    return hashlib.sha1(f"{e.get('ical_uid') or ''}|{e['baslik']}|{e['baslangic']}".encode()).hexdigest()[:20]


def zaman_alani(deger: str, dilim: str | None) -> dict:
    if len(deger) == 10:  # tüm gün
        return {"date": deger}
    alan = {"dateTime": deger}
    if dilim and dilim != "UTC":
        alan["timeZone"] = dilim
    return alan


def bitis_hesapla(e: dict) -> str:
    if e.get("bitis"):
        return e["bitis"]
    if len(e["baslangic"]) == 10:
        return (date.fromisoformat(e["baslangic"]) + timedelta(days=1)).isoformat()
    return (datetime.fromisoformat(e["baslangic"]) + timedelta(hours=1)).isoformat()


def mail_kovalari(gun: int = 7) -> dict[str, str]:
    """Son N günün posta verisinden mail_id → gerçek kova eşlemesi."""
    eslem = {}
    for i in range(gun):
        yol = VERI / "posta" / f"{(date.today() - timedelta(days=i)).isoformat()}.json"
        if yol.exists():
            eslem.update({m["id"]: m["kova"] for m in json_oku(yol)["mailler"]})
    return eslem


def onay_oku() -> list[dict]:
    return json_oku(ONAY_DOSYASI) if ONAY_DOSYASI.exists() else []


def onay_yaz(liste: list[dict]) -> None:
    ONAY_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
    ONAY_DOSYASI.write_text(json.dumps(liste, ensure_ascii=False, indent=2), encoding="utf-8")


def servis_al():
    from googleapiclient.discovery import build
    from ortak import google_kimlik
    hesap = yaml_oku("hesaplar.yaml").get("takvim_hesabi")
    if not hesap:
        raise SystemExit("HATA: ayarlar/hesaplar.yaml içinde takvim_hesabi tanımlı değil.")
    return build("calendar", "v3", credentials=google_kimlik(hesap), cache_discovery=False)


def ekle(servis, e: dict) -> dict | None:
    anahtar = anahtar_uret(e)
    var_mi = servis.events().list(
        calendarId="primary", privateExtendedProperty=f"asistan_anahtar={anahtar}", maxResults=1
    ).execute().get("items")
    if var_mi:
        print(f"Zaten var, atlandı: {e['baslik']}")
        return None
    if len(e["baslangic"]) > 10:  # BAŞLANGICI birebir aynı, saatli bir asistan etkinliği varsa tekrar ekleme
        bas = datetime.fromisoformat(e["baslangic"])
        if bas.tzinfo is None:
            bas = bas.replace(tzinfo=ZoneInfo(e.get("saat_dilimi") or ortam("SAAT_DILIMI", "Europe/Istanbul")))
        cakisan = servis.events().list(
            calendarId="primary", timeMin=bas.isoformat(), timeMax=(bas + timedelta(minutes=1)).isoformat(),
            singleEvents=True, maxResults=25
        ).execute().get("items", [])
        for o in cakisan:  # tüm gün / uzun etkinlikler de çakışır; yalnızca başlangıcı aynı olanlar sayılır
            o_bas = o.get("start", {}).get("dateTime")
            if (o.get("extendedProperties", {}).get("private", {}).get("asistan_anahtar") and o_bas
                    and datetime.fromisoformat(o_bas.replace("Z", "+00:00")) == bas):
                print(f"Aynı saatte asistan etkinliği var, atlandı: {e['baslik']}")
                return None
    dilim = e.get("saat_dilimi") or ortam("SAAT_DILIMI", "Europe/Istanbul")
    govde = {
        "summary": e["baslik"],
        "location": e.get("konum", ""),
        "description": (e.get("aciklama") or "") + "\n\n[Asistan tarafından eklendi]",
        "start": zaman_alani(e["baslangic"], dilim),
        "end": zaman_alani(bitis_hesapla(e), dilim),
        "extendedProperties": {"private": {"asistan_anahtar": anahtar}},
        "reminders": {"useDefault": True},
    }
    sonuc = servis.events().insert(calendarId="primary", body=govde).execute()
    print(f"📅 Eklendi: {e['baslik']} @ {e['baslangic']}")
    return {"baslik": e["baslik"], "baslangic": e["baslangic"], "link": sonuc.get("htmlLink")}


def onayla(numaralar: list[int]) -> int:
    bekleyen = onay_oku()
    kovalar = mail_kovalari()
    servis, kalan, eklenen = servis_al(), [], []
    for e in bekleyen:
        if e["no"] in numaralar:
            temiz = {k: v for k, v in e.items() if k != "no"}
            gecerli, neden = (hive_etkinlik_dogrula(temiz) if temiz.get("kaynak_kova") == "hive"
                              else etkinlik_dogrula(temiz, set(kovalar)))
            if gecerli and (sonuc := ekle(servis, temiz)):
                eklenen.append(sonuc)
            elif not gecerli:
                print(f"Reddedildi ({neden}): {e['baslik']}")
        else:
            kalan.append(e)
    onay_yaz(kalan)
    json_yaz("etkinlik", {"eklenen": eklenen}, f"{bugun()}-onaylanan")
    return 0


def hive_oner(ham: str) -> int:
    """Hive Mind'ın takvim önerisi: doğrulanır, ASLA eklenmez; yalnız onay listesine girer ("ekle N" ile eklenir).
    Çıktının son satırı JSON: {"durum": "bekliyor"|"reddedildi"|"zaten_var", "no"?, "neden"?}."""
    try:
        e = json.loads(ham)
    except ValueError:
        e = None
    if not isinstance(e, dict):
        print(json.dumps({"durum": "reddedildi", "neden": "JSON değil"}, ensure_ascii=False))
        return 1
    e["kaynak_kova"] = "hive"   # kaynak koddan; öneri sahibinin iddiası ezilir
    e.pop("no", None)
    gecerli, neden = hive_etkinlik_dogrula(e)
    if not gecerli:
        print(json.dumps({"durum": "reddedildi", "neden": neden}, ensure_ascii=False))
        return 1
    bekleyen = onay_oku()
    if any(anahtar_uret(b) == anahtar_uret(e) for b in bekleyen):
        print(json.dumps({"durum": "zaten_var"}, ensure_ascii=False))
        return 0
    no = max([b["no"] for b in bekleyen], default=0) + 1
    onay_yaz([*bekleyen, {**e, "no": no}])
    print(json.dumps({"durum": "bekliyor", "no": no}, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Etkinlikleri doğrula ve takvime ekle")
    ap.add_argument("dosya", nargs="?")
    ap.add_argument("--deneme", action="store_true", help="eklemeden sadece ne olacağını göster")
    ap.add_argument("--onayla", nargs="+", type=int, metavar="NO", help="onay bekleyen etkinlikleri ekle")
    ap.add_argument("--hive", metavar="JSON", help="Hive Mind önerisini (tek etkinlik, JSON metni) onay listesine ekle")
    arg = ap.parse_args()

    if arg.onayla:
        return onayla(arg.onayla)
    if arg.hive:
        return hive_oner(arg.hive)

    yol = Path(arg.dosya) if arg.dosya else VERI / "ajan" / "posta" / f"{bugun()}-etkinlik.json"
    if not yol.exists():
        print("Etkinlik dosyası yok, atlandı.")
        return 0
    adaylar = [e for e in json_oku(yol) if e.get("baslangic")]
    kovalar = mail_kovalari()

    otomatik, bekleyen, reddedilen = [], onay_oku(), []
    sonraki_no = max([b["no"] for b in bekleyen], default=0) + 1
    for e in adaylar:
        e.pop("no", None)
        e["kaynak_kova"] = kovalar.get(e.get("mail_id"), "bilinmiyor")  # LLM'in iddiası EZİLİR
        gecerli, neden = etkinlik_dogrula(e, set(kovalar))
        if not gecerli:
            reddedilen.append({"baslik": str(e.get("baslik"))[:150], "neden": neden})
        elif e["kaynak_kova"] == "persona":
            otomatik.append(e)
        elif not any(anahtar_uret(b) == anahtar_uret(e) for b in bekleyen):
            bekleyen.append({**e, "no": sonraki_no})
            sonraki_no += 1

    eklenen = []
    if arg.deneme:
        for e in otomatik:
            print(f"[deneme] otomatik eklenecek: {e['baslik']} @ {e['baslangic']}")
    elif otomatik:
        servis = servis_al()
        eklenen = [s for e in otomatik if (s := ekle(servis, e))]
    for r in reddedilen:
        print(f"Reddedildi ({r['neden']}): {r['baslik']}")
    print(f"Onay bekleyen: {len(bekleyen)}")

    if not arg.deneme:
        onay_yaz(bekleyen)
        json_yaz("etkinlik", {"eklenen": eklenen, "onay_bekleyen": bekleyen, "reddedilen": reddedilen},
                 f"{bugun()}-sonuc")
    return 0


if __name__ == "__main__":
    sys.exit(main())
