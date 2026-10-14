---
name: guvenli-duzenleme
description: Ters eğik çizgi (\), Windows yolu veya regex içeren bir dosya düzenlemesi ya da PowerShell ile toplu metin değiştirme / .ps1 kaydetme yapmadan ÖNCE kullan. Bash heredoc, sed, python -c kaçışları bozuyor; PowerShell dizi düzleşmesi ve BOM'suz .ps1 Türkçeyi bozuyor. Doğru aracı ve doğrulamayı söyler.
---

# Güvenli düzenleme (agentWork dersi, 3 kez tekrarlandı)

Bu projede kabuk üzerinden yapılan düzenlemeler ters eğik çizgileri **sessizce** bozdu:
- `\.env\b` → `\.env` + backspace karakteri (`guvenlik.py`, 2026-10-12)
- `.claude\headless.json` → `.claudeheadless.json` (`sabah_rutini.ps1`)
- Python içi `r"^\s*Adim .*\bOrkestra\b"` → `\x08` (test dosyası)

## Kural
1. İçinde `\` geçen her metni **Edit** veya **Write** aracıyla değiştir. `sed`, Bash heredoc ya da `python -c` kullanma.
2. Bir Windows yolu yazman gerekiyorsa düz eğik çizgi (`.claude/headless.json`) kullan. PowerShell ve Python bunu kabul eder.
3. Toplu değişiklik şartsa betiği önce **Write** ile bir `.py` dosyasına yaz, sonra çalıştır. Kaynakta raw string (`r"..."`) kullan.
4. Düzenledikten sonra doğrula:
   - Python: `python -X utf8 -c "import ast; ast.parse(open('<dosya>', encoding='utf-8').read())"`
   - PowerShell: `[System.Management.Automation.Language.Parser]::ParseFile(...)`
   - İlgili test: `python betikler/test_calistir.py <modul>`
5. Toplu değiştirmede (`assert a in s`) eşleşme bulunmazsa, değişikliği yarıda bırakma. Kalan parçaları Edit ile tamamla.

## Kodlama ve PowerShell tuzakları (2026-10-13, aynı ders 4. kez)
- **Tek çiftlik dizi düzleşir:** `@( @('eski','yeni') )` PowerShell'de tek boyutlu diziye dönüşür; döngüde `$c[0]` ilk KARAKTER olur.
  SEF.md'deki tüm `-` karakterleri boşluğa döndü. Belge düzenlemesini **Edit** ile yap; PowerShell şartsa `,@('eski','yeni')` yaz.
- **`.ps1` dosyası BOM'suzsa** Windows PowerShell 5.1 onu ANSI okur: Türkçe harfler bozulur ("GÃ¼nlÃ¼k" commit mesajı,
  `AraÅŸtÄ±rma` klasörü). Türkçe içeren `.ps1` dosyaları **UTF-8 BOM'lu** kaydedilir.
- **`Set-Content -Encoding utf8`** PowerShell 5.1'de BOM ekler; `.py`/`.md` dosyalarında kullanma.
  Gerekirse `[IO.File]::WriteAllText(yol, metin, (New-Object Text.UTF8Encoding $false))`.
- **Çift tırnak argümanı böler (2026-10-14, 2 kez):** PS 5.1 bir native programa (claude, git) verilen metindeki
  `"` karakterini kaçırmaz; metin orada kesilir ya da bölünür. Posta istemi "Bugünün…"te kesildi; commit mesajındaki
  `"Sesle: ... / ..."` git'e `/` diye ayrı argüman gitti. Uzun metin **stdin** (`$Metin | claude -p`, `$OutputEncoding`
  UTF-8) ya da **dosya** (`git commit -F dosya`) ile verilir; argüman olarak asla.
- **Rutin çalışırken korunan dosyaya dokunma (2026-10-14, 2 kez):** `sabah_rutini.ps1` başta korunan dosyaların
  (`betikler/`, `testler/`, `.claude/`...) kopyasını alır, sonda karşılaştırır ve değişeni sessizce geri yükler
  (test_ofis.py ve haber_cek.py düzenlemeleri kayboldu). Önce `Test-Path veri/rutin.kilit` bak; kilit varsa rutin
  bitene kadar bekle ya da yalnız korunmayan dosyalarla (`ofis/`, `notlar/`) çalış.
- Düzenleme sonrası hızlı doğrulama: değişmemesi gereken karakter sayısı (`-`, `\`) HEAD ile karşılaştırılır.
