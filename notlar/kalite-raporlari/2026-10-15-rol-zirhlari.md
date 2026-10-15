# Kalite raporu: rol zırhları (2026-10-15)

KARAR: ONAY

Kritik (commit'i engeller): yok.

Önemli (yakında düzelt):
- ofis/ofis.py:78 ile ofis/arayuz/ofis.js:228-232 ve 1621 çelişiyor. `galeri_oku` sahibi olan zırhta `yer`i None
  döndürüyor; `zirh_ata` (ofis.py:162) bu çıktıyı dosyaya geri yazdığından sonraki okumada da yer kaybolur.
  JS ise "köprü `yer`i dosyada korur, giyilen yedeğin vitrin sırası kaymaz, vitrini boş kalır" varsayıyor.
  Sonuç: bir vitrin yedeği (Iron Patriot/Rescue) giyildiğinde `sira` sayacı kayar, sonraki vitrin zırhları bir sola
  geçer, son vitrin boşalır; altın plaka dalı (ofis.js:1621, `yer.vitrin && z.sahip`) hiç çalışmaz (ölü kod).
  Platform zırhı (Mark 40) ilk atamada etkilenmez; sorun 2. yeni ajanda görünür. Düzeltme: ya sahipli zırhta da
  `yer`i koru (test ofis/test_atolyeler `test_yer_sahibi_varsa_none` güncellenir) ya da JS yorumunu/plaka dalını kaldır.

Öneri:
- Yok.

Uygun bulunanlar: anayasa (mail/sosyal/takvim/Telegram dokunuşu yok); sır taraması temiz, staged dosya yok;
ofis.js farkında innerHTML yok (textContent/replaceChildren); zirh_ata ajan deseni + tanım dosyası varlığı + kilit
korunuyor, yol yalnız sabit GALERILER'den; sprite klasörü 2,1 MB (zırh başına en çok 144 KB), liste.json kare
sayıları silinen mark38 3-5 ile tutarlı; Türkçe kuralı uygun; CLAUDE.md'ye dokunulmamış; test raporu 219/220 geçti,
1 atlandı, hata yok.
