# Kalite raporu: Kaggle tek token (Bearer) — 2026-10-14
Kapsam: `git diff -- betikler/haber_cek.py` (tek dosya). Test çalıştırılmadı (istek gereği).

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- betikler/haber_cek.py:125 + :165 — Token boşluk/satır sonu içerirse (`.env`de baştaki boşluk, CR) requests
  `InvalidHeader` fırlatır ve mesajında başlık değerini (`'Bearer <token>...'`) yazar. `cek()` bunu
  `str(hata)[:120]` ile `hatalar`a koyar → stderr (:192) ve veri/haber JSON (gitignore'da, ama araştırma
  ajanı okur). İlk ~25 karakter sızabilir. Düzeltme: `token = token.strip()` ve kaggle_cek içinde
  `requests.exceptions.InvalidHeader`ı sabit metinli RuntimeError'a çevir.
Öneri:
- testler/test_haber_cek.py:118-157 — Mevcut `ortam` yaması `sozluk.get(ad, v)` ile KAGGLE_API_TOKEN'ı None
  görüyor; basic auth testleri geçerli kalır. Bearer yolu için test yok: başlıkta `Authorization`, `auth`
  anahtarının yokluğu ve 401 mesajında token olmaması test edilmeli (test-muhendisi).
Uygun: anayasa (yalnız GET/liste), sır commit'i yok (git status yalnız haber_cek.py), Türkçe, hata
mesajları değer içermiyor (:129, :133), BASLIK sözlüğü değiştirilmeden kopyalanıyor.
