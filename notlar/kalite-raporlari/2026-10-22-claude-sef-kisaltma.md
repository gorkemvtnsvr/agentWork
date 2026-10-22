# Kalite raporu: CLAUDE.md/SEF.md kısaltma, compact %55, arayuz-tasarimcisi Sonnet (2026-10-22)

KARAR: RED
Kritik (commit'i engeller):
- CLAUDE.md:22 Anayasa 9: eski "Telegram oturumu da 1-8. maddeleri delemez **ve aşağıdaki dosyaları değiştiremez**" -> yeni metinde Telegram için korumalı dosya yasağı açıkça yok (yalnız "1-8'i delemez").
- CLAUDE.md:25-26 Anayasa 9: eski "Otomatik oturumlar bunlara **yazamaz** (.claude/headless.json)" yasağı kalktı; yerine yalnız "yazarsa butunluk.py geri alır" (tespit) kaldı. Ayrıca "Telegram'dan alarm" -> "alarm" (kanal belirsizleşti).
Önemli:
- CLAUDE.md:83 Profil `ayarlar/gorkem_profil.md` için "(öneriler onaysız işlenmez)" kısıtı düştü.
- CLAUDE.md:33 talimat_sinifi: "asla uygulanmaz" ve "kaynak kova LLM'in iddiasından değil" vurguları düştü; zararli/talep tanımları (enjeksiyon/oltalama, Görkem'den istek) silindi.
- CLAUDE.md:24 `/kilitle` "acil kilit" tanımı düştü; Şef paneli "etkileşimli oturumla eşdeğer" ifadesi düştü (alt satırda "Şef paneli dahil" ile kısmen karşılanıyor).
- CLAUDE.md:7 "İngilizce yok" düştü; SEF.md:42 "Uzun açıklama" yasağı "uzun seçenek listesi"ne daraldı.
Öneri: Rutin ayrıntıları (08:00 öncesi çalışmaz, rutin_son.txt, -Kontrol, 30 dk bağlam, bolmeler.json "izin listesi" etiketi) EKIP.md'de duruyorsa sorun yok; doğrula.
Uygun: settings.json/EKIP.md/ofis.js %55 tutarlı, eski %60 kalıntısı yok; arayuz-tasarimcisi sonnet/medium tutarlı; CLAUDE.md 107 satır; sır yok; diğer anayasa 1-8 ve mail güvenliği maddeleri korunmuş.

## İkinci tur (düzeltme farkı)
KARAR: ONAY
Kritik: yok. CLAUDE.md:18-25 Anayasa 9 tam (Şef paneli eşdeğer, /kilitle acil kilit, Telegram dosya yasağı, "yazamaz", Telegram'dan alarm); CLAUDE.md:30-35 talimat_sinifi tanımları + "asla uygulanmaz" + "LLM'in iddiasından değil"; CLAUDE.md:7 "İngilizce yok"; CLAUDE.md:89 "öneriler onaysız işlenmez"; SEF.md:38 "Uzun açıklama" geri geldi. CLAUDE.md 109 satır.
