# Kalite raporu: Orkestra istemi STDIN'e alındı (2026-10-14)

KARAR: ONAY

Kritik (commit'i engeller): yok.
Önemli (yakında düzelt): yok.
Öneri:
- betikler/sabah_rutini.ps1:41-42: Yeni yorumlar ASCII Türkçe (ı/ş/ğ yok). Dosyanın geri kalanıyla uyumlu, sorun değil.
- testler/test_sabah_rutini.py:147: İstemin STDIN'den verildiğini (`$Metin | claude -p`) ve `$OutputEncoding` ayarını
  doğrulayan bir assert eklenebilir. Böylece argümanla verme hatası yeniden ortaya çıkarsa test bunu yakalar.

Uygun bulunanlar:
- İzin listeleri: `--allowedTools $Izin --disallowedTools $Yasak`, `--settings .claude/headless.json` ve `--strict-mcp-config` değişmedi (sabah_rutini.ps1:44-45).
- Bölme ilkesi: Orkestra çağrıları ve izin/yasak çiftleri dokunulmamış. Model ve izin modu da aynı kaldı.
- Kodlama: BOM (EF BB BF) mevcut. `$OutputEncoding` yalnızca fonksiyon kapsamında, BOM'suz UTF-8 olarak ayarlanıyor.
- Test: test_claude_cagrilari_dogru_liste_cifti kırılmıyor. `claude -p` dosyada yine tek kez geçiyor ve yeni yorumlarda yok.
  `--settings .claude/headless.json` ifadesi eşleşen satırda. `--allowedTools $Izin --disallowedTools $Yasak` metni olduğu gibi duruyor.
- Sırlar ve anayasa: yeni bir yetki, alıcı ya da sır erişimi eklenmedi.
