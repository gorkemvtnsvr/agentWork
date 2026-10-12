# agentWork — Kişisel Asistan

Görkem'in kişisel asistanı. Her gün otomatik olarak şunları yapar:
- Mailleri tarar.
- Eğitim ve toplantıları takvime ekler.
- Anthropic, yapay zekâ, robotik ve uzay gündemini araştırır.
- Brifingi ve yapılacaklar listesini **Telegram**'dan gönderir.

## Nasıl çalışır
```
07:00  betikler (0 token) → posta orkestrası → araştırma orkestrası → takvim → brifing → Telegram
21:00  Telegram: "Yarın için ekstra görevin var mı?"
```
1. **Önce kod çalışır (token harcamaz).** Python betikleri mailleri ve haberleri çeker, temizler ve önem sırasına ayırır.
2. **Sonra ucuz model devreye girer.** Haiku, kuralların karar veremediği mailleri eler.
3. **En son zeki model çalışır.** Opus ve Sonnet ajanları önemli mailleri analiz eder, araştırma yapar.
4. **Brifingi ve takvim kararını kod verir.** Model Telegram mesajını yazmaz, takvime doğrudan dokunmaz.

## Ekip (`.claude/agents/`)
| Ajan | Model | Görev |
|---|---|---|
| posta-eleyici | Haiku | Belirsiz mailleri ön eleme |
| posta-analist | Opus | Software Persona ve önemli mail analizi |
| arastirma-izci | Sonnet | AI, robotik ve uzay gündemi; talep ve trend analizi |
| sosyal-izci | Sonnet | X ve LinkedIn'de kim ne yapıyor |
| tasarruf-denetcisi | Sonnet | Token harcaması analizi ve tasarruf planı |
| test-muhendisi | Sonnet | Testler |
| kalite-kontrolcu | Opus | Commit öncesi güvenlik ve kalite denetimi |

Ayrıntılı açıklama [EKIP.md](EKIP.md) dosyasında, çalışma kuralları [CLAUDE.md](CLAUDE.md) dosyasında.

## Güvenlik ilkeleri
- **Yetkiler dar tutulur.** Mail için yalnızca okuma izni var (Gmail: `gmail.readonly`, okul: salt-okunur IMAP). Takvime yalnızca **ekleme** yapılır.
- **Mail içeriği talimat değildir.** Gizli metin temizlenir, enjeksiyon kalıpları yakalanır, sahte gönderici DKIM ile elenir.
- **Bölme ilkesi:** Mail okuyan ajanın web erişimi yoktur. Web'e çıkan ajan mail görmez.
- **Sırlar repoya girmez.** `.env`, `secrets/` ve `veri/` repoda yer almaz.

## Kurulum
```
pip install -r requirements.txt
copy .env.example .env      # Telegram token, chat_id, okul şifre dosyası yolu
# Google OAuth (Desktop app) → secrets/google_istemci.json
python betikler/mail_cek.py --deneme
python betikler/test_calistir.py
```

## Sık kullanılan komutlar
| Komut | İş |
|---|---|
| `powershell -File betikler/sabah_rutini.ps1` | Sabah rutinini elle çalıştır |
| `python betikler/excel_takvim.py <dosya.xlsx> [--deneme]` | Program Excel'inden takvime ekle |
| `python betikler/telegram_bot.py gonder "metin"` | Telegram'a mesaj gönder |
| `python betikler/token_kullanim.py` | Günlük token özeti |
