# Kalite denetimi: X/LinkedIn Apify bağlantısı (2026-10-14)

KARAR: ONAY
Kritik (commit'i engeller): yok.

Önemli (yakında düzelt):
1. Kırılan testler (yalnız okunarak tespit edildi, çalıştırılmadı):
   - testler/test_sabah_rutini.py:115: regex `if \(\$Pazar -or \$HaberSayi -gt 0\)` artık eşleşmez (betikler/sabah_rutini.ps1:105 `-or $SosyalSayi -gt 0` eklendi).
   - testler/test_sabah_rutini.py:117-119: `assertNotIn("sosyal-izci", web)` artık bilerek kırılır (sabah_rutini.ps1:107).
   - testler/test_brifing_olustur.py:280-284 `test_sosyal_bolum_yok`: brifing_olustur.py:311-314 bölümü eklediği için kırılır.
   Bu üç test, Görkem'in kararıyla değişen sözleşmeyi denetliyor; test-muhendisi oturum sonunda güncellemeli (ters doğrulama: sosyal>0 iken web orkestrası çalışır, sosyal-izci posta ekibinde yok, Sosyal bölümü ozet_suz'dan geçer).
   Bolmeler eşitlik testi (test_sabah_rutini.py:184) etkilenmez: $WebIzin/$WebYasak dizgileri değişmedi.
2. Şüpheli gönderi LLM'e gidiyor: betikler/sosyal_cek.py:66 yalnızca `supheli` bayrağı koyuyor; metin hem veri/sosyal/<tarih>.json'da (günlük) hem telegram_dinleyici.py:387'de (incele) modele aynen gidiyor. Ajan WebFetch'e sahip olduğu için (bolmeler.json web izni) mail ilkesiyle tutarlı olsun: supheli=True ise metni kodla boşalt ya da "[gizlendi]" yap. Sır sızıntısı riski düşük (ortak_yasak .env/secrets okumayı kapatıyor), ama ilke kodda olmalı.
3. İstisna kapsamı: sosyal_cek.py:57 `yanit.json()` (geçersiz JSON → ValueError) ve sosyal_cek.py:75, 87 `int(...)` (sayısal olmayan alan → ValueError/TypeError) RuntimeError dışında; gunluk() döngüsü (sosyal_cek.py:150-154) tüm çekimi düşürür, GORULEN yazılmaz; dinleyicide (telegram_dinleyici.py:377) yakalanmaz. apify() içinde json hatasını sabit RuntimeError'a çevir, int dönüşümlerini güvenli yardımcıya al.

Öneri:
- Harcama: günlük 9 çağrı (X 1+6 arama, LinkedIn 2) × 0,06 $ tavan = en kötü 0,54 $/gün (~16 $/ay); kaynaklar.yaml'daki "~3-4 $" tahmini gerçekçi kullanım. Günlük toplam tavan (ör. sosyal_gunluk_tavan_usd) eklenebilir. /incele'de oran sınırı yok (yalnız doğrulanmış oturum, düşük risk).
- sosyal_cek.py:31-32: X_LINK `(?:\?.*)?` ve LI_LINK `[^\s]+` geniş; alan adı sabit olduğu için güvenli, istersen sorgu dizgisini atıp yalnız yolu gönder.
- .claude/agents/sosyal-izci.md:6 `tools` satırında Write var; headless izin Edit(./veri/ajan/web/**) ile sınırlı olduğu için etkisiz, önceden de vardı.

Uygun bulunanlar (tek satır): bölme ilkesi korunuyor (sosyal veri web bölmesinde, web_yasak posta verisini kapatıyor, posta bölmesi Agent(sosyal-izci) yasaklı); anayasa md. 3 (yalnız okuma, çerez/hesap yok, yazma çağrısı yok); APIFY_TOKEN yalnız başlıkta, hata metinleri sabit; diff'te ve yeni dosyada sır deseni yok; veri/ gitignore'da; serbest metin Apify'a gitmiyor (regex); brifing kodla ve ozet_suz ile birleşiyor; Telegram alıcısı değişmedi; /incele doğrulanmış oturumda (isle); adlar/yorumlar Türkçe; CLAUDE.md 129 satır.
