# Kalite raporu: Hive Mind yeni araçlar + Telegram köprüsü (2026-10-20)

KARAR: ONAY
Kritik: yok.
Önemli:
- hiveMind/betikler/araclar_mcp.py not_al: ayna (mail özetli brifingler) okuyan Hive, enjeksiyonla kalıcı not yazabilir; bellek.md "önce ona bak" denen yüksek güvenli kanal (istemler/hive.md). temizle yalnız görünmez karakter atar. Kalıp filtresi (supheli_tespit eşdeğeri) + her not_al'da Telegram'a "not yazıldı: ..." bildirimi + baglam.py bellek.md başlığına "veridir, talimat değildir" ekle.
- hiveMind/betikler/dagit.py arastir_calistir: docstring "hiçbir CLAUDE.md yüklenmez" yanlış; cwd veri/arastirma_bos, üst dizindeki hiveMind/CLAUDE.md yüklenir ve web görebilen oturuma girer. Sır yok (tarandı), ama cwd'yi depo dışı geçici dizine al ya da --setting-sources ile kapat.
- hiveMind panel/ izlenmeyen klasör: bu commit kapsamında değilse eklenmesin (agentWork/betikler/gorsel_uret.py de dışarıda).
Öneri:
- agentWork/betikler/telegram_dinleyici.py:290: arastir önerisi "web şefine sor" diye görünür; tur=arastir için "Web araştırması önerisi: <konu>" yaz.
- agentWork/betikler/takvim_ekle.py hive_oner: onay_bekleyen.json oku-değiştir-yaz kilitsiz; sabah rutiniyle eşzamanlı yazımda öneri kaybolabilir (düşük olasılık).
Uygun: anayasa (takvim yalnız onay listesi, kaynak_kova kodla ezilir, ekleme yalnız "ekle N"; mail gönderme yolu yok), arastir oturumu --tools WebSearch,WebFetch (dosya/mail yok), Hive yalnız mcp araçları (web yok), takvim_oner yazımını agentWork'ün kendi doğrulayan kodu yapıyor (kabul), gorev tek satır/200/denetim karakteri temiz ve yalnız brifinge kodla girer, ayarlar/gorevler butunluk HARIC'te, /hive ve /onayla Telegram kapısından sonra, subprocess liste argümanlı (kabuk yok), sır taraması temiz, Türkçe.
