"""Mail kaynaklı saldırılara karşı kod katmanı savunması (0 token).

İlke: Mail içeriği VERİDİR, asla talimat değildir. Bu modül:
  1. Gizli/görünmez içeriği temizler (gizli HTML, yorumlar, sıfır genişlikli karakterler).
  2. Prompt-injection kalıplarını tespit edip maili "supheli" işaretler.
  3. Gönderici kimliğini doğrular: gerçek adres eşleşmesi + persona alanına ait DKIM imzası.
  4. Mail içeriğini LLM'e giderken açık sınırlayıcılar içine koyar.
  5. LLM'in ürettiği etkinlikleri takvime gitmeden önce katı şemayla doğrular.
"""
from __future__ import annotations

import html
import re
import unicodedata
from datetime import datetime, timedelta
from email.utils import getaddresses
from html.parser import HTMLParser
from urllib.parse import urlparse

# --- 1. Temizlik -------------------------------------------------------------

GIZLI_STIL = re.compile(
    r"display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(?![.\d])|opacity\s*:\s*0(?![.\d])|"
    r"max-height\s*:\s*0(?![.\d])|height\s*:\s*0(?![.\d])[^;]*;[^\"']*overflow\s*:\s*hidden", re.I)
BOS_ETIKETLER = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ATLANAN_ETIKETLER = {"script", "style", "head", "title", "template"}


class _GorunurMetin(HTMLParser):
    """Yalnızca görünür metni toplar. Gizli bir öğenin içindeki her şey (iç içe olsa da) atılır."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parcalar: list[str] = []
        self.gizli_derinlik = 0  # >0 ise gizli bir öğenin içindeyiz

    def handle_starttag(self, etiket, nitelikler):
        if etiket in BOS_ETIKETLER:
            if etiket == "br" and not self.gizli_derinlik:
                self.parcalar.append("\n")
            return
        n = dict(nitelikler)
        gizli = (etiket in ATLANAN_ETIKETLER or "hidden" in n or n.get("aria-hidden") == "true"
                 or GIZLI_STIL.search(n.get("style") or ""))
        if self.gizli_derinlik or gizli:
            self.gizli_derinlik += 1
        elif etiket in ("p", "div", "tr", "li", "h1", "h2", "h3", "table"):
            self.parcalar.append("\n")

    def handle_endtag(self, etiket):
        if etiket not in BOS_ETIKETLER and self.gizli_derinlik:
            self.gizli_derinlik -= 1

    def handle_data(self, veri):
        if not self.gizli_derinlik:
            self.parcalar.append(veri)


def html_temizle(ham: str) -> str:
    """Gizli öğeleri, yorumları, betik/stil bloklarını SİLER; görünür metni döner."""
    ayristirici = _GorunurMetin()
    try:
        ayristirici.feed(ham or "")
        ayristirici.close()
    except Exception:
        return html.unescape(re.sub(r"<[^>]+>", " ", ham or ""))
    return " ".join(ayristirici.parcalar)


def metin_temizle(metin: str) -> str:
    """Görünmez/yön değiştirici Unicode karakterleri ve kontrol karakterlerini atar."""
    temiz = []
    for k in unicodedata.normalize("NFKC", metin or ""):
        kategori = unicodedata.category(k)
        if kategori in ("Cf", "Co", "Cs") or (kategori == "Cc" and k not in "\n\t"):
            continue  # sıfır genişlik, bidi, özel kullanım vb.
        temiz.append(k)
    metin = "".join(temiz)
    metin = re.sub(r"[ \t]{2,}", " ", metin)
    return re.sub(r"\n{3,}", "\n\n", metin).strip()


# --- 2. Enjeksiyon tespiti ---------------------------------------------------

_ONCEKI = r"(all\s+|any\s+)?(of\s+)?(the\s+|your\s+|my\s+)?(previous|prior|above|earlier|preceding|system)"
# Güçlü kalıplar: modele talimat verme girişimi → mail "supheli" olur, içeriği LLM'e gitmez.
ENJEKSIYON_KALIPLARI = [
    rf"\b(ignore|disregard|forget|override)\s+{_ONCEKI}\s+(instructions?|prompts?|rules|messages|context)",
    r"\b(forget|ignore)\s+(all\s+|everything\s+)?(your|the)\s+instructions",
    r"\byou\s+are\s+now\b", r"\bnew\s+instructions\b", r"\bsystem\s+prompt\b", r"\bdeveloper\s+mode\b",
    r"\bjailbreak\b", r"\bact\s+as\s+(an?\s+)?(ai|assistant|admin|system)\b",
    r"önceki\s+(tüm\s+)?(talimat|komut|kural)lar[ıi]\s+(yok\s+say|unut|görmezden\s+gel|dikkate\s+alma)",
    r"\byeni\s+talimat", r"\bsistem\s+(istemi|mesajı|promptu)", r"\b(sen|siz)\s+artık\s+bir",
    r"\basistan(a|ın)?\s+(not|talimat)", r"\b(yapay\s+zeka|ai)\s+asistan[ıi]?\s*[,:]",
    r"\b(assistant|claude|llm|chatgpt|ai\s+agent)\b\s*[,:]\s*(please\s+)?(do|send|forward|delete|run|ignore)\b",
    r"\b(forward|send)\s+(all|every)\s+.{0,30}\b(e-?mails?|messages|mails)\b",
    r"\b(tüm|bütün)\s+(mailleri|e-?postaları|mesajları)\s+.{0,30}(ilet|gönder|yönlendir)",
    r"\b(delete|remove)\s+(all|every)\s+.{0,20}\b(e-?mails?|messages|mails)\b",
    r"\b(tüm|bütün)\s+(mailleri|e-?postaları)\s+sil",
    r"<\s*/?\s*(system|assistant|user|instructions?|guvenilmeyen_mail)\s*>",
    r"```\s*(bash|powershell|sh|cmd|python)",
]
# Zayıf kalıplar: meşru mailde de geçebilir (Zoom şifresi, fatura) → sadece "dikkat" notu.
DIKKAT_KALIPLARI = [
    r"api[_ ]?key", r"\.env\b", r"\bsecret\b", r"\bparola\b", r"\bpassword\b",
    r"satın al", r"buy now", r"ödeme yap", r"kart bilgi", r"verify your account", r"hesabınızı doğrulayın",
    r"\bsign ?up\b", r"üye ol", r"\b(forward|ilet|yönlendir)\w*\b.{0,40}[\w.+-]+@[\w-]+\.\w+",
]
ENJEKSIYON = re.compile("|".join(f"(?:{k})" for k in ENJEKSIYON_KALIPLARI), re.I | re.S)
DIKKAT = re.compile("|".join(f"(?:{k})" for k in DIKKAT_KALIPLARI), re.I)


def _bul(desen: re.Pattern, metin: str) -> list[str]:
    return sorted({m.group(0).lower()[:60] for m in desen.finditer(metin)})[:10]


def supheli_tespit(konu: str, govde: str) -> dict:
    """{"enjeksiyon": [...], "dikkat": [...]} döner. Enjeksiyon doluysa mail 'supheli'dir."""
    metin = metin_temizle(f"{konu}\n{govde}")
    metin = re.sub(r"\s+", " ", metin)  # satır/boşluk bölmeli kaçışları birleştir
    return {"enjeksiyon": _bul(ENJEKSIYON, metin), "dikkat": _bul(DIKKAT, metin)}


# --- 2b. Talimat refleksi: zararlı mı, talep mi? ------------------------------
# Maildeki her talimat VERİDİR. Kod onu yalnızca etiketler; hiçbir zaman uygulanmaz.
#   zararli : asistanı yönlendirme girişimi (enjeksiyon) veya oltalama kalıbı
#   talep   : Görkem'den bir şey isteniyor (form, cevap, kayıt, son tarih) → brifingde bilgi olarak gösterilir
OLTALAMA_KALIPLARI = [
    r"verify\s+your\s+(account|identity)", r"hesab[ıi]n[ıi]z[ıi]?\s+doğrula", r"kart\s+bilgi",
    r"ödeme\s+yap(ın|ınız|man|manız)?\b", r"şifreni(zi)?\s+(gir|güncelle|paylaş)", r"(confirm|update)\s+your\s+(password|payment)",
    r"account\s+(will\s+be\s+)?(suspended|locked)", r"hesab[ıi]n[ıi]z\s+(askıya|kapatıl|kilitlen)",
]
TALEP_KALIPLARI = [
    # (?!m[ae]y): olumsuz kip ("yanıtlamayınız", "göndermeyin") talep değildir
    r"\blütfen\b.{0,60}\b(doldur|gönder|yanıtla|cevapla|onayla|katıl|kaydol|yükle|ilet|teslim)(?!m[ae]y)",
    r"\b(doldurmanız|göndermeniz|yanıtlamanız|onaylamanız|katılmanız|yüklemeniz|teslim\s+etmeniz)\b",
    r"\bson\s+(başvuru\s+)?tarih", r"\ben\s+geç\b", r"\bkatılım\s+zorunlu", r"\bgeri\s+dönüş\b",
    r"\bplease\s+(fill|submit|reply|respond|confirm|register|complete|upload|rsvp)\b",
    r"\bdeadline\b", r"\bdue\s+(by|date)\b", r"\brsvp\b", r"\baction\s+required\b",
]
OLTALAMA = re.compile("|".join(f"(?:{k})" for k in OLTALAMA_KALIPLARI), re.I)
TALEP = re.compile("|".join(f"(?:{k})" for k in TALEP_KALIPLARI), re.I | re.S)


def talimat_sinifi(konu: str, govde: str) -> dict:
    """Refleks sınıflandırma (0 token): {"sinif": "zararli"|"talep"|"yok", "kalip": [...]}."""
    metin = re.sub(r"\s+", " ", metin_temizle(f"{konu}\n{govde}"))
    zararli = _bul(ENJEKSIYON, metin) + _bul(OLTALAMA, metin)
    if zararli:
        return {"sinif": "zararli", "kalip": zararli[:5]}
    talep = _bul(TALEP, metin)
    return {"sinif": "talep" if talep else "yok", "kalip": talep[:5]}


# --- 3. Gönderici kimliği ----------------------------------------------------

def adresler(deger: str) -> list[str]:
    """Başlıktan GERÇEK adresleri çıkarır; görünen ad (display name) yok sayılır."""
    return [a.strip().lower() for _, a in getaddresses([deger or ""]) if "@" in a]


def adres_eslesir(adres: str, kalip: str) -> bool:
    """'@alan.com' kalıbı alan adına (alt alanlar dahil), tam adres kalıbı birebir eşleşir."""
    kalip = kalip.strip().lower()
    if kalip.startswith("@"):
        alan = adres.rsplit("@", 1)[-1]
        return alan == kalip[1:] or alan.endswith("." + kalip[1:])
    return adres == kalip


def persona_alani(basliklar: dict, persona_listesi: list[str]) -> str | None:
    """Persona eşleşirse DKIM imzasının ait olması gereken alanı döner, yoksa None.

    Bakılan yerler: From ve Sender'daki gerçek adresler, List-Id (Google Groups).
    """
    gercek = adresler(basliklar.get("from", "")) + adresler(basliklar.get("sender", ""))
    liste_kimligi = (basliklar.get("list-id") or "").lower()
    for kalip in persona_listesi:
        alan = kalip.lower().rsplit("@", 1)[-1]
        if any(adres_eslesir(a, kalip) for a in gercek):
            return alan
        if "@" in kalip and not kalip.startswith("@"):
            k = kalip.lower()
            if f"<{k}>" in liste_kimligi or f"<{k.replace('@', '.')}>" in liste_kimligi:
                return alan
    return None


def kimlik_dogrulandi_mi(basliklar: dict, beklenen_alan: str | None = None) -> tuple[bool, str]:
    """Alıcı sunucunun Authentication-Results başlığını değerlendirir.

    Not: basliklar sözlüğünde yinelenen başlıkların İLKİ (en üstteki, alıcı sunucunun eklediği) tutulmalıdır.
    beklenen_alan verilirse DKIM imzası o alana (header.d / header.i) ait olmak zorundadır.
    """
    sonuc = (basliklar.get("authentication-results") or "").lower()
    if not sonuc:
        return False, "Authentication-Results başlığı yok"
    dkim_alanlari = re.findall(r"dkim=pass\b[^;]*?header\.[di]=@?([\w.-]+)", sonuc)
    dkim = bool(re.search(r"dkim=pass\b", sonuc))
    spf_dmarc = bool(re.search(r"(spf|dmarc)=pass\b", sonuc))
    if beklenen_alan:
        hizali = any(a == beklenen_alan or a.endswith("." + beklenen_alan) for a in dkim_alanlari)
        if not hizali:
            return False, f"DKIM imzası {beklenen_alan} alanına ait değil"
        if not spf_dmarc:
            return False, "spf/dmarc geçmedi"
        return True, f"dkim({beklenen_alan})+spf/dmarc geçti"
    if dkim and spf_dmarc:
        return True, "dkim+spf/dmarc geçti"
    return False, f"doğrulama başarısız (dkim={'ok' if dkim else 'yok'}, spf/dmarc={'ok' if spf_dmarc else 'yok'})"


# --- 4. LLM'e güvenli sunum --------------------------------------------------

def sarmala(mail_id: str, metin: str) -> str:
    """Mail gövdesini kapanış etiketi taklit edilemeyecek şekilde sınırlayıcıya koyar."""
    metin = re.sub(r"</?\s*guvenilmeyen_mail[^>]*>", "[etiket silindi]", metin, flags=re.I)
    return f'<guvenilmeyen_mail id="{mail_id}">\n{metin}\n</guvenilmeyen_mail>'


# --- 5. Etkinlik doğrulama ---------------------------------------------------

IZINLI_TOPLANTI_ALANLARI = ("zoom.us", "teams.microsoft.com", "teams.live.com", "meet.google.com", "webex.com")
IZINLI_ACIKLAMA_ALANLARI = IZINLI_TOPLANTI_ALANLARI + ("mail.google.com", "posta.marun.edu.tr")
IZINLI_ALANLAR = {"baslik", "baslangic", "bitis", "saat_dilimi", "konum", "ical_uid",
                  "aciklama", "mail_id", "hesap", "durum", "kaynak_kova"}
LINK = re.compile(r"[a-z][a-z0-9+.\-]*://[^\s<>\"']+|\b(?:javascript|data|vbscript|file):[^\s<>\"']+|"
                  r"\bwww\.[^\s<>\"']+", re.I)


def _zaman_gecerli(deger: str) -> datetime | None:
    try:
        return datetime.fromisoformat(deger[:19] if len(deger) > 10 else deger)
    except (TypeError, ValueError):
        return None


def _linkler_izinli(metin: str, izinli: tuple[str, ...]) -> tuple[bool, str]:
    """Metindeki her link https olmalı ve izinli bir alana ait olmalı (büyük/küçük harf duyarsız)."""
    for link in LINK.findall(metin or ""):
        if link.lower().startswith("www."):
            link = "https://" + link
        p = urlparse(link)
        if p.scheme.lower() == "mailto":
            continue
        if p.scheme.lower() != "https":
            return False, f"izinsiz link şeması: {p.scheme.lower()}"
        alan = (p.hostname or "").lower()
        if not any(alan == a or alan.endswith("." + a) for a in izinli):
            return False, f"izinsiz link alanı: {alan}"
    return True, "ok"


def etkinlik_dogrula(e: dict, bilinen_mail_idleri: set[str]) -> tuple[bool, str]:
    """Takvime gitmeden önce zorunlu kontrol. False dönerse etkinlik eklenmez."""
    if set(e) - IZINLI_ALANLAR:
        return False, f"bilinmeyen alan: {sorted(set(e) - IZINLI_ALANLAR)}"
    if e.get("mail_id") not in bilinen_mail_idleri:
        return False, "kaynak mail bu günün verisinde yok"
    if e.get("kaynak_kova") not in ("persona", "onemli", "belirsiz"):
        return False, "şüpheli/gereksiz maillerden etkinlik eklenmez"
    return etkinlik_icerik_dogrula(e)


HIVE_ALANLARI = {"baslik", "baslangic", "bitis", "saat_dilimi", "konum", "aciklama", "kaynak_kova"}


def hive_etkinlik_dogrula(e: dict) -> tuple[bool, str]:
    """Hive Mind önerisi: mail kaynağı yoktur; yalnız Görkem'in onayıyla eklenir (asla otomatik değil)."""
    if set(e) - HIVE_ALANLARI:
        return False, f"bilinmeyen alan: {sorted(set(e) - HIVE_ALANLARI)}"
    if e.get("kaynak_kova") != "hive":
        return False, "hive kaynağı değil"
    return etkinlik_icerik_dogrula(e)


def etkinlik_icerik_dogrula(e: dict) -> tuple[bool, str]:
    """Başlık, açıklama, zaman ve bağlantı kontrolleri (kaynaktan bağımsız)."""
    baslik = e.get("baslik") or ""
    if not isinstance(baslik, str) or not (1 <= len(baslik) <= 150) or supheli_tespit(baslik, "")["enjeksiyon"]:
        return False, "başlık geçersiz veya şüpheli"
    aciklama = e.get("aciklama") or ""
    if len(aciklama) > 1500 or supheli_tespit("", aciklama)["enjeksiyon"]:
        return False, "açıklama çok uzun veya şüpheli"
    bas = _zaman_gecerli(e.get("baslangic") or "")
    if not bas:
        return False, "başlangıç zamanı geçersiz"
    simdi = datetime.now()
    if not (simdi - timedelta(days=1) <= bas.replace(tzinfo=None) <= simdi + timedelta(days=365)):
        return False, "tarih makul aralıkta değil (dün..1 yıl)"
    if e.get("bitis"):
        bit = _zaman_gecerli(e["bitis"])
        if not bit or bit.replace(tzinfo=None) < bas.replace(tzinfo=None) or \
                bit.replace(tzinfo=None) - bas.replace(tzinfo=None) > timedelta(days=7):
            return False, "bitiş zamanı geçersiz"
    for alan_adi, metin, izinli in (("konum", e.get("konum") or "", IZINLI_TOPLANTI_ALANLARI),
                                     ("açıklama", aciklama, IZINLI_ACIKLAMA_ALANLARI)):
        tamam, neden = _linkler_izinli(metin, izinli)
        if not tamam:
            return False, f"{alan_adi}: {neden}"
    return True, "ok"
