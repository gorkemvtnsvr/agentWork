# Kalite denetimi: 2026-10-13, atölye tek sahne + ikon + Kaggle/HF/GitHub kaynakları

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt): yok.
Öneri:
- ofis/sprite_hazirla.py:158 `NESNE_GENISLIK = {"egitim_kosesi": 250}` ve `nesneleri_hazirla` ölü kalıntı. Ham dosya varliklar/nesne/ altında duruyorsa betik silinen ofis/arayuz/nesne/egitim_kosesi.png'yi yeniden üretir. Kaldırılmalı.
- ofis/ajan_ofisi.ico ve ofis/arayuz/favicon.png henüz izlenmiyor (??). Commit'e eklenmeli, yoksa ofis.py:102 IKON yok sayılır ve ikon sessizce görünmez.
- CLAUDE.md tam 130 satır; kural "altında" diyor. Bu diff'te değişmedi, ama bir sonraki eklemede sınır aşılır.

Uygun bulunanlar (tek satır):
- Anayasa: Kaggle/HF isteği yalnızca GET ile listeleme yapıyor. Gönderme, silme, üyelik, satın alma, Telegram veya takvim yolu yok.
- Sırlar: Kaggle kimliği ortam() ile .env'den alınıyor ve yalnızca requests auth'a gidiyor (haber_cek.py:105). Hata mesajlarında yalnızca HTTP kodu ya da sabit metin var. Diff'te değer yok, .env gitignore'da. Desen taramasında eşleşme yok.
- Enjeksiyon: yeni öğeler main içinde supheli_tespit'ten geçiyor (haber_cek.py main). HF_KIMLIK ve KAGGLE_REF linki sabit alana kilitliyor, "../x" geçmiyor. Başlık ve özet kisa() ile kısaltılıyor.
- Bölme: yeni kaynaklar haber verisi olarak veri/haber/'e yazılıyor ve yalnızca web/araştırma bölmesine gidiyor; posta verisine karışmıyor.
- ofis.py: _windows_kimligi dar istisna yakalıyor. _pencere_ikonu'daki geniş except yorumla gerekçelendirilmiş ve yalnızca süs işini sarıyor; kabul edilebilir.
- Arayüz: gokdelen, klasik, pano ve sahne-sec için kalan referans yok. Object.hasOwn eski satır; WebView2'de destekleniyor. ofis-sahne-2 anahtarı eski kaydı geçersiz kılıyor, doğru.
- Testler: 68/68 geçti (şefin bildirimi). Adlar ve yorumlar Türkçe.
