# Kalite raporu: Şef paneli, temizlikçi, ekip denetimi, token maskeleme (2026-10-14)

KARAR: ONAY

Kritik (commit'i engeller): yok.

Önemli (yakında düzelt):
- ofis/sef_paneli.py:153-155 `calisiyor` kontrolü ile atanması atomik değil. pywebview js_api çağrılarını ayrı iş parçacıklarında çalıştırır; çift tıklamada iki `claude` süreci açılabilir. O durumda `self.surec` yalnız birini tutar, `durdur` öbürünü öldüremez. Kontrol ve atama `self.kilit` altında yapılmalı.
- ofis/sef_paneli.py:172-177 yalnızca OSError yakalanıyor. Akışta JSON nesnesi olmayan bir satır gelirse (`json.loads("123")` gibi) `v.get` AttributeError atar. `finally` durumu temizliyor ama hata metni boş kalır ve iş parçacığı sessizce ölür. `_satir_isle` içinde `isinstance(v, dict)` kontrolü yapılmalı.
- ofis/sef_paneli.py:343 `transcribe` istisnası yakalanmıyor; ses hatası köprüye ham istisna olarak döner. `try/except` ile `{"hata": ...}` dönmeli.

Öneri:
- betikler/olay_kancasi.py:34 `lstrip` içindeki BOM görünmez bir karakter. Okunabilirlik için `"﻿"` kaçışı kullanılmalı.
- Panel oturumunda mail, web ve Bash aynı süreçte bulunuyor; bölme ilkesinin istisnası bu. Etkileşimli oturumla eşdeğer olduğu ve Görkem açıkça seçtiği için kabul edildi. Panelde mail içeriği okunurken enjeksiyon riskinin etkileşimli oturumla aynı olduğu EKIP.md'de bir satırla belirtilmeli.

Uygun bulunanlar (tek satır):
- Sırlar: diff'te token, parola ya da `.env` yok; desen taraması temiz. `panel_kapi.json` yalnızca `yanlis` ve `kilit_bitis` tutuyor, `oturum` ve `son_hareket` siliniyor (sef_paneli.py:103-105). `sifre_dene` parola yazmıyor.
- XSS: Şef metni `guvenliYaz` ile yazılıyor (textContent + `<b>` düğümü); araç özetleri ve denetim kartları da textContent kullanıyor. Yeni `innerHTML` yok; img src sabit.
- Kabuk: komut liste olarak veriliyor, `shell=False`, metin stdin'den gidiyor. `taskkill /T /F /PID` yalnızca kendi sürecinin pid'ine uygulanıyor.
- Kapı: kapalıyken tüm `sef_*`/`ses_*` yöntemleri hata dönüyor. `_` önekli alanlar köprüye açılmıyor. Pencere kapanınca süreç durduruluyor.
- telegram_bot.py:34-40: token maskeleniyor ve `from None` ile URL'li zincir bastırılıyor. İstisna türü korunuyor.
- Temizlikçi kancaları (settings.json) ve ekip_denetle.py salt okuma, 0 token.
- Anayasa md. 9 güncellemesi Görkem'in kararıyla tutarlı. CLAUDE.md 129 satır (< 130).
- Adlar, yorumlar ve mesajlar Türkçe. Test çalıştırılmadı (Görkem'in isteği); yalnızca kod okundu.
