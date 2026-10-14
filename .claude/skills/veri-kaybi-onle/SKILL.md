---
name: veri-kaybi-onle
description: Günlük veri dosyası (veri/<tür>/<tarih>.json) yazan ya da "görülen" listesi tutan betik yazarken/düzenlerken kullan. Gün içi ikinci tur ve yazma sırası kaynaklı veri kaybını önler.
---

# Veri kaybını önleme (2026-10-14'te iki kez yaşandı)

1. **Üzerine yazma, birleştir.** Gün dosyası gün içinde birden çok kez yazılabilir (sabah rutini, Ajan Ofisi
   "Çalıştır", elle tur). Mevcut dosyayı oku, yeni öğeleri bağlantıya göre tekilleştirip ekle.
2. **Sıra: önce asıl veri, sonra yardımcı durum, en son ekran.** `json_yaz(gün dosyası)` → `görülen` listesi →
   `print`. Ekrana yazma (Windows cp1254 konsolu `→` gibi karakterde düşer) veriyi kaybettirmemeli.
3. **Yeni sayısını ayrı tut.** Birleşen dosyada `ogeler` günün toplamıdır; ajanı tetikleyen sayı `yeni` alanından
   okunur, yoksa gereksiz model çağrısı olur.
4. **Kurtarma yolu bırak.** "Görülen" listesini yok sayan bir bayrak (`--tumu`) kaybolan günü yeniden çekebilsin.
5. **Atlanan öğeyi say.** Dönüştürücü `None` döndürüyorsa (boş sonuç, tanınmayan tip) sayaçla görünür kıl;
   sessiz sıfır, kaynağın bozulduğunu gizler.
