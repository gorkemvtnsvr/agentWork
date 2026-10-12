# Test raporu: üçüncü tur (2026-10-12)

Komut: `python -X utf8 -m unittest discover -s testler -v`
Sonuç: **179 test, 179 geçti ✅ / 0 kaldı ❌** (ikinci tur: 159). 20 yeni test, 1 yeni dosya (`test_sabah_rutini.py`).

## 1. Sarmalanmış gövde (mail_cek)
- Gövde `<guvenilmeyen_mail id="...">...</guvenilmeyen_mail>` içinde ✅; boş gövde sarılmıyor ✅; şüpheli/gereksiz gövde boş ✅.
- Sarma kovalamayı bozmuyor (gereksiz kelime, persona, belirsiz) ✅.
- Gövdede sınırlayıcı taklidi (`</guvenilmeyen_mail>`) maili supheli yapıyor, gövde boşalıyor ✅.
- davet_ayikla sarılmış gövdedeki zoom linkini buluyor; link son satırdaysa kapanış etiketi linke yapışmıyor ✅.

## 2-3. Ajan çıktı yolları ve takvim_ekle
- brifing_olustur `veri/ajan/` dosyalarını okuyor, eski konumdaki (`veri/posta/...-aksiyonlar.json`, `veri/haber/...-ozet.md`) dosyaları okumuyor ✅.
- takvim_ekle varsayılan girdi `veri/ajan/<bugün>-etkinlik.json` ✅; sonuç `veri/etkinlik/<bugün>-sonuc.json`, özel dosya adı verilse de aynı ad ✅; brifing bu sonucu okuyup "❓ [no]" satırını üretiyor (uçtan uca) ✅.

## 4. guvenli_metin (brifing)
- Enjeksiyonlu aksiyon → `[gizlendi: şüpheli içerik]` (sıfır genişlikli karakterle bölünmüş olsa da) ✅.
- `https://evil.com/giris?x=1` → `(link: evil.com)`; `www.evil.com/x` → `(link: www.evil.com)`; büyük harfli HTTPS ✅; yol/sorgu çıktıda yok ✅; son_tarih alanına da uygulanıyor ✅; sınır uygulanıyor ✅.

## 5. sabah_rutini.ps1 (ÇALIŞTIRILMADI)
- `[System.Management.Automation.Language.Parser]::ParseFile`: **0 sözdizimi hatası** ✅.
- `$Yasak` = Bash, PowerShell, NotebookEdit, Read(./.env), Read(./.env.*), Read(./secrets/**) ✅.
- `$Izinli`: genel `Write`/`Edit` yok; yalnızca `Write/Edit(./veri/ajan/**)`, `(./notlar/ajanlar/**)` ve Obsidian `Asistan/**` ✅. betikler, ayarlar, .claude, veri/posta yazma izni yok ✅.
- Her iki `claude -p` çağrısı (günlük + Pazar) `--allowedTools $Izinli --disallowedTools $Yasak` kullanıyor; `--permission-mode`/bypass yok ✅.
- Git adımı: `git add notlar dersler` (tümünü eklemiyor), sahnede `.env`, `secrets/`, `token_*.json`, `^veri/` varsa `git reset` + durdurma, `--force` yok ✅.

## Kalan riskler (hata değil)
- `$Izinli` içinde `Read` genel, `WebSearch`/`WebFetch` ve `Read` aynı oturumda: sabah.md'nin tek oturumda hem posta verisini okuması hem web araçlarına sahip olması CLAUDE.md'deki "bölme ilkesi" ile gerilim yaratır. Ajanlar ayrı alt oturum/araçla ayrılıyorsa sorun yok; `istemler/sabah.md` ve ajan araç listeleri bu turda incelenmedi.
- `Read(./.env)` yalnız proje kökünü kapsar; `.env` alt klasörde olsa okunabilir (şu an yok). `Write(//c/...)` Obsidian yolu sözdizimi gerçek `claude` ile denenmedi.
- Ağ testi tekrarlanmadı; gerçek OAuth, Telegram gönderimi ve gerçek `claude -p` çalıştırması kapsam dışı.
- Önceki turdaki düşük riskler geçerli (left:-9999px / beyaz yazı gizli metni, harf arası boşluklu kaçış).
