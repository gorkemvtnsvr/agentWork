# Kalite raporu: Telegram dinleyici + kapı (2026-10-13)

KARAR: RED

Kritik (commit'i engeller):
- betikler/telegram_dinleyici.py:252-263 — Akşam penceresi (12 saat) kapıdan ÖNCE değerlendiriliyor. Şifre istendikten
  (sifre_istendi) sonra 21:00 sorusu gelirse Görkem'in yazdığı şifre görev sayılır ve düz metin olarak
  ayarlar/gorevler/<tarih>.md'ye yazılır: bu dosya git'te izleniyor (ayarlar/gorevler/.gitkeep), brifingde Telegram'a
  geri gider ve web bölmesi Read ile okuyup WebFetch ile dışarı sızdırabilir (ayarlar/ okuma yasağı yok).
  Düzeltme: akşam dalını `kapi.sifre_bekleniyor(kapi.durum_oku())` iken atla; şifre denemesi her zaman önce gelsin.

Önemli (yakında düzelt):
- betikler/telegram_kapi.py:68-74 — Docstring "iletilmiş mesaj kabul edilmez" diyor ama forward_origin/forward_from
  kontrolü yok. İletilmiş yabancı metin şifresiz akşam/görev yoluna girebilir. `mesaj.get("forward_origin") or
  mesaj.get("forward_from") or mesaj.get("forward_from_chat")` varsa reddet.
- CLAUDE.md 139 satır; kural 130 altı. Yeni "Gün içi Telegram" bölümünü EKIP.md'ye taşı, CLAUDE.md'de 2 satır bırak.
- CLAUDE.md:112 — "Cevaplar ve ekle N onayları sabah rutininin başında toplanır" artık dinleyici çalışırken geçersiz.

Öneri:
- .claude/headless.json deny listesine Edit(./veri/butunluk_telegram/**) ve Edit(./veri/telegram/**) ekle
  (sabah deposundaki gibi ikinci savunma hattı; şu an yalnız allowedTools'un darlığına dayanıyor).
- ayarlar/bolmeler.json web ek_yasak'a Read(./ayarlar/gorevler/**) eklemeyi düşün (görev metni kişisel veri).
- telegram_bot.py:topla — dinleyici çökmüşken bekleyen şifre mesajı topla'ya görev olarak düşebilir; aynı korumayı ekle.

Uygun: yetkili_mi (chat+private+from id+bot değil), scrypt + compare_digest, kilit/sayaç, yanlış şifrede bekleyen
mesajın atılması, stdin ile model girdisi, niyet çıktısının beyaz liste ile süzülmesi, posta bölmesi yalnız Read,
web bölmesinde posta yolları yasak, takvim_onayla yalnız rakam geçirir, sır taraması temiz, Türkçe kuralı uygun.

## İkinci tur (düzeltme farkı)
KARAR: ONAY
Kritik: yok. Akşam dalı şifre beklenirken atlanıyor (betikler/telegram_dinleyici.py:255); şifre görev dosyasına düşemez.
Önemli: yok. İletilmiş mesaj reddi (betikler/telegram_kapi.py:73-75); CLAUDE.md 130 satır.
Öneri: headless.json deny 4 yeni yol ve web Read(./ayarlar/gorevler/**) (bolmeler.json:20 = sabah_rutini.ps1:33) uygun. topla() gerekçesi kabul.
