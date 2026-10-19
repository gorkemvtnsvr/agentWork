# Üst YZ örnekleri: JARVIS benzeri hiyerarşik kişisel asistanlar (araştırma, 2026-10-19)

Kapsam: tek muhatap olan üst orkestratörün altında uzman ajanlar/"şefler" çalıştıran kişisel asistanlar.
Kaynaklar web aramasıyla toplandı. README'ler ve blog yazıları üçüncü taraf beyanıdır; yıldız sayıları ve tarihler doğrulanmadı.

## 1. amanimran786/jarvis-ai
- Link: https://github.com/amanimran786/jarvis-ai
- Mimari: `router.py` isteği doğrudan yanıt / skill / görev diye ayırır; `model_router.py` model seçer; `orchestrator.py` akışı yönetir;
  `task_runtime.py` işi 14 uzman ajana (backend_engineer, researcher, security_reviewer...) dağıtır. Takvim/görev/vault/kod/araştırma ajanları paralel (ThreadPool).
- Bellek: 4 katman — Obsidian tarzı vault, graf bağlamı, semantik arama, mem0 + yerel Qdrant ile episodik bellek; her çağrıya kimlik/tercih özeti eklenir.
- Ses: faster-whisper (STT), Kokoro (TTS); kamera/ekran, toplantı katmanı.
- Model: Ollama yerel (qwen3:8b varsayılan, deepseek-r1, devstral, llava); isteğe bağlı ücretli yedekler.
- Güçlü: kod görevleri sandbox + izole git worktree'de, otomatik merge yok (insan onayı).
- Sorunlar: yazar "tamamlanmadı" diyor; bağlayıcı sınırları ve yetkili araç ayrımı net değil; görevler tek kilitle sıralı.

## 2. Jammore1203/jarvis (Claude Agent SDK)
- Link: https://github.com/Jammore1203/jarvis
- Mimari: bellek (Obsidian vault) / beyin (Claude Agent SDK) / eller (vault, web, IMAP/SMTP posta, CalDAV takvim) / kanal (Telegram).
- Yönlendirme: basit istekler model çağırmadan kodla yanıtlanır; diğerleri hızlı/derin katmana. Posta sınıflaması Haiku, ana model Sonnet.
- Bellek: SQLite FTS5 + Ollama nomic-embed-text hibrit arama; Ollama yoksa kelime aramasına düşer.
- Ses: Whisper + Kokoro, bas-konuş.
- Güvenlik: izinli Telegram chat ID listesi (boşsa kilitli), yazma yalnız vault'a, gönderme/silme açık izin olmadan engelli.
- Sorun: README'de durum tutarsızlığı (takvim/posta hem "sırada" hem "tamam"). Bizim mimarimize en yakın örnek.

## 3. Daniel Miessler — PAI (Personal AI Infrastructure) / "Kai"
- Linkler: https://danielmiessler.com/blog/personal-ai-infrastructure · https://github.com/danielmiessler/Personal_AI_Infrastructure
- Mimari: Claude Code üstüne kurulu; yeni model ya da SaaS değil, dosya sistemi yapısı + skill'ler + workflow'lar + "Algorithm" çekirdeği.
  Bağlam hiyerarşik dizinde (UFC: Universal File-based Context). Kai tek muhatap, işleri skill/alt ajanlara dağıtır.
- Güçlü: bağlam dosyada kalıcı, sürümlenebilir; geniş topluluk (v3.0.0).
- Sorun: aktif geliştirme, kırıcı değişiklikler bekleniyor; repo adı/eklenti sürümleri arasında karışıklık.

## 4. open-jarvis/OpenJarvis
- Linkler: https://github.com/open-jarvis/OpenJarvis · https://open-jarvis.github.io/OpenJarvis/
- Mimari: kişisel cihazda çalışan çerçeve; 8 yerleşik ajan tipi, aralarında otomatik araç seçimli çok turlu "orchestrator" ajanı.
- Güçlü: yerel öncelikli, çerçeve olarak yeniden kullanılabilir. Sorun: sahada deneyim raporu bulunamadı.

## 5. rezaulhreza/jarvis
- Link: https://github.com/rezaulhreza/jarvis
- Mimari: Ollama tabanlı, yerel; çok ajanlı orkestratör karmaşık işi paralel alt görevlere böler, bağımsız alt ajanlar çalıştırır.
- Güçlü: tamamen yerel, maliyetsiz. Sorun: küçük yerel modellerde görev bölme kalitesi sınırlı (genel gözlem, repo beyanı değil).

## 6. Cherubeam/jarvis
- Link: https://github.com/Cherubeam/jarvis
- Mimari: sağlayıcıdan bağımsız; varsayılan orkestratör işi uzman ajanlara devreder; bağlam ve sohbet geçmişi yerelde (vendor lock-in çözümü).
- Not: yazarın öğrenme projesi; üretim olgunluğu iddiası yok.

## 7. qwwiwi/jarvis-telegram-gateway
- Link: https://github.com/qwwiwi/jarvis-telegram-gateway
- Mimari: otonom Claude Code ajanları için evrensel Telegram geçidi; her ajanın kendi bot token'ı ve çalışma alanı.
- Ders: "üst YZ" yerine her ajana ayrı kanal da bir seçenek; ama tek muhatap ilkesine ters, kullanıcı birden çok botla konuşur.

## 8. enochko/jarvis — Project Jarvis
- Link: https://github.com/enochko/jarvis
- Mimari: kendi makinede Claude Code tabanlı asistan; Web UI, CLI, Apple Watch kanalları.
- Güçlü: çok kanallı tek muhatap.

## 9. PersonalJarvis (çatallar)
- Link: https://github.com/jabduraxmanov09/PersonalJarvis
- Mimari: masaüstü "ajan süper-uygulaması": sesle konuşulur, o da kodlama CLI'larını (Claude Code vb.), tarayıcıyı, uygulamaları ve kalıcı ajanları yönetir. Windows/macOS/Linux, Apache 2.0.
- Not: Ajan Ofisi'ne benzer "ajanları yöneten kabuk" yaklaşımı. Çok sayıda çatal var; asıl kaynak belirsiz.

## 10. OpenClaw (ve NemoClaw) — güvenlik dersi
- Kaynaklar: https://www.mejba.me/blog/openclaw-autonomous-agent-security-risks · https://www.penligent.ai/hackinglabs/tr/?p=2307
- Durum: popüler kendi-barındırılan kişisel ajan; skill/eklenti pazarı.
- Sorunlar (ikincil kaynak beyanı): başlangıç ayarında eşleme/kilit kapalı; websocket origin kontrolü eksikliğiyle token ele geçirme açığı; pazarda kötücül eklenti kampanyası; ince taneli yetki yok;
  yaklaşık 30.000 açık örnek iddiası. NemoClaw sandbox eklese de **mail içindeki enjeksiyonu durduramıyor**.
- Ders: bizim "bölme ilkesi" + kodla doğrulama yaklaşımımızı doğruluyor.

## Blog / topluluk deneyimleri
- Sid Bharath, "How I built Jarvis with Claude Code": https://sidbharath.com/blog/how-i-built-jarvis/ — sistemi konuşarak Claude Code'a yaptırıp yinelemiş.
- FrankX, "Build Your Own Jarvis": https://www.frankx.ai/blog/build-your-own-jarvis-claude-code — izole işler alt ajanlara.
- Cindy Zhu rehberi: https://cindyzhu.com.au/guides/build-your-own-jarvis-with-claude.html — "on değil, iki ajanla başla".
- Arcade.dev, Telegram + Claude Routines + MCP gateway: https://www.arcade.dev/blog/claude-routines-arcade-gateways/ — saatlik sesli özet.
- Jennifer Hong, "Claude is my Jarvis": https://hongjennifer.substack.com/p/iron-man-claude-is-my-jarvis — kalıcı iş arkadaşı olarak bağlam dosyaları.
- Skool "always-on AI chief of staff": https://www.skool.com/cliefnotes/built-an-always-on-ai-chief-of-staff-that-texts-me — vektör DB yok; markdown klasörü, hep yüklü yönlendirme dosyası, bellek ihtiyaçta yüklenir.
- Reddit (ayna): https://reddit.sentinel-team.org/posts/1uju6d4/snapshots/2026-07-03T03%3A00%3A16.73148Z — takvim+posta+araştırmayı tek bağlamda yürüten tek şef ~1 haftada bozuluyor; kısa özet dönen alt ajanlar ana bağlamı temiz tutuyor.
- Zach Pan, 5 "agentic chief of staff" incelemesi: https://zachpan.substack.com/p/after-reviewing-five-agentic-chief — ciddi hataların çoğu orkestrasyondan: fazla yetki, kritik talimatın sohbette kalıp dosyaya yazılmaması, eylem sonrası doğrulama eksikliği; belirsizlikte muhakeme hiçbirinde yok.
- Redis, alt ajanlar: https://redis.io/blog/sub-agents-splitting-context-specialized-ai-agents.md — ajanlar birbirinin işini kaybediyor, adımı tekrarlıyor, bayat durumla hareket ediyor.
- MindStudio: https://www.mindstudio.ai/blog/ai-agent-orchestrator-chief-of-staff-shift — şef önce işin bir alt ajana ait olup olmadığına bakar; ortak bilgi dosyaları + ajan başına özel bellek.

## Ortak desenler (agentWork "ana YZ" için çıkarım)
1. Yönlendirme: kod/anahtar kelime hızlı yolu → ucuz model sınıflama → güçlü model. (Bizdeki Haiku niyet sınıflaması ile aynı.)
2. Bellek: markdown/Obsidian vault + FTS/embedding hibrit arama en yaygın; vektör DB şart değil.
3. Ses: Whisper (STT) + Kokoro (TTS) neredeyse standart.
4. Alt ajan sözleşmesi: kısa özet döner, ana bağlam temiz kalır (bizdeki "en fazla 10 satır").
5. En sık sorunlar: bağlam şişmesi, ajanlar arası bayat durum, fazla yetki, enjeksiyon (özellikle mailden), doğrulamasız eylem.
6. Öneri: ana YZ şefleri ajan gibi çağırsın, ortak durum tek dosyada (durum panosu) tutulsun, eylem sonrası kodla doğrulama olsun.
