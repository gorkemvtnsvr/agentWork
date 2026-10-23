"""Ajan Ofisi: ajanların canlı hareketlerini piksel-art ofiste gösteren masaüstü uygulaması.

  python ofis/ofis.py            → pencere açılır, veri/olaylar/<bugün>.jsonl canlı izlenir
  ofis/arayuz/index.html?demo=1  → tarayıcıda örnek olaylarla (geliştirme)

Uygulama olay günlüğünü yalnızca OKUR: kim/ne yaptı bilgisini taşır, mail/web/mesaj içeriği taşımaz.
Arayüze açılan köprü: bugünün olayları + son eğitim kaydının adı + ekip denetimi + Telegram hattını süreli açma/kapama.
Dosya yolu dışarıdan alınmaz;
süre yalnızca SURELER listesinden seçilir.

Ana panel Hive Mind (Görkem 2026-10-20): açılışta ilk ekran Hive Mind'dır; atölye sahneleri ondan açılır. Hive'ın
arayüzü ve köprü çekirdeği kopyalanmaz, kardeş klasörden yüklenir (TEK KAYNAK): ../hiveMind/panel/hive_kopru.py ve
../hiveMind/panel/arayuz/ (iframe; pywebview'in kendi yerel sunucusuyla 127.0.0.1'den). Kapı Ajan Ofisi'nin kapısıdır:
Şef paneliyle aynı oturum, ikinci parola yok; kapı kapalıyken hive_* yöntemleri çekirdeğe dokunmaz.
"""
from __future__ import annotations

import functools
import importlib.util
import json
import re
import subprocess
import sys
import threading
import time
from datetime import date, datetime
from pathlib import Path

import webview

KOK = Path(__file__).resolve().parent
PROJE = KOK.parent
sys.path.insert(0, str(PROJE / "betikler"))
sys.path.insert(0, str(KOK))   # ekip_denetle (testler ofis.py'yi dosya yolundan yükler)

from atolyeler import ANA, yukle as atolyeleri_yukle  # noqa: E402
from ekip_denetle import denetle  # noqa: E402  (ofis/ klasöründe; betik olarak da çalışır)
from ortak import olay_yaz  # noqa: E402
from sef_paneli import Kapi, Ses, Seslendirici, Sohbet, _json_oku, _json_yaz, suzulmus_ortam  # noqa: E402
from toplanti import KLASOR as TOPLANTILAR, calisiyor_mu as toplanti_calisiyor  # noqa: E402

TOPLANTI_DESENI = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}$")   # dışarıdan gelen toplantı kimliği yalnız bu biçimde
# Ajan Ofisi'nde tek ajan turu: ajan → sabah_rutini.ps1 -Yalniz değeri (posta-eleyici posta-analist ile birlikte koşar)
TEK_AJAN_TURU = {"posta-analist": "posta", "posta-eleyici": "posta", "arastirma-izci": "arastirma", "sosyal-izci": "sosyal"}
from telegram_bot import dinleyici_aktif  # noqa: E402
from telegram_dinleyici import aktiflik_bitisi, aktiflik_yaz  # noqa: E402

OLAYLAR = PROJE / "veri" / "olaylar"
EGITIM = PROJE / "notlar" / "egitim"   # öğretmenin eğitim kayıtları (<öğrenci>.md)
EGITIM_TAZELIK = 6 * 3600
SURELER = {"30": 30 * 60, "60": 3600, "120": 2 * 3600, "240": 4 * 3600, "480": 8 * 3600, "gun": None}
# Karar tahtası (Demir Atölye; biçim demirAtolye/istemler/gun_sonu.md)
TAHTA_MADDE, TAHTA_KARAKTER, TAHTA_BASLIK, TAHTA_PROJE = 8, 110, 40, 40
GORUNMEZ = re.compile(r"[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")


def _tek_satir(metin, sinir: int) -> str:
    """Kontrol ve görünmez karakterler boşluğa, satırlar tek satıra; sınırda kesilir."""
    return re.sub(r"\s+", " ", GORUNMEZ.sub(" ", str(metin or ""))).strip()[:sinir]


GALERILER = {"demir": KOK / "arayuz" / "sprite" / "demir" / "zirhlar.json"}   # atölye → zırh galerisi
AJAN_DESENI = re.compile(r"[a-z0-9][a-z0-9\-]{1,39}")
ZIRH_DESENI = re.compile(r"[a-z0-9][a-z0-9\-]{1,29}")


def galeri_oku(yol: Path) -> list[dict]:
    """zirhlar.json'u biçime zorlar: geçersiz anahtar atılır, aynı ajana ikinci zırh verilmez."""
    ham = _json_oku(yol, {})
    liste = ham.get("zirhlar") if isinstance(ham, dict) and isinstance(ham.get("zirhlar"), list) else []
    sonuc, sahipler, anahtarlar = [], set(), set()
    for z in liste:
        if not isinstance(z, dict) or not isinstance(z.get("anahtar"), str) or not ZIRH_DESENI.fullmatch(z["anahtar"]):
            continue
        if z["anahtar"] in anahtarlar:
            continue
        sahip = z.get("sahip")
        sahip = sahip if isinstance(sahip, str) and AJAN_DESENI.fullmatch(sahip) and sahip not in sahipler else None
        anahtarlar.add(z["anahtar"])
        if sahip:
            sahipler.add(sahip)
        sonuc.append({"anahtar": z["anahtar"], "ad": _tek_satir(z.get("ad"), 30) or z["anahtar"], "sahip": sahip,
                      "yedek": z.get("yedek") is True,
                      # yer giyildikten sonra da korunur: boşalan vitrin sırası kaymaz, plakası yanar
                      "yer": z.get("yer") if z.get("yer") in ("vitrin", "platform") else None})
    return sonuc


def tahta_oku(yol: Path) -> dict:
    """tahta.json'u biçime zorlar: bozuk alan atılır, en fazla 8 madde, yazan yalnız sef/gorkem."""
    ham = _json_oku(yol, {})
    ham = ham if isinstance(ham, dict) else {}
    kararlar = []
    for k in ham.get("kararlar") if isinstance(ham.get("kararlar"), list) else []:
        k = {"metin": k} if isinstance(k, str) else k
        if not isinstance(k, dict):
            continue
        metin = _tek_satir(k.get("metin"), TAHTA_KARAKTER)
        if metin:
            kararlar.append({"metin": metin, "proje": _tek_satir(k.get("proje"), TAHTA_PROJE),
                             "yazan": "gorkem" if k.get("yazan") == "gorkem" else "sef"})
    return {"tarih": _tek_satir(ham.get("tarih"), 10), "baslik": _tek_satir(ham.get("baslik"), TAHTA_BASLIK),
            "kararlar": kararlar[:TAHTA_MADDE], "guncelleme": _tek_satir(ham.get("guncelleme"), 19)}


# --- Hive Mind (ana panel) --------------------------------------------------------------------------------
# Kardeş klasör: yollar hesaplanır (klasörler Ekipler\ altına taşınınca da yan yana kalır).
HIVE_PANELI = PROJE.parent / "hiveMind" / "panel"
HIVE_ARAYUZU = HIVE_PANELI / "arayuz" / "index.html"
_hive_kilit = threading.Lock()
_hive: dict = {}   # "modul": hive_kopru ya da None, "adres": arayüzün yerel sunucu adresi


def hive_modulu():
    """hiveMind/panel/hive_kopru.py bir kez yüklenir; yoksa ya da bozuksa None (ofis Hive'sız açılır).
    Claude oturumları süzülmüş ortamla açılır: Ajan Ofisi süreci .env'i yüklemiş olsa da Hive'a geçmez."""
    with _hive_kilit:
        if "modul" not in _hive:
            try:
                tanim = importlib.util.spec_from_file_location("hive_kopru", HIVE_PANELI / "hive_kopru.py")
                modul = importlib.util.module_from_spec(tanim)
                tanim.loader.exec_module(modul)
                modul.ortam_suzgeci_kur(suzulmus_ortam)
                _hive["modul"] = modul
            except Exception as hata:  # noqa: BLE001 — Hive yoksa ofis yine açılır
                _hive["modul"], _hive["hata"] = None, type(hata).__name__
        return _hive["modul"]


def hive_adresi() -> str:
    """Hive arayüzü kendi kökünden (yalnız hiveMind/panel/arayuz) pywebview'in yerel sunucusuyla 127.0.0.1'de sunulur;
    Ajan Ofisi'nin sunucusu ofis/arayuz köküyle sınırlı olduğundan kardeş klasöre oradan ulaşılamaz."""
    with _hive_kilit:
        if "adres" not in _hive:
            try:
                from webview import http as webview_http
                adres, _yol, _sunucu = webview_http.start_server([str(HIVE_ARAYUZU)])
                _hive["adres"] = adres.rstrip("/") + "/index.html"
            except Exception:  # noqa: BLE001
                _hive["adres"] = ""
        return _hive["adres"]


def _gun_sonu() -> float:
    return datetime.now().replace(hour=23, minute=59, second=0, microsecond=0).timestamp()


class Kopru:
    """JavaScript'in çağırabildiği tek nesne (pywebview js_api)."""

    def __init__(self) -> None:
        # Alt çizgili alanlar pywebview'a açılmaz (yalnızca yöntemler köprüdür)
        self._kapi, self._ses, self._okuyucu = Kapi(), Ses(), Seslendirici()
        self._atolyeler = atolyeleri_yukle()
        self._aktif = ANA
        self._sohbetler = {ANA: Sohbet()}   # her atölyenin kendi Şef'i ve sohbet geçmişi; kapı ortak
        self._galeri_kilit = threading.Lock()   # iki eşzamanlı zirh_ata aynı zırhı almasın
        self._hive_sohbet = None               # hive_kopru.HiveSohbeti; ilk Hive çağrısında kurulur

    # --- atölyeler (ayarlar/atolyeler.json; Görkem 2026-10-15) -------------------------------------
    @property
    def _atolye(self):
        return self._atolyeler[self._aktif]

    @property
    def _sohbet(self) -> Sohbet:
        if self._aktif not in self._sohbetler:
            self._sohbetler[self._aktif] = Sohbet(self._atolye)
        return self._sohbetler[self._aktif]

    def atolyeler(self) -> dict:
        return {"aktif": self._aktif, "liste": [a.ozet() for a in self._atolyeler.values()]}

    def atolye_sec(self, anahtar: str) -> dict:
        """Arayüz geçiş animasyonunun ortasında çağırır. Diğer atölyenin süren işi durmaz, arkada sürer."""
        if not isinstance(anahtar, str) or anahtar not in self._atolyeler:
            return {"hata": "Atölye bulunamadı."}
        self._aktif = anahtar
        a = self._atolye
        self._ses.olay = olay_yaz if a.ana else functools.partial(olay_yaz, klasor=a.olaylar)
        return {"aktif": anahtar}

    # --- zırh galerisi (Demir Atölye; Görkem 2026-10-15: "yeni gelen ajanlar o kostümleri giyer") --------
    def zirhlar(self) -> dict:
        yol = GALERILER.get(self._aktif)
        if not yol:
            return {"hata": "Bu atölyede zırh galerisi yok."}
        return {"atolye": self._aktif, "zirhlar": galeri_oku(yol)}

    def zirh_ata(self, ajan: str) -> dict:
        """Tanımı olan ama zırhı olmayan ajana ilk boş 'yedek' zırhı verir; giyme sahnesi 'zirh_giydi' olayıyla
        oynar. Ajan adı yalnız desenle ve tanım dosyasının VARLIĞIyla doğrulanır (içerik okunmaz)."""
        yol, a = GALERILER.get(self._aktif), self._atolye
        if not yol:
            return {"hata": "Bu atölyede zırh galerisi yok."}
        if not isinstance(ajan, str) or not AJAN_DESENI.fullmatch(ajan) or not (a.tanimlar / f"{ajan}.md").is_file():
            return {"hata": "Ajan bulunamadı."}
        with self._galeri_kilit:   # oku-seç-yaz tek adım
            zirhlar = galeri_oku(yol)
            var = next((z for z in zirhlar if z["sahip"] == ajan), None)
            if var:
                return {"zirh": var["anahtar"], "ad": var["ad"], "yeni": False}
            # yalnız 'yedek' işaretli zırh giyilir; diğerleri vitrinde dekor (Görkem 2026-10-15)
            bos = next((z for z in zirhlar if not z["sahip"] and z["yedek"]), None)
            if not bos:
                return {"hata": "Galeride boş zırh kalmadı.", "bos_yok": True}
            bos["sahip"] = ajan
            ham = _json_oku(yol, {})
            try:
                _json_yaz(yol, {**(ham if isinstance(ham, dict) else {}), "zirhlar": zirhlar})
            except OSError:
                return {"hata": "Galeri yazılamadı."}
        olay_yaz(ajan, "zirh_giydi", bos["anahtar"], klasor=a.olaylar)
        return {"zirh": bos["anahtar"], "ad": bos["ad"], "yeni": True}

    def karar_tahtasi(self) -> dict:
        a = self._atolye
        if not a.karar_tahtasi:
            return {"hata": "Bu atölyede karar tahtası yok."}
        return {"atolye": a.anahtar, **tahta_oku(a.tahta)}

    def karar_tahtasi_yaz(self, baslik: str, kararlar: list) -> dict:
        """Görkem tahtayı uygulamadan düzenler (kapı açık olmalı). Değişen ya da yeni madde 'gorkem' sayılır:
        arayüz 'sef' dese de metni eski tahtadaki bir Şef maddesiyle birebir aynı değilse sunucu 'gorkem' yazar."""
        if self._kapali():
            return self._kapali()
        a = self._atolye
        if not a.karar_tahtasi:
            return {"hata": "Bu atölyede karar tahtası yok."}
        if not isinstance(kararlar, list):
            return {"hata": "Kararlar liste olmalı."}
        eski = tahta_oku(a.tahta)
        sefin = {(k["metin"], k["proje"]) for k in eski["kararlar"] if k["yazan"] == "sef"}
        yeni = []
        for k in kararlar:
            k = {"metin": k} if isinstance(k, str) else k
            if not isinstance(k, dict):
                continue
            metin = _tek_satir(k.get("metin"), TAHTA_KARAKTER)
            proje = _tek_satir(k.get("proje"), TAHTA_PROJE)
            if metin:
                sef = k.get("yazan") == "sef" and (metin, proje) in sefin
                yeni.append({"metin": metin, "proje": proje, "yazan": "sef" if sef else "gorkem"})
        if len(yeni) > TAHTA_MADDE:
            return {"hata": f"Tahtaya en fazla {TAHTA_MADDE} madde sığar."}
        tahta = {"tarih": date.today().isoformat(),
                 "baslik": _tek_satir(baslik, TAHTA_BASLIK) or eski["baslik"] or "Kararlar", "kararlar": yeni,
                 "guncelleme": datetime.now().isoformat(timespec="seconds"), "kaynak": "gorkem"}
        try:
            _json_yaz(a.tahta, tahta)
        except OSError:
            return {"hata": "Tahta yazılamadı."}
        olay_yaz("sef", "tahta_guncellendi", "gorkem", klasor=a.olaylar)
        return {"atolye": a.anahtar, **tahta_oku(a.tahta)}

    # --- Şef paneli: kapı kapalıyken yalnızca kapı yöntemleri çalışır ------------------------------
    def sef_kapi_durum(self) -> dict:
        return self._kapi.durum()

    def sef_kapi_ac(self, parola: str) -> dict:
        sonuc = self._kapi.ac(parola)
        if sonuc.get("acik"):
            self._ses.hazirla()   # model (~500 MB bellek) yalnızca panel açılınca yüklenir
        return sonuc

    def _kapali(self) -> dict | None:
        return None if self._kapi.acik else {"hata": "Panel kilitli.", "kilitli": True}

    def sef_gecmis(self) -> dict:
        return self._kapali() or {"mesajlar": self._sohbet.gecmis(), "calisiyor": self._sohbet.calisiyor}

    def sef_gonder(self, metin: str, sesli: bool = False) -> dict:
        return self._kapali() or self._sohbet.gonder(metin, bool(sesli))

    def sef_akis(self, ofset: int = 0) -> dict:
        return self._kapali() or {**self._sohbet.akis(ofset), "atolye": self._aktif}

    def sef_durdur(self) -> dict:
        return self._kapali() or self._sohbet.durdur()

    def sef_yeni(self) -> dict:
        return self._kapali() or self._sohbet.yeni()

    def sef_sohbetler(self) -> dict:
        return self._kapali() or {"sohbetler": self._sohbet.sohbetler(), "aktif": self._sohbet.aktif}

    def sef_sohbet_ac(self, kimlik: str) -> dict:
        return self._kapali() or self._sohbet.ac(kimlik)

    def sef_sohbet_sil(self, kimlik: str) -> dict:
        return self._kapali() or self._sohbet.sil(kimlik)

    def ses_durum(self) -> dict:
        return self._kapali() or self._ses.durum()

    def ses_basla(self) -> dict:
        return self._kapali() or self._ses.basla()

    def ses_bitir(self) -> dict:
        return self._kapali() or self._ses.bitir()

    def ses_iptal(self) -> dict:
        return self._kapali() or self._ses.iptal()

    # --- Hive Mind: ana panel (Görkem 2026-10-20). Kapı Şef paneliyle ORTAK: aynı oturum, ikinci parola yok. --------
    # Arayüz Hive'ın kendi panel.js'idir (iframe); çağrılarını ofis.js aktarır, ad listesi orada (HIVE_CAGRILARI).
    def hive_durum(self) -> dict:
        """Hive kurulu mu ve arayüzü nereden açılır (kapıdan önce de çağrılır; Hive verisi okumaz)."""
        if hive_modulu() is None or not HIVE_ARAYUZU.is_file():
            return {"var": False, "hata": "Hive Mind bulunamadı."}
        adres = hive_adresi()
        return {"var": bool(adres), "adres": adres} if adres else {"var": False, "hata": "Hive arayüzü açılamadı."}

    def hive_kapi_durum(self) -> dict:
        return self.sef_kapi_durum()

    def hive_kapi_ac(self, parola: str) -> dict:
        return self.sef_kapi_ac(parola)

    def _hive_cagir(self, ad: str, *arg) -> dict:
        if self._kapali():
            return self._kapali()
        modul = hive_modulu()
        if modul is None:
            return {"hata": "Hive Mind bulunamadı."}
        with _hive_kilit:
            if self._hive_sohbet is None:
                self._hive_sohbet = modul.HiveSohbeti(self._kapali)
        return getattr(self._hive_sohbet, ad)(*arg)

    def hive_pano(self) -> dict:
        return self._hive_cagir("pano")

    def hive_gonder(self, metin: str) -> dict:
        return self._hive_cagir("gonder", metin)

    def hive_onayla(self) -> dict:
        return self._hive_cagir("onayla")

    def hive_vazgec(self) -> dict:
        return self._hive_cagir("vazgec")

    def hive_yeni(self) -> dict:
        return self._hive_cagir("yeni")

    def hive_akis(self, ofset: int = 0) -> dict:
        return self._hive_cagir("akis", ofset)

    def hive_seslendir(self, metin: str) -> dict:
        """Hive Mind'ın sesli cevabı: Piper, yerel (hiveMind/panel/hive_kopru.PiperSes)."""
        return self._hive_cagir("seslendir", metin)

    # bas-konuş: Şef paneliyle aynı mikrofon ve aynı Whisper; "dinliyor" olayı Hive'ın günlüğüne gider
    def hive_ses_durum(self) -> dict:
        return self.ses_durum()

    def hive_ses_basla(self) -> dict:
        if self._kapali():
            return self._kapali()
        modul, onceki = hive_modulu(), self._ses.olay
        benim = (lambda _ajan, olay, *a, **k: modul.olay_yaz("hive", olay)) if modul else onceki
        self._ses.olay = benim
        try:
            return self._ses.basla()
        finally:
            if self._ses.olay is benim:   # bu arada atölye değiştiyse onun ayarı kalır
                self._ses.olay = onceki

    def hive_ses_bitir(self) -> dict:
        return self.ses_bitir()

    def hive_ses_iptal(self) -> dict:
        return self.ses_iptal()

    # --- sabah rutinini elle bir tur (Görkem 2026-10-14: "gün içinde bir buton, tüm döngü 1 tur") --------
    def rutin_durum(self) -> dict:
        s = getattr(self, "_rutin", None)
        kayit = PROJE / "veri" / "kayitlar" / f"{date.today().isoformat()}-sabah.log"
        try:
            son = datetime.fromtimestamp(kayit.stat().st_mtime).strftime("%H:%M")
        except OSError:
            son = ""
        # 08:00 zamanlı tur da sayılır: rutinin kilit dosyası tazeyse (60 dk) çalışıyor kabul edilir
        kilit = PROJE / "veri" / "rutin.kilit"
        try:
            kilit_an = kilit.stat().st_mtime
        except OSError:
            kilit_an = 0
        benimki = bool(s and s.poll() is None)
        zamanli = time.time() - kilit_an < 3600
        basladi = getattr(self, "_rutin_baslangic", "") if benimki else \
            datetime.fromtimestamp(kilit_an).strftime("%H:%M") if zamanli else ""
        return {"calisiyor": benimki or zamanli, "basladi": basladi, "son": son}

    def rutin_calistir(self, ajan: str = "") -> dict:
        """Aynı sabah_rutini.ps1 (mail, haber, ajanlar, takvim, brifing, Telegram, git) gizli konsolda çalışır.
        ajan verilirse yalnız o ajanın turu (-Yalniz): izin listesi TEK_AJAN_TURU, başka değer reddedilir."""
        if self.rutin_durum()["calisiyor"]:
            return {**self.rutin_durum(), "hata": "Rutin zaten çalışıyor."}
        ek = ["-Zorla"]  # elle tur: günde-bir-kez ve 08:00 öncesi korumasından muaf
        if ajan:
            if ajan not in TEK_AJAN_TURU:
                return {**self.rutin_durum(), "hata": "Bu ajan tek başına çalıştırılamaz."}
            ek = ["-Yalniz", TEK_AJAN_TURU[ajan]]
        # Ayrı, görünmez konsol + yeni süreç grubu: claude kapanırken CTRL_C yayıp rutini öldürmesin (0xC000013A)
        self._rutin = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
             "-File", str(PROJE / "betikler" / "sabah_rutini.ps1"), *ek], cwd=PROJE,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        self._rutin_baslangic = datetime.now().strftime("%H:%M")
        return self.rutin_durum()

    # --- ekip toplantısı (betikler/toplanti.py; her gün 22:30 + istek üzerine) ----------------------
    def toplanti_listesi(self) -> dict:
        if self._kapali():
            return self._kapali()
        liste = []
        for yol in sorted(TOPLANTILAR.glob("*.json"), reverse=True)[:30]:
            if TOPLANTI_DESENI.match(yol.stem):
                liste.append({"kimlik": yol.stem, "kaynak": (_json_oku(yol, {}) or {}).get("kaynak", "")})
        return {"toplantilar": liste, "hazirlaniyor": toplanti_calisiyor() or self._toplanti_sureci_acik()}

    def toplanti_ac(self, kimlik: str) -> dict:
        if self._kapali():
            return self._kapali()
        if not isinstance(kimlik, str) or not TOPLANTI_DESENI.match(kimlik):
            return {"hata": "Toplantı bulunamadı."}
        veri = _json_oku(TOPLANTILAR / f"{kimlik}.json", {})
        return veri if isinstance(veri, dict) and veri else {"hata": "Toplantı bulunamadı."}

    def toplanti_baslat(self) -> dict:
        """Panelden 'Toplantı yap': betik arka planda çalışır (konsolsuz); arayüz toplanti_listesi ile bekler."""
        if self._kapali():
            return self._kapali()
        if toplanti_calisiyor() or self._toplanti_sureci_acik():
            return {"hata": "Toplantı zaten hazırlanıyor."}
        pythonw = Path(sys.executable).with_name("pythonw.exe")
        self._toplanti_sureci = subprocess.Popen(
            [str(pythonw if pythonw.exists() else sys.executable), str(PROJE / "betikler" / "toplanti.py"),
             "--kaynak", "panel"], cwd=PROJE, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return {"tamam": True}

    def _toplanti_sureci_acik(self) -> bool:
        s = getattr(self, "_toplanti_sureci", None)
        return bool(s and s.poll() is None)

    def sef_seslendir(self, metin: str) -> dict:
        """Şef'in cevabı doğal sesle: {ses: data-URL} ya da {hata, yedek} (yedek: Windows'un çevrimdışı sesi)."""
        return self._kapali() or self._okuyucu.seslendir(metin)

    def olaylar(self, tarih: str | None = None, ofset: int = 0) -> dict:
        bugun = date.today().isoformat()
        if not isinstance(tarih, str) or tarih != bugun:  # yalnızca bugünün dosyası; yol dışarıdan gelmez
            tarih, ofset = bugun, 0
        yol = (OLAYLAR if self._atolye.ana else self._atolye.olaylar) / f"{tarih}.jsonl"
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
            if not isinstance(o, dict):
                continue
            yeni.append({k: str(o.get(k, ""))[:80] for k in ("zaman", "ajan", "olay", "ayrinti")})
        return {"tarih": tarih, "ofset": len(satirlar), "olaylar": yeni, "atolye": self._aktif}

    def egitim(self) -> dict:
        """Eğitim sahnesi için en son eğitim kaydının yalnızca ADI (öğrenci ajan). İçerik okunmaz.
        Sınıf yalnız ana atölyede (öğretmen orada); diğer atölyelerde boş döner."""
        if not self._atolye.ana:
            return {"ogrenci": ""}
        try:
            kayitlar = [(k.stat().st_mtime, k) for k in EGITIM.glob("*.md")] if EGITIM.is_dir() else []
        except OSError:
            kayitlar = []
        if not kayitlar:
            return {"ogrenci": ""}
        zaman, son = max(kayitlar)
        if time.time() - zaman > EGITIM_TAZELIK:
            return {"ogrenci": ""}
        return {"ogrenci": re.sub(r"[^a-z0-9\-]", "", son.stem.lower())[:40]}

    def ekip_denetimi(self) -> dict:
        """Atölye açılınca: tanımlı her ajanın görseli, kartı ve masası var mı (0 token, yalnızca adlar)."""
        try:
            return denetle(atolye=self._aktif)
        except OSError:
            return {"toplam": 0, "tam": 0, "eksikler": [], "fazla": [], "hata": True}

    def telegram_durum(self) -> dict:
        bitis = aktiflik_bitisi()
        kalan = max(0, int((bitis - time.time()) / 60))
        return {"acik": bitis > time.time() and dinleyici_aktif(), "baslatiliyor": bitis > time.time(),
                "bitis": datetime.fromtimestamp(bitis).strftime("%H:%M") if bitis else "", "kalan_dk": kalan}

    def telegram_ac(self, sure: str) -> dict:
        if sure not in SURELER:
            return {"hata": "geçersiz süre"}
        bitis = _gun_sonu() if SURELER[sure] is None else time.time() + SURELER[sure]
        aktiflik_yaz(bitis)
        # Her seferinde başlatılır: çalışan kopya varsa yeni süreç tek kopya kilidine takılıp hemen çıkar ve
        # mevcut kopya yeni süreyi dosyadan okur. (Nabız dosyasına güvenilmez: öldürülen süreç taze nabız bırakır.)
        pythonw = Path(sys.executable).with_name("pythonw.exe")
        calistir = str(pythonw if pythonw.exists() else sys.executable)
        bayrak = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen([calistir, str(PROJE / "betikler" / "telegram_dinleyici.py"), "--kayit"], cwd=PROJE,
                         creationflags=bayrak, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=True)
        return self.telegram_durum()

    def telegram_kapat(self) -> dict:
        aktiflik_yaz(time.time())  # dinleyici en geç bir yoklama sonra (≤20 sn) kapanır
        return self.telegram_durum()


IKON = KOK / "ajan_ofisi.ico"   # Higgsfield üretimi (ofis/varliklar/ikon), kısayol da bunu kullanır


def _windows_kimligi() -> None:
    """Görev çubuğu uygulamayı pythonw olarak değil "Ajan Ofisi" olarak gruplasın ve pencere ikonunu göstersin."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Gorkem.AjanOfisi")
        except (AttributeError, OSError):
            pass


def _pencere_ikonu(pencere) -> None:
    """pywebview Windows'ta (WinForms) icon parametresini kullanmaz; ikon formun kendisine verilir."""
    if sys.platform != "win32" or not IKON.exists():
        return
    try:
        from System import Action  # pythonnet: pywebview'in WinForms arka ucuyla gelir
        from System.Drawing import Icon
        form = pencere.native
        form.Invoke(Action(lambda: setattr(form, "Icon", Icon(str(IKON)))))
    except Exception:  # noqa: BLE001 — ikon süs; pencereyi asla düşürmemeli
        pass


def main() -> int:
    _windows_kimligi()
    hive_modulu()   # çekirdek pencere açılmadan, tek iş parçacığında yüklenir (modül adı yalıtımı)
    kopru = Kopru()
    pencere = webview.create_window("Ajan Ofisi", str(KOK / "arayuz" / "index.html"), js_api=kopru,
                                    width=1360, height=800, min_size=(960, 600), background_color="#0f1630")
    pencere.events.shown += lambda: _pencere_ikonu(pencere)
    # yarım iş arkada kalmasın: her atölyenin Şef'i durur
    pencere.events.closed += lambda: ([s.durdur() for s in kopru._sohbetler.values()], kopru._ses.iptal())
    webview.start(icon=str(IKON))
    return 0


if __name__ == "__main__":
    sys.exit(main())
