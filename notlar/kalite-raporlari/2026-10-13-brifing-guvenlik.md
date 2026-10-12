# Kalite raporu 2026-10-13: brifing yenileme, talimat refleksi, bütünlük kilidi

KARAR: ONAY

Kritik (commit'i engeller): yok.

Önemli (yakında düzelt):
- betikler/brifing_olustur.py:48-52 `ozet_suz`: Gündem 6000 karaktere çıktı ve çok satırlı geçiyor. Web kaynaklı bir metin "❓ [1] ..." ya da "Eklemek için cevapla: ekle 1" gibi sahte bir brifing satırı üretebilir. Ayrı mesajda olduğu için risk düşük; yine de "ekle N" bir aksiyon tetikliyor. Öneri: gündemde `^(✅|❓|Eklemek için)` ile başlayan satırları gizle.
- betikler/brifing_olustur.py:114-120 `kategori`: "claude" grubu, DKIM'e bakmadan `kimden` adresinden belirleniyor. Ayrıca ayarlar/hesaplar.yaml:37-38 sahte "@anthropic.com" göndericisini `onemli` yapıp Opus analiste taşıyor. Bu yalnızca gruplama ve maliyeti etkiliyor, aksiyonu etkilemiyor. Persona gibi kimlik doğrulaması şartı eklenmeli.
- İlk gerçek 07:00 koşusundan sonra veri/kayitlar/<tarih>-sabah.log dosyasına bakılmalı. posta-analist'in `Write` aracı artık yalnızca `Edit(./veri/ajan/posta/**)` izniyle karşılanıyor. CLI uyarısı (2026-10-12 kaydı, satır 58-62) "only Edit rules apply to file writes" diyerek bunu doğruluyor, ama `mail-ozet.json` dosyasının yazıldığı çalışırken teyit edilmedi.

Öneri:
- betikler/telegram_bot.py:67: Bütün bölümler boşsa `[""]` gönderilir; Telegram boş metni reddeder. Boşsa hiç gönderme.
- betikler/butunluk.py:65: Alarm metnindeki dosya adları saldırgan kontrollü olabilir. Kısa, ama `guvenli_metin` benzeri bir süzgeçten geçirilebilir.
- betikler/brifing_olustur.py:94: Saat dilimi `+03:00` sabit. Şimdilik doğru; ileride ayardan okunabilir.

Uygun bulunanlar:
- Anayasa: Gönderme, silme, paylaşım, satın alım yok. `takvim_bugun` yalnızca `events().list` çağırıyor (anayasa 8 uygun; kapsam calendar.events, kod salt-okuma).
- Bölme: mail-ozet.json alanları (`ozet`, `talep`) ve konu/takvim başlıkları `guvenli_metin`'den geçiyor. Kategori ve talimat sınıfı veriden okunuyor; bilinmeyen, şüpheli ya da gereksiz `mail_id` yok sayılıyor. Web oturumu `veri/ajan/posta`, `veri/butunluk` ve `veri/karantina` dizinlerini okuyamıyor.
- İzinler: sabah_rutini.ps1 içinde yol sınırsız Write yok, yalnızca Edit(yol) var. `butunluk_kaydet` (satır 73) posta/web orkestralarından önce, `denetle` (satır 93) sonra ve takvim/brifingten önce çalışıyor. Dosya UTF-8 BOM'lu. headless.json talimat dosyalarına ve `veri/butunluk` dizinine Edit'i yasaklıyor.
- settings.json: Kaldırılan `Write(...)` kuralları CLI tarafından zaten uygulanmıyordu; `Edit(./secrets/**)` ve Obsidian Edit kuralları yazmayı kapsıyor. Güvenlik azalmadı. Grep/Glob yasakları Read yasaklarıyla kapsanıyor.
- Talimat refleksi: Supheli mailde kalıp metni taşınmıyor (mail_cek.py:148). Analiste yalnızca sınıf adı gidiyor.
- CLAUDE.md (121 satır), madde 9, SEF.md ve EKIP.md tutarlı. Sosyal izci istemlerden ve brifingten çıkarılmış.
- Sırlar: .env ve secrets/ yok sayılıyor (gitignore). Desen taramasında eşleşme yok.
- Testler: 338 test; 337 geçti, 1 atlandı, hiçbiri kalmadı. Türkçe kuralına uyuluyor.
