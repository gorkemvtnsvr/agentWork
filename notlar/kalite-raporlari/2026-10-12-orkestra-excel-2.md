# Kalite raporu (2. tur) — 2026-10-12 — Orkestra düzeltmeleri

Kapsam (Ö-3): yalnız düzeltme farkı. sabah_rutini.ps1 Orkestra + posta_hazirla çağrıları, posta_hazirla.py dönüş değeri,
istemler/posta.md, takvim_ekle.ekle() aynı-saat bloğu. Şefin bildirdiği test sonucu: 223/224 geçti, 1 atlandı, ParseFile 0 hata.

KARAR: ONAY

## Kritik
- Yok. 1. turdaki Kritik kapandı. Desen her bölmenin kendi `$Ajanlar` listesinden kuruluyor (sabah_rutini.ps1:38).
  Posta orkestratörünün `sosyal-izci:` vb. satırları artık eşleşmiyor. Posta bölmesi `-SadeceSayi` ile çalışıyor ve
  nota yalnız en fazla 6 sayı yazılıyor (sabah_rutini.ps1:42, :70-71). Mail türevi serbest metin nota ya da GitHub'a gitmiyor.

## Önemli
- Yok. 1. turun Önemli 1-5 maddeleri kapandı:
  - Ö1 (serbest metin GitHub'a gidiyordu): `-SadeceSayi` ile kapandı.
  - Ö2 (Opus gereksiz çağrılıyordu): posta.md:9 kesin/eleme koşulu ve posta_hazirla.py:66-67/:77-78 iki sayı ile kapandı.
  - Ö3 (tekrar kontrolü çakışmaya bakıyordu): takvim_ekle.py:89-101 başlangıç eşitliği ve ZoneInfo ile kapandı.
    tzdata, requirements.txt:8'de var.
  - Ö4 (posta bölmesinden web ajanı çağrılabiliyordu): PostaYasak'a Agent/Task(arastirma-izci|sosyal-izci) eklenerek kapandı.
  - Ö5 (girdi hazırlama hatası sessiz kalıyordu): try/catch eklendi ve çıktılar kayda yazılıyor.

## Öneri (yeni tur açmaz)
- sabah_rutini.ps1:63-64: `2>&1` ile python stderr'e uyarı basarsa (ör. DeprecationWarning) `[int]` dönüşümü düşer ve posta
  orkestrası o gün atlanır. Bu güvenli yönde bir hata ve kayda yazılıyor. Yine de stderr'i ayrı yakalamak daha sağlam olur.
- PostaYasak yalnız iki web ajanını adıyla yasaklıyor. general-purpose ve claude-code-guide gibi diğer alt ajanlarda web
  araçlarını oturum düzeyindeki WebSearch/WebFetch deny'i engelliyor. Bunu doğrulayan bir test eklenmesi iyi olur.
- Web bölmesindeki not süzgeci (sabah_rutini.ps1:43) web türevi metni karakter düzeyinde temizliyor ama içeriği değil.
  Bu metin GitHub'a gider; şimdilik kabul edilebilir.
