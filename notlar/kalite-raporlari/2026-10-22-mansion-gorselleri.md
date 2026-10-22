# Kalite raporu: X Mansion görselleri + gorsel_uret.py (2026-10-22)

KARAR: ONAY
Kritik (commit'i engeller): yok
Önemli (yakında düzelt): yok
Öneri:
- betikler/gorsel_uret.py:75 `gradio_client` bağımlılığı requirements dosyasında yok; kurulum notuna eklenmeli.
- betikler/gorsel_uret.py:84 Space hata metni 300 karakter basılıyor; HF_TOKEN istemciye yalnız parametre olarak gidiyor, hata metninde görünmesi beklenmez ama print öncesi `ortam("HF_TOKEN")` maskelemesi ucuz bir ek güvence olur.
- ofis/varliklar/ .gitignore'da (satır 25): ham mansion görselleri ve _eski/ commit'e girmez; yalnız arayuz/sprite/mansion çıktıları girer (beklenen davranış).

Uygun: anayasa (mail/sosyal/satın alım/takvim/Telegram yok; gorsel_uret yalnız KOK içine yazar, ad/space/oran doğrulanıyor), sır taraması temiz, ofis/ofis.py değişmedi, Türkçe ad/yorum, demo düzeltmesi (DEMO_SIRALARI, sayaç ?? 0) doğru, testler geçti (48 + 172).
