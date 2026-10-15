# Kalite raporu 2026-10-15: Telegram şifresiz kapı

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- betikler/telegram_dinleyici.py:401-416: 0-token işler ("ekle N", akşam cevabı) kilit ve hız kontrolünün (satır 425) önünde. /kilitle veya hız kilidinden sonra da ele geçmiş hesap bekleyen takvim davetlerini onaylayabilir ve görev dosyasına yazabilir; bu mesajlar hız sayacına da girmez. Etki sınırlı (takvim yalnız ekleme, görev yalnız brifinge düşer), ama acil kilit "tam kilit" değil. Düzeltme: `acil_kilit` (en azından) varken 0-token işler de reddedilsin.
- Kalan risk (hesap ele geçerse): /posta ile mail özetleri (salt okuma), şef modu ile repo okuma (ham posta/karantina/.env/secrets hariç; veri/ajan/posta özetleri, notlar, ayarlar/gorevler okunur), web/Apify harcaması. Yazma, mail, takvim değişikliği, korumalı dosya yok. Saatte 40'ın altında kalan yavaş saldırgan alarm üretmez; tespit Görkem'in sohbeti görmesine kalır.
Öneri:
- betikler/telegram_dinleyici.py:445 civarı (oturumu_tazele True): yeni oturum açılışında kısa bildirim ("Telegram oturumu açıldı HH:MM") yavaş saldırıyı görünür kılar.
- betikler/telegram_kapi.py:33 SIFRE_BEKLEME ve sifre_bekleniyor artık Telegram'da kullanılmıyor; ölü kod temizlenebilir.
- ayarlar/bolmeler.json ortak_yasak: `Read(./token*.json)` / `Read(./**/token*.json)` eklenmesi anayasa md. 6 ile birebir olur (bu değişiklikten bağımsız).
Uygun: md. 9 yeni metni tutarlı, 1-8 ve korumalı dosya kuralı aynen duruyor; acil kilit Telegram'dan açılamıyor (yalnız kilit-ac CLI, telegram_kapi.py:193); hız sayacı /cikis ile sıfırlanmıyor; izlenen belgelerde eski "şifreli Telegram" ifadesi yok (yalnız gitignore'daki veri/butunluk*/kopya); CLAUDE.md 129 satır (sınırda); sır yok; testler 259/259; adlar Türkçe.

Ek tur (Önemli-1 düzeltmesi): ONAY. telegram_dinleyici.py:400-409 acil kilitte 0-token işler kapalı, mesaj kilit yoluna düşüyor; hız kilidinde 0-token açık kalıyor (kabul edilebilir).
