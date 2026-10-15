# Kalite raporu: sabah rutini günde-bir-kez / -Zorla / -Kontrol (2026-10-15)

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- ofis/ofis.py:113-121 `rutin_durum` kilidi yalnız 60 dk tazeliğiyle değerlendiriyor; PID kontrolü yok. Süreci ölmüş taze kilitte betik (sabah_rutini.ps1:21-27 KilitCanli) turu serbest bırakır ama ofis "Rutin zaten çalışıyor" deyip elle turu reddeder. İki taraf aynı ölçütü kullanmalı.
Öneri:
- betikler/sabah_rutini.ps1:168-169 Çok parçalı brifingde yarıda Telegram hatası: işaret yazılmaz, sonraki açılışta önceki parçalar tekrar gider (çift mesaj). Kabul edilebilir.
- sabah_rutini.ps1:34-36 Rutin çalışıp yalnız Telegram başarısız olduysa uyarı metni "çalışmadı" der; "tamamlanmadı" daha doğru.
- sabah_rutini.ps1:24 PID yeniden kullanımı (60 dk içinde) kilidi canlı gösterebilir; düşük olasılık.
Uygun: $LASTEXITCODE doğru (native komut global değişkeni ayarlar, Out-File sıfırlamaz; telegram_bot hata halinde istisnayla sıfırdan farklı çıkar). Kontrol metni çift tırnaksız, dosya UTF-8 BOM'lu (Türkçe karakter PS 5.1'de bozulmaz). Anayasa: alıcı yalnız .env chat_id, yeni yazma yalnız veri/; sır yok. CLAUDE.md 129 satır. Testler 75/75.
