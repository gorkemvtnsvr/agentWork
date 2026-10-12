---
name: guvenli-duzenleme
description: Ters eğik çizgi (\), Windows yolu veya regex içeren bir dosya düzenlemesi yapmadan ÖNCE kullan. Bash heredoc, sed ve python -c bu projede kaçış karakterlerini bozuyor (\b → backspace, .claude\x → .claudex). Doğru aracı ve doğrulamayı söyler.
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
