# Kalite raporu: Telegram şef modu + gönderi tam metni (2026-10-15)

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- CLAUDE.md tam 130 satır; kural "130'un altında". Bir satır kısalt (CLAUDE.md:100 yeni satır EKIP.md'de zaten var).
- Şef bölmesi hiçbir testte yok: sef_izinleri için Write/Edit yalnız veri/ajan/sef, WebFetch/WebSearch/Bash yasak testi ekle (ayarlar/bolmeler.json:23, testler/test_sabah_rutini.py:200).
Öneri:
- veri/ajan/sef/istekler.md, web/posta çıktısı okumuş modelin yazdığı dosya; panelde talimat değil veri olarak okunmalı (istemler/sef_telegram.md:19).
- GUNDEM_ATFI "saat 9'da" gibi ifadeleri de yakalar; madde sosyal kaynaklıysa her mesajda Apify çağrısı (~0,002 $). Önbellek ya da daha dar kalıp (betikler/telegram_dinleyici.py:174).
- SEF_CAGIR "şefi çağırır mısın"ı yakalamaz (\b); Haiku'ya düşer, zararsız (telegram_dinleyici.py:237).
Uygun: Md. 9 sağlanıyor (headless.json deny + izin yalnız Edit(./veri/ajan/sef/**), -p'de izinsiz yazma reddedilir, bütünlük kilidi kilitli_calistir'da); bölme ilkesi korunuyor (şefin web/kabuk/alt ajanı yok, dışarı kanal yok; ham mail/karantina yasak); supheli_tespit 8000 karakterlik kesilmiş tam metinde çalışıyor ve şüpheli metin gizleniyor (sosyal_cek.py:80-84); RuntimeError mesajlarında sır yok; oturum kapanınca mod/sef_kimligi düşüyor; sır taraması temiz; testler: test_s* 75 OK, test_telegram_* 119 OK.

## Ek tur (öneri düzeltmeleri)
KARAR: ONAY. CLAUDE.md 129 satır; "saat 9'da" eşleşmiyor; SEF_CAGIR "çağırır mısın" kapsıyor; istekler.md notu eklendi; test_telegram_* OK.
Öneri: GUNDEM_ATFI "2'si" ve "3'ünü" kalıplarını kaçırıyor (telegram_dinleyici.py:173); bu durumda mesaj sohbete düşüyor, zararsız.
