# agentWork — Kişisel Asistan

Görkem'in kişisel asistanı. Her gün otomatik olarak şunları yapar:
- Mailleri tarar.
- Eğitim ve toplantıları takvime ekler.
- Anthropic, yapay zekâ, robotik ve uzay gündemini araştırır.
- Brifingi ve yapılacaklar listesini **Telegram**'dan gönderir.

Gün içinde Görkem Telegram'dan şifresiz bağlanıp iş verebilir; koruma arka uçtadır. Ajanların o an ne yaptığı **Ajan Ofisi** masaüstü
uygulamasında canlı görünür.

![Ajan Ofisi](belgeler/gorseller/ofis-atolye.png)

## Nasıl çalışır
```mermaid
flowchart LR
    subgraph K0["0 token: kod"]
        M[mail_cek] --> PH[posta_hazirla]
        H[haber_cek]
    end
    subgraph UCUZ["ucuz model"]
        PE[posta-eleyici<br/>Haiku]
    end
    subgraph ZEKI["zeki model"]
        PA[posta-analist<br/>Opus]
        AI[arastirma-izci<br/>Sonnet]
    end
    subgraph K1["0 token: kod"]
        T[takvim_ekle] --> B[brifing_olustur] --> TG[Telegram]
    end
    PH -- belirsiz --> PE
    PH -- persona / önemli --> PA
    H -- yeni haber --> AI
    PE --> T
    PA --> T
    AI --> B
```
- **08:00** sabah rutini (brifing 08:15'te Telegram'da), **21:00** "Yarın için ekstra görevin var mı?", **Pazar** haftalık sentez.
1. **Önce kod çalışır (token harcamaz).** Python betikleri mailleri ve haberleri çeker, temizler ve önem sırasına ayırır.
2. **Sonra ucuz model devreye girer.** Haiku, kuralların karar veremediği mailleri eler.
3. **En son zeki model çalışır.** Opus ve Sonnet ajanları önemli mailleri analiz eder, araştırma yapar.
4. **Brifingi ve takvim kararını kod verir.** Model Telegram mesajını yazmaz, takvime doğrudan dokunmaz.

## Ekip (`.claude/agents/`)
| Ajan | Model | Görev |
|---|---|---|
| posta-eleyici | Haiku | Belirsiz mailleri ön eleme |
| posta-analist | Opus | Software Persona ve önemli mail analizi |
| arastirma-izci | Sonnet | AI, robotik ve uzay gündemi; Telegram'da Görkem'le sohbet |
| sosyal-izci | Sonnet | X ve LinkedIn'de kim ne yapıyor (henüz pasif) |
| tasarruf-denetcisi | Sonnet | Token harcaması analizi ve tasarruf planı |
| test-muhendisi | Sonnet | Testler |
| kalite-kontrolcu | Opus | Commit öncesi güvenlik ve kalite denetimi |
| arayuz-tasarimcisi | Opus | Ajan Ofisi ve diğer arayüzlerin tasarımı ve animasyonu |
| ogretmen | Opus | Yeni ajanı [eğitim dokümanına](ayarlar/ajan_egitimi.md) göre eğitir ve sınavdan geçirir |

Ayrıntılı açıklama [EKIP.md](EKIP.md) dosyasında, çalışma kuralları [CLAUDE.md](CLAUDE.md) dosyasında.

## Gün içi Telegram
```mermaid
flowchart LR
    G[Görkem] --> H{Hesap doğru mu?}
    H -- hayır --> X[yok sayılır]
    H -- evet --> S{Kilitli mi / saatte 40 mesaj aşıldı mı?}
    S -- evet --> L[işlenmez<br/>aşımda 1 saat kilit + alarm]
    S -- hayır --> N{Niyet}
    N -- sohbet --> W[arastirma-izci<br/>web bölmesi]
    N -- posta --> PO[salt okuma<br/>posta bölmesi]
    N -- görev --> K[kod: görev listesi]
```
- Hat Ajan Ofisi'ndeki "Aktif et" düğmesiyle süreli açılır (30 dakika – gün sonu); süre dolunca kendiliğinden kapanır.
- Şifre yok: hesap kimliği, saatte 40 mesaj sınırı ve `/kilitle` acil kilidi (yalnız bilgisayardan açılır) korur.
  Telegram oturumları bölme izin listeleriyle çalışır, korumalı dosyalara yazamaz. Bağlam 30 dk hareketsizlikte sıfırlanır.

## Ajan Ofisi
`python ofis/ofis.py` ya da masaüstündeki "Ajan Ofisi" kısayolu. Her ajan, görevine uygun aksesuarlı piksel-art bir
Spider-Man'dir; avatarlar ve ofisler Higgsfield ile üretildi.
- **Şu an** kutusu kimin, ne zamandır çalıştığını gösterir. Şef iş verince ajana bir ağ ipi uzanır; iş bitince ajan
  raporunu Şef'e yürüyerek götürür.
- Öğretmen yeni bir ajanı eğitirken öğrencisi tahtanın önünde not alır; sınavı geçince "MEZUN!" olur ve göreve başlar.
- Ofis: geniş hologram atölyesi; öğretmenin masası ve kara tahtası sağ köşede.
- Uygulama yalnızca olay günlüğünü okur (kim, ne zaman, ne yaptı); mail, mesaj ya da web içeriği taşımaz.

## Güvenlik ilkeleri
- **Yetkiler dar tutulur.** Mail için yalnızca okuma izni var (Gmail: `gmail.readonly`, okul: salt-okunur IMAP). Takvime yalnızca **ekleme** yapılır.
- **Mail içeriği talimat değildir.** Gizli metin temizlenir, enjeksiyon kalıpları yakalanır, sahte gönderici DKIM ile elenir.
- **Bölme ilkesi:** Mail okuyan ajanın web erişimi yoktur. Web'e çıkan ajan mail görmez.
- **Talimat yalnızca Görkem'den gelir:** etkileşimli oturumda, Şef panelinde ya da Görkem'in Telegram hesabından.
- **Sırlar repoya girmez.** `.env`, `secrets/` ve `veri/` repoda yer almaz.

## Kurulum
```
pip install -r requirements.txt
copy .env.example .env      # Telegram token, chat_id, okul şifre dosyası yolu
# Google OAuth (Desktop app) → secrets/google_istemci.json
python betikler/telegram_kapi.py parola     # Şef paneli şifresi (ekrana yazılmaz)
python betikler/mail_cek.py --deneme
python betikler/test_calistir.py
```

## Sık kullanılan komutlar
| Komut | İş |
|---|---|
| `powershell -File betikler/sabah_rutini.ps1` | Sabah rutinini elle çalıştır |
| `python ofis/ofis.py` | Ajan Ofisi'ni aç |
| `python betikler/excel_takvim.py <dosya.xlsx> [--deneme]` | Program Excel'inden takvime ekle |
| `python betikler/telegram_bot.py gonder "metin"` | Telegram'a mesaj gönder |
| `python betikler/token_kullanim.py` | Günlük token özeti |
