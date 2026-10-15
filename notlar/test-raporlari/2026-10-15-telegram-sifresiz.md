# Test raporu 2026-10-15: Telegram şifre adımı kaldırıldı + şef modu

Kapsam: betikler/telegram_kapi.py, betikler/telegram_dinleyici.py (mesaj_isle, isle, sef_izinleri, GUNDEM_ATFI, gonderi_baglantilari), ayarlar/bolmeler.json.
Çalıştırma: python betikler/test_calistir.py telegram_kapi telegram_dinleyici telegram_bot sosyal_cek sabah_rutini
Sonuç: 259 çalıştı, 259 geçti, 0 kaldı (ağ yok, claude/Apify taklit, geçici veri).

## Güncellenen (şifreli akışa dayanan testler)
- Silinen sınıf: MesajIsleSifreBekleniyorTest (3 test). Yerine tek test: eski durumdaki sifre_istendi/bekleyen aksam cevabını engellemez, deleteMessage çağrılmaz.
- MesajIsleKapiTest yeniden yazıldı: ilk mesaj doğrudan işlenir (şifre sorulmaz, bekleyen yok, bildirim yok), şifre benzeri metin sıradan mesaj, 30 dk sonra bağlam düşer ama mesaj işlenir.
- Akşam cevabı/komut testlerinde "Oturum kapalı" beklentisi kaldırıldı; mesaj isle'ye gider.
- HatKapaliykenTest: şifre alanları yerine hız sayacı/kilit; /kilitle kuyrukta işlenmez, durum dosyası byte düzeyinde değişmez.
- test_telegram_kapi: oturumu_kapat artık sef_kimligi, mod; acil_kilit ve mesajlar korunur.
- Yabancı hesap yok sayılır testi (MesajIsleKimlikTest) değişmeden geçiyor.

## Yeni testler
- HizSiniriTest: 40 serbest, 41. kilitler (1 saat), 3600 sn eski pencere dışı, 3599 içi, kilit sonrası sayaç sıfır.
- AcilKilitTest: acil_kilitle + kilitli (süre dolmaz) + kilit-ac temizliği (main) + durum komutu kilidi değiştirmez.
- OturumuTazeleTest: 1800 sn sınırında sohbet_kimligi/sef_kimligi/mod düşer, 1799'da korunur; kilit alanları korunur.
- MesajIsleKilitHizTest: /kilitle (büyük harf dahil), kilit bildirimi bir kez, kilit-ac sonrası hat açılır, hız aşımı alarm+isle çağrılmaz.
- KilitliykenModelCagrilmazTest (gerçek isle, claude_calistir taklit): acil kilit, süreli kilit, hız aşımında claude hiç çağrılmaz; kontrol testi kilitsizken çağrıldığını doğrular.
- SefIzinleriTest: yazma yalnız Edit(./veri/ajan/sef/**); düz Write/Edit yok; WebFetch/WebSearch/Bash/PowerShell/Agent/Task yasak; Read(./veri/posta/**) ve karantina, .env, secrets yasak; bolmeler.json tüm öğeler boşluksuz.
- SefYonlendirmeTest: /sef metin, /sef boş, "Şefi çağırır mısın? x", /bitir ve "şefi bırak", mod=sef iken düz mesaj şefe (devam kimliği sürer), mod yokken niyete, hata olunca bağlamsız yeniden deneme.
- GonderiYonlendirmeTest, GundemAtfiTest, GonderiBaglantilariTest (en fazla 2, tekrarsız, profil bağlantısı sayılmaz, gündem atfı yalnız tek gönderi bağlantıları).

## Hata: yok. Gözlemler (üretim kodu değiştirilmedi)
1. GUNDEM_ATFI "2'nin" (tamlayan eki -nin) eşleşmez; "3'ün" eşleşir. Düşük risk, yalnız atıf kaçar.
2. sef_izinleri araclar listesi "Write" içerir ama izinde Write yok; headless'ta Write reddedilir (web_izinleri ile aynı desen). Şef istemi "not düşer" derken Edit kullanmalı; yeni dosya için Edit çalışmayabilir (Write olmadan dosya oluşturulamaz). Gerçek oturumda doğrulanmadı.
3. hiz_asildi sayacı "/kilitle" ve komutları da sayar; sorun değil.

## Kapsanmayan riskler
- Gerçek claude/Telegram/Apify çağrısı yok (taklit). Şef bölmesinin gerçekten yalnız veri/ajan/sef/ altına yazabildiği canlı doğrulanmadı.
- gonderi_verisi (Apify) ve sef_paneli.py şifre akışı bu turda test edilmedi.
