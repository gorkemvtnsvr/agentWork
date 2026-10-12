# Test raporu: beşinci tur (2026-10-12)

Komut: `python betikler/test_calistir.py posta_hazirla excel_takvim takvim_ekle`
Sonuç: **39 test: 39 geçti ✅, 0 kaldı ❌, 0 atlandı** (yeni: 10 + 10 + 3 = 23 test; kalanı mevcut takvim_ekle testleri). Tek tur yetti.
Gerçek takvim/Gmail/ağ kullanılmadı: `VERI` geçici klasöre yönlendirildi, servis mock'landı, xlsx geçici dosya.

## 1. posta_hazirla.py (testler/test_posta_hazirla.py)
- eleme_girdisi yalnızca belirsizleri yazıyor, özet 600 karakter, alanlar {id, kimden, konu, ozet} ✅
- analiz_girdisi: persona + önemli her zaman ✅; eleme dosyası yokken belirsizler "bekliyor" ✅; dosya varken yalnızca onemli/etkinlik ✅
- Bilinmeyen id, geçersiz etiket, sözlük olmayan öğe ✅; bozuk JSON çökertmiyor (belirsizler girmiyor) ✅
- Şüpheli/gereksiz girmiyor, şüpheli yalnızca sayı, gövdesi çıktıda yok ✅; aday_etkinlikler yalnızca seçilen maillere ait ✅; aday dosyası/posta yoksa güvenli ✅

## 2. excel_takvim.py (testler/test_excel_takvim.py)
- Tek gün + tek saat (1 saat) ✅; saat aralığı ✅; aralık + saat yalnızca hafta içi (09-18.10.2026 → 6 gün) ✅
- Saatsiz aralık: "başlıyor"/"bitiyor" tüm gün ✅; "23.59": bitiş > başlangıç ✅
- Meet linki bulunuyor ve konum oluyor ✅; evil.com, evil-zoom.us, meet.google.com.evil.com konum olmuyor ✅
- main: `--deneme` ile servis/ekle/yazma çağrılmıyor ✅. Not: `--deneme` zorunlu değil (parametresiz çalışırsa ekler); `main` yalnızca --deneme ile test edildi, deneme dışı yol yalnızca sahte servisle.

## 3. takvim_ekle.ekle (testler/test_takvim_ekle.py)
- Aynı saatte asistan_anahtar'lı etkinlik varsa insert çağrılmıyor ✅; asistansız etkinlik veya boş liste → insert çağrılıyor ✅

## Kapsanmayan riskler
- Başlık satırı olmayan xlsx (`StopIteration`), OTURUM/SAAT sütunu eksik xlsx (`KeyError`) denenmedi; kod yakalamıyor.
- Gerçek Google API yanıt biçimi ve saat dilimi kayması (+03:00 sabiti) mock'la doğrulanamaz.
