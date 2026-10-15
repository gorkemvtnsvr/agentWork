# Sabah rutini (07:00): betikler (0 token) -> orkestra (orkestrator + ajanlari) -> takvim -> brifing -> Telegram -> git
# Ajanlar buyuk dosyalari bastan okumaz: kod her ajana yalniz ihtiyac duydugu kucuk girdiyi hazirlar.
# Ajanlar not dosyalarini okumaz/yazmaz: orkestratorun "<ajan>: <ozet>" satirlarini KOD not dosyalarina ekler.
# -Yalniz posta|arastirma|sosyal: Ajan Ofisi'nden tek ajan turu (Gorkem 2026-10-14). Yalniz o ajanin verisi
# cekilir, yalniz o ajan calisir, Telegram'a yalniz onun bolumu gider; 08:15 beklenmez.
# -Zorla: Ajan Ofisi'nden elle tam tur (gunde-bir-kez ve 08:00 oncesi korumasi uygulanmaz).
# -Kontrol: 10:00 zamanli denetim; tam tur bugun bitmediyse ve calismiyorsa Telegram'dan uyarir (0 token).
param([ValidateSet("", "posta", "arastirma", "sosyal")][string]$Yalniz = "", [switch]$Zorla, [switch]$Kontrol)
$Tam = $Yalniz -eq ""
$ErrorActionPreference = "Continue"
$Kok = Split-Path -Parent $PSScriptRoot
Set-Location $Kok
$Tarih = Get-Date -Format "yyyy-MM-dd"
$Kayit = Join-Path $Kok "veri\kayitlar\$Tarih-sabah.log"
New-Item -ItemType Directory -Force (Split-Path $Kayit) | Out-Null
$env:PYTHONIOENCODING = "utf-8"

# Tek tur kilidi: 08:00 zamanli tur ile Ajan Ofisi'ndeki "Rutini simdi calistir" ayni anda calismasin.
# 60 dk'dan eski kilit ya da sureci olmus kilit (yeniden baslatma, 0xC000013A) olu sayilir; yarida kalan tur tamamlanabilsin.
$Kilit = Join-Path $Kok "veri\rutin.kilit"
function KilitCanli {
    if (-not (Test-Path $Kilit)) { return $false }
    if (((Get-Date) - (Get-Item $Kilit).LastWriteTime).TotalMinutes -ge 60) { return $false }
    $KilitPid = ((Get-Content $Kilit -Raw) -split '\s+')[1]
    if ($KilitPid -match '^\d+$') { return [bool](Get-Process -Id ([int]$KilitPid) -ErrorAction SilentlyContinue) }
    return $true
}

# Gunde bir kez (Gorkem 2026-10-15): tam tur Telegram'i basariyla gonderince bugunun tarihi yazilir.
# Oturum acilis tetikleyicisi rutini gun icinde tekrar cagirir: bitmisse cikar, bitmemisse (kacti/yarida kaldi) tamamlar.
$SonDosya = Join-Path $Kok "veri\rutin_son.txt"
$BugunBitti = (Test-Path $SonDosya) -and ("$(Get-Content $SonDosya -Raw)".Trim() -eq $Tarih)
if ($Kontrol) {
    if (-not $BugunBitti -and -not (KilitCanli)) {
        "=== $(Get-Date -Format HH:mm:ss) kontrol: rutin bugun calismadi, uyari gonderildi ===" | Out-File $Kayit -Append -Encoding utf8
        python betikler\telegram_bot.py gonder "Sabah rutini bugün çalışmadı (10:00 kontrolü). Bilgisayar açıksa Ajan Ofisi'nden çalıştırabilirsin." *>&1 | Out-File $Kayit -Append -Encoding utf8
    }
    exit 0
}
if ($Tam -and -not $Zorla) {
    if ($BugunBitti) { exit 0 }
    # Gece/sabah erken oturum acilisinda brifing erken gitmesin; 08:00 tetikleyicisi calistirir
    if ((Get-Date).Hour -lt 8) {
        "=== $(Get-Date -Format HH:mm:ss) atlandi: 08:00 oncesi ===" | Out-File $Kayit -Append -Encoding utf8
        exit 0
    }
}

if (KilitCanli) {
    "=== $(Get-Date -Format HH:mm:ss) atlandi: baska bir tur calisiyor ===" | Out-File $Kayit -Append -Encoding utf8
    exit 0
}
New-Item -ItemType Directory -Force (Split-Path $Kilit) | Out-Null
Set-Content -Path $Kilit -Value "$(Get-Date -Format o) $PID" -Encoding ascii

function Adim($Ad, [scriptblock]$Is) {
    "=== $(Get-Date -Format HH:mm:ss) $Ad ===" | Out-File $Kayit -Append -Encoding utf8
    & $Is *>&1 | Out-File $Kayit -Append -Encoding utf8
}

# GUVENLIK - izin LISTESI (CLI listeyi bosluktan da boler; kurallarda bosluk OLMAMALI)
#   Bash/PowerShell yok -> ajan kod calistiramaz. Headless oturumlar Obsidian'a kapali (.claude/headless.json).
#   BOLME: posta ajanlarinda web YOK; web ajanlari mail verisini OKUYAMAZ. Her bolme yalniz kendi alanina yazar.
#   Yol kurallari: CLI Write(...)/Grep(...)/Glob(...) yol kuralini YOK SAYAR (kayit 2026-10-12).
#   Yazma yalniz Edit(yol) ile, okuma yalniz Read(yol) ile sinirlanir; ikisi de tum ilgili araclari kapsar.
#   Duz "Write" izni ASLA verilmez: yol sinirsiz yazma demektir (SEF.md/CLAUDE.md zehirlenir).
#   Talimat dosyalarina (SEF.md, CLAUDE.md, .claude, betikler, ayarlar, istemler) yazma ayrica headless.json'da yasak.
#   Bu dizgiler ayarlar/bolmeler.json ile AYNI tutulur (telegram_dinleyici.py JSON'u okur; test esitligi denetler).
#   mcp__higgsfield: gorsel uretimi kredi harcar; yalniz etkilesimli oturumda kullanilir. --strict-mcp-config MCP'yi hic yuklemez.
$OrtakYasak = "Bash,PowerShell,NotebookEdit,mcp__higgsfield,Read(./.env),Read(./.env.*),Read(./secrets/**),Read(./veri/telegram/**)"
$PostaIzin = "Read,Agent,Task,Edit(./veri/ajan/posta/**)"
$PostaYasak = "$OrtakYasak,WebSearch,WebFetch,Agent(arastirma-izci),Agent(sosyal-izci),Task(arastirma-izci),Task(sosyal-izci)"
$WebIzin = "Read,Glob,Agent,Task,WebSearch,WebFetch,Edit(./veri/ajan/web/**)"
$WebYasak = "$OrtakYasak,Read(./veri/posta/**),Read(./veri/etkinlik/**),Read(./veri/ajan/posta/**)," +
            "Read(./notlar/ajanlar/posta-*.md),Read(./veri/rapor/**),Read(./veri/kayitlar/**)," +
            "Read(./veri/butunluk/**),Read(./veri/butunluk_telegram/**),Read(./veri/karantina/**)," +
            "Read(./ayarlar/gorevler/**)"
New-Item -ItemType Directory -Force "veri\ajan\posta\kasa\Mailler", "veri\ajan\web\kasa\Araştırma", "veri\ajan\web\kasa\Dersler" | Out-Null

# Orkestra oturumu: orkestrator (Sonnet) ajanlari Agent araciyla yonetir.
# Son mesajindaki "<ajan>: <ozet>" satirlarini KOD ilgili not dosyalarina ekler (ajanlar notlari okumaz).
function Orkestra($Ad, $IstemDosya, $Degerler, $Izin, $Yasak, [string[]]$Ajanlar, [switch]$SadeceSayi) {
    $Metin = Get-Content "istemler\$IstemDosya" -Raw -Encoding utf8
    foreach ($k in $Degerler.Keys) { $Metin = $Metin.Replace("{$k}", [string]$Degerler[$k]) }
    # Istem STDIN'den gider: PS 5.1 argumandaki cift tirnakta metni keser (2026-10-14, posta istemi yarim gitti).
    # STDIN kodlamasi UTF-8 olmali, yoksa PS 5.1 ASCII gonderir ve Turkce harfler "?" olur.
    $OutputEncoding = New-Object Text.UTF8Encoding $false
    $Cikti = $Metin | claude -p --model sonnet --settings .claude/headless.json --strict-mcp-config `
        --allowedTools $Izin --disallowedTools $Yasak 2>&1 | Out-String
    # BOLME: her orkestra YALNIZ kendi ajanlarinin not dosyasina yazabilir.
    # Posta bolmesinde (-SadeceSayi) serbest metin ASLA nota/GitHub'a gecmez; yalniz sayilar yazilir.
    $Desen = '^\s*(' + (($Ajanlar | ForEach-Object { [regex]::Escape($_) }) -join '|') + ')\s*:\s*(.+)$'
    foreach ($Satir in ($Cikti -split "`n")) {
        if ($Satir -match $Desen) {
            $AjanAdi = $Matches[1]
            $Not = if ($SadeceSayi) { "sayilar: " + ((([regex]::Matches($Matches[2], '\d+') | Select-Object -First 6) | ForEach-Object { $_.Value }) -join ',') }
                   else { ($Matches[2].Trim() -replace '[^\p{L}\p{N} .,:;/()%+\-]', '') }
            "$Tarih | $($Not.Substring(0, [Math]::Min(200, $Not.Length)))" | Out-File "notlar\ajanlar\$AjanAdi.md" -Append -Encoding utf8
        }
    }
    "$Tarih | $Ad orkestrasi calisti" | Out-File "notlar\ajanlar\sef.md" -Append -Encoding utf8
    return $Cikti
}

$Posta = $Tam -or $Yalniz -eq "posta"
$Arastirma = $Tam -or $Yalniz -eq "arastirma"
$Sosyal = $Tam -or $Yalniz -eq "sosyal"
if (-not $Tam) { "=== $(Get-Date -Format HH:mm:ss) yalniz: $Yalniz ===" | Out-File $Kayit -Append -Encoding utf8 }

# 0) Gece gelen Telegram cevaplari (ek gorevler, "ekle N" takvim onaylari) - 0 token
if ($Tam) { Adim "telegram_topla" { python betikler\telegram_bot.py topla } }

# 1) Veri toplama ve ajan girdilerini hazirlama - 0 token
if ($Posta) { Adim "mail_cek" { python betikler\mail_cek.py } }
if ($Arastirma) { Adim "haber_cek" { python betikler\haber_cek.py } }
if ($Sosyal) { Adim "sosyal_cek" { python betikler\sosyal_cek.py } }
if ($Posta) { Adim "davet_ayikla" { python betikler\davet_ayikla.py } }
# Girdi hazirlama: hata olursa kayda yazilir ve posta orkestrasi atlanir (sessizce 0'a dusmez)
$Belirsiz = 0; $Kesin = 0
if ($Posta) { try {
    # stderr (uyarilar) dogrudan kayda; sayi okumasini bozmasin
    $E = python betikler\posta_hazirla.py eleme 2>> $Kayit; "posta_hazirla eleme: $E" | Out-File $Kayit -Append -Encoding utf8
    $A = python betikler\posta_hazirla.py analiz 2>> $Kayit; "posta_hazirla analiz: $A" | Out-File $Kayit -Append -Encoding utf8
    $Belirsiz = [int]"$E".Trim()
    $Kesin = [int](("$A".Trim() -split '\s+')[0])  # "kesin bekleyen": persona+onemli sayisi
} catch { "HATA posta_hazirla: $_" | Out-File $Kayit -Append -Encoding utf8 } }

# Butunluk kilidi: otomatik oturumlardan once talimat dosyalarinin kopyasi alinir (0 token)
Adim "butunluk_kaydet" { python betikler\butunluk.py kaydet }

# 2) Posta orkestrasi (web YOK) - yalniz is varsa
if ($Belirsiz -gt 0 -or $Kesin -gt 0) {
    Adim "posta-orkestrasi" { Orkestra "posta" "posta.md" @{ TARIH = $Tarih; BELIRSIZ = $Belirsiz; KESIN = $Kesin } `
        $PostaIzin $PostaYasak @("posta-eleyici", "posta-analist") -SadeceSayi }
}

# 3) Web orkestrasi (mail verisine KAPALI) - yeni haber varsa; Pazar her durumda (haftalik gorevler)
#    sosyal-izci: veri/sosyal/<tarih>.json'da (Apify, sosyal_cek.py) yeni gonderi varsa calisir.
$HaberSayi = 0; $SosyalSayi = 0
if ($Arastirma -and (Test-Path "veri\haber\$Tarih.json")) { $HaberSayi = @((Get-Content "veri\haber\$Tarih.json" -Raw -Encoding utf8 | ConvertFrom-Json).ogeler).Count }
if ($Sosyal -and (Test-Path "veri\sosyal\$Tarih.json")) {
    # Gün dosyası gün içi turlarla birikir: yalnız bu turda gelen yeni gönderi sayılır (eski dosyada alan yoksa hepsi)
    $SosyalVeri = Get-Content "veri\sosyal\$Tarih.json" -Raw -Encoding utf8 | ConvertFrom-Json
    $SosyalSayi = if ($null -ne $SosyalVeri.yeni) { [int]$SosyalVeri.yeni } else { @($SosyalVeri.ogeler).Count }
}
$Pazar = $Tam -and (Get-Date).DayOfWeek -eq "Sunday"   # haftalik gorevler yalniz tam turda
$Istem = if ($Pazar) { "haftalik.md" } else { "arastirma.md" }
if ($Pazar -or $HaberSayi -gt 0 -or $SosyalSayi -gt 0) {
    Adim "web-orkestrasi" { Orkestra "web" $Istem @{ TARIH = $Tarih; HABER = $HaberSayi; SOSYAL = $SosyalSayi } `
        $WebIzin $WebYasak @("arastirma-izci", "sosyal-izci", "kalite-kontrolcu") }
}

# Butunluk denetimi: talimat dosyalari degistiyse geri yuklenir, yeni dosya karantinaya alinir, Gorkem'e alarm gider
Adim "butunluk_denetle" { python betikler\butunluk.py denetle --alarm }

# 4) Takvim (dogrulama + yalniz ekleme), kasa, brifing - 0 token
$Etkinlik = "veri\ajan\posta\$Tarih-etkinlik.json"
if (-not (Test-Path $Etkinlik)) { $Etkinlik = "veri\etkinlik\$Tarih-aday.json" }
if ($Posta) { Adim "takvim_ekle" { python betikler\takvim_ekle.py $Etkinlik } }
# Web ozetleri robotik atolyesine (demirAtolye/girdiler); kasaya_aktar kasayi arsive tasimadan once
if ($Arastirma -or $Sosyal) { Adim "atolyeye_aktar" { python betikler\atolyeye_aktar.py } }
Adim "kasaya_aktar" { python betikler\kasaya_aktar.py }
if ($Tam) {
    Adim "brifing" { python betikler\brifing_olustur.py }
    # Brifing Görkem'e 08:15'te gider: rutin 08:00'de başlar, erken biterse burada bekler.
    # Bilgisayar geç açıldıysa (08:15 geçtiyse) beklemeden hemen gönderir.
    $Bekle = ((Get-Date -Hour 8 -Minute 15 -Second 0) - (Get-Date)).TotalSeconds
    if ($Bekle -gt 0 -and $Bekle -lt 3600) { Start-Sleep -Seconds ([int]$Bekle) }
    Adim "telegram" { python betikler\telegram_bot.py gonder --dosya "veri\rapor\$Tarih-telegram.md" }
    # Brifing gittiyse gun tamam: oturum tetikleyicisi tekrar calistirip ikinci brifing gondermesin
    if ($LASTEXITCODE -eq 0) { Set-Content -Path $SonDosya -Value $Tarih -Encoding ascii }
} else {
    # Tek ajan turu: tam brifing de tazelenir ama Telegram'a yalniz o ajanin bolumu gider
    Adim "brifing ($Yalniz)" { python betikler\brifing_olustur.py --bolum $Yalniz }
    Adim "telegram ($Yalniz)" { python betikler\telegram_bot.py gonder --dosya "veri\rapor\$Tarih-$Yalniz.md" }
}

# 5) Gunluk notlari commitle (veri/ ve sirlar .gitignore'da)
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

Remove-Item $Kilit -ErrorAction SilentlyContinue
