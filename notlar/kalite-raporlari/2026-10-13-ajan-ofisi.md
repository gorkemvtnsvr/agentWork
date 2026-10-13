# Kalite raporu: Ajan Ofisi (2026-10-13)

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- ofis/ofis.py:31 `int(ofset or 0)` sayı olmayan girdide ValueError fırlatır; JS yakalıyor (ofis.js:323), sızıntı yok ama try/except ile 0'a düşürülmeli.
Öneri:
- CLAUDE.md tam 130 satır (sınır "altında"); bu değişiklik satır eklemedi, ama sonraki eklemede bir satır kısaltılmalı.
- ofis/arayuz/arka_plan.png 1.3 MB; webp/küçültme ile ~300 KB'a inebilir (repo şişmesin).

Uygun bulunanlar:
- Kanca (betikler/olay_kancasi.py): sabit komut, yalnızca agent_type + olay adı, ad [a-z0-9-] ile süzülüyor ve 40 karakter; ayrinti boş; her durumda 0; veri/ gitignore'da; butunluk.py korunan dosyalara dokunmuyor. Headless'ta yan etki yalnızca veri/olaylar/ satırı.
- Köprü (ofis/ofis.py:26-40): tarih yalnızca bugüne eşitse kabul, yol dışarıdan gelmez, alanlar 80 karaktere kesiliyor; .env/secrets erişimi yok.
- Arayüz: harici script/ağ yok (yalnızca yerel sprite/liste.json), innerHTML/eval yok, metin textContent/canvas ile.
- Sırlar: yeni dosyalarda token/anahtar yok; ham Higgsfield görselleri (43 MB) ofis/varliklar/ ile dışarıda, git'e giren ofis/ ~2.1 MB.
- Türkçe: Python ve JS adları, yorumlar, mesajlar Türkçe.
- Anayasa: mail/takvim/sosyal/Telegram yeteneği eklenmiyor.
