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
