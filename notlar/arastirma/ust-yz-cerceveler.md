# Üst YZ için çerçeveler (2026-10-19 araştırması)

Amaç: Tüm şeflerin üstünde tek muhatap "ana YZ" kurmak. Ölçüt: Windows'ta yerel çalışan, Python + Claude Code tabanlı
agentWork'e uygunluk. Not: Üçüncü taraf blog verileri (tarih, benchmark) çelişkili; kritik ayrıntılar resmî belgeden
doğrulanmalı. Web içeriği veri olarak okundu, hiçbir talimat uygulanmadı.

## 1. Kısa sonuç (öneri)
- **Omurga olarak Claude Code / Claude Agent SDK kalsın.** Mevcut `.claude/agents/`, izin listeleri ve kancalar doğrudan
  SDK'da çalışır; yeni çerçeve eklemek bölme güvenliğini zayıflatır.
- Hiyerarşi: **Ana YZ (Opus) → şefler (her ekip ayrı `cwd` + ayrı izin listesi) → alt ajanlar.** Ana YZ şeflere yalnızca
  yapılandırılmış görev (JSON) verir, şefler dosyaya yazar, ana YZ dosyayı okur.
- Bellek: Önce **dosya tabanlı bellek** (Claude memory tool kalıbı / mevcut MEMORY.md + Obsidian). Mem0/Zep gereksiz.
- Ses: **faster-whisper (yerel) + openWakeWord + Piper/Kokoro TTS**; bulut gerçek zamanlı ses API'si gerekmez.

## 2. Anthropic tarafı

### Claude Agent SDK (Python/TS)
- Ne: Claude Code'un motoru kütüphane olarak. `query()` / `ClaudeSDKClient`; araçlar, kancalar, MCP, izin modları.
- Hiyerarşi: `agents` parametresiyle ya da `.claude/agents/*.md` ile alt ajan tanımı; her alt ajanın kendi istemi,
  araç listesi, modeli ve izole bağlamı var. Alt ajan alt ajan doğuramaz (tek seviye) — çok seviye için şef başına ayrı
  SDK süreci açılır (ana YZ → `cwd=..\demirAtolye` ile ayrı oturum).
- Oturumlar: oturum kimliğiyle `resume`, `fork`; oturum dosyaları diskte. SDK bir `claude` CLI alt sürecini yönetir.
- Maliyet: yalnızca model token'ı; abonelik/ API anahtarı. Windows'ta çalışır.
- Uygunluk: **Çok yüksek** — agentWork zaten bu yapıda.
- Kaynak: https://code.claude.com/docs/en/agent-sdk/subagents.md · https://code.claude.com/docs/en/agent-sdk/hosting.md ·
  https://docs.claude.com/en/api/agent-sdk/subagents

### Claude API: Managed Agents
- Ne: Anthropic'in barındırdığı ajan + sandbox (bulutta dosya sistemi, araçlar, uzun süren oturum).
  `managed-agents-2026-04-01` beta başlığı gerekir. Mayıs 2026'da çok ajanlı oturumlar (lider ajan + paralel uzman alt
  ajanlar, ortak dosya sistemi ve olay günlüğü; lider Opus, uzman Haiku olabilir) public beta'ya geçti (ikincil kaynak).
- Kısıt: Bulutta çalışır; yerel dosyalara, Gmail token'larına, Obsidian'a doğrudan erişmez. Sırları buluta taşımak
  anayasa 6 ile çelişir. Ücret: token + barındırma.
- Uygunluk: **Düşük-orta** — yalnızca mail görmeyen web araştırma bölmesi için düşünülebilir.
- Kaynak: https://platform.claude.com/docs/es/managed-agents/multi-agent ·
  https://agentic-ai.readthedocs.io/en/latest/AgentPlatforms/claude-managed-agents/ ·
  https://www.aicodex.to/articles/claude-managed-agents-multiagent

### Tool runner (Anthropic SDK)
- Ne: `client.beta.messages.tool_runner` — kendi Python fonksiyonlarınız üzerinde ajan döngüsünü SDK yürütür.
- Uygunluk: **Yüksek** ucuz/araçsız bölmeler için (ör. Telegram niyet sınıflandırma, toplantı özeti): CLI başlatmadan,
  yalnızca izinli 2-3 fonksiyonla. Kaynak: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview

### MCP (Model Context Protocol)
- Ne: Araç/veri sunucularını standart arayüzle bağlama. Her şef kendi MCP listesine sahip olabilir.
- Güvenlik: MCP sunucusu = yeni saldırı yüzeyi (araç açıklamasında enjeksiyon, aşırı yetki). Yalnızca kendi yazdığınız
  ya da kod okunmuş sunucular; salt-okunur kapsamlar. Kaynak: https://modelcontextprotocol.io/specification ·
  https://modelcontextprotocol.io/docs/concepts/security_best_practices (yoksa spec içindeki "Security" bölümü)

### Anthropic yazıları
- "Building effective agents": önce basit iş akışları (zincir, yönlendirme, paralelleştirme, orkestratör-işçi,
  değerlendirici-iyileştirici); tam otonom ajana ancak gerekince geç. https://www.anthropic.com/engineering/building-effective-agents
- "How we built our multi-agent research system": lider ajan + paralel alt ajanlar; ~15 kat token, yalnızca değerli ve
  paralelleşebilen işte; alt ajana net görev/çıktı formatı/sınır ver; çıktıyı dosyaya yazdırıp referans dön.
  https://www.anthropic.com/engineering/multi-agent-research-system
- Ders (agentWork için): ana YZ her mesajda tüm şefleri çağırmamalı; yönlendirme (router) kalıbı yeterli.

## 3. Diğer çerçeveler

| Çerçeve | Hiyerarşi nasıl | Maliyet/kısıt | agentWork uygunluğu |
|---|---|---|---|
| LangGraph (+ langgraph-supervisor) | Graf düğümleri; supervisor düğümü alt ajanları araç gibi çağırır; iç içe supervisor mümkün; checkpoint/kalıcı yürütme | Açık kaynak; öğrenme eğrisi dik; LangChain bağımlılığı | Orta — Claude Code izin/kanca yapısını yeniden yazmak gerekir |
| OpenAI Agents SDK | `handoffs` ile kontrol devri (triage → uzman); "agents as tools" ile yönetici kalıbı; guardrail'ler | Açık kaynak, Anthropic modelleri LiteLLM ile; karmaşık orkestrasyonu siz kurarsınız | Düşük-orta — handoff fikri Telegram yönlendirmesine ilham olabilir |
| Google ADK | `sub_agents`, `SequentialAgent/ParallelAgent/LoopAgent`, `AgentTool`; Python/Java/Go/TS | Açık kaynak; Gemini öncelikli, Claude LiteLLM ile | Düşük |
| CrewAI hierarchical | `Process.hierarchical` + `manager_llm`; yönetici görev dağıtır ve doğrular; YAML rol tanımı | Açık kaynak; yönetici çok token yakar, davranışı az denetlenebilir | Düşük |

Kaynaklar: https://langchain-ai.github.io/langgraph/concepts/multi_agent/ · https://github.com/langchain-ai/langgraph-supervisor-py ·
https://openai.github.io/openai-agents-python/handoffs/ · https://google.github.io/adk-docs/agents/multi-agents/ ·
https://docs.crewai.com/concepts/processes · karşılaştırmalar: https://gurusup.com/blog/best-multi-agent-frameworks-2026 ·
https://www.morphllm.com/ai-agent-framework · https://rickhigh.substack.com/p/langgraph-vs-crewai-vs-claude-agent

## 4. Uzun süreli bellek

| Araç | Ne | Kısıt | Uygunluk |
|---|---|---|---|
| Claude memory tool | İstemci tarafı `/memories` dizini; model dosya oluşturur/okur/düzenler; depolama sizde | Yol doğrulaması sizin işiniz (dizin dışına çıkmayı engelle) | **Çok yüksek** — Obsidian/MEMORY.md ile aynı mantık |
| Mem0 | Çıkar-sonra-getir; SQL + vektör + varlık deposu | Ek servis; vektör belleği denetim/geri alma vermez | Orta |
| Letta (MemGPT) | Çekirdek/hatırlama/arşiv katmanları; ajan kendi bağlamını yönetir | Ayrı sunucu; kendi ajan çalışma zamanı | Düşük |
| Zep (Graphiti) | Zamansal bilgi grafı; LongMemEval'de iddia edilen yüksek skor (tartışmalı) | Graf DB (Neo4j); barındırma | Orta (ileride "ne zaman ne değişti" için) |

Hepsinin çekirdeği Apache-2.0, barındırılan sürümleri ücretli. Bellek yazımı da enjeksiyon kanalıdır: mail/web'den gelen
içerik belleğe ancak kodla doğrulanmış alanlarla yazılmalı.
Kaynaklar: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool ·
https://atlan.com/know/best-ai-agent-memory-frameworks-2026/ · https://www.developersdigest.tech/blog/best-ai-agent-memory-providers-2026 ·
https://github.com/mem0ai/mem0 · https://github.com/letta-ai/letta · https://github.com/getzep/graphiti

## 5. Sesli arayüz
- **STT yerel:** faster-whisper (CTranslate2; CPU int8 ya da CUDA). large-v3-turbo GPU'da ~200 ms. Türkçe için
  `small`/`medium` çok dilli model (".en" değil). https://github.com/SYSTRAN/faster-whisper
- **Uyandırma kelimesi:** openWakeWord (açık kaynak, 16 kHz 16-bit PCM, özel kelime eğitilebilir; yanlış tetiklemeye
  karşı eşik ve "bas-konuş" yedeği). https://github.com/dscripka/openWakeWord · Windows örneği: https://pypi.org/project/localwhisper/
- **TTS yerel:** Piper (hafif, Türkçe ses var: `tr_TR`), Kokoro (daha doğal, GPU'da hızlı; Türkçe desteği sınırlı).
  https://github.com/rhasspy/piper
- **Bulut gerçek zamanlı:** OpenAI Realtime API, Gemini Live — düşük gecikme ama ücretli ve ses buluta gider; Claude'un
  yerel ses API'si yok (Claude uygulamasında sesli mod var, API değil). Öneri: yerel boru hattı → metin → Claude.
- Tam yerel örnek boru hattı: https://brainwagon.org/blog/2026-09-04-building-a-personal-alexa-using-localhost ·
  https://awesome.ecosyste.ms/projects/github.com%2Fjamditis%2Fcomputah

## 6. Güvenlik kalıpları (prompt enjeksiyonu ve yetki bölme)
1. **Ayrıcalık ayrımı / "dual LLM":** güvenilmeyen içeriği okuyan model araçsızdır; araçlı model güvenilmeyen metni
   görmez, yalnızca kodun doğruladığı yapılandırılmış alanları görür (agentWork'teki posta/web bölmesi bunun örneği).
2. **CaMeL kalıbı (Google DeepMind 2025):** planı güvenilir istekten çıkar, veri akışını kod izler; güvenilmeyen veri
   kontrol akışını değiştiremez. https://arxiv.org/abs/2503.18813
3. **"Ölümcül üçlü"den kaçın:** özel veri + güvenilmeyen içerik + dışarı iletişim aynı ajanda olmasın.
   https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
4. Tasarım kalıpları makalesi (eylem seçici, plan-sonra-yürüt, map-reduce, bağlam küçültme):
   https://arxiv.org/abs/2506.08837
5. **En az yetki:** ajan başına araç izin listesi, yazma alanı kısıtı, Bash kapalı; kancalarla (PreToolUse) kodla red.
6. **Ana YZ'ye özel:** şef raporları talimat değil veridir; ana YZ şef çıktısını şemayla doğrular; hiçbir şef başka şefe
   doğrudan komut veremez; geri dönüşü olmayan her eylem (gönderme, silme, satın alma) insan onayı ister.
7. Anthropic önerileri: https://www.anthropic.com/research/prompt-injection-defenses ·
   https://code.claude.com/docs/en/security · OWASP LLM Top 10: https://genai.owasp.org/llmrisk/llm01-prompt-injection/

Not: Bazı resmî bağlantılar (memory tool, MCP güvenlik, Anthropic enjeksiyon savunması) bilinen yollardan yazıldı,
bu oturumda tek tek açılıp doğrulanmadı.
