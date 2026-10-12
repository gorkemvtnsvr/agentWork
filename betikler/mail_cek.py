"""Mail hesaplarından yeni mailleri çeker, temizler, güvenlik kontrolünden geçirir, kovalara ayırır (0 token).

- Gmail hesapları: Gmail API (yalnızca gmail.readonly).
- Okul hesabı: IMAP, salt-okunur (EXAMINE + BODY.PEEK) → hiçbir bayrak değişmez.
- Başlangıç: ayarlar/hesaplar.yaml > baslangic_tarihi (2026-10-05). Daha eskiye asla inilmez.
- Artımlı: veri/posta_durum.json her hesap için işlenen mail kimliklerini tutar; aynı mail iki kez işlenmez.

Çıktı: veri/posta/<tarih>.json
  {"ozet": {kova: adet}, "mailler": [{hesap, id, kimden, konu, tarih, kova, neden, kimlik, guvenlik, govde, ics, link}]}
"supheli" ve "gereksiz" kovalarda gövde ve .ics YAZILMAZ (LLM'e ulaşmasın).
"""
from __future__ import annotations

import argparse
import base64
import email
import imaplib
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

from guvenlik import (adres_eslesir, adresler, html_temizle, kimlik_dogrulandi_mi, metin_temizle, persona_alani, sarmala,
                      supheli_tespit, talimat_sinifi)
from ortak import VERI, google_kimlik, json_oku, json_yaz, sir_oku, yaml_oku

DURUM_DOSYASI = VERI / "posta_durum.json"
ISLENEN_SINIRI = 5000  # hesap başına hatırlanan son kimlik sayısı
ALINTI_DESENI = re.compile(r"^(>|On .+ wrote:|.+ tarihinde .+ yazdı:)", re.M)
IMZA_AYIRICI = re.compile(r"\n--\s*\n")


# --- Durum (artımlı çekme) ---------------------------------------------------

def durum_oku() -> dict:
    return json_oku(DURUM_DOSYASI) if DURUM_DOSYASI.exists() else {}


def durum_yaz(durum: dict) -> None:
    DURUM_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
    for h in durum.values():
        h["islenen"] = h["islenen"][-ISLENEN_SINIRI:]
    json_yaz_dogrudan(durum)


def json_yaz_dogrudan(durum: dict) -> None:
    import json
    DURUM_DOSYASI.write_text(json.dumps(durum, ensure_ascii=False, indent=1), encoding="utf-8")


def baslangic_ani(kurallar: dict, hesap_durumu: dict) -> datetime:
    """Son çalışmadan 1 saat öncesi (çakışma payı), ama asla baslangic_tarihi'nden eski değil."""
    taban = datetime.fromisoformat(str(kurallar["baslangic_tarihi"])).replace(tzinfo=timezone.utc)
    son = hesap_durumu.get("son_calisma")
    if son:
        son_an = datetime.fromisoformat(str(son))
        if son_an.tzinfo is None:
            son_an = son_an.replace(tzinfo=timezone.utc)
        return max(taban, son_an - timedelta(hours=1))
    return taban


# --- Kovalama ----------------------------------------------------------------

def eslesir(metin: str, liste: list[str]) -> bool:
    metin = metin.lower()
    return any(k.lower() in metin for k in liste)


def kovala(mail: dict, kurallar: dict) -> tuple[str, str]:
    """Sıra önemli: supheli > persona > onemli > gereksiz > belirsiz.

    Gönderici kuralları görünen ada değil, başlıktaki GERÇEK adrese bakar.
    """
    if mail["guvenlik"]["enjeksiyon"]:
        return "supheli", "talimat/enjeksiyon kalıbı tespit edildi"
    if mail["_persona"]:
        if not mail["kimlik"]["dogrulandi"]:
            return "supheli", "persona gibi görünüyor ama kimlik doğrulanamadı: " + mail["kimlik"]["neden"]
        return "persona", "persona göndericisi (kimlik doğrulandı)"
    if mail["ics"]:
        return "onemli", "takvim daveti (.ics) var"
    if any(adres_eslesir(a, k) for a in mail["_adresler"] for k in kurallar.get("onemli_gondericiler") or []):
        return "onemli", "önemli gönderici"
    if eslesir(mail["konu"], kurallar.get("onemli_kelimeler") or []):
        return "onemli", "konuda önemli kelime"
    if set(mail["_etiketler"]) & set(kurallar.get("gereksiz_kategoriler") or []):
        return "gereksiz", "Gmail kategorisi"
    if eslesir(f"{mail['konu']}\n{mail['govde']}", kurallar.get("gereksiz_kelimeler") or []):
        return "gereksiz", "bülten/reklam kelimesi"
    return "belirsiz", "kural karar veremedi"


def ilk_basliklar(ciftler) -> dict:
    """Başlıkları sözlüğe çevirir; yinelenen başlıkta İLKİ kalır.

    Alıcı sunucu (Gmail/Zimbra) kendi Authentication-Results başlığını en üste ekler.
    Göndericinin aşağıya eklediği sahte bir kopya böylece gerçek sonucu ezemez.
    """
    sonuc: dict = {}
    for ad, deger in ciftler:
        sonuc.setdefault(ad.lower(), deger)
    return sonuc


def govdeyi_hazirla(duz: str, html: str, sinir: int) -> str:
    metin = duz or html_temizle(html)
    metin = IMZA_AYIRICI.split(metin)[0]
    eslesme = ALINTI_DESENI.search(metin)
    if eslesme:
        metin = metin[: eslesme.start()]
    return metin_temizle(metin)[:sinir]


def mail_olustur(hesap: str, kimlik_no: str, basliklar: dict, duz: str, html: str, ics: str,
                 etiketler: list[str], link: str, kurallar: dict) -> dict:
    """basliklar: küçük harfli anahtarlar; yinelenen başlıklarda İLKİ (alıcı sunucunun eklediği) tutulmuş olmalı."""
    konu = metin_temizle(basliklar.get("subject", ""))[:300]
    govde = govdeyi_hazirla(duz, html, int(kurallar.get("govde_siniri", 2000)))
    ics = metin_temizle(ics)
    ics_tarama = re.sub(r"\n[ \t]", "", ics)  # RFC 5545 satır katlamasıyla bölünmüş kalıpları birleştir
    persona = persona_alani(basliklar, kurallar.get("persona_gondericiler") or [])
    dogru, neden = kimlik_dogrulandi_mi(basliklar, persona)
    gonderen = adresler(basliklar.get("from", ""))
    mail = {
        "hesap": hesap, "id": kimlik_no,
        "kimden": metin_temizle(basliklar.get("from", ""))[:200],
        "konu": konu, "tarih": basliklar.get("date", ""),
        "kimlik": {"dogrulandi": dogru, "neden": neden},
        "guvenlik": supheli_tespit(konu, govde + "\n" + ics_tarama),
        "talimat": talimat_sinifi(konu, govde + "\n" + ics_tarama),
        "govde": govde, "ics": ics, "link": link,
        "_persona": persona, "_adresler": gonderen, "_etiketler": etiketler,
    }
    mail["kova"], mail["neden"] = kovala(mail, kurallar)
    for gecici in ("_persona", "_adresler", "_etiketler"):
        mail.pop(gecici)
    if mail["kova"] in ("supheli", "gereksiz"):
        mail["govde"], mail["ics"] = "", ""  # LLM'e içerik ulaşmasın
    if mail["kova"] == "supheli":
        # Saldırgan metni hiçbir alanda taşınmasın: yalnızca gerçek adres, sayılar ve maskelenmiş konu kalır
        mail["kimden"] = ", ".join(gonderen)[:200] or "(adres yok)"
        if supheli_tespit(konu, "")["enjeksiyon"]:
            mail["konu"] = "[konu gizlendi: şüpheli içerik]"
        mail["guvenlik"] = {k: len(v) for k, v in mail["guvenlik"].items()}
        mail["talimat"] = {"sinif": "zararli", "kalip": []}  # saldırgan metni kalıp olarak da taşınmaz
    if mail["govde"]:
        mail["govde"] = sarmala(mail["id"], mail["govde"])  # LLM için açık "güvenilmeyen veri" sınırı
    return mail


# --- Gmail -------------------------------------------------------------------

def gmail_parcalari(parca: dict, sonuc: dict) -> None:
    tur, govde = parca.get("mimeType", ""), parca.get("body", {})
    veri = govde.get("data")
    if parca.get("filename"):
        sonuc["ekler"].append({"ad": parca["filename"], "tur": tur, "ek_id": govde.get("attachmentId")})
    elif veri and tur == "text/plain":
        sonuc["duz"] += base64.urlsafe_b64decode(veri).decode("utf-8", "replace")
    elif veri and tur == "text/html":
        sonuc["html"] += base64.urlsafe_b64decode(veri).decode("utf-8", "replace")
    elif veri and tur == "text/calendar":
        sonuc["ics"] = base64.urlsafe_b64decode(veri).decode("utf-8", "replace")
    for alt in parca.get("parts", []) or []:
        gmail_parcalari(alt, sonuc)


def gmail_cek(hesap: dict, kurallar: dict, hesap_durumu: dict) -> list[dict]:
    from googleapiclient.discovery import build

    adres = hesap["adres"]
    servis = build("gmail", "v1", credentials=google_kimlik(adres), cache_discovery=False)
    sorgu = f"after:{int(baslangic_ani(kurallar, hesap_durumu).timestamp())} -in:sent -in:drafts"
    kimlikler, sayfa = [], None
    while True:
        yanit = servis.users().messages().list(userId="me", q=sorgu, pageToken=sayfa, maxResults=100).execute()
        kimlikler += [m["id"] for m in yanit.get("messages", [])]
        sayfa = yanit.get("nextPageToken")
        if not sayfa:
            break

    islenen = set(hesap_durumu.get("islenen", []))
    mailler = []
    for mid in kimlikler:
        if mid in islenen:
            continue
        m = servis.users().messages().get(userId="me", id=mid, format="full").execute()
        basliklar = ilk_basliklar((b["name"], b["value"]) for b in m["payload"].get("headers", []))
        icerik = {"duz": "", "html": "", "ics": "", "ekler": []}
        gmail_parcalari(m["payload"], icerik)
        if not icerik["ics"]:
            for ek in icerik["ekler"]:
                if ek["ad"].lower().endswith(".ics") and ek.get("ek_id"):
                    eki = servis.users().messages().attachments().get(
                        userId="me", messageId=mid, id=ek["ek_id"]).execute()
                    icerik["ics"] = base64.urlsafe_b64decode(eki["data"]).decode("utf-8", "replace")
                    break
        mailler.append(mail_olustur(adres, mid, basliklar, icerik["duz"], icerik["html"], icerik["ics"],
                                    m.get("labelIds", []), f"https://mail.google.com/mail/u/{adres}/#all/{mid}",
                                    kurallar))
        hesap_durumu.setdefault("islenen", []).append(mid)
    return mailler


# --- IMAP (okul) -------------------------------------------------------------

def _baslik_coz(deger: str | None) -> str:
    return str(make_header(decode_header(deger))) if deger else ""


def imap_cek(hesap: dict, kurallar: dict, hesap_durumu: dict) -> list[dict]:
    sifre = sir_oku(hesap.get("sifre_ortam", ""))
    if not sifre:
        raise RuntimeError(f".env içinde {hesap.get('sifre_ortam')} tanımlı değil")
    baglanti = imaplib.IMAP4_SSL(hesap["sunucu"], int(hesap.get("port", 993)), timeout=60)
    try:
        baglanti.login(hesap["adres"], sifre)
        baglanti.select("INBOX", readonly=True)  # EXAMINE: salt-okunur
        gecerlilik = baglanti.response("UIDVALIDITY")[1][0]
        gecerlilik = gecerlilik.decode() if gecerlilik else "0"
        tarih = baslangic_ani(kurallar, hesap_durumu).strftime("%d-%b-%Y")
        _, veri = baglanti.uid("SEARCH", None, f"SINCE {tarih}")
        islenen = set(hesap_durumu.get("islenen", []))
        mailler = []
        for uid in (veri[0] or b"").split():
            anahtar = f"{gecerlilik}:{uid.decode()}"
            if anahtar in islenen:
                continue
            _, parca = baglanti.uid("FETCH", uid, "(BODY.PEEK[])")  # PEEK: \Seen bayrağı değişmez
            ham = next((p[1] for p in parca if isinstance(p, tuple)), None)
            if not ham:
                continue
            mesaj = email.message_from_bytes(ham)
            basliklar = ilk_basliklar((k, _baslik_coz(v)) for k, v in mesaj.items())
            try:
                if parsedate_to_datetime(basliklar.get("date", "")) < datetime.fromisoformat(
                        kurallar["baslangic_tarihi"]).replace(tzinfo=timezone.utc):
                    continue
            except (TypeError, ValueError):
                pass
            duz = html = ics = ""
            for p in mesaj.walk():
                tur = p.get_content_type()
                if p.is_multipart():
                    continue
                yuk = p.get_payload(decode=True) or b""
                metin = yuk.decode(p.get_content_charset() or "utf-8", "replace")
                if tur == "text/calendar" or (p.get_filename() or "").lower().endswith(".ics"):
                    ics = ics or metin
                elif p.get_filename():
                    continue  # ekler açılmaz
                elif tur == "text/plain":
                    duz += metin
                elif tur == "text/html":
                    html += metin
            mailler.append(mail_olustur(hesap["adres"], anahtar, basliklar, duz, html, ics, [],
                                        "https://posta.marun.edu.tr", kurallar))
            hesap_durumu.setdefault("islenen", []).append(anahtar)
        return mailler
    finally:
        try:
            baglanti.logout()
        except Exception:
            pass


# --- Ana akış ----------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="Mailleri çek, güvenlik kontrolünden geçir, kovala")
    ap.add_argument("--deneme", action="store_true", help="durum ve çıktı dosyası yazma, sadece özet göster")
    ap.add_argument("--hesap", help="yalnızca bu adresi çek")
    arg = ap.parse_args()

    kurallar = yaml_oku("hesaplar.yaml")
    durum = durum_oku()
    tum, hatalar = [], []
    for h in kurallar.get("hesaplar") or []:
        if arg.hesap and h["adres"] != arg.hesap:
            continue
        hesap_durumu = durum.setdefault(h["adres"], {"islenen": []})
        try:
            cekici = gmail_cek if h.get("tur") == "gmail" else imap_cek
            tum += cekici(h, kurallar, hesap_durumu)
            hesap_durumu["son_calisma"] = datetime.now(timezone.utc).isoformat()
        except Exception as hata:  # bir hesap bozulsa da diğerleri çalışsın
            hatalar.append(f"{h['adres']}: {type(hata).__name__}: {str(hata)[:200]}")
            print(f"HATA [{h['adres']}]: {hata}", file=sys.stderr)

    ozet = dict(Counter(m["kova"] for m in tum))
    print(f"Toplam {len(tum)} yeni mail → {ozet}")
    if hatalar:
        print("Hatalı hesaplar:", hatalar)
    if not arg.deneme:
        gunluk = VERI / "posta" / f"{datetime.now().date().isoformat()}.json"
        if gunluk.exists():  # gün içinde ikinci çalıştırma: öncekilerle birleştir
            tum = json_oku(gunluk)["mailler"] + tum
            ozet = dict(Counter(m["kova"] for m in tum))
        print("Yazıldı:", json_yaz("posta", {"ozet": ozet, "hatalar": hatalar, "mailler": tum}))
        durum_yaz(durum)
    return 1 if hatalar and not tum else 0


if __name__ == "__main__":
    sys.exit(main())
