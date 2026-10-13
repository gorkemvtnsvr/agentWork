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
DISLA = {"arastirma-izci": (2,), "tasarruf-denetcisi": (2,), "ogretmen": (0, 1, 5), "caylak": (3, 7)}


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


def arka_plani_hazirla() -> None:
    ham = Image.open(KOK / "varliklar" / "ofis_arka_plan.png").convert("RGB")
    ham.resize((1600, 900), Image.LANCZOS).save(KOK / "arayuz" / "arka_plan.png", optimize=True)


NESNE_GENISLIK = {"egitim_kosesi": 250}  # sahnedeki genişlik (px)


def nesneleri_hazirla() -> None:
    """varliklar/nesne/*.png: karakterle aynı dış çizgi maskesi; büyük parçaların birleşimi tek nesne olur."""
    klasor = KOK / "arayuz" / "nesne"
    klasor.mkdir(parents=True, exist_ok=True)
    for yol in sorted((KOK / "varliklar" / "nesne").glob("*.png")):
        asil = Image.open(yol).convert("RGB")
        kucuk = asil.resize((CALISMA, CALISMA), Image.BOX)
        maske = karakter_maskesi(kucuk)
        kutular = bilesenler(maske)
        en_buyuk = max(k[4] for k in kutular)
        parcalar = [k for k in kutular if k[4] > en_buyuk * 0.05]
        tam = Image.new("L", kucuk.size)
        tam.putdata([255 if v else 0 for satir in maske for v in satir])
        izin = Image.new("L", kucuk.size)
        for x0, y0, x1, y1, _ in parcalar:
            izin.paste(tam.crop((x0, y0, x1 + 1, y1 + 1)), (x0, y0))
        nesne = asil.convert("RGBA")
        nesne.putalpha(izin.resize(asil.size, Image.NEAREST))
        nesne = mor_temizle(nesne)
        nesne = nesne.crop(nesne.getbbox())
        en = NESNE_GENISLIK.get(yol.stem, 200)
        nesne.resize((en, int(nesne.height * en / nesne.width)), Image.LANCZOS).save(klasor / yol.name)
        print(f"nesne: {yol.stem}")


def main() -> int:
    ikonlari_hazirla()
    arka_plani_hazirla()
    nesneleri_hazirla()
    liste = {}
    for yol in sorted(HAM.glob("*.png")):
        ajan = yol.stem
        kareler = kareleri_bul(yol)
        if not kareler:
            print(f"{ajan}: kare bulunamadı")
            continue
        klasor = CIKTI / ajan
        klasor.mkdir(parents=True, exist_ok=True)
        for eski in klasor.glob("*.png"):
            eski.unlink()
        for i, kare in enumerate(normalize(kareler)):
            kare.save(klasor / f"{i}.png")
        liste[ajan] = len(kareler)
        print(f"{ajan}: {len(kareler)} kare")
    (CIKTI / "liste.json").write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
