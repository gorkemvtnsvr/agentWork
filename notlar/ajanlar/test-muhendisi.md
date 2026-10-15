# test-muhendisi çalışma notları
<!-- Biçim: YYYY-AA-GG | ne yapıldı | sorun/not -->
2026-10-12 | İlk tur: 130 test yazıldı (117 geçti, 13 kaldı); rapor notlar/test-raporlari/2026-10-12-ilk-tur.md | 2 kritik: sahte Authentication-Results (mail_cek.py:158) ve görünen ad ile persona taklidi (mail_cek.py:72); Epoch AI kaynağı sessizce 0 öğe
2026-10-12 | İkinci tur: ilk tur bulguları (1-9) doğrulandı, 29 test eklendi; 159/159 geçti, rapor ikinci-tur.md | Kalan: left:-9999px / color:white gizli metin ve harf arası boşluklu kaçış yakalanmıyor (düşük)
2026-10-12 | Üçüncü tur: sarmalanmış gövde, veri/ajan yolları, guvenli_metin, sabah_rutini.ps1 (çalıştırılmadı, ParseFile 0 hata) doğrulandı; 179/179 geçti | Not: Izinli'de Read+WebFetch aynı oturumda (bölme ilkesi gerilimi)
2026-10-12 | Dördüncü tur: ajan bölmesi, kasaya_aktar, ozet_suz, sabah_rutini listeleri doğrulandı; 198 geçti/0 kaldı/1 atlandı | Öneri: WebYasak'a Read(./veri/rapor/**); aktarımda is_symlink reddi

- 2026-10-12 beşinci tur: posta_hazirla, excel_takvim, takvim_ekle.ekle (aynı saat koruması) için 23 yeni test; hepsi geçti.
- 2026-10-13 altıncı tur: talimat_sinifi, brifing yeniden yazımı, telegram bölme, butunluk, sabah_rutini; 338 test, 0 kalan, 7 beklenen-hata (üretim hatası: brifing konu/başlık sızıntısı x3, butunluk klasör silme + alarm istisnası, 2 regex yanlış pozitif). Eski brifing testleri gerçek Takvim API'sine bağlanıyordu, mock'landı. Rapor: 2026-10-13-brifing-guvenlik.md
- 2026-10-13 doğrulama: 7 üretim hatası düzeltildi, expectedFailure kaldırıldı; 338 test, 337 geçti, 0 kaldı, 1 atlandı.

- 2026-10-13 akşam turu: Telegram kapısı/dinleyici/ofis/olay_kancasi/butunluk/gundem_numarala/bolmeler eşitliği; 143 yeni test, paket 483 test, 480 geçti, 2 kaldı, 1 atlandı. Üretim hatası 2 (düşük): telegram_kapi.py:60 non-hex özet ValueError, ofis.py:55 sözlük olmayan JSON satırı AttributeError. Rapor: 2026-10-13-oturum-sonu.md (ikinci bölüm)
- 2026-10-13 ofis egitim turu: Kopru.egitim (15 test) ve nesneleri_hazirla (5 test, geçici KOK + sentetik görsel) eklendi; testler/test_ofis.py 38/38 geçti, üretim hatası yok. Not: egitim() klasör adı *.md ise de ad döner (düşük, pratikte önemsiz).

## 2026-10-13 · haber_cek: hf_trend_cek, kaggle_cek, yeni kaynaklar
- testler/test_haber_cek.py: +12 test (HfTrendTest, KaggleTest, GithubTrendingDesenTest, yeni kaynak kaydı). Ağ yok; hc.ortam ve requests.get yamalı, .env okunmadı.
- Sonuç: 30 test, 28 geçti, 2 kaldı. Kalan ikisi gerçek üretim hatası: HF_KIMLIK ve KAGGLE_REF "." karakterine izin verdiği için "../x", "./x", "a/.." geçiyor (link .../../x). Düşük risk (aynı alan adı), regex'e nokta dizini reddi eklenmeli.
- Ders: kimlik süzme regex'lerinde karakter sınıfına "." koyunca yalnızca nokta içeren dizinler de geçer; reddi ayrıca test et.

## 2026-10-14 · sosyal_cek, brifing --bolum, sabah_rutini -Yalniz, ofis rutin_calistir
- +73 test (test_sosyal_cek.py yeni; BolumTest, TekAjanTuruTest, RutinTurTest). 589 test geçti, 1 bilinen hata işaretli. Apify/Popen mock.
- Bulgular: --tumu görülen listesine yinelenen yazıyor; test_calistir.py emojili hatada UnicodeEncodeError ile çöküyor.
- Ders: kodlama ve kaçış sorunlarında (heredoc içinde \n) test dosyalarını Write/Edit ile yaz; Python heredoc'ta ters bölü dizileri bozulabiliyor.

## 2026-10-15 · Telegram şifresiz akış, şef modu
- Şifreli akış testleri güncellendi; +hız sınırı, acil kilit, oturumu_tazele, kilitliyken model çağrılmaz, sef_izinleri, şef yönlendirmesi, GUNDEM_ATFI, gonderi_baglantilari. 259 test (5 modül) geçti. Hata yok; 3 gözlem raporda.
- Ders: Python/bash heredoc içinde kesme işareti ve üçlü tırnak komutu bozdu; uzun test bloklarını Write ile dosyaya yazıp küçük bir yama betiğiyle birleştir.

## 2026-10-15 atölyeler
- testler/test_atolyeler.py (104 test) eklendi; test_ofis.py `olaylar` beklentisi `atolye` alanına uyduruldu.
- Bulgu: atolyeler.py:17 ve atolyeye_aktar.py:28 regex `$` sondaki satır sonunu kabul ediyor (fullmatch/\Z). Rapor: notlar/test-raporlari/2026-10-15-atolyeler.md

## 2026-10-15 zırh galerisi
57 yeni test (test_atolyeler.py). 2 üretim hatası: galeri_oku sayısal anahtar kabulü (ofis.py:66), boş/görünmez ad anahtara düşmüyor (ofis.py:75). Rapor: notlar/test-raporlari/2026-10-15-zirh-galerisi.md.
