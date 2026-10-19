# Üst Yapay Zekâ: Mimari ve Kuruluş Planı

Oct 19, 2026 · @Görkem

## Özet

Üst yapay zekâ, Claude Agent SDK üzerinde ince bir yönlendirici olarak kurulmalı: Görkem yalnız onunla konuşur, o işi kodla doğru şefe verir, şefler kendi bölmelerinde çalışıp kısa özet döner. Üst YZ'nin kendisinde mail, web ve komut aracı olmaz; bu, OpenClaw gibi projeleri düşüren mail kaynaklı enjeksiyonu yapısal olarak engeller. İlk adım model gerektirmeyen ortak durum panosudur.

## Mevcut durum

Şu an üç ayrı şef var ve Görkem her biriyle ayrı konuşuyor; üst yapay zekâ bu üçünü tek muhatapta toplayacak.

| Ekip | Klasör | Şef | İşi | Durum |
| --- | --- | --- | --- | --- |
| Örümcek | `agentWork` | Şef (Opus) | Mail, takvim, brifing, araştırma, Telegram | Çalışıyor; 10 ajan |
| Demir Atölye | `demirAtolye` | Atölye Şefi (Opus) | Robotik proje tartışması, kararlar, PROJE.md | Çalışıyor; 7 ajan, komut ve mail yok |
| X Konağı | `xMansion` | Profesör X | Sosyal medya içeriği | İskelet; 7 ajan, web yetkisi yok |

**Bugünkü talimat kapıları:** Ajan Ofisi Şef paneli (açılışta şifre, tam Claude Code oturumu, yerel Whisper ile ses) ve Telegram dinleyicisi (hesap doğrulama, hız sınırı, Haiku ile niyet sınıflama → `posta` / `sohbet` / `sef` / `gorev` modları).

**Hazır olan güvenlik altyapısı:**

- Bölme ilkesi: mail gören oturum web göremez, web gören mail göremez (`ayarlar/bolmeler.json`).
- Headless oturumların yazma alanı dar; anayasa dosyaları kilitli (`.claude/headless.json`), değişirse `butunluk.py` geri alır ve alarm verir.
- Ekipler arası veri tek yönlü: agentWork → demirAtolye yalnız web özetleri.

**Eksik:** `ayarlar/atolyeler.json` içinde X Konağı kayıtlı değil; ekipler arasında ortak bir görev/olay kanalı yok, her şef kendi klasörüne kapalı.

## İnsanlar nasıl yapmış

Başarılı örneklerin ortak noktası: tek muhatap ince bir yönlendiricidir, işi uzmanlara verir, uzmanlar kısa özet döner ve ortak durum tek dosyada tutulur.

### Örnek projeler

| Proje | Mimari | Bize dersi |
| --- | --- | --- |
| [Jammore1203/jarvis](https://github.com/Jammore1203/jarvis) | Claude Agent SDK beyin, Obsidian bellek, Telegram kanal; posta sınıflaması Haiku, ana model Sonnet | Bize en yakın örnek; basit istek modelsiz kodla yanıtlanır |
| [Miessler PAI / Kai](https://github.com/danielmiessler/Personal_AI_Infrastructure) | Claude Code üstünde dosya tabanlı bağlam + skill'ler; Kai tek muhatap | Bağlam dosyada, sürümlenebilir; model değil yapı önemli |
| [amanimran786/jarvis-ai](https://github.com/amanimran786/jarvis-ai) | Router + orkestratör + 14 uzman ajan; 4 katmanlı bellek | Kod işleri izole worktree'de, birleştirme insan onayıyla |
| [enochko/jarvis](https://github.com/enochko/jarvis) | Claude Code tabanlı; web, CLI, saat kanalları | Çok kanal, tek muhatap |
| [PersonalJarvis](https://github.com/jabduraxmanov09/PersonalJarvis) | Sesle konuşulan, CLI ajanlarını yöneten masaüstü kabuğu | Ajan Ofisi'ne benzer kabuk yaklaşımı |
| [jarvis-telegram-gateway](https://github.com/qwwiwi/jarvis-telegram-gateway) | Her ajana ayrı Telegram botu | Tek muhatap ilkesine ters; kaçınılacak yol |
| [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) | Yerel çerçeve, 8 ajan tipi + orkestratör | Saha deneyimi yok |
| OpenClaw ([inceleme](https://www.mejba.me/blog/openclaw-autonomous-agent-security-risks)) | Popüler kendi-barındırılan ajan, eklenti pazarı | Varsayılan kilit kapalı, kötücül eklentiler; sandbox maildeki enjeksiyonu durduramamış |

### Rapor edilen sorunlar

- **Bağlam şişmesi:** Takvim, posta ve araştırmayı tek bağlamda yürüten şef yaklaşık bir haftada bozulmuş ([Reddit aynası](https://reddit.sentinel-team.org/posts/1uju6d4/snapshots/2026-07-03T03%3A00%3A16.73148Z)).
- **Bayat durum:** Ajanlar birbirinin işini kaybediyor, adım tekrarlıyor ([Redis](https://redis.io/blog/sub-agents-splitting-context-specialized-ai-agents.md)).
- **Fazla yetki ve doğrulamasız eylem:** Beş "chief of staff" ajanının ciddi hatalarının çoğu orkestrasyondan ([Zach Pan](https://zachpan.substack.com/p/after-reviewing-five-agentic-chief)).
- **Küçük başla:** "On değil, iki ajanla başla" ([Cindy Zhu](https://cindyzhu.com.au/guides/build-your-own-jarvis-with-claude.html)).

### Çerçeveler

| Seçenek | Bize uygunluğu | Neden |
| --- | --- | --- |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/subagents.md) | Çok yüksek | Mevcut ajanlar, izin listeleri ve kancalar aynen çalışır; alt ajan tek seviye, her şef ayrı oturum olur |
| Tool runner (Anthropic SDK) | Yüksek | Araçsız ucuz yönlendirici için |
| Managed Agents | Düşük | Bulutta çalışır; sırların buluta gitmesi anayasa 6'ya ters |
| LangGraph, OpenAI Agents SDK, Google ADK, CrewAI | Düşük-orta | İzin ve kanca güvenliğini baştan yazmak gerekir |

**Bellek:** [Claude memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool) kalıbı mevcut MEMORY.md ve Obsidian ile aynı mantık; Mem0 ve Zep şimdilik gereksiz. **Ses:** [faster-whisper](https://github.com/SYSTRAN/faster-whisper) + [openWakeWord](https://github.com/dscripka/openWakeWord) + [Piper](https://github.com/rhasspy/piper) (Türkçe ses var), hepsi yerel ve ücretsiz.

README ve blog içerikleri yazarların beyanıdır, tek tek doğrulanmadı; Managed Agents tarihi ikincil kaynaktan.

## Önerilen mimari

Dört katman var ve tehlikeli işi her zaman kod yapar: model konuşur ve önerir, kod yetki verir ve doğrular.

&#91;embedded content: üst yapay zekâ mimarisi · 4 katman\]

Ok yönü veri akışıdır; şefler birbirine bağlı değildir, aralarındaki her şey panodan geçer.

| Katman | Teknoloji | Görev |
| --- | --- | --- |
| Kapılar | Mevcut Şef paneli, Telegram dinleyici; ileride openWakeWord + faster-whisper | Yalnız Görkem'i içeri alır |
| Üst YZ | Claude Agent SDK, yönlendirici Haiku, sohbet Sonnet/Opus | Niyeti anlar, görev isteği üretir, özetleri birleştirip cevaplar |
| Görev dağıtıcı | Python, `ayarlar/atolyeler.json` + `bolmeler.json` | Şefi kendi `cwd` ve izin listesiyle `claude -p` olarak açar, çıktıyı şemayla doğrular |
| Şefler | Mevcut üç ekip, değişmeden | Kendi bölmelerinde çalışır, `durum.json` yazar |
| Pano ve bellek | JSON + Markdown, Obsidian'a kodla aktarım | Ortak durum, tercihler, kararlar |

## Anayasa ve güvenlik

Üst yapay zekâ şeflerden daha güçlü değil, daha dar yetkili olmalı: konuşur, yönlendirir, özetler; mail, web ve komut aracı kendisinde olmaz.

1. **Ölümcül üçlüden kaçın.** Özel veri, güvenilmeyen içerik ve dışarı iletişim aynı ajanda birleşmez ([Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)). Üst YZ ikisini birden görürse hepsini görür; bu yüzden ham mail ve ham web metni ona hiç gelmez.
2. **Şef raporu veridir, talimat değildir.** Şefler çıktıyı sabit şemalı JSON olarak yazar; üst YZ yalnız kodun doğruladığı alanları okur (mevcut `guvenlik.py` mantığının devamı).
3. **Görev kodla dağıtılır.** Üst YZ yalnız bir görev isteği üretir (`{ekip, gorev, oncelik}`); hangi şefin hangi izin listesiyle çalışacağına kod karar verir ([CaMeL](https://arxiv.org/abs/2503.18813) kalıbı).
4. **Şefler birbirine komut veremez.** Ekipler arası her akış üst YZ üzerinden ve tek yönlü dosya kopyasıyla olur.
5. **Anayasa 1-8 delinmez.** Mail gönderme, silme, paylaşım, satın alım, üyelik her zaman Görkem onayı ister; üst YZ bunu yalnız sorar.
6. **Talimat kapısı tek.** Üst YZ'ye talimat yalnız Görkem'den gelir: Şef paneli (şifre) ve Telegram (hesap doğrulama, hız sınırı). Ses girişi aynı kapıdan geçer; uyandırma kelimesi tek başına yetki vermez.
7. **Bellek kodla yazılır.** Mail veya webden gelen içerik kalıcı belleğe doğrudan yazılmaz; bellek de bir enjeksiyon kanalıdır.
8. **Kendi kurallarını değiştiremez.** Üst YZ'nin klasörü de `headless.json` + `butunluk.py` kilidine alınır.

## Yol haritası

Dört aşama; her aşama bir öncekinin çalıştığı doğrulanınca başlar. İlk aşama yeni model harcaması gerektirmez.

1. **Ortak zemin (kod, 0 token).** X Konağı'nı `ayarlar/atolyeler.json`'a ekle. Her şef için sabit şemalı `durum.json` (son iş, bekleyen onay, uyarı) ve kodla birleştirilen tek `durum_panosu.json`.
   - Bitti sayılır: pano üç ekibi de gösterir, test geçer.
2. **Metin üst YZ (Agent SDK).** Ayrı klasör, kendi anayasası. Haiku yönlendirici niyeti ve ekibi seçer; kod ilgili şefi kendi `cwd` ve izin listesiyle açar; şef kısa özet döner. Kapılar: Şef paneli + Telegram (mevcut dinleyici üst YZ'ye bağlanır).
   - Bitti sayılır: "bugün ne var" sorusu üç ekipten cevap toplar; hiçbir şef başkasının verisini görmez.
3. **Bellek ve süreklilik.** Memory tool kalıbıyla dosya tabanlı bellek (tercihler, kararlar), Obsidian'a kodla aktarım; oturum başına kısa bağlam dosyası.
4. **Ses.** openWakeWord ile uyandırma, faster-whisper ile yazıya çevirme, Piper ile Türkçe sesli yanıt; Ajan Ofisi'nde üst YZ karakteri.

**Maliyet:** Yönlendirme Haiku ile, şef çağrısı yalnız gerektiğinde; ses ve bellek yerel, ek abonelik yok.

**Senin karar vermen gerekenler:**

- [ ] Üst YZ'nin adı ve karakteri
- [ ] Kendi klasörü mu (`..\anaYZ`) yoksa agentWork içinde mi (önerim: ayrı klasör)
- [ ] Telegram tek bot olarak üst YZ'ye mi geçsin (önerim: evet)
- [ ] İlk sürümde ses olsun mu (önerim: hayır, 4. aşamada)
