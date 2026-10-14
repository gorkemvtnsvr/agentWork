# Kalite raporu: 2026-10-14, Şef paneli sesli cevap

Kapsam: `git diff` (4823dfb sonrası). Kapsamda 6 dosya var: ofis/sef_paneli.py, ofis/ofis.py, ofis/arayuz/{index.html, ofis.js, stil.css}, notlar/ajanlar/arayuz-tasarimcisi.md. Test çalıştırılmadı; Görkem'in isteğiyle yalnızca kod okundu.

KARAR: ONAY

Kritik (commit'i engeller): yok.

Önemli (yakında düzelt):
- requirements.txt: `edge-tts` listede yok. Yeni kurulumda ImportError yakalanır ve her seferinde çevrimdışı sese düşülür; Microsoft'un doğal sesi hiç çalmaz. Bağımlılık eklenmeli.
- ofis/sef_paneli.py:297: `asyncio.run(uret())` için zaman aşımı yok. Ağ asılı kalırsa köprü çağrısı dönmez ve arayüz "Sesleniyor..." durumunda takılır (ofis.js:1419). Sustur ve Esc ile kurtarılabiliyor. Çağrı `asyncio.wait_for(..., 15)` ile sarılmalı.
- Veri çıkışı: Şef'in cevabı (mail özeti de içerebilir) okunmak üzere Microsoft'un edge-tts servisine gidiyor. Görkem bunu biliyor ve kabul etti. Bu bölme kuralının dışında kalan bir dış veri akışı olduğu için EKIP.md'ye tek satırla yazılmalı.

Öneri:
- ofis/arayuz/ofis.js:1427: `sesCal`, `kaynak` değerinin `data:audio/` ile başladığını denetleyebilir (savunma derinliği; köprü yerel olduğu için risk düşük).
- ofis/sef_paneli.py:264: `import re` fonksiyonun içinde. Çevredeki kodla uyum için modül başına taşınabilir.

Uygun bulunanlar:
- Anayasa: Değişiklik mail, takvim, sosyal medya ya da Telegram alıcısına dokunmuyor.
- Sırlar: Desen taramasında sonuç çıkmadı; `.env` ya da `secrets/` diff'te yok.
- XSS: Şef metni ve durum yazıları textContent ile basılıyor (`sefHalYaz`, `mesajOgesi`); yeni innerHTML kullanımı yok. data-URL yalnızca `new Audio()`'ya gidiyor ve ses diske yazılmıyor.
- localStorage: okuma ve yazma try/catch içinde; speechSynthesis çağrıları korumalı.
- `sef_seslendir`: kapı kapalıyken `_kapali()` ile reddediliyor.
- Önceki QC maddeleri: kilit altında `calisiyor` kontrolü (sef_paneli.py:158), nesne olmayan JSON satırı (sef_paneli.py:210) ve transcribe hatasının yakalanması (sef_paneli.py:396) zaten HEAD'de; bu diff'te yer almıyorlar.
- Mantık: `gonderiliyor` bayrağı çift gönderimi kesiyor; reddedilen gönderimde balon geri alınıyor ve metin kutuya dönüyor; kimlik sayacı eski sesi düşürüyor; yedek ses 4 sn içinde başlamazsa kesiliyor.
- Kurallar: Adlar ve yorumlar Türkçe; CLAUDE.md 129 satır.
