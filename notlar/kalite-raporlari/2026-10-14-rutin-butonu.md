# Kalite raporu: 2026-10-14, "Rutini şimdi çalıştır" butonu

KARAR: ONAY
Kritik (commit'i engeller): Yok.

Önemli (yakında düzelt):
- ofis/ofis.py:115 `rutin_calistir` (ve `rutin_durum`) `self._kapali()` kapısını kontrol etmiyor. Aynı dosyadaki
  `toplanti_baslat` (ofis.py:145) kontrol ediyor. Rutin token harcıyor, Telegram'a yazıyor ve git push yapıyor;
  panel kilitliyken tetiklenememeli. Başa `if self._kapali(): return self._kapali()` ekle.
- ofis/ofis.py:115-117 Çift çalışma koruması yalnızca bu panelin başlattığı süreci görüyor. 08:00 Görev Zamanlayıcı
  turu ya da ikinci bir ofis kopyası aynı anda çalışabilir; sonuç çift brifing ve git çakışması olur.
  betikler/sabah_rutini.ps1 içinde kilit yok. Öneri: ps1 başında kilit dosyası ya da isimli Mutex kullan; panel de
  bu kilide baksın.

Öneri:
- ofis/ofis.py:104-107 `son` değeri log dosyasının mtime'ından geliyor. Zamanlanmış tur sürerken panel bunu
  "bitti" diye gösterir. Kilit eklenince durum o kilitten okunabilir.
- ofis/arayuz/stil.css:358 `.rutin-dugme`, `.tg-kapat` ile `.tg-kapat:hover` arasına girmiş. Bunu kuralın altına taşı.
- `-WindowStyle Hidden` ile CREATE_NO_WINDOW aynı işi yapıyor; ikisinin birlikte olması zararsız.

Uygun bulunanlar: komut enjeksiyonu yok (argümanlar sabit, dışarıdan girdi alınmıyor). Arayüz yalnızca textContent
kullanıyor. Hata yolu yakalanıyor ("Rutin başlatılamadı."). Adlar ve mesajlar Türkçe. Anayasa ihlali ve sır yok
(diff'te token deseni yok). Yeni süreç grubu kullanılması bilinçli bir tercih. Test çalıştırılmadı (talimat gereği).
