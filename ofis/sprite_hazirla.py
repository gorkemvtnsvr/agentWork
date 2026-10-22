"""Higgsfield'ın ürettiği ham sprite sayfalarını uygulama karelerine böler (0 token).

Ham görsellerde arka plan rengi ve kare düzeni tutarsız; ama her karakterin kalın koyu dış çizgisi var.
Yöntem: koyu dış çizgi maskesi → görselin kenarından dış çizgiye çarpmadan taşma doldurma (arka plan)
→ ulaşılamayan her piksel karakterdir → bağlı bileşenler → küçük/kenara kesik parçalar elenir.

  python ofis/sprite_hazirla.py   → ofis/arayuz/sprite/<ajan>/<n>.png + ofis/arayuz/sprite/liste.json
"""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = Path(__file__).resolve().parent
HAM = KOK / "varliklar" / "ham"
CIKTI = KOK / "arayuz" / "sprite"
CALISMA = 768          # işlem çözünürlüğü (2048 → 768): hız ve çizgi sürekliliği dengesi
HEDEF_BOY = 112        # uygulamadaki kare yüksekliği (px)
EN_FAZLA_KARE = 6
KOYU = 70              # dış çizgi parlaklık eşiği
# Elle elenen bozuk kareler (bulunma sırasına göre): aksesuarı silinmiş ya da modelin bozduğu kareler
# ogretmen: ilk satır çubuksuz/kitapsız, 5. kare sırttan görünüm; caylak: 3. ve 7. kare sırttan görünüm
# temizlikci: 3. kare kırmızı şapkalı (diğerleri sarı)
DISLA = {"arastirma-izci": (2,), "tasarruf-denetcisi": (2,), "ogretmen": (0, 1, 5), "caylak": (3, 7),
         "temizlikci": (3,),
         # Demir zırhları (anahtar zırh adı): rescue 6-8. kareler küçük/çömelmiş; mark40 3. kare kafasız;
         # silver-centurion 2/5/8. kareler kırmızı-altın; mark38 yalnız ilk 3 karede baret var
         "rescue": (5, 6, 7), "mark40": (2,), "silver-centurion": (1, 4, 7), "mark38": (3, 4, 5, 6, 7),
         # X Mansion kostümleri (anahtar karakter adı; 2026-10-22 gözle): Profesör 3. ve 5. kare hale başı örtüyor;
         # Jean 3. kare yeşil saçlı, 6. kare yalnız grafik; Storm 4-5. kare mavi/sarı saçlı; Nightcrawler 6. kare
         # duman bulutu (kare boyunu bozuyor); Beast 3. ve 5. kare farklı (küçük) gövde; Rogue yalnız 1. ve 4. karede
         # beyaz perçem var; Kitty 2-3. karede Lockheed yarım, 5. kare yalnız Lockheed'siz, 6. kare duvar + hayalet
         "profesor-x": (2, 4), "jean-grey": (2, 5), "storm": (3, 4), "nightcrawler": (5,), "beast": (2, 4),
         "rogue": (1, 2, 4, 5), "kitty-pryde": (1, 2, 4, 5)}


def karakter_maskesi(g: Image.Image) -> list[list[bool]]:
    """Dış çizgi 1 px kalınlaştırılır (küçük boşluklar kapanır, aksesuar içi arka plana sızmaz);
    dışarıdan taşma doldurma yapılır; sonuç 1 px inceltilip arka plan halesi atılır."""
    w, h = g.size
    engel = g.convert("L").point(lambda v: 255 if v < KOYU else 0).filter(ImageFilter.MaxFilter(3))
    for x in range(w):
        for y in (0, h - 1):
            if engel.getpixel((x, y)) == 0:
                ImageDraw.floodfill(engel, (x, y), 128)
    for y in range(h):
        for x in (0, w - 1):
            if engel.getpixel((x, y)) == 0:
                ImageDraw.floodfill(engel, (x, y), 128)
    karakter = engel.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MinFilter(3))
    return (np.array(karakter) > 0).tolist()


def bilesenler(maske: list[list[bool]]) -> list[tuple[int, int, int, int, int]]:
    """(x0, y0, x1, y1, piksel) kutuları."""
    h, w = len(maske), len(maske[0])
    gorulen = [[False] * w for _ in range(h)]
    kutular = []
    for y in range(h):
        for x in range(w):
            if not maske[y][x] or gorulen[y][x]:
                continue
            kuyruk, x0, y0, x1, y1, n = deque([(x, y)]), x, y, x, y, 0
            gorulen[y][x] = True
            while kuyruk:
                cx, cy = kuyruk.popleft()
                n += 1
                x0, y0, x1, y1 = min(x0, cx), min(y0, cy), max(x1, cx), max(y1, cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and maske[ny][nx] and not gorulen[ny][nx]:
                        gorulen[ny][nx] = True
                        kuyruk.append((nx, ny))
            kutular.append((x0, y0, x1, y1, n))
    return kutular


def kareleri_bul(yol: Path) -> list[Image.Image]:
    asil = Image.open(yol).convert("RGB")
    olcek = asil.width / CALISMA
    kucuk = asil.resize((CALISMA, CALISMA), Image.BOX)
    maske = karakter_maskesi(kucuk)
    kutular = bilesenler(maske)
    if not kutular:
        return []
    en_buyuk = max(k[4] for k in kutular)
    secilen = [k for k in kutular
               if k[4] > en_buyuk * 0.45                                   # aksesuar kırıntısı değil
               and k[0] > 1 and k[1] > 1 and k[2] < CALISMA - 2 and k[3] < CALISMA - 2]  # kenara kesik değil
    satir_boyu = max(k[3] - k[1] for k in secilen) if secilen else 1
    secilen.sort(key=lambda k: (round(k[1] / (satir_boyu * 0.8)), k[0]))  # satır satır, soldan sağa
    kareler = []
    tam_maske = Image.new("L", kucuk.size)
    tam_maske.putdata([255 if v else 0 for satir in maske for v in satir])
    tam_maske = tam_maske.resize(asil.size, Image.NEAREST)
    disla = DISLA.get(yol.stem, ())
    secilen = [k for i, k in enumerate(secilen) if i not in disla]
    for x0, y0, x1, y1, _ in secilen[:EN_FAZLA_KARE]:
        kutu = tuple(int(v * olcek) for v in (x0, y0, x1 + 1, y1 + 1))
        kare = asil.crop(kutu).convert("RGBA")
        kare.putalpha(tam_maske.crop(kutu))
        kareler.append(mor_temizle(kare))
    return kareler


# X Mansion ham sayfaları (Hugging Face / Higgsfield) düz magenta zeminli; ama bazı karelerde dış çizgi açık (açık renk
# saç, hale) ve çizgi taşma doldurması saçı/başı yutuyordu (Jean'in saçı, Profesör'ün başı, Storm'un 5. karesi).
# Bu klasörlerde renk anahtarı kullanılır: pembelik = min(R, B) - G (zemin ~150, ayak gölgesi ~95, karakter renkleri <= 45).
RENK_ANAHTARLI = {"mansion"}
PEMBE_DOLGU = 50     # kenardan taşma doldurmada zemin sayılır (gölge ve kenar karışımı dahil; Lockheed'in moru 45)
PEMBE_KESIN = 120    # kapalı boşlukta da (kol ile gövde arası) zemin sayılır: yalnız saf zemin


def renk_maskesi(g: Image.Image) -> np.ndarray:
    """Tam çözünürlükte karakter maskesi (True = karakter). Kenara bağlı pembe bölge + her yerdeki saf zemin atılır;
    sonra 1 px inceltilir (pembe kenar karışımı halesi gider; koyu dış çizgi kalın olduğu için kare bozulmaz)."""
    d = np.asarray(g).astype(int)
    pembe = np.minimum(d[..., 0], d[..., 2]) - d[..., 1]
    # .copy(): fromarray salt okunur bir tampon verir, floodfill onu sessizce değiştirmiyor
    # mavi kırmızıya yakın olmalı: Mystique'in pembe-kırmızı saçı (250,55,91) zemin sayılmasın
    zemin_rengi = (pembe > PEMBE_DOLGU) & (np.minimum(d[..., 0], d[..., 2]) > 80) & (d[..., 2] > d[..., 0] * 0.6)
    engel = Image.fromarray(np.where(zemin_rengi, 0, 255).astype(np.uint8)).copy()
    w, h = engel.size
    for x in range(0, w, 4):
        for y in (0, h - 1):
            if engel.getpixel((x, y)) == 0:
                ImageDraw.floodfill(engel, (x, y), 128)
    for y in range(0, h, 4):
        for x in (0, w - 1):
            if engel.getpixel((x, y)) == 0:
                ImageDraw.floodfill(engel, (x, y), 128)
    karakter = (np.array(engel) != 128) & (pembe <= PEMBE_KESIN)
    ince = Image.fromarray(karakter.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(3))
    return np.array(ince) > 0


def kareleri_bul_renkle(yol: Path) -> list[Image.Image]:
    """Renk anahtarlı ayıklama: kenara değen bileşen (duvar, ayraç çizgisi) boyut eşiğinden ÖNCE elenir; yoksa en büyük
    bileşen o olur ve gerçek kareler küçük sayılırdı."""
    asil = Image.open(yol).convert("RGB")
    tam = renk_maskesi(asil)
    olcek = asil.width / CALISMA
    kucuk = Image.fromarray(tam.astype(np.uint8) * 255).resize((CALISMA, CALISMA), Image.NEAREST)
    kutular = [k for k in bilesenler((np.array(kucuk) > 0).tolist())
               if k[0] > 1 and k[1] > 1 and k[2] < CALISMA - 2 and k[3] < CALISMA - 2]
    if not kutular:
        return []
    en_buyuk = max(k[4] for k in kutular)
    secilen = [k for k in kutular if k[4] > en_buyuk * 0.45]
    satir_boyu = max(k[3] - k[1] for k in secilen)
    secilen.sort(key=lambda k: (round(k[1] / (satir_boyu * 0.8)), k[0]))
    disla = DISLA.get(yol.stem, ())
    secilen = [k for i, k in enumerate(secilen) if i not in disla]
    alfa = Image.fromarray(tam.astype(np.uint8) * 255)
    kareler = []
    for x0, y0, x1, y1, _ in secilen[:EN_FAZLA_KARE]:
        kutu = (max(0, int(x0 * olcek) - 3), max(0, int(y0 * olcek) - 3),
                min(asil.width, int((x1 + 1) * olcek) + 3), min(asil.height, int((y1 + 1) * olcek) + 3))
        kare = asil.crop(kutu).convert("RGBA")
        kare.putalpha(kesik_parcalari_at(alfa.crop(kutu)))
        kare = kare.crop(kare.getbbox())
        kareler.append(kare)
    return kareler


def kesik_parcalari_at(alfa: Image.Image) -> Image.Image:
    """Kırpılan karede başka bir parçanın kenara kesik ucu kalmasın (Mystique'in konuşma balonu): en büyük parça ve
    kırpma kenarına değmeyen parçalar (Storm'un şimşeği, Wolverine'in pençesi) kalır. Etiketleme yarım çözünürlükte."""
    w, h = alfa.size
    yarim = np.array(alfa.resize((max(1, w // 2), max(1, h // 2)), Image.NEAREST)) > 0
    yh, yw = yarim.shape
    etiket = np.zeros(yarim.shape, dtype=np.int32)
    parcalar = []   # (piksel, kenara değiyor mu)
    for y in range(yh):
        for x in range(yw):
            if not yarim[y, x] or etiket[y, x]:
                continue
            no = len(parcalar) + 1
            etiket[y, x] = no
            kuyruk, n, kenar = deque([(x, y)]), 0, False
            while kuyruk:
                cx, cy = kuyruk.popleft()
                n += 1
                kenar = kenar or cx in (0, yw - 1) or cy in (0, yh - 1)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < yw and 0 <= ny < yh and yarim[ny, nx] and not etiket[ny, nx]:
                        etiket[ny, nx] = no
                        kuyruk.append((nx, ny))
            parcalar.append((n, kenar))
    if not parcalar:
        return alfa
    ana = max(range(len(parcalar)), key=lambda i: parcalar[i][0]) + 1
    tut = [i + 1 for i, (_, kenar) in enumerate(parcalar) if i + 1 == ana or not kenar]
    maske = Image.fromarray((np.isin(etiket, tut) * 255).astype(np.uint8)).resize((w, h), Image.NEAREST)
    maske = maske.filter(ImageFilter.MaxFilter(5))   # yarım çözünürlüğün kaba kenarı asıl alfayı kırpmasın
    return Image.fromarray(np.minimum(np.array(alfa), np.array(maske)))


def mor_temizle(kare: Image.Image) -> Image.Image:
    """Arka planın mor/magenta gölge ve sızıntıları saydam yapılır (karakter renklerinde bu ton yok)."""
    d = np.array(kare)
    r, g, b = (d[..., i].astype(int) for i in range(3))
    mor = (r > 90) & (b > 90) & (g < np.minimum(r, b) * 0.6)
    d[mor, 3] = 0
    return Image.fromarray(d)


def normalize(kareler: list[Image.Image]) -> list[Image.Image]:
    """Tüm kareler aynı tuvale, ayakları aynı çizgide, aynı ölçekte."""
    en_yuksek = max(k.height for k in kareler)
    olcek = HEDEF_BOY / en_yuksek
    genislik = int(max(k.width for k in kareler) * olcek) + 4
    sonuc = []
    for k in kareler:
        k = k.resize((max(1, int(k.width * olcek)), max(1, int(k.height * olcek))), Image.LANCZOS)
        tuval = Image.new("RGBA", (genislik, HEDEF_BOY + 2), (0, 0, 0, 0))
        tuval.paste(k, ((genislik - k.width) // 2, HEDEF_BOY + 2 - k.height), k)
        sonuc.append(tuval)
    return sonuc


IKON_KUTULARI = {  # ikonlar_ham.png'de 800 px ölçekli kutular (ızgara çizgileri dışarıda kalır)
    "zarf": (40, 40, 225, 170), "ucak": (300, 40, 480, 170), "rapor": (580, 35, 725, 190),
    "alarm": (55, 220, 215, 370), "zzz": (290, 240, 510, 350), "onay": (50, 410, 225, 545),
    "ampul": (305, 385, 490, 560), "cark": (45, 600, 230, 790), "balon": (305, 615, 500, 770),
}


def ikonlari_hazirla() -> None:
    """Pembe arka plan renk anahtarıyla silinir, ikon kırpılıp 48 px'e indirilir."""
    ham = Image.open(KOK / "varliklar" / "ikonlar_ham.png").convert("RGBA")
    olcek = ham.width / 800
    pembe = np.array(ham)[5:40, 5:40, :3].reshape(-1, 3).mean(axis=0)
    klasor = KOK / "arayuz" / "ikon"
    klasor.mkdir(parents=True, exist_ok=True)
    for ad, kutu in IKON_KUTULARI.items():
        parca = np.array(ham.crop(tuple(int(v * olcek) for v in kutu)))
        uzaklik = np.sqrt(((parca[..., :3].astype(float) - pembe) ** 2).sum(axis=-1))
        parca[uzaklik < 95, 3] = 0
        ikon = Image.fromarray(parca)
        ikon = ikon.crop(ikon.getbbox())
        ikon.thumbnail((48, 48), Image.LANCZOS)
        ikon.save(klasor / f"{ad}.png")
    print(f"{len(IKON_KUTULARI)} ikon")


# Higgsfield ham çıktısı (varliklar/) → uygulamadaki sahne görseli (1600×900)
# X Mansion arka planı (2026-10-22 seçildi): üç aday içinde dolapları masalarla örtülmeyen ve 6 masalı olan arka-plan_3;
# diğer ikisi ham/mansion/_eski/ altında. Görsel değişirse ofis.js'teki SAHNELER.mansion konumları yeniden ölçülür.
ARKA_PLANLAR = {"atolye/genis.png": "arka_plan_atolye.png", "demir/genis.png": "arka_plan_demir.png",
                "ham/mansion/arka-plan_3.png": "arka_plan_mansion.png"}
# Diğer atölyelerin sprite'ları: varliklar/ham/<atölye>/<ad>.png → arayuz/sprite/<atölye>/<ad>/ (+ kendi liste.json'u).
# Demir'de <ad> zırhın, X Mansion'da kostümün (karakterin) anahtarıdır: galeri dosyası (zirhlar.json / kostumler.json)
# ajanı görsele bağlar.
ATOLYE_SPRITELARI = ("demir", "mansion")
ARKA_PLAN_ONEKI = "arka-plan"   # ham atölye klasöründe duran sahne görselleri sprite sayılmaz


def arka_plan_yap(ham: Path, hedef: Path) -> None:
    """Ortadan 16:9 kırpılır (16:9 olmayan ham görsel sünmesin), 1600×900'e indirilir."""
    g = Image.open(ham).convert("RGB")
    w, h = g.size
    if w * 9 > h * 16:
        yeni = round(h * 16 / 9)
        g = g.crop(((w - yeni) // 2, 0, (w - yeni) // 2 + yeni, h))
    elif w * 9 < h * 16:
        yeni = round(w * 9 / 16)
        g = g.crop((0, (h - yeni) // 2, w, (h - yeni) // 2 + yeni))
    g.resize((1600, 900), Image.LANCZOS).save(hedef, optimize=True)


def arka_plani_hazirla() -> None:
    for ham_yol, hedef in ARKA_PLANLAR.items():
        ham = KOK / "varliklar" / ham_yol
        if ham.exists():
            arka_plan_yap(ham, KOK / "arayuz" / hedef)


def spritelari_hazirla(ham: Path, cikti: Path, renkle: bool = False) -> None:
    liste = {}
    for yol in sorted(ham.glob("*.png")):
        ajan = yol.stem
        if ajan.startswith(ARKA_PLAN_ONEKI):
            continue
        kareler = kareleri_bul_renkle(yol) if renkle else kareleri_bul(yol)
        if not kareler:
            print(f"{ajan}: kare bulunamadı")
            continue
        klasor = cikti / ajan
        klasor.mkdir(parents=True, exist_ok=True)
        for eski in klasor.glob("*.png"):
            eski.unlink()
        for i, kare in enumerate(normalize(kareler)):
            kare.save(klasor / f"{i}.png")
        liste[ajan] = len(kareler)
        print(f"{ajan}: {len(kareler)} kare")
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / "liste.json").write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> int:
    ikonlari_hazirla()
    arka_plani_hazirla()
    spritelari_hazirla(HAM, CIKTI)
    for atolye in ATOLYE_SPRITELARI:
        if (HAM / atolye).is_dir():
            spritelari_hazirla(HAM / atolye, CIKTI / atolye, renkle=atolye in RENK_ANAHTARLI)
    return 0


if __name__ == "__main__":
    sys.exit(main())
