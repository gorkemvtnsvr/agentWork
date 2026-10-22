# Devir kartı (bağlam yöneticisi)

Şef bir ajana iş verirken konuşma geçmişini değil bu kartı verir. Ajan yalnızca karttaki bilgiyle başlar;
eksik bilgiyi kendisi Grep/Read ile (satır aralığıyla) getirir. Kart 25 satırı geçmez.

```
Hedef:        <tek cümle; tek iş. İki ayrı iş varsa iki kart>
Kararlar:     <alınmış teknik kararlar ve Görkem'in tercihleri; yeniden tartışılmaz>
Dosyalar:     <yol:satır-aralığı; yalnızca dokunulacak ve okunması şart olanlar>
Kısıtlar:     <yazma alanı, yasaklar, anayasa dışı özel sınırlar>
Bitti sayılır: <doğrulanabilir ölçüt: komut, beklenen çıktı>
Bütçe:        <beklenen tur sayısı; tanımdaki maxTurns tavandır>
Dönüş:        en fazla 10 satır; yapılan, doğrulanan, doğrulanmayan, açık soru
```

## Bellek katmanları (nereden ne getirilir)
- **Çalışma belleği:** bu kart + ajanın kendi turu. İş bitince atılır.
- **Olay belleği:** `dersler/DERSLER.md`, `notlar/ajanlar/<ajan>.md`, `notlar/kalite-raporlari/`. Kartta yalnız ilgili satır anılır.
- **Anlam belleği:** `CLAUDE.md`, `EKIP.md`, `.claude/agents/`, Claude hafızası. Ajan bunları zaten yükler; karta kopyalanmaz.

## Tavan aşılırsa
Ajan `maxTurns`'e ulaşırsa yarım işi ve kalan adımları raporlar. Şef aynı ajanı SendMessage ile sürdürür
(bağlam korunur) ya da işi yeni kartla böler. Tavan kaliteyi kesmek için değil, kaçak döngüyü yakalamak içindir.
