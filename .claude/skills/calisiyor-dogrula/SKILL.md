---
name: calisiyor-dogrula
description: Bir arka plan süreci, zamanlanmış görev, dinleyici ya da rutin için "çalışıyor/kuruldu/açık" demeden ÖNCE kullan. Belge ve ilk başarılı başlangıç yeterli kanıt değil; süreç bir süre sonra yeniden doğrulanır. agentWork'te 2 kez yaşandı.
---

# "Çalışıyor" demeden önce doğrula (agentWork dersi, 2 kez tekrarlandı)

- 2026-10-13 sabah: EKIP.md "07:00'de çalışır" diyordu; Görev Zamanlayıcı'da hiç görev yoktu.
- 2026-10-13 akşam: Telegram dinleyicisi "Running" ve taze nabızla raporlandı; 44 sn sonra ilk ajan çağrısında
  öldü (0xC000013A). Görkem bota giremeyince fark edildi.

## Kural
1. **Belgeye değil sisteme bak:** `Get-ScheduledTask`, süreç listesi (`Get-CimInstance Win32_Process`), kayıt dosyası.
2. **Bir kez değil, iki kez bak:** başlattıktan hemen sonra ve asıl iş yolunu tetikledikten **sonra** (ör. dinleyici
   için gerçek bir ajan çağrısı). İlk başarı, ilk işte ölmeyeceği anlamına gelmez.
3. **Canlılık kanıtı sırası:** süreç var mı → tek kopya kilidi tutuluyor mu → kayıt satırı yazılıyor mu →
   nabız güncelleniyor mu. Nabız tek başına yetmez: öldürülen süreç taze nabız bırakır.
4. **Çıkış kodunu oku:** `Get-ScheduledTaskInfo` → `LastTaskResult`. `3221225786` (0xC000013A) = CTRL_C/konsol
   kapanması. Alt süreçleri `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` ile başlat.
5. **Raporda ayır:** "başlattım ve X dakika sonra hâlâ çalışıyor" ile "başlattım" farklı cümlelerdir.
   Doğrulanmayanı "doğrulanmadı" diye yaz.

## Windows tuzakları
- NUL'a yönlenmiş stdout'ta `isatty()` True döner → kayıt yönlendirmesini açık bayrakla (`--kayit`) yap.
- pythonw'da `sys.stdout` None'dır.
- Gizli PowerShell penceresi de bir konsoldur; konsol sinyallerinden etkilenir.
