# Telegram dinleyicisi: Windows oturumu acilinca baslar (Gorev Zamanlayici: "Telegram dinleyici").
# Python cokerse 30 sn sonra yeniden baslatilir. Tek kopya kilidi telegram_dinleyici.py icindedir.
$Kok = Split-Path -Parent $PSScriptRoot
Set-Location $Kok
$env:PYTHONIOENCODING = "utf-8"
New-Item -ItemType Directory -Force (Join-Path $Kok "veri\kayitlar") | Out-Null
while ($true) {
    $Kayit = Join-Path $Kok "veri\kayitlar\$(Get-Date -Format yyyy-MM-dd)-dinleyici.log"
    "=== $(Get-Date -Format HH:mm:ss) dinleyici basliyor ===" | Out-File $Kayit -Append -Encoding utf8
    python betikler\telegram_dinleyici.py *>&1 | Out-File $Kayit -Append -Encoding utf8
    if ((Get-Content $Kayit -Tail 3 -Encoding utf8) -match "zaten") { break }  # baska kopya calisiyor
    Start-Sleep -Seconds 30
}
