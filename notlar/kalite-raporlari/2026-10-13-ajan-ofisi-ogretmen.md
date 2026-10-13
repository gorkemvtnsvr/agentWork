# Kalite raporu: Ajan Ofisi canlılık + arayuz-tasarimcisi + ogretmen (2026-10-13)

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- .claude/agents/arayuz-tasarimcisi.md:6 — Bash + PowerShell yazma alanı kuralını yalnızca metinle sınırlıyor (kabukla her yere yazabilir, .env okunabilir). Doğrulama (node --check, başsız Edge) gerekçeli; ama tanıma ".env/secrets/veri/posta okunmaz" satırı açıkça eklenmeli (ogretmen.md:31 ve ajan_egitimi.md:21 bunu söylüyor, tasarımcıda yok).
- .claude/agents/arayuz-tasarimcisi.md (Çalışma alanın, son madde) — "Köprü yalnızca bugünün olaylarını okur" ifadesi eskidi; artık egitim() de var. Tanım güncellenmeli ki tasarımcı köprü sınırını doğru bilsin.
Öneri:
- ofis/arayuz/ofis.js:331 — ajanlar[ad] düz nesne üzerinde; "constructor" gibi bir eğitim kaydı adı prototip anahtarına çarpar. Object.hasOwn(ajanlar, ad) kullanılabilir (zararsız, yalnızca görsel).
- Demo görselinde "Belge Ozetleyici" Ö'süz görünüyor (guzelAd ya da yazı tipi); kozmetik.

Uygun bulunanlar:
- ofis/ofis.py:63-74 egitim(): sabit klasör, yalnızca stat + dosya adı, [a-z0-9-] süzgeci ve 40 karakter sınırı, parametre yok, içerik okunmuyor. Güvenli.
- ofis.js: innerHTML yalnızca saat (459) ve temizleme (780); olay alanları textContent ile basılıyor. Dış CDN/URL yok; yazılar yerel, OFL metinleri mevcut.
- ogretmen araçları Read/Write/Edit/Glob/Grep (Bash/Agent/MCP yok), yazma alanı dar; ajan_egitimi.md anayasa ve bölme ilkesiyle uyumlu, Higgsfield ve Agent yasak.
- Görseller yalnızca demo verisi; kişisel veri yok. Diff'te sır deseni yok; .env/secrets/veri/ofis/varliklar gitignore'da.
- CLAUDE.md 130 satır (sınırda); EKIP.md/README/CLAUDE.md ajan tablosu tutarlı; Türkçe kuralı uyuldu. Testler 38/38.
