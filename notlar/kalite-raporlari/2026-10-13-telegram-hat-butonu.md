# Kalite raporu: Telegram hattı butonu + iki düzeltme (2026-10-13)

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- CLAUDE.md 130 satır; kural "130'un altında" diyor. Bu değişiklik satır eklemiyor (+1/-1), ama sınır dolu; bir sonraki eklemede kısaltılmalı.
- betikler/telegram_dinleyici.py:395-400: açılıştaki kuyruk taraması tek getUpdates (en çok 100 güncelleme). 100'ü aşan eski mesajlar canlı döngüde kapıya gider ve şifre denemesi sayılabilir. Boş dönene kadar döngüyle tara.
Öneri:
- ofis/ofis.py:61: "acik" bayrağı nabza dayanıyor; süreç çökerse panel 180 sn boyunca açık gösterir. Bilgi amaçlı, risk yok.
- betikler/dinleyici_baslat.ps1 silindi; commit'te `git rm` (ya da `git add -A`) kullanılmalı. Başka dosyada ona referans kalmadı.
Uygun bulunanlar: md.9 kapısı korunmuş (şifresiz yalnızca "ekle N" ve akşam cevabı, telegram_dinleyici.py:276-277); kapanışta ve açılışta oturum düşüyor (kapi.oturumu_kapat yanlış sayacını ve kilidi korur); köprü süreyi yalnız SURELER anahtarından alıyor, Popen argümanları sabit, kabuk yok; aktiflik.json ve kayitlar veri/ altında (gitignore), headless oturumlar oraya yazamıyor; sır deseni yok; adlar, yorumlar ve mesajlar Türkçe.
