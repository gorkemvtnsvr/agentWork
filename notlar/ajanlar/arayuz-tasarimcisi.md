# arayuz-tasarimcisi çalışma notları
<!-- Biçim: YYYY-AA-GG | ne yapıldı | ders/not -->

## 2026-10-13 | Ajan Ofisi canlılık turu (şef yazdı, tasarımcı eleştirip düzeltti)

### Görkem'in istedikleri
- "Uygulamayla daha çok uğraşalım, fontlar ve animasyonlar gelişsin, sistem daha canlı olsun."
- "Ajanlar çalışırken onları uygulamada canlı göreyim." (asıl ölçüt: açılınca kim çalışıyor, hemen görünmeli)
- "Arka planı daha yaratıcı yap."
- Bu ajan her çalışmadan ders ve not çıkarsın.

### Şefin yaptıkları (commit edilmedi)
- `ofis.js`, `stil.css`, `index.html` baştan: Bangers + Pixelify Sans (yerel, OFL), çizgi roman kimliği, Şef'ten çalışan
  ajana ağ ipi ve üzerinde akan veri, THWIP!/TAMAM!/HATA! patlamaları, ajan üstünde geçen süre, işe özgü kıvılcımlar,
  masa ışığı, boşta gezinme, toz zerreleri, sarsıntı/flaş, fareyle ajan kartı, "Şu an" kutusu, 4×2 ekip, sahne seçimi.
- Higgsfield Z Image ile 3 arka plan denendi: `arka_plan_gokdelen.png` (ana sahne, 8 masa), `arka_plan_atolye.png`
  (hologram, roket, robot kol). Masa konumları gözle eşlendi.

### Ne iyi gitti
- Mantıksal durum ile animasyonun ayrılması: olay gelince durum hemen değişir, animasyon yalnızca süs. Açılışta
  "Test Mühendisi çalışıyor 03:06" doğru görünüyor (şef gerçek pywebview penceresinde geçici olay klasörüyle doğruladı).
- Panel güncellemesi `setInterval`'e taşındı: pencere arka plandayken ve başsız tarayıcıda da "Şu an" doğru.
- İsim etiketlerinin ayrı geçişte çizilmesi önde duran ajanın arkadakinin adını örtmesini çözdü.
- Gökdelen sahnesinde 8 ajanın hepsi bir sandalyede/masada; konumlar doğru (ızgaralı kaplamayla kontrol edildi).
- Çizgi roman kimliği tutarlı: başlık Bangers, gövde Pixelify, sarı = çalışıyor her yerde aynı anlamda.

### Ne hata oldu (ve kök neden)
- Açılışta çalışan ajan görünmüyordu: pywebview `window.pywebview.api` nesnesini önce boş kurar, işlevleri sonra ekler.
  `api.olaylar` tanımsızken çağrı hata verdi; sonra tüm günün olayları animasyonlu yığın olarak işlendi, gecikmeli
  geri çağrılar durumu bozdu. Ders: köprüde `typeof api.x === "function"` olana kadar bekle; ilk yüklemede animasyon yok.
- Kanca, türü bilinmeyen alt ajan bitişlerini "sef bitti" diye yazıyor. Arayüz `gurultu()` ile süzüyor. Kalıcı çözüm
  kancada (betikler/, şefin alanı): alt ajan türünü doğru yazsın.
- Panel rAF döngüsüne bağlıydı → arka planda donuyordu. Ders: veri gösteren DOM asla rAF'a bağlanmaz.
- Higgsfield: ilk istek sunucu hatasıyla düştü (kredi iade edildi); ücretsiz planda paralel istek 429 verdi, sırayla
  gönderilince geçti. Ders: Higgsfield isteklerini sırayla gönder.

### Bu turda tasarımcının bulduğu ve düzelttiği kusurlar
1. Geçen süre rozeti iş ikonunun (ampul) altında kalıyordu: tam "işe başladı" anında süre okunmuyordu ("00:" görünüyordu).
   Rozet başın sağına, çark onun ucuna alındı (`ofis.js` `ajanCiz`). Ders: aynı anda çizilebilecek rozetlere sabit,
   çakışmayan yuvalar ver (sol: geçici ikon, orta: taşınan, sağ: süre + çark, üst: balon).
2. Atölye sahnesinde Şef masanın üstünde duruyordu ve etiketi Posta Eleyici'nin kafasına biniyordu: `[560,560]` →
   `[628,518]` (hologram masasının önü). Ders: konum eşlemeyi gözle değil, arka plana ızgara + nokta kaplayarak yap
   (PIL ile 100 px ızgara, scratchpad'de). Atölyede yalnızca 5 sandalye var; 3 ajan ayakta duruyor (kabul edilebilir).
3. 860 px yükseklikte "Bugün" kutusu ezilip tek yarım satıra iniyordu (panel `overflow: hidden`). Panel artık kayıyor,
   günlük en az 180 px; "Süreyi değiştir" düğmesi tek satır; ekipte "rapor getiriyor" yerine "teslimde" (kutucuklar kısaldı).
4. "Şu an" `aria-live` bölgesindeki saniyelik sayaç ekran okuyucuyu her saniye konuşturacaktı: sayaç `aria-hidden`.
   Tuvale `role="img"` eklendi.
5. Izgara sütunları `minmax(0, 1fr)` yapıldı (uzun içerik sütunu genişletmesin diye sağlamlaştırma).

### Doğrulama dersleri (başsız Edge)
- Başsız Edge Windows'ta pencereyi en az ~496 px genişlikte kurar: `--window-size=420,...` görüntüsü 496 px düzenin
  sol 420 px'ini keser ve sahte "mobil taşma" gösterir. Dar ekranı sınamak için `ofis/arayuz/` altında geçici bir sayfada
  `<iframe style="width:390px">` ile aç, görüntüyü al, geçici sayfayı hemen sil. 390 px'de taşma yok (doğrulandı).
- Başsız modda rAF düzensiz: yürüme yarıda, balonlar küçük (giriş ölçeği 0.6'da kalıyor), ağ ipi hiç uzamamış görünebilir.
  Bunlar başsız görüntüyle doğrulanamaz; gerçek pencerede (`python ofis/ofis.py`) bakılmalı.
- Yazı tipi denemesi `file://` ile yapılınca yazı yüklenmez (CORS): font dosyasını aynı klasöre kopyala.
- Pixelify Sans'ta 5 ile S, 2 ile Z, 8 ile B birebir aynı glif (büyük boyutta kontrol edildi). Rakam bağlamında okunuyor
  ama sayaçlar "00:0S" gibi görünüyor.

### Bekleyen öneriler (uygulanmadı, Görkem/şef onayı gerekir)
- Sayaç ve saat için ayrık rakamlı ikinci bir OFL piksel yazı (ör. Silkscreen ya da Press Start 2P) yalnızca rakamlar
  için `unicode-range: U+0030-0039, U+003A` ile; ya da sayaçlarda Bangers. Pixelify gövdede kalır.
- Dar ekranda (<600 px) sahne etiketleri okunmuyor (~6 px). Öneri: dar ekranda tuval etiketlerini gizle, yalnızca çalışan
  ajanın etiketini ve süresini büyük çiz; "Şu an" kutusu zaten asıl bilgi kaynağı.
- Balonlar başka ajanın isim etiketini geçici olarak örtüyor (gökdelende Posta Analist balonu → Tasarruf Denetçisi etiketi).
  Öneri: balon kutusu bir etiketle kesişirse balonu yukarı it (basit dikdörtgen çakışma kontrolü).
- Ekip kutucukları `li tabIndex=0` ile düğme gibi davranıyor ama rolü yok; `role="button"` + `aria-pressed` ya da
  içine gerçek `<button>` konmalı.
- Atölyede 3 ajan ayakta: Higgsfield'den 8 sandalyeli atölye varyantı istenebilir.
- Ağ ipinin ve teslim yürüyüşünün gerçek pencerede kısa bir video/gif kaydıyla doğrulanması (başsızda görünmüyor).

### Denenen ve vazgeçilen fikirler
- Klasik ofis (`arka_plan.png`) ana sahne olmaktan çıktı; seçenek olarak duruyor. Gündüz sahnesi akşam kararıyor.
- Panelin rAF içinde güncellenmesi (vazgeçildi, yukarıdaki hata).

### Higgsfield'den istenecek görseller (şef iletir; kredi harcar, önce maliyet + Görkem onayı)
1. **Arayüz Tasarımcısı avatarı** (şu an sahnede yok, yalnızca panelde "misafir"): mevcut sprite'larla aynı stil,
   istem önerisi: "piksel-art, chibi Spider-Man tarzı kahraman, saydam arka plan, elinde çizim kalemi ve renk paleti,
   başında bere, izometrik 3/4 görünüm, mevcut ajan sprite'larıyla aynı stil; boşta + 4 kareli çalışma animasyonu".
2. **Arayüz Tasarımcısı masası**: gökdelen ve atölye arka planına uyan, çizim tableti + iki monitör + renk örnekleri
   olan bir masa; ya ayrı saydam PNG ya da 9 masalı gökdelen varyantı.
3. **Atölye için 8 sandalyeli varyant** (yukarıdaki öneri).
4. İsteğe bağlı: Kâşif / Genel ajan / Planlayıcı misafirleri için tek ortak "misafir" sprite'ı (kapıdan girip çıkan).

## 2026-10-14 | Şef'le konuş çekmecesi + temizlikçi süpürme turu
- Yapılan: kenar çubuğunda kırmızı "Şef'le konuş" düğmesi; sahnenin sağından kayan çekmece (kapı: şifre, kalan hak,
  kilit, yanlışta sarsıntı; Görkem/Şef balonları, akan cevap + imleç, araç etiketleri, alt ajan "THWIP!" etiketi,
  Durdur, iki basışlı "Yeni sohbet", Enter/Shift+Enter, Esc). Mikrofon bas-konuş: `--seviye` ile büyüyen halka + dalga,
  süre, "yazıya dökülüyor", metin kutuya gelir (sarımsı zemin = sesten; değişmeden gönderilirse `sesli=true`).
  Sahne: `panel_acildi` (GİZLİ HAT!), `dinliyor` (ses yayları), `panel_dusunuyor` (kalıcı "Düşünüyorum…" + çark),
  `panel_cevapladi` (CEVAP!). Temizlikçi: masaları x sırasıyla dolaşır, her masada 1.7 sn süpürür (toz), bitince
  TERTEMİZ! ve eve döner; ip çizilmez (onu Şef değil kanca çalıştırır). `?demo=1` sahte köprüyle her hali örnekler
  (`&kapi=1` kapı ekranı, demo şifresi `ag`).
- Ders: ilk deneme tek büyük yazımda 10 dk ilerlemesiz düştü; küçük Edit adımlarıyla (HTML → CSS blokları → JS işlevleri)
  iş tek oturumda bitti. Büyük arayüz işinde planı kafada tut, dosyaya parça parça yaz.
- Ders: `file://` ile `sprite/liste.json` fetch edilemez (sprite'sız sahne); başsız Edge doğrulaması yerel http
  sunucusuyla yapılmalı (`python -m http.server` + `--virtual-time-budget=9000` ile demonun ortası yakalanır).
- Doğrulanmayan: temizlikçinin turu (masası çekmecenin altında kaldı, tek görüntü hakkı), gerçek köprüyle kapı/akış/ses
  (gerçek pencerede `python ofis/ofis.py` ile bakılmalı). Akış ofseti açılışta `sef_akis(0)` ile alınır; süren iş varsa
  son `basladi`dan sonrası akan balona yeniden oynatılır.
- Vazgeçilen: mikrofon için çizilmiş ikon (görsel üretmeme kuralı); yerine Bangers "SES" yazısı + halka.
- Öneri (Higgsfield, isteğe bağlı): piksel-art mikrofon ikonu (saydam, 64 px, mevcut ikon setiyle aynı stil).

2026-10-14 | Şef paneli: sesle direkt gönderme + Şef'in sesli cevabı | İki anahtar (localStorage, try/catch): "Sesle: Direkt gönder/Enter ile", "Sesli cevap: Açık/Kapalı".
- Direkt modda Whisper metni kutuya uğramadan `sefeGonder` ile gider; Şef meşgulse kutuya düşer. Görkem balonu köprü
  cevabını beklemeden eklenir, reddedilirse geri alınır ve metin kutuya döner (`gonderiliyor` bayrağı çift gönderimi keser).
- Sesli cevap: `bitti` gelince `sef_seslendir` (beklenmez, akış sürer); `konusma.kimlik` sayacı yalnız en son cevabı
  çaldırır. Yedek speechSynthesis (tr, Tolga) 4 sn içinde başlamazsa kendiliğinden kesilir. Esc/kayıt/yeni mesaj keser;
  Sustur hem çekmecede hem kenar çubuğunda. Sahnede Şef'in ağzından sola sarı ses dalgaları, panelde halka nabzı.
- `panel_cevapladi` olayı artık "konuşuyor" halini silmiyor (ses 2-4 sn sonra başlayabiliyor, olay arada gelebilir).
- Doğrulanan yalnız `node --check`; ses ve görünüm gerçek pencerede denenmedi (Görkem: gereksiz test yok).

2026-10-14 | Şef paneline sohbet geçmişi + sahnede toplantı köşesi | 
- Geçmiş: çekmecenin içinde soldan kayan arşiv kâğıdı (`#gecmis`, dış kap kırpar, iç kâğıt kayar; yoksa kayarken
  sahnenin üstüne taşıyordu). Satır: başlık, göreli tarih, mesaj sayısı; açık sohbet sarı + kırmızı kenar. Silme aynı
  satırda onay şeridi (odak "Vazgeç"te), başarılı silmede `ezil` animasyonu; HAREKET_AZ'da animationend gelmez, anında
  kaldırılır. "Yeni sohbet"in iki basışlı onayı kaldırıldı (artık silmiyor). Şef çalışırken satırlar pasif, title'da gerekçe.
- Toplantı: Şef'in masasına göre 4 yuva (sol, sağ, sol-ön, sağ-ön); masası soldaki ajan sol yuvaları önce alır (yollar
  çaprazlanmaz). Yuva mantıksal olarak anında ayrılır. Tetik: mesajdaki kelime-başı kalıp (`(?<![\p{L}\p{N}])`) ve
  akıştaki Agent/Task. Dağılma bekçide: Şef susunca (konusma.hal yok) 3 sn sonra sırayla "Görüşürüz"; çalışan kalır.
- Kararlar: işi süren ajan kelimeyle masasından kalkmaz ("Masamdan dinliyorum"); öğretmen toplantıdayken iş alırsa
  sınıfa gider (eğitim sahnesi masaya bağlı), temizlikçi tura çıkar. "eğitim" kelimesi öğretmeni çağırmaz (Persona eğitimi).
- Doğrulanan yalnız `node --check`; görünüm ve yuva çakışması başsız Edge'de bakılmadı. Bakılacak: sol-ön yuva (710,562)
  tasarruf denetçisinin masasına (628,632) yakın. Demo: `?demo=1&gecmis=1` geçmiş listesini açar.

2026-10-14 | Ekip toplantısı sunumu (çekmecede "Toplantı") | 
- Sunum geçmişle aynı örtü kalıbını kullanır (`.gecmis.ortu`); iki örtü aynı anda açılmaz, arka plan inert döngüsü
  `.ortu` sınıfını atlar. Sıra: Şef özeti → ajan kartları (balon yorum, CSS yatay çubuk, kısa sayı "311 bin") → kararlar.
- Sesli anlatım `konusma.kimlik` mekanizmasıyla: parçalar sırayla `sef_seslendir`, sonraki parça çalarken üretilir;
  Audio `pause` olayı susturmayı yakalar (yoksa Promise asılı kalırdı). Kararları da Şef okur (muhatap Şef).
- Sahne: toplanti_basladi/toplantida/toplanti_bitti mevcut toplantı yuvalarını kullanır; 5. katılımcı masasından
  dinler. Dağılma: sunum kapanınca ya da bitişten 60 sn sonra (sunum açık kalırsa en geç 5 dk).
- `veri/toplanti/*.json` okunmadı: içinde mail/web özeti olabilir (kural 0); yapı şefin mesajından alındı.
- Doğrulanan yalnız `node --check`. Demo: `?demo=1&toplanti=1`.

2026-10-15 | Çok atölyeli Ajan Ofisi: Demir Atölye (robotik, Iron Man) + animasyonlu geçiş + karar tahtası |
- Yapı: `ATOLYELER` profilleri (sahne, kadro, bitiş sesleri, görev sesi/sözü, ip rengi/kavisi, ışık, tema, açık bölümler,
  giris/cikis sinematiği). Kadro `AJANLAR` (Örümcek) ve `DEMIR_AJANLAR`; sahneler `SAHNELER.atolye` / `SAHNELER.demir`.
  `atolyeYukle` (önbellekli, dosya yoksa yer tutucu rozet), `atolyeKur` (kadro, sahne, tema, panel baştan).
  Yeni ekip = profil + kadro + sahne konumları + (görsel gelince) dosyalar; kod dosya varsa onu kullanır.
- Geçiş: ilk yarı çıkılanın (Örümcek: ağ ipi + salınma + gece ışıkları yatay kayar; Demir: itki + ışıklar dikey akar),
  ortada `atolye_sec` (cevap gelene kadar karanlık kare bekler), ikinci yarı girilenin (Demir: repulsor flaşı + HUD
  halkaları + "ATÖLYE 02 · DEMİR" tuş tuş + iris; Örümcek: sayfa flaşı + eğik çizgi roman paneli + sarı başlık kutusu,
  Şef ağ ipiyle iner). Hareket azaltılmışsa 0,8 sn karartma + durağan başlık. `gecisNesli` sayacı uçuşta kalan
  olaylar/akış/geçmiş/tahta cevaplarını atar (köprünün `atolye` alanı da kontrol edilir). Şef'e mesaj giderken geçiş yok.
- Demir sahnesi: teslimde rapor Şef'e değil tartışma masasına bırakılır (ekip masada toplanır, Şef masanın başına
  geçer); masada kimse çalışmıyor ve Şef susuyorsa 25 sn sonra dağılırlar, Şef tahtaya uğrayıp "Kararı tahtaya
  yazıyorum" der. Görev sesi VIZZ!, camgöbeği veri hattı (ağ ipi yerine), sıcak kıvılcım tozu, rozetler aynalanmaz.
- Karar tahtası: tuvalde çizilir (8 madde, sığmayan "…"), Şef "Ş" camgöbeği, Görkem "G" altın (renk + harf).
  Değişince maddeler soldan yazılır + kalem ucu kıvılcımı; 30 sn'de bir, Şef cevabından ve mimar bitince tazelenir.
  Fare tuvalden; klavye için tahtanın üstünde görünmez odaklanabilir düğme (pointer-events yok, ekran okuyucuya gizli
  liste). Düzenleme kutusu sahnenin solunda açılır: değiştirilen/yeni madde canlı olarak "G" olur; kilitliyse Şef
  çekmecesi kapı ekranıyla açılır, taslak kutuda bekler.
- `ekip_denetle.py`: `denetle(atolye="orumcek")`, `--atolye demir`; klasör `ayarlar/atolyeler.json`'dan (yalnız ad
  okunur). Örümcek çıktısı aynı (11/11). Demir şu an 0/7: yalnız "karakter görseli" eksik (tanımlar öğretmenden geldi).
- Ek düzeltme: kapalı Şef çekmecesi sağa taşıp sayfaya yatay kaydırma çubuğu açıyordu → `.sahne-kutu{overflow:hidden}`
  (dar ekranda visible).
- Doğrulanan: `node --check`, `python ofis/ekip_denetle.py` (iki atölye), başsız Edge + yerel http: Demir boşta/çalışırken,
  Örümcek, geçişin iki yönde ortası, hareket azaltılmış geçiş, tahta düzenleme kutusu, Demir'de sohbet akışı.
  Doğrulanmayan: gerçek köprüyle (`python ofis/ofis.py`) atolye_sec/karar_tahtasi_yaz/kilitli akışı, telefon genişliği.
- Ders: başsız Edge'de CSS geçişleri sanal zamanda ilerlemeyebilir; yarı saydam kutu görürsen
  `--force-prefers-reduced-motion` ile yeniden çek (aynı komut hareket azaltılmış geçişi de doğrular).
- Ders: önceki oturum yarıda kapanınca iş kayboldu; büyük işi küçük Edit adımlarıyla yazmak bu kez işe yaradı.
- Vazgeçilen: gece şehri silüetini kodla çizmek (görsel üretme kuralı) → yerine üç derinlikte ışık izleri (paralaks).
  Tahta için DOM katmanı (Şef'in başı tahtanın altına değiyor, tıklamayı yutardı) → tuval tıklaması + klavye düğmesi.

### Higgsfield istem önerileri (Demir Atölye; Görkem onayı ve maliyet bilgisiyle şef üretir)
Zırh sprite şablonu (her ajan için ayrı görsel; ham dosya `ofis/varliklar/ham/demir/<ajan>.png`, sprite_hazirla.py ile
`ofis/arayuz/sprite/demir/<ajan>/0..5.png` + `sprite/demir/liste.json`; sprite_hazirla'ya demir klasörü eklenmeli):
> Pixel art sprite sheet, 6 frames in a 2x3 grid, solid flat magenta background (#a040a0), no grid lines, no text.
> Chibi Iron Man character wearing the {ZIRH} armor, {AKSESUAR}, thick dark outline, 3/4 front view facing right,
> full body standing on the ground with a soft shadow, same size and pose family in every frame: frames 1-2 idle
> breathing, frames 3-4 walking, frames 5-6 working with the accessory. Same art style as a cute 16-bit office game,
> crisp pixels, no background objects.
- sef: Mark 85 (red and gold, nanotech), holding a glowing tablet · proje-izci: Mark 16 Stealth (matte black/grey),
  holding a radar scanner · arastirmaci: Mark 42 (gold and red), holding a holographic paper stack ·
  mekanik-donanim: Hulkbuster (bulky red and gold, still chibi, same height), holding a big wrench ·
  yazilim-yz: Mark 50 (red and dark gold, sleek), typing on a floating holo keyboard ·
  seytanin-avukati: Mark 1 (grey rough iron, riveted), holding a red warning sign ·
  proje-mimari: Mark 7 (red and gold), holding a rolled blueprint.
Atölye arka planı (`ofis/varliklar/demir/genis.png` → `arka_plan_demir.png`, 1600×900; ARKA_PLANLAR'a eklenmeli):
> Isometric pixel art interior, 16:9, same style as a cozy night-time pixel office game: Tony Stark's garage workshop at
> night. Dark warm walls with red and gold accents, cyan arc-reactor holographic lights. Back wall center: a large EMPTY
> dark glass board with a thin gold frame (no text, no drawings), occupying roughly the middle third of the width and the
> top third of the height. In front of the board: a small desk. Center of the floor, lower half: a large round
> holographic discussion table with a glowing cyan ring, empty around it. Left side: two research workstations with
> screens (upper-left and middle-left) and one small desk at the front-left corner. Right side: a heavy engineering
> bay with a robotic arm and armor stand (upper-right), a computer station (middle-right), a drafting table at the
> front-right corner. Small door at the far left wall. No characters, no text, floor clearly visible between desks.
Masa konumları (1600×900, ayak noktası): Şef 860,492 · izci 300,524 · araştırmacı 440,648 · avukat 282,780 ·
mekanik 1330,524 · yazılım 1196,648 · mimar 1352,780 · tahta x590 y86 w540 h292 · tartışma masası merkez 860,700.
Görsel gelince konumlar ve tahta dikdörtgeni gerekirse `SAHNELER.demir`'de ince ayarlanır.

2026-10-15 | Demir Atölye: Higgsfield arka planı + 12 zırh yerleşti; zırh galerisi ve giyinme sahnesi | Konumlar görselden ölçüldü
  (ızgaralı kırpma, 2-3x yakınlaştırma): 11 vitrin (x, halka y, cam üstü), plaka = halka+66, platform 990,800, robot kol
  uçları 948,724 / 1084,648, kapı ön duvarda 292,846, tahta camı eğik (egim 0.078; yazı tek dönüşümle: translate+transform+scale).
- Mimari: zırh ajan tablosunda değil galeride (zirhlar.json); kareler zırh adıyla yüklenir, galeriEsle sahipliği karelere,
  panel avatarına ve karta bağlar. Mantıksal sahiplik zirh_giydi olayıyla hemen değişir; `gorunum` (vitrin/ucuyor/bos) yalnız sahne.
  Zırhsız ajan `gelmedi` (sahnede yok, kapıdan girecek); boş zırh yoksa ya da zirh_ata hata verirse rozetle masasında durur.
- Giyinme: kapı → vitrin önü (430 px/sn) → vitrin ışığı → zırh yay çizip platforma → ajan platforma → 5 parça (bot→kask), kol
  ışınları + kıvılcım → KLANK! + HUD "MARK 40 · ELEKTRONİK · ÇEVRİMİÇİ" → masaya. Kuyruk: birden çok yeni ajan sırayla.
  "Baştan oynat" bugünkü zirh_giydi'leri vitrine geri koyup yeniden oynatır. Azaltılmış harekette masasında belirir + HUD.
- Ders: başsız Edge'de --virtual-time-budget ile rAF seyrek çalışıyor; yürüyüşü bekçi (setInterval) tamamlıyor. Ara anı
  yakalamak için süre tahmini yetmiyor; sahne aşamalarını (vitrin önü, platformdaki zırh) ayrı ayrı doğruladım.
- Ders: canvas `filter: brightness(0) drop-shadow(...)` konturu küçültülmüş görüntüde görünmedi → resim başına önbellekli
  tek renkli silüet (source-in) + 4 yönlü 2 px kayık kontur. Piksel sanatta filtre yerine bu yol daha net.
- Ders: Demir'in masaları sık; ajan ölçeği sahneye bağlandı (sahne.boy: Demir 0.98, varsayılan 1.15).
- Ders: gerçek uygulama ilk Demir açılışında zirh_ata ile zirhlar.json'u ve olay günlüğünü gerçekten yazar (tasarım gereği);
  deneme yalnız demo modunda yapılmalı (demoZirh bellek içi, dosyaya yazmaz).
- Vazgeçilen: zırhsız ajanı masada silüetle beklet (spec "kapıdan girer" diyor) · zirhlar() köprüsünü geçişte okumak (köprü
  henüz eski atölyede; durağan dosya no-store ile okunuyor).
- Açık: giyinme sahnesinin ortası (parça parça takma) ve yeni silüet konturu başsız Edge'de görüntülenemedi (yerel sunucu
  bellek baskısıyla kapandı); gerçek uygulamada gözle doğrulanmalı. Tahta küçük (241 px): maddeler kısalıyor.

2026-10-15 | Galeri kuralları değişti (Görkem): yeni şema sahip/yedek/yer | Vitrin yeri artık dizi sırasından değil
  `yer:"vitrin"` sırasından (z.sira) gelir; 11 vitrin hep dolu (dekor + yedek), platform zırhı (Mark 40) platformda bekler.
  Köprü atamada `yer`i dosyada koruduğu için giyilen yedeğin vitrin sırası kaymaz, cam boş kalır (altın plaka).
  Boş yedek plakası camgöbeği ve hızlı nabız + "Yedek · yeni ajan giyebilir"; dekor plakası sönük, ipucu "Koleksiyon zırhı".
  Platform zırhı sırası gelince havada süzülür; sahne vitrinden uçmadan platformdan başlar. gelmedi/bos_yok/demo artık
  yalnız `yedek` zırhları sayar.
- Doğrulandı (başsız Edge, demo): 11 vitrin dolu, 2 yedek plakası camgöbeği; &giyinme=1 ile Elektronik platformda, zırh
  alttan yarıya açılmış, robot kol ışını ve silüet konturu görünür. Yerel sunucu yalnız çekim süresince açık tutuldu
  (önceki sefer bellek baskısıyla kapanmıştı).
- Ders: dosya şeması değişince konumu dizi sırasına bağlamak kırılgan; konumu veri alanına (yer) bağla.

2026-10-20 | Hive Mind paneli kuruldu (hiveMind/panel: panel.py, arayuz/, hive_paneli.cmd) + ek istekle ses | Çekirdeğe dokunulmadı
- Kimlik: koyu kovan, tek cesur renk bal sarısı (#ffb547); JARVIS'in camgöbeği daireleri yerine altıgen halkalar ve yedi
  gözlü petek çekirdek. Yazı Windows yerel (Bahnschrift, Cascadia Mono); dış kaynak yok.
- Faz bayraklardan hesaplanır (kilitli > dinliyor > yaziya > dusunuyor > konusuyor > bosta); bayrak değişince etiket o an
  değişir, çizim yalnız süs. Beklerken ~30 kare/sn (CPU), sesli/düşünürken tam hız. Organik zar: 3 sinüs, 96 nokta.
- Kapı: agentWork'ün sef_paneli + telegram_kapi'si `ortak` SAPLAMASIYLA yüklenir (iki projede de ortak.py var; agentWork'ün
  ortak.py'si .env'i ortama yüklüyor, saplama bunu önler). Yükleme sonrası sys.path geri alınır. Sayaç Hive'ın kendi
  veri/panel_kapi.json'unda; Ajan Ofisi paneli kilitliyse bu da kilitli (o dosya salt okunur).
- Ses: Şef panelinin Ses sınıfı aynen (sounddevice + yerel faster-whisper small). Mikrofon seviyesi Web Audio yerine
  Python akımının RMS'inden (Ses.seviye, 60 ms yoklama): WebView2 file:// altında getUserMedia izin penceresi açabilir ve
  mikrofon iki kez açılırdı. Sesli cevap: WebView2 speechSynthesis = Windows yerel sesi (Microsoft Tolga tr-TR var);
  okunan sesin seviyesi alınamaz, kelime sınırı (boundary) olaylarıyla nabız + hece salınımı.
- Ders: WebView2 speechSynthesis kullanıcı etkileşimi olmadan "not-allowed" verir (sahte pencerede denendi). Panelde parola
  yazımı etkileşim sayılır; olmazsa ipucu "pencereye bir kez tıkla". WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS denemesi
  pywebview'in kendi argümanlarıyla çakıştı; vazgeçildi.
- Ders: file:// altında fetch(json) başsız Edge'de engelli; sprite listesi <script> ile yüklenen liste.js oldu.
- Ders: lang="tr" + text-transform: uppercase "Hive" → "HİVE" yapar; Latin marka adı elle büyük yazılır.
- Ders: başsız Edge --window-size=420 aslında 496 px görüntü alanı verir; dar ekran taşması orada yanıltıcı.
- Sprite: Örümcek ajanları + Demir'de zırh sahibine göre kareler 64 px yüksekliğe indirilip kopyalandı (965 KB).
  Konak'ın görseli yok, altıgen rozet. Yenilemek için kopyalama elle tekrarlanır (betiği panel'e eklenmedi).
- Doğrulandı: node --check; başsız Edge demo 6 an (bosta, dusunuyor, onay, mik, konusuyor, kapi) + 420 px; gerçek
  pywebview penceresi (köprü 12 işlev, Tolga seçildi); geçici parola özetiyle kapı (3 yanlış → 60 dk kilit) ve kapı arkası
  "durum" mesajı (iş parçacığı, kod etiketi), Whisper ~6 sn'de hazır. Doğrulanmadı: gerçek mikrofonla kayıt/çeviri,
  sesli okumanın gerçek etkileşim sonrası çalışması, hive.onayla (token harcar).
- Çekirdekte gözlenen: pano_topla KISA_AD deseni alt çizgiye izin vermiyor; "panel_dusunuyor", "zirh_giydi" gibi olaylar
  "?" oluyor, bu olaylarla "çalışıyor" algılanamıyor. hive.pano_metni uyarısız ekibi "çalışıyor" diyor, kart "Boşta".

2026-10-20 | Ajan Ofisi'nin ana paneli Hive Mind (Görkem'in kararı) | Tek kaynakla yapıldı:
- Python: sohbet/öneri/pano mantığı hiveMind/panel/hive_kopru.py'ye (HiveSohbeti) taşındı; panel.py (bağımsız pencere,
  hive_paneli.cmd) ve ofis.py (hive_* köprü yöntemleri) aynı modülü kullanır. Kapı Ajan Ofisi'nin kapısı (Şef paneliyle
  aynı oturum); kapı kapalıyken hive_* hiçbir Hive verisine dokunmaz (öneri kartı bile ilk açık çağrıda okunur).
- Tuzak 1: Hive çekirdeğinin de `ortak` adlı modülü var; Ajan Ofisi'ninki .env yüklüyor. cekirdek_yukle ev sahibinin
  modüllerini kenara alıp çekirdeği yükler, sonra geri koyar (sys.path de). Hive'ın claude süreçleri ofiste
  suzulmus_ortam ile açılır (bağımsız panelde .env hiç yüklenmiyordu; ofiste de sır ortamı geçmesin).
- Tuzak 2: pywebview 6 yerel yolu kendi bottle sunucusuyla 127.0.0.1'den sunar, kökü index.html'in klasörü; kardeş
  klasördeki Hive arayüzüne oradan ulaşılamaz. Çözüm: webview.http.start_server ile yalnız hiveMind/panel/arayuz kökünde
  ikinci yerel sunucu; adresi köprü (hive_durum) verir. Klasör dışı yol 403 (denendi). Demoda kardeş klasörün dosya yolu.
- Arayüz: Hive'ın kendi panel.js'i iframe'de (?gomulu=1). Köprü çağrıları postMessage ile ofis.js'e gelir, yalnız
  izinli 12 ad hive_<ad> olarak aktarılır, mesaj yalnız o iframe'den kabul edilir. Ekip kartı → o ekibin sahnesi
  (atolyeGec sinematiği), şeridin başındaki "Hive Mind" düğmesi ve Hive'daki "Ofise geç" → gezinme. Hive açıkken
  ofis tuvali çizilmez (mantık sürer). Hive yoksa ofis eskisi gibi açılır.
- Ders: global script'te sabitler kullanıldığı yerden SONRA tanımlanırsa ve çağrı ilk await'ten önce senkron koşarsa
  TDZ hatası (GOMULU_CAGRILAR); sabitleri dosyanın başına koy. Ders: heredoc içinde CSS "\2192" kaçışı bozuldu,
  chr() ile düzeltildi (guvenli-duzenleme skill'i haklı). Ders: başsız Edge 500 px altında sayfayı daha geniş dizer;
  dar ekran denemesi 560 px ile yapılmalı.
- Doğrulandı: node --check, py_compile; ofis/atölye/hive testleri (48+172+82) ve hiveMind testleri (218) geçti;
  ekip_denetle 0; köprüden kapı kapalıyken engel, açıkken pano + "durum" (kod cevabı); gerçek pencerede evaluate_js ile
  iframe yüklendi, iframe→köprü zinciri (hive_kapi_durum) çalıştı, kart→Demir sahnesi→Hive dönüşü çalıştı;
  başsız Edge demo: Hive ilk ekran, sahne, dönüş, 560 px. Doğrulanmadı: gerçek parola ile kapı, mikrofon, sesli okuma
  (iframe içinde speechSynthesis), onayla (token).
- Demo anları: ofis ?demo=1&hive_an=onay|sahne, &hive_don=ms (dönüş), &hive=0 (doğrudan ofis; README görselleri için).
2026-10-20 | Hive postMessage köken sabitlemesi (kalite bulgusu) sonrası düzeltme | Üst köken artık iframe adresinde
  (?ust=<origin>), yoksa referrer. Ders: Chromium'da file:// sayfanın new URL().origin değeri "file://", mesajın e.origin
  değeri "null"; ikisi de postMessage hedefi olamaz. Köken sabitlemesi yalnız http(s) kökende; file:// demoda "*" + yalnız
  pencere denetimi. Gerçek pencerede (evaluate_js) zincir, "durum" ve sahne gidiş-dönüş yeniden doğrulandı.

2026-10-22 | X Mansion paneli görsel tarafı bitti (kostüm galerisi, arka plan, kareler) | Ajan görevleri kapsam dışı.
- Kareler: çizgi taşma doldurması bu sayfalarda saçı/başı yutuyordu (Jean'in saçı, Profesör'ün başı, Storm'un 5. karesi
  yarım). sprite_hazirla.py'ye yalnız mansion için renk anahtarı eklendi (pembelik = min(R,B) - G; kenara bağlı zemin +
  her yerde saf zemin; 1 px inceltme; kenara değen bileşen boyut eşiğinden önce elenir; kırpmada komşu parçanın kesik
  ucu atılır). Ayak gölgesi ve pembe hale de gitti. Demir/Örümcek yolu değişmedi.
- Seçimler: jean-grey_2 (önden, el hareketli) ve storm_2 (beyaz saç; ilk sürümde mavi yüz Mystique ile karışıyordu)
  asıl oldu, eskiler ham/mansion/_eski/. DISLA: Profesör hale kareleri, Jean yeşil saç + grafik, Storm mavi/sarı saç,
  Nightcrawler duman (kare boyunu bozuyor), Beast küçük gövde, Rogue perçemsiz, Kitty Lockheed'siz + hayalet. Beast'i
  yeniden üretmeye gerek kalmadı (sorun ayıklamadaydı, görselde değil). Kare sayısı: 2-6.
- Arka plan: arka-plan_3 kaldı (artık geçici değil). _2'de dolapların önünü masalar örtüyor, _1'de 5 masa ve oda küçük.
  Diğerleri _eski/'de. Dolap camları renk taramasıyla ölçüldü (eğik cam, camEgim 0.34); görseldeki koyu siluetler cam
  rengiyle örtülür (camOrt), kostüm cama sığdırılıp camla kırpılır. "EXACTLY" plakası artık aynı altın plaka biçiminde
  "ONAY TAHTASI" ile örtülüyor (tabelaCiz; daha önce yorumda vardı, kodda yoktu).
- kostumler.json: 8 sahip + 4 yedek (cyclops, rogue, beast, kitty-pryde) ilk 4 dolapta; 5. dolap boş ışıklı cam.
  ekip_denetle.py'ye mansion eklendi (8/8). Demo: X Mansion akışı eklendi (önceden demoSayac.mansion yoktu, her adımda
  TypeError atardı); demo onay tahtası boş döner; boş tahtada başlık "Gün sonu kararları" yerine tahtaAdi.
- Doğrulandı: node --check; başsız Edge + yerel http (boşta, çalışırken, Demir) konsolda hata yok; ekip_denetle üç atölye;
  test_ofis (48) + test_atolyeler (172) geçti. Doğrulanmadı: gerçek pencere (python ofis/ofis.py), platformsuz giyinme
  sahnesi (yeni ajan yok), dar ekran.
- Ders: Image.fromarray salt okunur tampon verir; ImageDraw.floodfill onu sessizce değiştirmez (.copy() şart). İlk
  denemede maske hiç çalışmadı, gölgeler kaldı; sayıyla (maske oranı) kontrol etmeseydim eşiği suçlayacaktım.
- Ders: ekran görüntüsünde zemin yansıması camın devamı gibi görünüyor; "yüzüyor" izlenimini piksel sütunu taramasıyla
  çürüttüm. Gözle ölçüm ile renk taraması çelişirse taramaya güven.
- Açık (şefe): ofis.py GALERILER'de mansion yok; yeni bir xMansion ajanı gelirse zirh_ata hata verir ve ajan rozetle
  kalır (köprü güvenlik sınırı, onay gerekir). Hive paneli sprite kopyası Konak için hâlâ altıgen rozet.
