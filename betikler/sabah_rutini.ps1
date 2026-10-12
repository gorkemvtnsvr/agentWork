# Sabah rutini (07:00): betikler (0 token) -> gerekirse ajanlar -> takvim -> brifing -> Telegram -> git
$ErrorActionPreference = "Continue"
$Kok = Split-Path -Parent $PSScriptRoot
Set-Location $Kok
$Tarih = Get-Date -Format "yyyy-MM-dd"
$Kayit = Join-Path $Kok "veri\kayitlar\$Tarih-sabah.log"
New-Item -ItemType Directory -Force (Split-Path $Kayit) | Out-Null
$env:PYTHONIOENCODING = "utf-8"

function Adim($Ad, [scriptblock]$Is) {
    "=== $(Get-Date -Format HH:mm:ss) $Ad ===" | Out-File $Kayit -Append -Encoding utf8
    & $Is *>&1 | Out-File $Kayit -Append -Encoding utf8
}

# 1) Veri toplama - 0 token
Adim "mail_cek" { python betikler\mail_cek.py }
Adim "haber_cek" { python betikler\haber_cek.py }
Adim "davet_ayikla" { python betikler\davet_ayikla.py }

# 2) Ajanlar - orkestrator hangi ajanin isi oldugunu ozet sayilara bakarak secer
#    (sosyal-izci her gun calistigi icin oturum her gun acilir; diger ajanlar yalnizca veri varsa)
# GUVENLIK - izin LISTESI: ajanlar yalnizca kendi cikti klasorlerine yazabilir.
#   Bash/PowerShell yok -> kod calistiramaz. betikler/, ayarlar/, .claude/, veri/posta/ vb. salt-okunur.
#   Kasitli olarak --permission-mode verilmez: listede olmayan her arac -p modunda otomatik reddedilir.
# BOLME ILKESI arac duzeyinde: posta oturumunda web YOK; arastirma oturumu mail verisini OKUYAMAZ.
#   Her bolme yalniz kendi alanina yazar: veri/ajan/posta/** <-> veri/ajan/web/**
#   Headless oturumlarin Obsidian erisimi YOK (.claude/headless.json deny); kasa notlari kasaya_aktar.py ile tasinir.
#   Not: CLI arac listesini bosluktan da boler; kurallarda bosluk OLMAMALI.
$OrtakYasak = "Bash,PowerShell,NotebookEdit,Read(./.env),Read(./.env.*),Read(./secrets/**)"
$PostaIzin = "Read,Glob,Grep,Agent,Task,Write(./veri/ajan/posta/**),Edit(./veri/ajan/posta/**)," +
             "Write(./notlar/ajanlar/posta-*.md),Edit(./notlar/ajanlar/posta-*.md)"
$PostaYasak = "$OrtakYasak,WebSearch,WebFetch"
$WebIzin = "Read,Glob,Grep,Agent,Task,WebSearch,WebFetch,Write(./veri/ajan/web/**),Edit(./veri/ajan/web/**)," +
           "Write(./notlar/ajanlar/arastirma-izci.md),Edit(./notlar/ajanlar/arastirma-izci.md)," +
           "Write(./notlar/ajanlar/sosyal-izci.md),Edit(./notlar/ajanlar/sosyal-izci.md)"
$WebYasak = "$OrtakYasak,Read(./veri/posta/**),Read(./veri/etkinlik/**),Read(./veri/ajan/posta/**)," +
            "Read(./notlar/ajanlar/posta-*.md),Read(./veri/rapor/**),Read(./veri/kayitlar/**)," +
            "Grep(./veri/**),Grep(./notlar/**)"
New-Item -ItemType Directory -Force "veri\ajan\posta\kasa\Mailler", "veri\ajan\web\kasa\Araştırma", "veri\ajan\web\kasa\Dersler" | Out-Null

function Istem($Dosya, $Degerler) {
    $Metin = Get-Content "istemler\$Dosya" -Raw -Encoding utf8
    foreach ($k in $Degerler.Keys) { $Metin = $Metin.Replace("{$k}", [string]$Degerler[$k]) }
    return $Metin
}

# Is var mi? Kod karar verir; is yoksa oturum hic acilmaz (0 token)
$Ozet = $null
if (Test-Path "veri\posta\$Tarih.json") { $Ozet = (Get-Content "veri\posta\$Tarih.json" -Raw -Encoding utf8 | ConvertFrom-Json).ozet }
$HaberSayi = 0
if (Test-Path "veri\haber\$Tarih.json") { $HaberSayi = @((Get-Content "veri\haber\$Tarih.json" -Raw -Encoding utf8 | ConvertFrom-Json).ogeler).Count }

if ($Ozet -and ($Ozet.belirsiz -or $Ozet.persona -or $Ozet.onemli)) {
    $OzetMetni = "persona=$([int]$Ozet.persona) onemli=$([int]$Ozet.onemli) belirsiz=$([int]$Ozet.belirsiz)"
    $P = Istem "posta.md" @{ TARIH = $Tarih; OZET = $OzetMetni }
    Adim "claude-posta" { claude -p $P --model sonnet --settings .claude/headless.json --allowedTools $PostaIzin --disallowedTools $PostaYasak }
}
$A = Istem "arastirma.md" @{ TARIH = $Tarih; HABER = $HaberSayi }
Adim "claude-arastirma" { claude -p $A --model sonnet --settings .claude/headless.json --allowedTools $WebIzin --disallowedTools $WebYasak }
if ((Get-Date).DayOfWeek -eq "Sunday") {
    $H = Istem "haftalik.md" @{ TARIH = $Tarih }
    Adim "claude-haftalik" { claude -p $H --model sonnet --settings .claude/headless.json --allowedTools $WebIzin --disallowedTools $WebYasak }
}

# 3) Takvim (dogrulama + yalniz ekleme) ve brifing - 0 token
#    posta-analist calismadiysa kodun ayikladigi aday etkinlikler kullanilir
$Etkinlik = "veri\ajan\posta\$Tarih-etkinlik.json"
if (-not (Test-Path $Etkinlik)) { $Etkinlik = "veri\etkinlik\$Tarih-aday.json" }
Adim "takvim_ekle" { python betikler\takvim_ekle.py $Etkinlik }
Adim "kasaya_aktar" { python betikler\kasaya_aktar.py }
Adim "brifing" { python betikler\brifing_olustur.py }
Adim "telegram" { python betikler\telegram_bot.py gonder --dosya "veri\rapor\$Tarih-telegram.md" }

# 4) Gunluk notlari commitle (veri/ ve sirlar .gitignore'da)
Adim "git" {
    git add notlar dersler
    # Son emniyet: sahnede sir benzeri bir yol varsa commit/push YAPILMAZ
    $Sahne = git diff --cached --name-only
    if ($Sahne | Where-Object { $_ -match '(^|/)\.env|secrets/|token_.*\.json|^veri/' }) {
        "GIT DURDURULDU: sahnede sir benzeri dosya var" | Out-File $Kayit -Append -Encoding utf8
        git reset -q
        return
    }
    git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        git commit -m "Günlük notlar: $Tarih"
        git push
    }
}
