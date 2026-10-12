# Kalite raporu: ilk commit öncesi denetim (2026-10-12)

Kapsam: `git add -A --dry-run` listesindeki 55 dosya. Test durumu: ikinci tur 159/159 ✅ (`notlar/test-raporlari/2026-10-12-ikinci-tur.md`).

## KARAR: RED

Sırlar açısından commit temiz. Ancak headless rutinde mail kaynaklı bir enjeksiyonun kod çalıştırmaya dönüşmesini sağlayan bir izin açığı var. Düzeltmesi birkaç satır sürer; düzeltildikten sonra yeniden denetim yeterli.

## Kritik (commit'i engeller)

1. **Headless oturum kendi yazdığı Python dosyasını çalıştırabiliyor.**
   - `.claude/settings.json:7`: `Bash(python betikler/*)` proje genelinde izinli. `claude -p` oturumu da bu izni miras alır.
   - `betikler/sabah_rutini.ps1:24-25` ve `:30-31`: oturum `Write,Edit` + `--permission-mode acceptEdits` ile açılıyor; `betikler/`, `.claude/`, `ayarlar/` için deny kuralı yok.
   - Sonuç: posta-analist veya posta-eleyici (`.claude/agents/posta-analist.md:6`, `posta-eleyici.md:6`, Write yolu kısıtsız) ya da orkestratör `betikler/x.py` yazabilir ve orkestratör bunu hemen çalıştırabilir. Yazılan dosya ertesi sabah 07:00'de zamanlayıcıyla da çalışır. Bu kod `.env` (IMAP şifresi, Telegram token) ve `secrets/` dosyalarına erişebilir. Böylece Anayasa 1, 2, 6 ve 7 delinir; bölme ilkesi (`CLAUDE.md:32`) fiilen geçersiz kalır.
   - Aynı izinle `python betikler/takvim_ekle.py --onayla N` çağrılarak Görkem'in onayı atlanabilir. `telegram_bot.py gonder --dosya <herhangi dosya>` ile de dosya içeriği gönderilebilir.
   - **Düzeltme:** `sabah_rutini.ps1` içindeki iki `claude -p` çağrısına şunu ekle: `--disallowedTools "Bash,PowerShell,Write(./betikler/**),Edit(./betikler/**),Write(./.claude/**),Edit(./.claude/**),Write(./ayarlar/**),Edit(./ayarlar/**),Write(./istemler/**),Edit(./istemler/**)"`. Ayrıca `Bash(python betikler/*)` iznini `.claude/settings.local.json` dosyasına (gitignore) taşı ya da somut komutlara daralt.

## Önemli (yakında düzelt)

2. `betikler/guvenlik.py:184`: `sarmala()` hiçbir yerde çağrılmıyor. Mail gövdesi LLM'e `veri/posta/*.json` içinden sınırlayıcısız gidiyor; modül açıklaması (`guvenlik.py:7`) bunun aksini söylüyor.
3. `betikler/brifing_olustur.py:54`: posta-analist'in yazdığı `is` metni (mail kaynaklı) Telegram'a `supheli_tespit` ve link süzgecinden geçmeden gidiyor. "Model Telegram mesajını yazmaz" ilkesi (`CLAUDE.md:31`) burada kısmen deliniyor.
4. `betikler/sabah_rutini.ps1:25`: orkestratörde WebSearch/WebFetch açık, orkestratör de mail türevli ajan özetlerini okuyor (`EKIP.md:48-49`, şef hem mail hem web). İzcilerin web izni bu bayraktan geldiği için kaldırılamıyor. Bunun yerine posta-analist'in şefe dönüşünü serbest metin yerine sabit biçimli sayılarla sınırla (`posta-analist.md:37`).
5. `.env.example` (`.gitignore:4` ile commite giriyor) izin kuralı (`settings.json:16`) nedeniyle denetlenemedi. Şef commit'ten önce içindeki değerlerin boş veya örnek olduğunu gözle teyit etmeli.
6. `betikler/sabah_rutini.ps1:44-50`: otomatik push yalnızca `notlar` ve `dersler` klasörlerini ekliyor; `.gitignore` sırları dışarıda tutuyor. Kritik 1 kapanınca sır itme riski düşük. Yine de ajan notlarına mail içeriği yazılırsa bu içerik GitHub'a gider. Push öncesine `git diff --cached --name-only` ile `notlar/|dersler/` dışını reddeden bir kontrol eklenebilir.

## Öneri

7. `istemler/haftalik.md:4`: "effort: medium" Agent çağrısıyla aktarılamaz; efor frontmatter'dan gelir (`sosyal-izci.md:5` = low). `sosyal-izci.md:6` araç listesinde Chrome araçları yok, `--allowedTools` içinde de yok; Pazar derin taraması fiilen yalnızca WebSearch ile çalışır.
8. `EKIP.md:39` Pazar işlerini 10:00'a koyuyor, `sabah_rutini.ps1:27` ise 07:00'de çalıştırıyor. Biri düzeltilmeli.
9. `betikler/ortak.py:22`: `calendar.events` kapsamı silmeye de izin veriyor (kod silmiyor). Anayasa 8'i kodun iyi niyetine bırakmamak için Kritik 1'in kapanması önemli.
10. Test kapsamı dışında kalanlar (`ikinci-tur.md:30`): ps1 rutinleri, `onayla()` uçtan uca ve haber_cek'te kapatılmayan sqlite bağlantısı.

## Uygun bulunanlar
- Dry-run listesinde `.env`, `secrets/`, `token*.json` ve `veri/` yok. Sır deseni taraması (sk-, AIza, ghp_, bot token, password=) temiz; eşleşmeler yalnızca test verisi.
- Gmail `readonly`, IMAP `readonly=True` + `BODY.PEEK`; gönderme/silme kodu yok. Takvim yalnızca `insert` kullanıyor. Telegram yalnızca `TELEGRAM_CHAT_ID`'ye gidiyor; yabancı chat yok sayılıyor.
- Mail ajanlarının araçları Read ve Write; web ve Bash yok. Takvim girdisi `etkinlik_dogrula` ile denetleniyor; kova veriden okunuyor.
- CLAUDE.md 107 satır (<130). Kod, ad ve yorumlar Türkçe. Model/efor seçimleri makul; ajanlar yalnızca veri varsa çağrılıyor.
