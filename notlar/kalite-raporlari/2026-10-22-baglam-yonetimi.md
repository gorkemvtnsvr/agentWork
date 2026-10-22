# Kalite raporu: bağlam yönetimi paketi (maxTurns, BASH_MAX_OUTPUT_LENGTH, devir kartı, rol_bazli) 2026-10-22

KARAR: ONAY
Kritik: yok.
Önemli: yok.
Öneri:
- betikler/token_kullanim.py:39 ajan_rolu: UnicodeDecodeError ve meta'nın dict olmaması (AttributeError) yakalanmıyor; `except (OSError, ValueError, AttributeError)` daha sağlam.
- betikler/token_kullanim.py:81 rol `split(":")[1]`: agentType iki nokta içerirse (eklenti ajanı "eklenti:ad") rol kesilir; `rsplit(":", 1)[0].split(":", 1)[1]` ya da kaynağı ayrı alanda tut.
- .claude/agents/posta-analist.md maxTurns 15: 2 okuma + 4 yazma (~6 tur) yeterli; ama büyük analiz girdisi offset'le parça parça okunursa tavana yaklaşır. Sabah rutini headless'ta yarım iş fark edilmez; Ö-18 ölçümünde posta ajanlarının tavan çarpmasını ayrıca izle.
Uygun: settings.json geçerli JSON; script meta yokken "?" ile çalışıyor (bugün 232 mesajla doğrulandı); stem[6:14] "agent-" önekini doğru atıyor; with_suffix(".meta.json") doğru dosyayı buluyor; maxTurns ve çıktı sınırı yalnızca kısıtlayıcı, anayasa/güvenlik etkisi yok; devir_karti.md anayasa ile çelişmiyor; CLAUDE.md 112 satır civarı (<130); tümü Türkçe.
