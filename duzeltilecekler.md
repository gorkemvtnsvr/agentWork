# Düzeltilecekler — Sabah rutini kaçırma (2026-10-15)

## Ne oldu
- 04:44 Windows Update oturumu kapattı, 04:46-04:49 arası 3 kez yeniden başlattı (planlı yükseltme).
- 05:49-11:08 bilgisayar modern bekleme (uyku) konumundaydı; oturum 11:08:12'de açıldı.
- "Sabah rutini" görevi: `LogonType=Interactive` (yalnızca oturum açıkken), `WakeToRun=False`.
- 08:00'de oturum yoktu ve makine uykudaydı; görev başlamadı.
- `StartWhenAvailable=True` telafisi 11:08:10'da uyanışta denendi; oturum 2 sn sonra açıldığı için kaçırıldı sayıldı.
- Ek: 14.10 çalıştırması 10:02'de `0xC000013A` (yarıda kapatıldı) ile bitmiş.

## Düzeltilecekler
1. **Oturum açılış tetikleyicisi:** "Sabah rutini" görevine "oturum açılınca" tetikleyicisi ekle (günlük 08:00 tetikleyicisi kalır).
2. **Uyandırma:** `WakeToRun=True`. Modern beklemede pil durumunda uyandırma zamanlayıcısı kısıtlı olabilir; güç planında "uyandırma zamanlayıcılarına izin ver" kontrol edilecek.
3. **Günde bir kez koruması:** `betikler/sabah_rutini.ps1` başında "bugün zaten tamamlandıysa çık" kontrolü
   (ör. `veri/rutin_son.txt` içinde bugünün tarihi). Yalnızca rutin başarıyla bitince yazılır; yoksa oturum
   tetikleyicisi rutini gün içinde tekrar çalıştırır. `-Yalniz` ile tek ajan çalıştırma bu korumadan muaf olmalı.
4. **08:00 öncesi koruması:** Oturum tetikleyicisi 08:00'den önce gelirse rutin çalışmamalı (gece açılışlarında erken brifing gitmesin).
5. **Yarıda kalma kaydı:** 14.10'daki `0xC000013A` sebebi araştırılacak (oturum kapanışı / yeniden başlatma mı); yarıda kalan turu
   bir sonraki açılışta tamamlama ihtimali değerlendirilecek.
6. **Uyarı:** Rutin 10:00'a kadar çalışmadıysa Telegram'dan Görkem'e "sabah rutini çalışmadı" bildirimi (kodla, 0 token).
7. **Windows Update saatleri:** Etkin saatleri 07:00-23:00 dışına kaydırmak ya da yeniden başlatmayı 08:00 sonrasına bırakmak (Görkem ayarlar).

## Durum (2026-10-15)
- 1, 2: Yapıldı. `\agentWork\Sabah rutini`: 08:00 + oturum açılışı tetikleyicisi, `WakeToRun=True`. Güç planı: uyandırma
  zamanlayıcısı prizdeyken açık (AC=1); pilde kapalı bırakıldı (çantada uyanmasın).
- 3, 4: Yapıldı. `veri/rutin_son.txt` yalnız brifing Telegram'a başarıyla gidince yazılır; 08:00 öncesi tam tur çıkar.
  `-Yalniz` ve ofisteki elle tur (`-Zorla`) muaf.
- 5: 0xC000013A = Ctrl+C/konsol kapanışı sinyali (14.10 10:02'de tur yarıda kesildi, 10:02:50'de yeniden başladı; ofis.py
  aynı gün ayrı süreç grubuyla düzeltilmişti). Artık kilit PID tutar; süreci ölmüş kilit beklenmez, yarıda kalan tur
  işaret yazmadığı için sonraki açılışta tamamlanır.
- 6: Yapıldı. `\agentWork\Sabah rutini kontrol` 10:00, `sabah_rutini.ps1 -Kontrol` (makine o saatte kapalıysa çalışmaz;
  açılışta zaten rutin çalışır).
- 7: Görkem'de: Ayarlar > Windows Update > Gelişmiş > Etkin saatler **07:00-01:00** (en fazla 18 sa; 08:00, 10:00, 21:00,
  22:30 görevleri içinde). Ek: Hesaplar > Oturum açma seçenekleri > "güncelleme sonrası kurulumu otomatik tamamlamak için
  oturum açma bilgilerimi kullan" açık olmalı; yoksa yeniden başlatma sonrası oturum açılmaz ve rutin bekler.

## Akış
Şef yazar → kalite-kontrolcu ONAY → commit + push. Görev Zamanlayıcı ayarı (1, 2) Görkem'in onayıyla uygulanır.
