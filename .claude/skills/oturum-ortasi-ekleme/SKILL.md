---
name: oturum-ortasi-ekleme
description: Oturum ortasında yeni MCP sunucusu, ajan tanımı (.claude/agents/) ya da benzeri yapılandırma eklendiğinde kullan. Claude Code bunları oturum başında yükler; aynı oturumda görünmezler. agentWork'te 2 kez yaşandı.
---

# Oturum ortasında eklenen şey görünmez (agentWork dersi, 2 kez tekrarlandı)

- 2026-10-13 akşam: Higgsfield MCP eklendi, `/mcp`'de görünmedi → `/exit` + `claude --continue` gerekti.
- 2026-10-13 gece: `.claude/agents/arayuz-tasarimcisi.md` yazıldı, Agent aracı "not found" dedi.

## Kural
1. Ekledikten sonra Görkem'e açıkça söyle: "Bu, bir sonraki oturumda (ya da `/exit` + `claude --continue` sonrası) çağrılabilir olur."
2. Aynı oturumda gerekiyorsa:
   - **Ajan tanımı:** genel ajanı (`general-purpose`, tanımdaki model) çağır; istemin ilk satırı "Önce `.claude/agents/<ad>.md`'yi oku, sen o ajansın; kuralları aynen geçerli" olsun. Araç sınırı bu yolla zorlanamaz → istemde yazma alanını ve yasakları tekrar et.
   - **MCP sunucusu:** `/exit` + `claude --continue`, sonra `/mcp` ile doğrula. Kimlik doğrulama gerekiyorsa Görkem `/mcp`'den yapar.
3. Olay kancası yeni ajanı bilinmeyen tür olarak yazar; Ajan Ofisi'nde avatar/masa yoksa panelde "misafir" görünür (`MISAFIR_ADLARI`).
