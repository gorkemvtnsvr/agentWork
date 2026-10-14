"""Günlük brifingi ajan çıktılarından KODLA birleştirir (0 token).

Brifingi model yazmaz. Böylece mail kaynaklı bir enjeksiyon Telegram mesajını ele geçiremez.
Mail özetlerinin kategorisi (persona/Claude/okul/önemli) LLM'den değil, veriden okunur.
Çıktılar:
  veri/rapor/<tarih>-telegram.md      → telegram_bot.py gonder --dosya (PARCA satırlarından ayrı mesajlara bölünür)
  $VAULT_PATH/Asistan/Günlük/<tarih>.md
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from guvenlik import LINK, adres_eslesir, adresler, metin_temizle, supheli_tespit
from ortak import AYARLAR, VERI, bugun, json_oku, ortam, yaml_oku

TOPLAM_SINIR = 15000   # telegram_bot.py bunu 4096'lık parçalara böler
GUNDEM_SINIRI = 6000
# Görünmez ayırıcı (U+2063): metin_temizle Cf karakterlerini sildiği için mail/web içeriği bunu taklit edemez
PARCA = "⁣"
# Web metni takvim bölümünün satırlarını ("❓ [1] ...", "✅ eklendi", "ekle 1 2") taklit edemesin
ONAY_TAKLIDI = re.compile(r"[\s\-*>#•·]*(❓|✅|eklemek\s+için|ekle(\s+\d+)+\b)", re.I)  # markdown önekleri dahil
GRUPLAR = (("persona", "🎓 Software Persona"), ("claude", "🧠 Claude / Anthropic mailleri"),
           ("okul", "🏫 Okul"), ("onemli", "📨 Diğer önemli"))


def oku(yol: Path, varsayilan=None):
    if not yol.exists():
        return varsayilan
    return json_oku(yol) if yol.suffix == ".json" else yol.read_text(encoding="utf-8").strip()


def guvenli_metin(metin: str, sinir: int) -> str:
    """Mailden türemiş metni Telegram'a hazırlar: talimat kalıbı varsa gizler, linkleri alan adına indirger.

    Tek satıra indirir: içerikteki satır sonu sahte bir brifing satırı ("✅ eklendi: ...") açamaz.
    """
    metin = re.sub(r"\s+", " ", metin_temizle(str(metin))).strip()
    if supheli_tespit(metin, "")["enjeksiyon"]:
        return "[gizlendi: şüpheli içerik]"
    metin = LINK.sub(lambda m: f"(link: {urlparse(m.group(0) if '://' in m.group(0) else 'https://' + m.group(0)).hostname})",
                     metin)
    return metin[:sinir]


BOLUMLER = {"posta": "📧", "arastirma": "🤖", "sosyal": "📣"}   # tek ajan turunda gönderilen bölümün başı


def ozet_suz(metin: str, sinir: int) -> str:
    """Web ajanlarının özetleri: linkler korunur, talimat kalıbı veya takvim onay satırı taklidi gizlenir."""
    satirlar = [("[gizlendi: şüpheli içerik]" if supheli_tespit(s, "")["enjeksiyon"] or ONAY_TAKLIDI.match(s) else s)
                for s in metin_temizle(metin).splitlines()]
    return "\n".join(satirlar)[:sinir]


def gundem_numarala(metin: str) -> str:
    """Altında "Kaynak:" satırı olan her paragrafa sıra numarası verir (Telegram'da "3'ü konuşalım" için).

    Numarayı model değil kod verir; sohbet ajanı aynı numaralı kopyayı veri/gundem/<tarih>.md'den okur.
    """
    satirlar, no = metin.splitlines(), 0
    for i, satir in enumerate(satirlar[:-1]):
        if satir.strip() and not satir.lstrip().lower().startswith("kaynak:") \
                and satirlar[i + 1].lstrip().lower().startswith("kaynak:"):
            no += 1
            satirlar[i] = f"{no}. {satir}"
    return "\n".join(satirlar)


def gorevler(tarih: str) -> list[str]:
    satirlar = []
    for yol in (AYARLAR / "gunluk_gorevler.md", AYARLAR / "gorevler" / f"{tarih}.md"):
        metin = oku(yol, "")
        satirlar += [re.sub(r"^- \[.\]\s*", "", s).strip() for s in metin.splitlines() if s.startswith("- [")]
    return satirlar


def stoaci_soz(tarih: str) -> str:
    """Güne göre sırayla bir söz seçer; aynı gün hep aynı söz gelir."""
    sozler = [s[2:].strip() for s in oku(AYARLAR / "stoaci_sozler.md", "").splitlines() if s.startswith("- ")]
    return sozler[date.fromisoformat(tarih).toordinal() % len(sozler)] if sozler else ""


GUNLER = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


def rutin_bolumu(tarih: str) -> list[str]:
    """Karbonhidrat döngüsü ve antrenman günü ayarlar/rutin.yaml'dan kodla hesaplanır."""
    try:
        rutin = yaml_oku("rutin.yaml") or {}
    except FileNotFoundError:
        return []
    gun = date.fromisoformat(tarih)
    istisna = (rutin.get("istisnalar") or {}).get(tarih) or {}
    b = []
    beslenme = rutin.get("beslenme") or {}
    dongu = beslenme.get("dongu") or []
    if dongu and beslenme.get("baslangic"):
        fark = (gun - date.fromisoformat(str(beslenme["baslangic"]))).days
        bugun_ne, yarin_ne = dongu[fark % len(dongu)], dongu[(fark + 1) % len(dongu)]
        b.append(f"🥩 Beslenme: {istisna.get('beslenme', bugun_ne)} (yarın: {yarin_ne})")
    antrenman = istisna.get("antrenman") or (rutin.get("antrenman") or {}).get(GUNLER[gun.weekday()])
    b.append(f"🏋️ Antrenman: {antrenman}" if antrenman else "🏋️ Antrenman yok, dinlenme günü")
    return b


def takvim_bugun(tarih: str) -> list[str]:
    """Google Takvim'den bugünün etkinliklerini SALT-OKUMA ile listeler (eğitimler dahil).

    Davetiyeler takvime dışarıdan düşebildiği için başlıklar güvenilmeyen veri gibi süzülür.
    """
    try:
        from takvim_ekle import servis_al
        olaylar = servis_al().events().list(
            calendarId="primary", timeMin=f"{tarih}T00:00:00+03:00", timeMax=f"{tarih}T23:59:59+03:00",
            singleEvents=True, orderBy="startTime", maxResults=15).execute().get("items", [])
    except Exception as hata:
        print(f"UYARI takvim okunamadı: {type(hata).__name__}", file=sys.stderr)
        return []
    satirlar = []
    for o in olaylar:
        bas = o.get("start", {})
        saat = bas["dateTime"][11:16] if "dateTime" in bas else "tüm gün"
        satirlar.append(f"🕒 {saat} {guvenli_metin(o.get('summary', '(başlıksız)'), 100)}")
    return satirlar


def kategori(m: dict, claude_listesi: list[str]) -> str:
    """Kategori VERİDEN gelir: kova, gerçek gönderici adresi ve hesap."""
    if m["kova"] == "persona":
        return "persona"
    gonderen = adresler(m.get("kimden", ""))
    if any(adres_eslesir(a, k) for a in gonderen for k in claude_listesi):
        return "claude"
    if m.get("hesap", "").endswith("@marun.edu.tr"):
        return "okul"
    return "onemli"


def talimat(m: dict) -> str:
    return (m.get("talimat") or {}).get("sinif", "yok")


def mail_bolumu(t: str, mailler: list[dict], claude_listesi: list[str]) -> list[str]:
    """Analistin içerik özetlerini kod doğrulayıp gruplar. Özet yoksa persona/Claude maillerinin konusu yazılır."""
    sozluk = {m["id"]: m for m in mailler if m["kova"] not in ("supheli", "gereksiz")}
    ozetler = oku(VERI / "ajan" / "posta" / f"{t}-mail-ozet.json", []) or []
    gruplar: dict[str, list[str]] = {ad: [] for ad, _ in GRUPLAR}
    islenen = set()
    for o in ozetler if isinstance(ozetler, list) else []:
        m = sozluk.get(o.get("mail_id")) if isinstance(o, dict) else None
        if not m or m["id"] in islenen:
            continue  # bilinmeyen id veya şüpheli/gereksiz mail: yok sayılır
        islenen.add(m["id"])
        konu = guvenli_metin(m.get("konu", ""), 90)
        satir = f"• {konu}\n  {guvenli_metin(str(o.get('ozet', '')), 500)}"
        if talimat(m) == "zararli":
            satir += "\n  ⚠️ olası oltalama: içindeki isteği yapma"
        elif o.get("talep"):
            satir += f"\n  📝 Talep: {guvenli_metin(str(o['talep']), 200)}"
        gruplar[kategori(m, claude_listesi)].append(satir)
    for m in sozluk.values():  # analist çalışmadıysa en azından konu görünsün
        grup = kategori(m, claude_listesi)
        if m["id"] not in islenen and grup in ("persona", "claude"):
            gruplar[grup].append(f"• {guvenli_metin(m.get('konu', ''), 90)} (özet yok)")
    b = []
    for ad, baslik in GRUPLAR:
        if gruplar[ad]:
            b += ["", baslik, *gruplar[ad][:10]]
    return b


def main() -> int:
    ap = argparse.ArgumentParser(description="Günlük brifingi oluştur")
    ap.add_argument("--tarih", default=bugun())
    ap.add_argument("--bolum", choices=tuple(BOLUMLER), help="tek ajan turu: yalnız bu bölüm veri/rapor/<tarih>-<bolum>.md")
    arg = ap.parse_args()
    t = arg.tarih

    posta = oku(VERI / "posta" / f"{t}.json", {"ozet": {}, "mailler": [], "hatalar": []})
    aksiyonlar = sorted(oku(VERI / "ajan" / "posta" / f"{t}-aksiyonlar.json", []) or [], key=lambda a: a.get("oncelik", 3))
    takvim = oku(VERI / "etkinlik" / f"{t}-sonuc.json", {}) or {}
    haber = oku(VERI / "ajan" / "web" / f"{t}-haber-ozet.md", "")
    haber_ham = oku(VERI / "haber" / f"{t}.json", {}) or {}
    claude_listesi = yaml_oku("hesaplar.yaml").get("claude_gondericiler") or []
    mailler = posta["mailler"]
    zararli = [m for m in mailler if m["kova"] == "supheli"]
    oltalama = [m for m in mailler if m["kova"] not in ("supheli", "gereksiz") and talimat(m) == "zararli"]
    talep_sayisi = sum(1 for m in mailler if m["kova"] not in ("supheli", "gereksiz") and talimat(m) == "talep")
    ozet = posta.get("ozet", {})

    b = [f"☀️ {t} Günlük Brifing"]
    soz = stoaci_soz(t)
    if soz:
        b += ["", f"🏛️ {soz}"]
    b += ["", f"🗓️ Bugün: {GUNLER[date.fromisoformat(t).weekday()]}", *rutin_bolumu(t), *takvim_bugun(t)]
    b += ["", "📌 Yapılacaklar"]
    for a in aksiyonlar:
        son = f" (son: {guvenli_metin(str(a['son_tarih']), 30)})" if a.get("son_tarih") else ""
        isaret = {1: "🔴", 2: "🟡"}.get(a.get("oncelik"), "⚪")
        b.append(f"{isaret} {guvenli_metin(str(a.get('is', '')), 160)}{son}")
    b += [f"▫️ {g}" for g in gorevler(t)]

    eklenen, bekleyen = takvim.get("eklenen", []), takvim.get("onay_bekleyen", [])
    takvim_bas = len(b)
    if eklenen or bekleyen:
        b += ["", "📅 Takvim"]
        b += [f"✅ eklendi: {guvenli_metin(e['baslik'], 100)} — {e['baslangic'][:16].replace('T', ' ')}"
              for e in eklenen]
        b += [f"❓ [{e['no']}] {guvenli_metin(e['baslik'], 100)} — {e['baslangic'][:16].replace('T', ' ')}"
              for e in bekleyen]
        if bekleyen:
            b.append("Eklemek için cevapla: ekle <no> (örn. ekle 1 2)")
    takvim_satirlari = b[takvim_bas:]   # tek posta turunda "ekle N" sorusu da gitsin

    # --- 2. mesaj: posta ---
    b += [PARCA, f"📧 Posta: {sum(ozet.values())} yeni · persona {ozet.get('persona', 0)} · önemli {ozet.get('onemli', 0)}"
                 f" · belirsiz {ozet.get('belirsiz', 0)} · gereksiz {ozet.get('gereksiz', 0)}"]
    if talep_sayisi:
        b.append(f"📝 Senden bir şey isteyen mail: {talep_sayisi}")
    b += mail_bolumu(t, mailler, claude_listesi)
    if zararli or oltalama:
        b += ["", "🛡️ Talimat refleksi"]
    for m in zararli[:5]:  # savunma derinliği: veride ne olursa olsun saldırgan metni taşınmaz
        kimden = ", ".join(adresler(m.get("kimden", "")))[:60] or "(adres yok)"
        konu = m.get("konu", "")
        konu = "[gizlendi]" if supheli_tespit(konu, "")["enjeksiyon"] else guvenli_metin(konu, 60)
        b.append(f"⛔ zararlı (engellendi): {kimden} — {konu} ({m.get('neden', '').split(':')[0][:60]})")
    for m in oltalama[:5]:
        kimden = ", ".join(adresler(m.get("kimden", "")))[:60] or "(adres yok)"
        b.append(f"⚠️ olası oltalama: {kimden} — {guvenli_metin(m.get('konu', ''), 60)}")
    if posta.get("hatalar"):
        b.append("❗ okunamayan hesap: " + "; ".join(h.split(":")[0] for h in posta["hatalar"]))

    # --- 3. mesaj: gündem ---
    if haber:
        gundem = gundem_numarala(ozet_suz(haber, GUNDEM_SINIRI))
        b += [PARCA, "🤖 Gündem", "", gundem]
        (VERI / "gundem").mkdir(parents=True, exist_ok=True)  # sohbet ajanı (web bölmesi) buradan okur
        (VERI / "gundem" / f"{t}.md").write_text(gundem, encoding="utf-8")
    elif haber_ham.get("ogeler") == []:
        b += [PARCA, "🤖 Gündem: yeni haber yok"]
    # --- 4. mesaj: sosyal (X/LinkedIn, Apify; sosyal-izci süzdü). SEF.md: bağlanınca söz edilir ---
    sosyal = oku(VERI / "ajan" / "web" / f"{t}-sosyal-ozet.md", "")
    if sosyal:
        b += [PARCA, "📣 Sosyal: kim ne yapıyor", "", ozet_suz(sosyal, 1200)]
    haftalik = oku(VERI / "ajan" / "web" / f"{t}-haftalik-ozet.md", "")
    if haftalik:
        b += [PARCA, "🗓️ Haftalık değerlendirme", ozet_suz(haftalik, 1500)]

    telegram = "\n".join(b)[:TOPLAM_SINIR]
    rapor = VERI / "rapor"
    rapor.mkdir(parents=True, exist_ok=True)
    (rapor / f"{t}-telegram.md").write_text(telegram, encoding="utf-8")
    if arg.bolum:   # Ajan Ofisi'nden tek ajan turu: yalnız o bölüm gönderilir
        bas = BOLUMLER[arg.bolum]
        # TOPLAM_SINIR kesmesinden önceki metinden: sondaki bölüm kırpılmasın
        parca = next((p for p in "\n".join(b).split(f"\n{PARCA}\n") if p.lstrip().startswith(bas)), "")
        parca = parca or f"{bas} Bugün bu bölüm için yeni içerik çıkmadı."
        if arg.bolum == "posta" and takvim_satirlari:
            parca = parca + "\n" + "\n".join(takvim_satirlari)
        (rapor / f"{t}-{arg.bolum}.md").write_text(parca[:TOPLAM_SINIR], encoding="utf-8")

    okunur = telegram.replace(PARCA, "")
    kasa = ortam("VAULT_PATH")
    if kasa:
        gunluk = Path(kasa) / "Asistan" / "Günlük"
        gunluk.mkdir(parents=True, exist_ok=True)
        baglantilar = "\n".join(f"- [[{ad}]]" for ad in (f"Mailler/{t}-persona", f"Araştırma/{t}", f"Tasarruf/{t}"))
        (gunluk / f"{t}.md").write_text(
            f"---\ntarih: {t}\ntur: gunluk-brifing\n---\n\n{okunur}\n\n## Detaylı notlar\n{baglantilar}\n",
            encoding="utf-8")
    print(okunur)
    return 0


if __name__ == "__main__":
    sys.exit(main())
