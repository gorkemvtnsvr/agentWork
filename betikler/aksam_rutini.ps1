# Akşam rutini (0 token): 21:00 -Mod sor. (topla modu sabah_rutini.ps1 başında çalışır; elle de çağrılabilir)
param([ValidateSet("sor", "topla")][string]$Mod = "sor")
$Kok = Split-Path -Parent $PSScriptRoot
Set-Location $Kok
$env:PYTHONIOENCODING = "utf-8"
$Kayit = Join-Path $Kok "veri\kayitlar\$(Get-Date -Format yyyy-MM-dd)-aksam.log"
New-Item -ItemType Directory -Force (Split-Path $Kayit) | Out-Null
python betikler\telegram_bot.py $Mod *>&1 | Out-File $Kayit -Append -Encoding utf8
