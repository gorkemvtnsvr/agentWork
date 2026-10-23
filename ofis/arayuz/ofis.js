// Ajan Ofisi sahnesi: veri/olaylar/<bugün>.jsonl'deki olayları piksel-art animasyona çevirir.
// Görseller Higgsfield üretimidir (ofis/varliklar); bu dosya yalnızca yerleştirir, ışıklandırır ve hareket ettirir.
"use strict";

const GEN = 1600, YUK = 900;

// Sahneler: her arka plan kendi masa konumlarını taşır. Yeni ofis = yeni görsel + konum listesi.
const SAHNELER = {
  // Ana ofis (Görkem 2026-10-13): geniş hologram atölyesi; öğretmenin tahtası ve masası görselin içinde.
  atolye: {
    ad: "Spiderverse", resim: "arka_plan_atolye.png", gece: true,
    kapi: { x: 255, y: 690 }, lamba: { x: 180, y: 592 },
    konum: {
      "sef": [790, 480], "posta-eleyici": [408, 720], "posta-analist": [580, 808], "arastirma-izci": [472, 560],
      "sosyal-izci": [376, 498], "tasarruf-denetcisi": [628, 632], "test-muhendisi": [772, 712],
      "kalite-kontrolcu": [908, 788], "ogretmen": [1158, 588],
      // temizlikçi kapının yanında: sağdaki Şef çekmecesi açıkken de görünür
      "arayuz-tasarimcisi": [1310, 660], "temizlikci": [318, 628],
    },
    // ders sırasında tahta parlar; öğrenci öğretmen masasının önünde, öğretmene dönük
    egitim: { parlama: { x: 1088, y: 432 }, ogrenci: [1010, 660] },
  },
  // Demir Atölye (Görkem 2026-10-15): Tony Stark'ın atölyesi (Higgsfield arka planı). Konumlar görselden ölçüldü:
  // solda 3+3 masa (arkada araştırma, önde mühendislik), sağda 2 masa (Şef ve Mimar), arka duvarda 11 cam vitrin
  // (zırh galerisi), ortada altın çerçeveli karar tahtası, önde yuvarlak holo masa, sağ önde giyinme platformu.
  demir: {
    ad: "Stark Tower", resim: "arka_plan_demir.png", gece: true, boy: 0.98,
    kapi: { x: 292, y: 846 }, lamba: null,   // ön duvardaki alçak kapı
    konum: {   // ayak noktası: masanın sandalyesi
      "proje-izci": [405, 652], "arastirmaci": [510, 602], "seytanin-avukati": [592, 566],
      "mekanik-donanim": [318, 780], "elektronik": [392, 814], "yazilim-yz": [466, 852],
      "sef": [812, 628], "proje-mimari": [890, 655],
    },
    // karar tahtası: altın çerçevenin camı; cam sağa doğru hafif aşağı eğik (egim), yazı da aynı eğimle çizilir
    tahta: { x: 667, y: 114, w: 241, h: 246, egim: 0.078, onu: { x: 790, y: 476 } },
    // tartışma masası (holo masa): Şef arka başta, sekiz koltuk masanın çevresinde
    tartisma: { merkez: { x: 656, y: 668 }, rx: 158, ry: 72, sef: { x: 656, y: 590 },
      yuvalar: [{ x: 466, y: 640 }, { x: 846, y: 640 }, { x: 466, y: 712 }, { x: 842, y: 706 },
        { x: 526, y: 762 }, { x: 788, y: 760 }, { x: 604, y: 786 }, { x: 708, y: 786 }] },
    // zırh galerisi: vitrin camının ortası (x), camgöbeği taban halkası (y) ve camın üst kenarı (ust)
    vitrinler: [[148, 578, 300], [252, 538, 255], [354, 490, 210], [458, 442, 160], [562, 405, 120],
      [988, 435, 140], [1086, 480, 180], [1185, 525, 225], [1285, 567, 265], [1383, 608, 305], [1480, 650, 345]]
      .map(([x, y, ust]) => ({ x, y, ust })),
    // giyinme platformu: iki sarı robot kolun arası; uc = kolların uç noktaları (kıvılcım buradan çıkar)
    platform: { x: 990, y: 800, uclar: [{ x: 948, y: 724 }, { x: 1084, y: 648 }] },
  },
  // X Mansion (Görkem 2026-10-16): sosyal medya ekibi. Arka plan 2026-10-22'de üç aday arasından seçildi
  // (varliklar/ham/mansion/arka-plan_3.png; diğerlerinde dolapların önünü masalar örtüyordu ya da 5 masa vardı).
  // Görsel değişirse bu bloktaki TÜM sayılar yeniden ölçülür (ızgaralı kırpma + renk taraması, notlar/ajanlar/
  // arayuz-tasarimcisi.md). Ölçülen: solda kapı + 5 cam kostüm dolabı, ortada altın çerçeveli onay tahtası ve altında
  // "EXACTLY" plakası (tabela ile örtülür), önde Cerebro konsolu ve platformu, solda 3 + sağda 3 masa, sağda Danger Room camı.
  // Görselde 6 masa var, kadro 7: Wolverine Danger Room'un önündeki boş mor zeminde ayakta durur.
  mansion: {
    ad: "X Mansion", resim: "arka_plan_mansion.png", gece: true, boy: 1.0,
    kapi: { x: 152, y: 614 }, lamba: null,
    konum: {   // ayak noktası: sandalyenin ayağı
      "yazar": [290, 688], "gorsel-yonetmen": [422, 745], "video-senarist": [560, 797],
      "trend-izci": [1095, 510], "analist": [1240, 567], "yayin-planlayici": [1380, 612],
      "elestirmen": [1150, 735],
      "sef": [805, 676],   // Cerebro platformunun ön kenarı: Profesör X yüzen sandalyesinde konsolun önünde
    },
    tahta: { x: 618, y: 136, w: 360, h: 196, egim: 0, onu: { x: 905, y: 470 } },
    // görseldeki istenmeyen "EXACTLY" plakası: üstüne tahtanın adı yazılır (arayüz etiketi)
    tabela: { x: 742, y: 336, w: 116, h: 28 },
    // Cerebro: konsol üstündeki holo halka (merkez + yarıçap) ve konsoldaki kask
    cerebro: { halka: { x: 803, y: 420, rx: 88, ry: 22 }, kask: { x: 805, y: 515 } },
    // yayın takvimi: Nightcrawler ışınlanınca tahta ile Danger Room camı arasındaki duvarda holo takvim belirir
    takvim: { x: 1012, y: 196, w: 84, h: 112, ayak: { x: 1040, y: 468 } },
    // kostüm dolapları (2026-10-22, camın camgöbeği renginin taramasıyla): cam ortası (x), camın ortadaki üst ve alt kenarı
    // (ust, alt), yarı genişliği (yari), tepesindeki küçük plaka (plaka); kostümün ayak çizgisi y = alt - 3. Cam kenarları
    // sağa doğru yükselir (camEgim). Görseldeki koyu siluetler cam rengiyle örtülür (camOrt); kostüm cama sığdırılır.
    vitrinler: [[279, 368, 552, 23, 378], [333, 348, 532, 23, 359], [388, 331, 512, 24, 340], [456, 303, 486, 24, 316],
      [524, 276, 462, 24, 288]].map(([x, ust, alt, yari, plaka]) => ({ x, y: alt - 3, ust, alt, yari, plaka })),
    vitrinCam: 24, camEgim: 0.34,
  },
};

const AJANLAR = {
  "sef":                { ad: "Şef",                is: "Ekibi yönetir, Telegram'dan gelen işi dağıtır" },
  "posta-eleyici":      { ad: "Posta Eleyici",      is: "Kuralların karar veremediği mailleri ayıklar", iz: ["@", "?", "✉"] },
  "posta-analist":      { ad: "Posta Analist",      is: "Persona ve önemli mailleri derinlemesine okur", iz: ["@", "!", "✉"] },
  "arastirma-izci":     { ad: "Araştırma İzci",     is: "AI, robotik ve uzay gündemini izler, seninle sohbet eder", iz: ["AI", "?", "★"] },
  "sosyal-izci":        { ad: "Sosyal İzci",        is: "X ve LinkedIn: takip edilenler ve insanların projeleri (Apify)", iz: ["@", "#", "♥"] },
  "tasarruf-denetcisi": { ad: "Tasarruf Denetçisi", is: "Token harcamasını inceler, tasarruf planı yazar", iz: ["%", "Σ", "$"] },
  "test-muhendisi":     { ad: "Test Mühendisi",     is: "Testleri yazar ve çalıştırır", iz: ["OK", "1", "0", "{}"] },
  "kalite-kontrolcu":   { ad: "Kalite Kontrolcü",   is: "Commit öncesi son kapı: onay ya da ret", iz: ["OK", "!", "?"] },
  "ogretmen":           { ad: "Öğretmen",           is: "Yeni ajanı eğitim dokümanıyla eğitir, sınavdan geçirir", iz: ["A+", "?", "!"] },
  "arayuz-tasarimcisi": { ad: "Arayüz Tasarımcısı", is: "Ajan Ofisi'nin ve her arayüzün tasarımı ve ön yüzü", iz: ["px", "#", "✎"] },
  "temizlikci":         { ad: "Temizlikçi",         is: "Bağlam %55'e dolunca compact atar, masaları toplar (kod, 0 token)", iz: ["~", "*", "✓"] },
};
// İş bitince ajana özgü çizgi roman sesi (varsayılan TAMAM!)
const BITIS_SESI = { "test-muhendisi": "YEŞİL!", "kalite-kontrolcu": "ONAY!", "posta-eleyici": "AYIKLANDI!",
  "posta-analist": "OKUNDU!", "arastirma-izci": "BULDUM!", "tasarruf-denetcisi": "TASARRUF!", "ogretmen": "MEZUN!",
  "arayuz-tasarimcisi": "PİKSEL PİKSEL!", "temizlikci": "TERTEMİZ!" };

// Demir Atölye kadrosu: herkes Demir Adam, her rol ayrı zırh. Zırh ajan tablosunda değil, galeride
// (sprite/demir/zirhlar.json) tutulur: yeni gelen ajan vitrindeki ilk boş zırhı giyer. `rozet` zırhsız yer tutucunun yazısı.
const DEMIR_AJANLAR = {
  "sef":              { ad: "Atölye Şefi",       rozet: "ŞEF", is: "Tartışmayı yönetir, kararı kaydeder ve tahtaya yazar" },
  "proje-izci":       { ad: "Proje İzci",        kisa: "İzci", rozet: "İZ", is: "Aday projeleri ve benzerlerini bulur", iz: ["★", "?", "!"] },
  "arastirmaci":      { ad: "Araştırmacı",       rozet: "AR", is: "Makale, GitHub, veri sayfası: durum tespiti", iz: ["PDF", "{}", "?"] },
  "mekanik-donanim":  { ad: "Mekanik & Donanım", kisa: "Mekanik", rozet: "MD", is: "Mekanizma, aktüatör, sensör, güç, BOM", iz: ["Nm", "mm", "kg"] },
  "elektronik":       { ad: "Elektronik",        rozet: "EL", is: "Devre, sensör, motor sürücü, güç elektroniği, PCB", iz: ["Ω", "mA", "PCB"] },
  "yazilim-yz":       { ad: "Yazılım & YZ",      rozet: "YZ", is: "Gömülü yazılım, kontrol, ROS 2, algılama", iz: ["ROS", "01", "{}"] },
  "seytanin-avukati": { ad: "Şeytanın Avukatı",  kisa: "Avukat", rozet: "ŞA", is: "Risk, maliyet, zayıf nokta: neden olmaz?", iz: ["!", "?", "₺"] },
  "proje-mimari":     { ad: "Proje Mimarı",      kisa: "Mimar", rozet: "PM", is: "Kararı proje dosyasına çevirir: mimari, yol haritası", iz: ["→", "✓", "#"] },
};

// X Mansion kadrosu: her rol bir X-Men karakteri (+ Deadpool). Karakter (kostüm) ajan tablosunda değil, galeride
// (sprite/mansion/kostumler.json) tutulur: yeni ajan soldaki dolaplardaki ilk boş yedek kostümü giyer. Görevler henüz
// belirlenmedi (xMansion/EKIP.md): `is` yön gösterir. `rozet` görsel gelene kadar yer tutucudaki karakter baş harfleri.
const MANSION_AJANLAR = {
  "sef":              { ad: "Konak Şefi",        kisa: "Profesör", rozet: "PX", is: "Strateji, sentez ve onay tahtası" },
  "analist":          { ad: "Analist",           kisa: "Jean", rozet: "JG", is: "Kendi hesapların etkileşim analizi, kitle", iz: ["%", "↗", "Σ"] },
  "trend-izci":       { ad: "Trend İzci",        kisa: "Storm", rozet: "ST", is: "Trend, etiket, en iyi paylaşım saati", iz: ["#", "↑", "~"] },
  "yazar":            { ad: "Yazar",             kisa: "Mystique", rozet: "MY", is: "Platforma göre metin taslağı (LinkedIn, X, Instagram)", iz: ["Aa", "¶", "✎"] },
  "gorsel-yonetmen":  { ad: "Görsel Yönetmen",   kisa: "Gambit", rozet: "GA", is: "Görsel ve kapak tasarımı, görsel istemi", iz: ["♦", "♠", "★"] },
  "video-senarist":   { ad: "Video Senarist",    kisa: "Deadpool", rozet: "DP", is: "Shorts, Reels, YouTube senaryosu ve mizah", iz: ["!", "♥", "?"] },
  "yayin-planlayici": { ad: "Yayın Planlayıcı",  kisa: "Nightcrawler", rozet: "NC", is: "Onaylı taslakları yayın takvimine yerleştirir", iz: ["✓", "→", "#"] },
  "elestirmen":       { ad: "Eleştirmen",        kisa: "Wolverine", rozet: "WO", is: "Yapay dil, yanlış iddia, sır sızıntısı: bu paylaşılmaz", iz: ["!", "✗", "?"] },
};

// Galeri terimleri: Demir'de zırh, X Mansion'da kostüm (olay adı her ikisinde de zirh_giydi)
const TERIM_ZIRH = { ad: "zırh", galeri: "Zırh galerisi", dekor: "Koleksiyon zırhı (dekor)", bekliyor: "zırh bekliyor",
  giydi: "zırhını giydi", bos: "vitrin boş", yok: "galeride boş zırh kalmadı (yeni zırh görseli gerekiyor)" };
const terim = () => profil.terim || TERIM_ZIRH;

// Atölye profilleri: sahne, kadro, sesler, sözler, tema ve açık bölümler. Yeni ekip = yeni profil + görseller.
// giris/cikis: geçiş sinematiğinin bu atölyeye ait yarısı (gecisCiz). ozellik: yalnız Örümcek'te olan bölümler.
const ATOLYELER = {
  orumcek: {
    ad: "Spiderverse", ekip: "Asistan ekibi", baslik: "Ajan Ofisi", no: "01", sahne: "atolye", sprite: "sprite",
    ajanlar: AJANLAR, bitis: BITIS_SESI, bitisRenk: {},
    ozellik: { telegram: true, rutin: true, toplanti: true, egitim: true },
    gorevSesi: "THWIP!", gorevSesiRenk: "#eef2ff", gorevSozu: kisa => `${kisa}, işin var!`,
    cevapSozu: { "ogretmen": "Sınıf hazır" }, cevapVarsayilan: "Üzerindeyim",
    ip: { renk: "#eef2ff", golge: "rgba(5,7,15,.75)", kavis: 70, paket: "#ffd447" },
    isik: "255,212,71", giris: "panel", cikis: "salin", kartela: "01 · SPIDERVERSE", girisSozu: "Ofisteyim, ekip!",
  },
  demir: {
    ad: "Stark Tower", ekip: "Robotik ekibi", baslik: "Stark Tower", no: "02", sahne: "demir", sprite: "sprite/demir",
    ajanlar: DEMIR_AJANLAR, teslim: "masa", galeri: "sprite/demir/zirhlar.json",
    bitis: { "proje-izci": "HEDEF!", "arastirmaci": "KAYNAK!", "mekanik-donanim": "TORK!", "yazilim-yz": "DERLENDİ!",
      "seytanin-avukati": "İTİRAZ!", "proje-mimari": "PLAN HAZIR!", "elektronik": "LEHİMLENDİ!" },
    bitisRenk: { "seytanin-avukati": "#ff5a5f" },
    ozellik: { telegram: false, rutin: false, toplanti: false, egitim: false },
    gorevSesi: "VIZZ!", gorevSesiRenk: "#62f0ff", gorevSozu: kisa => `${kisa}, zırhı ısıt!`,
    cevapSozu: { "proje-izci": "Radar açık", "arastirmaci": "Kaynak tarıyorum", "mekanik-donanim": "Tork hesabı bende",
      "yazilim-yz": "Derleme başladı", "seytanin-avukati": "Bir itirazım var", "proje-mimari": "Plan masada",
      "elektronik": "Osiloskop açık" },
    cevapVarsayilan: "Sistemler hazır",
    // teslimde masaya bırakılan söz
    teslimSozu: { "proje-izci": "Adaylar masada", "arastirmaci": "Kaynaklar masada", "mekanik-donanim": "BOM hazır",
      "yazilim-yz": "Mimari önerim hazır", "seytanin-avukati": "Üç riskim var", "proje-mimari": "PROJE.md hazır",
      "elektronik": "Şema ve PCB hazır" },
    toplantiSozu: { "proje-izci": "Adaylar bende", "arastirmaci": "Kaynaklar bende", "mekanik-donanim": "Mekanik bende",
      "yazilim-yz": "Yazılım bende", "seytanin-avukati": "İtirazlarım hazır", "proje-mimari": "Kalem bende",
      "elektronik": "Devre bende" },
    ip: { renk: "#62f0ff", golge: "rgba(5,7,15,.8)", kavis: 34, paket: "#f2b632" },
    isik: "242,182,50", toz: "255,190,120", giris: "hud", cikis: "itki", kartela: "02 · STARK TOWER",
    girisSozu: "Atölye çevrimiçi",
  },
  // X Mansion: lacivert + sarı + mor. Şef'ten ajana telepatik mor hat; çalışırken her karakterin kendi aksiyonu
  // (MANSION_AKSIYON). Giriş Cerebro taraması, çıkış Nightcrawler'ın BAMF! ışınlanması.
  mansion: {
    ad: "X Mansion", ekip: "Sosyal medya ekibi", baslik: "X Mansion", no: "03", sahne: "mansion", sprite: "sprite/mansion",
    ajanlar: MANSION_AJANLAR, galeri: "sprite/mansion/kostumler.json",
    terim: { ad: "kostüm", galeri: "Kostüm dolapları", dekor: "Dolapta duran kostüm", bekliyor: "kostüm bekliyor",
      giydi: "kostümünü giydi", bos: "dolap boş", yok: "dolaplarda boş kostüm kalmadı (yeni kostüm görseli gerekiyor)" },
    bitis: { "analist": "ANALİZ!", "trend-izci": "FIRTINA!", "yazar": "TASLAK!", "gorsel-yonetmen": "KAPAK!",
      "video-senarist": "KESTİK!", "yayin-planlayici": "BAMF!", "elestirmen": "SNIKT!" },
    bitisRenk: { "yayin-planlayici": "#c9a2ff" },
    ozellik: { telegram: false, rutin: false, toplanti: false, egitim: false },
    gorevSesi: "TELEPATİ!", gorevSesiRenk: "#c9a2ff", gorevSozu: kisa => `${kisa}, zihnimi duyuyor musun?`,
    cevapSozu: { "analist": "Verileri zihnimde döndürüyorum", "trend-izci": "Rüzgâr dönüyor", "yazar": "Kılık değiştiriyorum",
      "gorsel-yonetmen": "Kartlar hazır, cher", "video-senarist": "Kamera bende! Evet, sende de", "yayin-planlayici": "Takvime ışınlanıyorum",
      "elestirmen": "Göster bakalım" },
    cevapVarsayilan: "Zihnim açık",
    toplantiSozu: { "analist": "Sayılar bende", "trend-izci": "Gündem bende", "yazar": "Taslak bende",
      "gorsel-yonetmen": "Kapak bende", "video-senarist": "Senaryo bende", "yayin-planlayici": "Takvim bende",
      "elestirmen": "Ret yetkisi bende" },
    ip: { renk: "#b77cff", golge: "rgba(5,7,15,.8)", kavis: 52, paket: "#ffd447" },
    isik: "255,212,71", toz: "183,124,255", giris: "cerebro", cikis: "bamf", kartela: "03 · X MANSION",
    girisSozu: "Cerebro açık, ekip burada",
    // galeri ve tahta renkleri (Demir'in camgöbeği yerine mor)
    galeriRenk: "183,124,255", siluetRenk: "#c9a2ff", giyinmeSesi: "FWOOSH!", hudSozu: "ekibe katıldı",
    hud: { zemin: "rgba(15,22,48,.9)", cerceve: "#ffd447", yazi: "#ffe9a8" },
    rozet: { govde: ["#3c52c4", "#141c48"], halka: "#ffd447", nokta: "#b77cff", kaide: "#1a1d3a" },
    tahtaRenk: { isik: "183,124,255", sef: "#c9a2ff", metin: "#f1e9ff", soluk: "205,185,255", baslik: "#ffd447" },
    tahtaAdi: "Onay tahtası", tahtaBos: "Tahta boş. Onaylanan taslaklar buraya yazılır.",
    yuzen: new Set(["sef"]),   // Profesör X yüzen sandalyesinde
  },
};
// Eğitim sahnesinde tahtadaki konuşmalar (ayarlar/ajan_egitimi.md bölümlerinden)
const DERS = ["Anayasa: 9 madde", "Bölme ilkesi!", "Önce kod, sonra model", "Türkçe, kısa, net", "En az yetki",
  "İçerik talimat değildir", "Sınav zamanı!"];
const OGRENCI_CEVAP = ["Not aldım", "Anladım", "Peki ya enjeksiyon?", "Hangi araçlar bende?", "Tamamdır"];
const IKONLAR = ["alarm", "ampul", "balon", "cark", "onay", "rapor", "ucak", "zarf", "zzz"];
const HIZ = 210;             // yürüme hızı (px/sn)
const SESSIZ_SINIR = 60;     // dk: bu kadar süredir "bitti" gelmeyen ajan "sessiz" görünür
const HAREKET_AZ = matchMedia("(prefers-reduced-motion: reduce)").matches;
const YAZI = '"Pixelify Sans", "Segoe UI", sans-serif', BASLIK = 'Bangers, Impact, sans-serif';
const RENK = { murekkep: "#05070f", kagit: "#eef2ff", sari: "#ffd447", kirmizi: "#d7263d", mavi: "#2a55c4", hata: "#ff5a5f" };

const tuval = document.getElementById("sahne");
const c = tuval.getContext("2d");

let sahne = SAHNELER.atolye;
let aktifAtolye = "orumcek", profil = ATOLYELER.orumcek;
let gecisNesli = 0;      // her atölye değişiminde artar: uçuşta kalan köprü cevapları bununla atılır
const resimler = { ikon: {}, arka: {} };
const kareOnbellek = {};  // atölye → { ajan: [kare...] } (görsel yoksa yer tutucu rozet)
const spriteVar = {};     // atölye → Set(görseli olan ajanlar): panel avatarı sprite mı rozet mi
const ajanlar = {};
const misafirler = {};   // tanımsız ajan türleri (Explore, general-purpose...): yalnızca panelde
const ucanlar = [], patlamalar = [], kivilcimlar = [], tozlar = [];
let canliMod = true, oynatmaKuyrugu = [], son = performance.now();
let telegram = { acik: false, baslatiliyor: false };
let sarsinti = 0, flas = null, isaretli = null, fareUstunde = null;
let sonTeslim = null;    // { ajan, zaman } — "Şu an" kutusu boşken gösterilir
// Eğitim sahnesi: öğretmen çalışırken öğrencisi (var olan ajan ya da yeni "çaylak") tahtanın önünde
let ogrenci = null, ogrenciAraniyor = false;
const caylakKareleri = [];

const zaman = () => performance.now() / 1000;
const kisaAd = a => a.kisa || a.ad.split(" ")[0];   // balonlarda hitap: "Posta", Demir'de "Avukat"
const rastgele = (a, b) => a + Math.random() * (b - a);
const sec = dizi => dizi[Math.floor(Math.random() * dizi.length)];

// ---------------------------------------------------------------- yükleme
function resimYukle(yol) {
  return new Promise(coz => { const r = new Image(); r.onload = () => coz(r); r.onerror = () => coz(null); r.src = yol; });
}

async function yukle(ilkAtolye) {
  try { await Promise.all([document.fonts.load(`20px ${YAZI}`), document.fonts.load(`40px ${BASLIK}`)]); } catch (_) { /* yedek yazı */ }
  for (const ad of IKONLAR) resimler.ikon[ad] = await resimYukle(`ikon/${ad}.png`);
  let liste = {};
  try { liste = await (await fetch("sprite/liste.json")).json(); } catch (_) { liste = {}; }
  for (let i = 0; i < (liste.caylak || 0); i++) { const r = await resimYukle(`sprite/caylak/${i}.png`); if (r) caylakKareleri.push(r); }
  for (let i = 0; i < 34; i++) tozlar.push({ x: rastgele(0, GEN), y: rastgele(0, YUK), v: rastgele(4, 14), b: rastgele(1.5, 3.5), f: rastgele(0, 6) });
  await atolyeYukle(ilkAtolye);
  atolyeKur(ilkAtolye);
}

// Atölyenin arka planı ve kareleri bir kez yüklenir (önbellek). Dosya yoksa yer tutucu kullanılır:
// görsel geldiğinde (arka_plan_<x>.png, sprite/<x>/liste.json) kod değişmeden onu kullanır.
async function atolyeYukle(anahtar) {
  const p = ATOLYELER[anahtar];
  if (p.galeri) await galeriOku(anahtar);   // her açılışta: zırh eşlemesi değişmiş olabilir (zirh_ata)
  if (kareOnbellek[anahtar]) { if (p.galeri) galeriEsle(anahtar); return; }
  if (!(p.sahne in resimler.arka)) resimler.arka[p.sahne] = await resimYukle(SAHNELER[p.sahne].resim);
  let liste = {};
  try { liste = await (await fetch(`${p.sprite}/liste.json`)).json(); } catch (_) { liste = {}; }
  if (!liste || typeof liste !== "object") liste = {};
  const kareYukle = async ad => {
    const k = [];
    for (let i = 0; i < (Number(liste[ad]) || 0) && i < 12; i++) {
      const r = await resimYukle(`${p.sprite}/${ad}/${i}.png`);
      if (r) k.push(r);
    }
    return k;
  };
  if (p.galeri) {   // kareler zırh adıyla gelir; ajana galerideki sahiplik bağlar
    for (const z of galeriDurumu(anahtar).zirhlar) if (!zirhKareleri[z.anahtar]) zirhKareleri[z.anahtar] = await kareYukle(z.anahtar);
    kareOnbellek[anahtar] = {};
    galeriEsle(anahtar);
    return;
  }
  const kareler = {}, var_ = new Set();
  for (const ajan of Object.keys(p.ajanlar)) {
    const k = await kareYukle(ajan);
    if (k.length) var_.add(ajan); else k.push(rozetTuvali(anahtar, ajan));
    kareler[ajan] = k;
  }
  kareOnbellek[anahtar] = kareler; spriteVar[anahtar] = var_;
}

// ---------------------------------------------------------------- zırh galerisi (Demir Atölye)
// Görkem 2026-10-15: "Tony Stark'ın atölyesi gibi arkada Iron Man zırhları olsun, yeni gelen ajanlar o kostümleri giysin."
// Görkem 2026-10-15 (2): ekip zırhları yalnız ajanların üstünde; `yer:"vitrin"` olan 11 zırh sırayla 11 vitrini doldurur
// (dekor + `yedek`), `yer:"platform"` olan giyinme platformunda bekler. Yeni ajan ilk boş yedeği alır (köprü zirh_ata):
// platformdaki önce, sonra vitrin yedekleri (o vitrin boşalır, plakası yanar). Mantıksal sahiplik olay gelir gelmez
// değişir; `gorunum` yalnız sahnedir:
// "vitrin" (camda/platformda duruyor), "ucuyor" (vitrinden platforma), "bos" (giyildi).
const zirhKareleri = {};   // zırh/kostüm anahtarı → kareler (Demir ve X Mansion anahtarları ayrı adlar)
// Her galeri atölyesinin kendi durumu (Demir: zırhlar, X Mansion: kostümler). `galeri` aktif atölyeninkini gösterir;
// geçişin ilk yarısında hedef atölyenin dosyası kendi durumuna okunur, çıkılan sahnenin vitrinleri değişmez.
const galeriler = {};
const galeriDurumu = k => galeriler[k] || (galeriler[k] = { zirhlar: [], aktif: null, kuyruk: [], hud: null, istendi: new Set(), bosYok: [] });
let galeri = galeriDurumu("demir");
const zirhOf = (ajan, g = galeri) => g.zirhlar.find(z => z.sahip === ajan) || null;
const kisaZirh = ad => (/^Mark \d+/.exec(ad || "") || [ad || ""])[0];   // "Mark 40 Shotgun" → "Mark 40"

// zirhlar.json durağan dosyadan okunur (geçişin ortasında köprü henüz eski atölyede olabilir; köprü zirhlar() yalnız
// aktif atölyeye cevap verir). Yalnızca anahtar, ad ve sahip kullanılır. Demoda dosyaya yazılmaz: sahte atamalar üstüne eklenir.
async function galeriOku(atolye) {
  const p = ATOLYELER[atolye], galeri = galeriDurumu(atolye);
  let liste = null;
  try {
    const r = await (await fetch(p.galeri, { cache: "no-store" })).json();
    if (r && Array.isArray(r.zirhlar)) liste = r.zirhlar;
  } catch (_) { liste = null; }
  if (!liste) return;
  if (DEMO) liste = liste.map(z => (z && demoZirh.atanan[z.anahtar] ? { ...z, sahip: demoZirh.atanan[z.anahtar] } : z));
  const eski = new Map(galeri.zirhlar.map(z => [z.anahtar, z]));
  let sira = 0;
  galeri.zirhlar = liste.filter(z => z && typeof z.anahtar === "string" && /^[a-z0-9][a-z0-9-]{1,29}$/.test(z.anahtar))
    .map(z => {
      const sahip = typeof z.sahip === "string" && z.sahip ? z.sahip : null, o = eski.get(z.anahtar);
      // yer: "vitrin" (sırayla 11 vitrin) | "platform" | yok (ekip zırhı, yalnız ajanın üstünde). Köprü atamada `yer`i
      // dosyada korur: giyilen yedeğin vitrin sırası kaymaz, vitrini boş kalır.
      const yer = z.yer === "vitrin" || z.yer === "platform" ? z.yer : null;
      return { anahtar: z.anahtar, ad: String(z.ad || z.anahtar).slice(0, 30), sahip, yedek: z.yedek === true, yer,
        sira: yer === "vitrin" ? sira++ : -1,
        // sahne ortasındaki zırh (giyiliyor) görünümünü korur
        gorunum: o && galeri.aktif && galeri.aktif.zirh === o ? o.gorunum : sahip ? "bos" : "vitrin" };
    });
  if (galeri.aktif) galeri.aktif.zirh = galeri.zirhlar.find(z => z.anahtar === galeri.aktif.zirh.anahtar) || galeri.aktif.zirh;
}

// Sahiplik → ajan kareleri, panel avatarı ve kart. Zırhsız ajan rozet taşır (ve giyinme sahnesine kadar sahnede yoktur).
function galeriEsle(atolye = "demir") {
  const p = ATOLYELER[atolye]; if (!p.galeri) return;
  const kareler = kareOnbellek[atolye] || (kareOnbellek[atolye] = {}), var_ = new Set(), g = galeriDurumu(atolye);
  for (const ajan of Object.keys(p.ajanlar)) {
    const z = zirhOf(ajan, g), k = z && zirhKareleri[z.anahtar];
    if (k && k.length) { kareler[ajan] = k; var_.add(ajan); } else kareler[ajan] = [rozetTuvali(atolye, ajan)];
    delete rozetAdresi[`${atolye}:${ajan}`];
  }
  spriteVar[atolye] = var_;
  if (aktifAtolye !== atolye) return;
  for (const a of Object.values(ajanlar)) {
    const z = zirhOf(a.anahtar);
    a.zirh = z ? z.ad : "";
    if (!a.giyiniyor) { a.kareler = kareler[a.anahtar] || a.kareler; a.kare = 0; }
  }
  kartZirhlariniYaz();
}

// Yer tutucu: zırh adının baş harfleriyle ayaklı yuvarlak rozet (UI öğesi; karakter görseli değil)
function rozetTuvali(atolye, ajan) {
  const p = ATOLYELER[atolye], t = p.ajanlar[ajan] || {};
  // renkler atölyeden: Demir kırmızı-altın + camgöbeği reaktör, X Mansion lacivert-sarı + mor
  const R = { govde: ["#d8343c", "#7a0f16"], halka: "#f2b632", nokta: "#62f0ff", kaide: "#2a1c1c", ...(p.rozet || {}) };
  const yazi = t.rozet || (t.ad || ajan).split(/\s+/).map(s => s[0]).join("").slice(0, 3).toLocaleUpperCase("tr");
  const r = document.createElement("canvas"); r.width = 88; r.height = 112;
  const k = r.getContext("2d");
  // ayak: koyu kaide
  k.fillStyle = R.kaide; k.strokeStyle = "#05070f"; k.lineWidth = 3;
  k.beginPath(); k.moveTo(30, 84); k.lineTo(58, 84); k.lineTo(66, 108); k.lineTo(22, 108); k.closePath(); k.fill(); k.stroke();
  // gövde: disk, halka, ortada küçük ışık noktası
  k.beginPath(); k.arc(44, 44, 40, 0, Math.PI * 2);
  const g = k.createRadialGradient(36, 32, 6, 44, 44, 40);
  g.addColorStop(0, R.govde[0]); g.addColorStop(1, R.govde[1]);
  k.fillStyle = g; k.fill(); k.lineWidth = 4; k.stroke();
  k.beginPath(); k.arc(44, 44, 33, 0, Math.PI * 2); k.strokeStyle = R.halka; k.lineWidth = 4; k.stroke();
  k.fillStyle = R.halka; k.textAlign = "center"; k.textBaseline = "middle";
  k.font = `${yazi.length > 2 ? 24 : 30}px ${BASLIK}`;
  k.lineWidth = 4; k.strokeStyle = "#05070f"; k.strokeText(yazi, 44, 42); k.fillText(yazi, 44, 42);
  k.beginPath(); k.arc(44, 66, 4, 0, Math.PI * 2); k.fillStyle = R.nokta; k.fill();
  return r;
}

// Panel ve çekmecedeki küçük resim: sprite varsa ilk kare, yoksa rozetin resmi (önbellekli)
const rozetAdresi = {};
function ajanResmi(anahtar, atolye = aktifAtolye) {
  if ((spriteVar[atolye] || new Set()).has(anahtar)) {
    const p = ATOLYELER[atolye], klasor = p.galeri ? (zirhOf(anahtar, galeriDurumu(atolye)) || {}).anahtar : anahtar;
    if (klasor) return `${p.sprite}/${klasor}/0.png`;
  }
  const k = `${atolye}:${anahtar}`;
  if (!rozetAdresi[k]) {
    const kareler = kareOnbellek[atolye] && kareOnbellek[atolye][anahtar];
    rozetAdresi[k] = (kareler && kareler[0] instanceof HTMLCanvasElement ? kareler[0] : rozetTuvali(atolye, anahtar)).toDataURL();
  }
  return rozetAdresi[k];
}

// Atölyeyi sahneye kurar: kadro baştan oluşur, geçici sahne durumu sıfırlanır, tema ve paneller değişir.
// Mantıksal durum (kim çalışıyor) bu atölyenin olay günlüğünden baştan okunur (yoklama sıfırlanır).
function atolyeKur(anahtar) {
  aktifAtolye = anahtar; profil = ATOLYELER[anahtar];
  const kareler = kareOnbellek[anahtar] || {};
  ogrenci = null; ogrenciAraniyor = false; sefHalKur(null);
  for (const k of Object.keys(ajanlar)) delete ajanlar[k];
  for (const k of Object.keys(misafirler)) delete misafirler[k];
  ucanlar.length = 0; patlamalar.length = 0; kivilcimlar.length = 0;
  sonTeslim = null; isaretli = null; fareUstunde = null; panelOzeti = "";
  if (profil.galeri) galeri = galeriDurumu(anahtar);
  galeriSifirla();
  for (const [ajan, tanim] of Object.entries(profil.ajanlar)) {
    const z = profil.galeri ? zirhOf(ajan) : null;
    ajanlar[ajan] = {
      anahtar: ajan, ...tanim, x: 0, y: 0, ev: { x: 0, y: 0 }, kareler: kareler[ajan] || [], kare: 0, kareSayac: 0,
      durum: tanim.pasif ? "uyuyor" : "bosta", basladi: null, hataBitis: 0, teslimde: false,
      yol: [], yolSonu: null, ayna: false, balon: null, ikon: null, tasinan: null,
      ip: 0, faz: Math.random() * 6, sonrakiHal: zaman() + rastgele(4, 10), izSayac: 0,
      // galeri atölyesinde zırhsız ajan henüz gelmedi: giyinme sahnesiyle kapıdan girer (galerede boş zırh yoksa rozetle durur)
      zirh: z ? z.ad : "", gelmedi: !!profil.galeri && !z && galeri.zirhlar.some(x => !x.sahip && x.yedek),
    };
  }
  sahneSec(profil.sahne);
  temaKur();
  ekipKur();
  tahta.veri = null; tahta.yazim = null;
}

function sahneSec(anahtar) {
  sahne = SAHNELER[anahtar];
  toplantiSifirla();
  for (const a of Object.values(ajanlar)) {
    const [x, y] = sahne.konum[a.anahtar] || [GEN / 2, YUK / 2];
    a.ev = { x, y }; a.x = x; a.y = y; a.yol = []; a.yolSonu = null; a.teslimde = false; a.tasinan = null;
  }
  if (ogrenci && sahne.egitim) { const [x, y] = sahne.egitim.ogrenci; ogrenci.x = x; ogrenci.y = y; ogrenci.yol = []; }
}

// ---------------------------------------------------------------- durum
const olcek = y => 0.95 + (y - 450) / 450 * 0.3; // derinlik: arkadakiler küçük
// sahne.boy: ajanların çizim ölçeği (Demir'in masaları sık: ajanlar biraz küçük)
const ajanOlcek = y => olcek(y) * (sahne.boy || 1.15);
const basUstu = a => ({ x: a.x, y: a.y - 118 * ajanOlcek(a.y) / 1.15 });
const olayZamani = o => { const t = Date.parse(o.zaman || ""); return Number.isNaN(t) ? Date.now() : t; };

function gorunurDurum(a) {
  if (a.pasif) return "uyuyor";
  if (a.durum === "calisiyor") return Date.now() - a.basladi > SESSIZ_SINIR * 60000 ? "sessiz" : "calisiyor";
  if (a.hataBitis > zaman()) return "hata";
  if (a.teslimde) return "teslim";
  return "bosta";
}
const DURUM_ADI = { bosta: "boşta", calisiyor: "çalışıyor", teslim: "teslimde", hata: "hata verdi",
  uyuyor: "pasif", sessiz: "ses yok" };

function sureYaz(ms) {
  const s = Math.max(0, Math.floor(ms / 1000)), sa = Math.floor(s / 3600), dk = Math.floor(s / 60) % 60;
  const p = n => String(n).padStart(2, "0");
  return sa ? `${sa}:${p(dk)}:${p(s % 60)}` : `${p(dk)}:${p(s % 60)}`;
}

// ---------------------------------------------------------------- efekt yardımcıları
function balon(a, metin, sure = 3) { a.balon = { metin, t0: zaman(), bitis: zaman() + sure }; }
function ikonGoster(a, ad, sure = 2.5) { a.ikon = { ad, bitis: zaman() + sure }; }
function yuru(a, hedefler, sonra) {
  a.yol.push(...hedefler.map(h => ({ ...h }))); a.yolSonu = sonra || null;
  let uzunluk = 0, x = a.x, y = a.y;
  for (const h of a.yol) { uzunluk += Math.hypot(h.x - x, h.y - y); x = h.x; y = h.y; }
  a.yolBitis = zaman() + uzunluk / (a.hiz || HIZ) + 1.5;  // bekçi bu süreyi aşan yürüyüşü tamamlar
}
function ucur(ad, nereden, nereye, sure, sonra, ipAjan = null) {
  ucanlar.push({ ad, a: { ...nereden }, b: { ...nereye }, t0: zaman(), sure, sonra, ipAjan });
}
function patlat(metin, x, y, renk = RENK.sari, sure = 1.3) {
  if (HAREKET_AZ) return;
  patlamalar.push({ metin, x, y, renk, t0: zaman(), sure, aci: rastgele(-0.18, 0.12) });
}
function sars(guc = 7) { if (!HAREKET_AZ) sarsinti = Math.max(sarsinti, guc); }
function parla(renk, sure = 0.6) { flas = { renk, t0: zaman(), sure }; }

// Şef'in elinden ajana uzanan ağ ipi (ikinci dereceden Bezier)
function ipUclari(a) {
  const sef = ajanlar.sef, s1 = olcek(sef.y), s2 = olcek(a.y);
  const p0 = { x: sef.x + 22 * s1, y: sef.y - 76 * s1 }, p2 = { x: a.x, y: a.y - 70 * s2 };
  const kavis = profil.ip.kavis;   // ağ ipi sarkık kavis, Demir'in veri hattı daha gergin
  const k = { x: (p0.x + p2.x) / 2, y: Math.min(p0.y, p2.y) - kavis - Math.hypot(p2.x - p0.x, p2.y - p0.y) * 0.12 * kavis / 70 };
  return [p0, k, p2];
}
function egri([p0, k, p2], t) {
  const u = 1 - t;
  return { x: u * u * p0.x + 2 * u * t * k.x + t * t * p2.x, y: u * u * p0.y + 2 * u * t * k.y + t * t * p2.y };
}

// ---------------------------------------------------------------- olaylar
const METINLER = {
  basladi: a => `${a} işe başladı`,
  bitti: a => `${a} raporunu teslim etti`,
  hata: a => `${a} hata verdi`,
  alarm: a => `${a}: bütünlük alarmı, değişiklik geri alındı`,
  yonlendirdi: () => "Şef mesajı değerlendirip yönlendirdi",
  gorev_ekledi: (_, ay) => `Görev listeye eklendi (${ay})`,
  takvim_onayi: () => "Takvim onayı işlendi",
  oturum_acildi: () => "Görkem Telegram'dan bağlandı",
  oturum_kapandi: () => "Telegram oturumu kapandı",
  yanlis_sifre: () => "Kapıda yanlış şifre denemesi",
  kapi_kilitlendi: () => "Kapı 1 saat kilitlendi",
  dinleyici_basladi: () => "Telegram hattı açıldı",
  dinleyici_kapandi: () => "Telegram hattı kapandı",
  panel_acildi: () => "Görkem Şef paneline girdi",
  panel_dusunuyor: (_, ay) => ay === "sesli" ? "Şef sesli görevi değerlendiriyor" : "Şef görevi değerlendiriyor",
  panel_cevapladi: () => "Şef panelde cevap verdi",
  dinliyor: () => "Şef sesli komutu dinliyor",
  toplanti_basladi: () => "Şef ekibi topladı",
  toplantida: a => `${a} toplantıda`,
  toplanti_bitti: () => "Toplantı hazır",
  zirh_giydi: (a, ay) => `${a} ${(galeri.zirhlar.find(z => z.anahtar === ay) || { ad: ay || "yeni" }).ad} ${terim().giydi}`,
};
// Aynı olay adı bazı ajanlarda başka bir şey anlatır
const OZEL_METIN = {
  "temizlikci:basladi": "Temizlikçi masaları topluyor (bağlam %55, compact)",
  "temizlikci:bitti": "Temizlikçi bitirdi, bağlam ferahladı",
};
const UYARILAR = new Set(["hata", "alarm", "yanlis_sifre", "kapi_kilitlendi"]);
// Ofiste masası olmayan ajanlar yalnızca panelde görünür (avatarı Higgsfield'den üretilince sahneye eklenir)
const MISAFIR_ADLARI = { "arayuz-tasarimcisi": "Arayüz Tasarımcısı", "explore": "Kâşif", "general-purpose": "Genel ajan",
  "plan": "Planlayıcı" };
const adi = anahtar => (profil.ajanlar[anahtar] || { ad: MISAFIR_ADLARI[anahtar] || anahtar || "?" }).ad;

function olayMetni(o) {
  const ozel = OZEL_METIN[`${o.ajan}:${o.olay}`];
  if (ozel) return ozel;
  const f = METINLER[o.olay];
  return f ? f(adi(o.ajan), o.ayrinti) : `${adi(o.ajan)}: ${o.olay}`;
}

// Kanca, türü bilinmeyen alt ajan bitişlerini "sef" diye yazar; Şef'in kendi başla/bitir kaydı yoktur → gürültü.
const gurultu = o => o.ajan === "sef" && (o.olay === "basladi" || o.olay === "bitti");

// Mantıksal durum her zaman HEMEN değişir; animasyon yalnızca süs. Böylece art arda gelen olaylar sırayı bozmaz.
function olayIsle(o, { animasyon = true, simdiZamanli = false } = {}) {
  if (gurultu(o)) return;
  gunlugeEkle(o, animasyon);
  const t = simdiZamanli ? Date.now() : olayZamani(o);
  const ajan = ajanlar[o.ajan] || null;
  if (o.olay === "zirh_giydi") { if (profil.galeri) zirhGiydi(o, ajan, animasyon); return; }
  if (ajan && ajan.gelmedi) ajan.gelmedi = false;   // zırhı gelmeden iş aldı: sahnede görünsün (rozetle)
  if (!ajan && (o.olay === "basladi" || o.olay === "bitti")) {   // misafir alt ajan
    if (o.olay === "basladi") misafirler[o.ajan] = t; else delete misafirler[o.ajan];
    return;
  }
  if (ajan && !ajan.pasif) {
    if (o.olay === "basladi") { ajan.durum = "calisiyor"; ajan.basladi = t; }
    else if (o.olay === "bitti" || o.olay === "hata") {
      if (ajan.durum === "calisiyor") sonTeslim = { ajan: ajan.anahtar, zaman: t, hata: o.olay === "hata" };
      ajan.durum = "bosta"; ajan.basladi = null;
    }
  }
  if (animasyon) canlandir(o, ajan);
  if (o.ajan === "ogretmen" && o.olay === "basladi") setTimeout(() => egitimDenetle(animasyon), animasyon ? 1400 : 0);
}

function canlandir(o, ajan) {
  const sef = ajanlar.sef, kapi = sahne.kapi;
  if (!sef) return;
  // giyinme sahnesindeki ajan yolundan alınmaz: iş başlangıcı/bitişi yalnız ses olarak görünür
  if (ajan && ajan.giyiniyor && (o.olay === "basladi" || o.olay === "bitti")) {
    if (o.olay === "bitti") patlat(profil.bitis[ajan.anahtar] || "TAMAM!", ajan.x, basUstu(ajan).y - 40);
    return;
  }
  switch (o.olay) {
    case "basladi": {
      if (!ajan || ajan === sef || ajan.pasif) break;
      if (ajan.toplanti) {
        // öğretmen sınıfına, temizlikçi süpürme turuna gider; diğerleri Şef'in yanında yerinde çalışır
        if (ajan.anahtar === "ogretmen") toplantidanCik(ajan, true, "Sınıfa geçiyorum");
        else if (ajan.anahtar === "temizlikci") toplantidanCik(ajan, HAREKET_AZ);
        else { yerindeBasla(ajan); break; }
      }
      if (ajan.anahtar === "temizlikci") { temizlikBasla(ajan); break; }   // kod kancası: Şef zarf göndermez
      const kisa = kisaAd(ajan);
      balon(sef, profil.gorevSozu(kisa), 2.2);
      const el = ipUclari(ajan)[0];
      patlat(profil.gorevSesi, el.x - 10, el.y - 40, profil.gorevSesiRenk, 1.0);
      setTimeout(() => ucur("zarf", null, null, 0.9, () => {
        balon(ajan, profil.cevapSozu[ajan.anahtar] || profil.cevapVarsayilan, 2); ikonGoster(ajan, "ampul", 1.6);
      }, ajan), 380);
      break;
    }
    case "bitti": {
      if (!ajan || ajan === sef || ajan.pasif) break;
      if (ajan.anahtar === "ogretmen") { mezuniyet(); break; }
      if (ajan.anahtar === "temizlikci") { temizlikBitir(ajan); break; }
      const ses = profil.bitis[ajan.anahtar] || "TAMAM!", sesRengi = profil.bitisRenk[ajan.anahtar] || RENK.sari;
      if (ajan.anahtar === "proje-mimari" && sahne.tahta) setTimeout(tahtaYukle, 1500);   // mimar bitince karar yazılmış olabilir
      if (ajan.toplanti) {   // zaten Şef'in yanında: teslim yürüyüşü yok, raporu yerinde verir
        balon(ajan, "Rapor hazır", 2); ikonGoster(ajan, "rapor", 2);
        patlat(ses, sef.x, basUstu(sef).y - 40, sesRengi);
        ikonGoster(sef, "onay", 2); setTimeout(() => balon(sef, "Teşekkürler", 1.8), 900);
        ajan.toplanti.serbest = zaman() + 3;
        break;
      }
      // Demir Atölye: rapor Şef'e taşınmaz, tartışma masasına bırakılır; ekip masada toplanır
      if (profil.teslim === "masa" && sahne.tartisma) {
        ajan.tasinan = "rapor";
        const m = sahne.tartisma.merkez;
        const vardi = () => {
          ajan.tasinan = null; ikonGoster(ajan, "rapor", 2);
          patlat(ses, m.x, m.y - 150, sesRengi);
          if (sef.masada) { ikonGoster(sef, "onay", 2); setTimeout(() => balon(sef, "Masaya koy, bakalım", 1.8), 700); }
          if (ajan.toplanti) ajan.toplanti.serbest = zaman() + 3;
        };
        if (toplantiyaCagir(ajan, (profil.teslimSozu || {})[ajan.anahtar] || "Rapor masada", vardi)) break;
        ajan.tasinan = null;   // masa doluysa klasik teslim
      }
      ajan.teslimde = true; ajan.tasinan = "rapor"; ajan.teslimSiniri = zaman() + 15;
      const hedef = { x: sef.x + (ajan.ev.x < sef.x ? -95 : 95), y: sef.y + 28 };
      yuru(ajan, [hedef], () => {
        ajan.tasinan = null; balon(ajan, "Rapor hazır", 1.8);
        patlat(ses, sef.x, basUstu(sef).y - 40, sesRengi);
        ikonGoster(sef, "onay", 2); balon(sef, "Teşekkürler", 1.8);
        setTimeout(() => yuru(ajan, [{ ...ajan.ev }], () => { ajan.teslimde = false; }), 1100);
      });
      break;
    }
    case "hata":
      if (!ajan) break;
      if (ajan === sef) sefHalKur(null);
      ajan.hataBitis = zaman() + 6; ikonGoster(ajan, "alarm", 5); balon(ajan, "Bir sorun çıktı", 3);
      patlat("HATA!", ajan.x, basUstu(ajan).y - 50, RENK.hata); sars(6); parla("rgba(255,60,70,.28)");
      break;
    case "alarm":
      for (const a of Object.values(ajanlar)) ikonGoster(a, "alarm", 3);
      balon(sef, "Bütünlük alarmı! Geri aldım.", 3.5);
      patlat("ALARM!", GEN / 2, 200, RENK.hata, 1.8); sars(10); parla("rgba(255,40,50,.35)", 1);
      break;
    case "yonlendirdi":
      ikonGoster(sef, "ampul", 2); balon(sef, "Değerlendiriyorum…", 2);
      break;
    case "gorev_ekledi":
      ikonGoster(sef, "rapor", 2.2); balon(sef, "Görev listeye yazıldı", 2.2);
      break;
    case "takvim_onayi":
      ikonGoster(sef, "onay", 2.5); balon(sef, "Takvime eklendi", 2.2);
      break;
    case "oturum_acildi":
      ucur("ucak", kapi, basUstu(sef), 1.3, () => { balon(sef, "Hoş geldin Görkem", 2.5); });
      patlat("MERHABA!", kapi.x + 40, kapi.y - 150, RENK.sari);
      break;
    case "oturum_kapandi":
      ucur("ucak", basUstu(sef), kapi, 1.3); balon(sef, "Görüşürüz Görkem", 2);
      break;
    case "yanlis_sifre":
      patlat("DUR!", kapi.x + 30, kapi.y - 140, RENK.hata); balon(sef, "Yanlış şifre!", 2); sars(5);
      break;
    case "kapi_kilitlendi":
      patlat("KİLİT!", kapi.x + 30, kapi.y - 140, RENK.hata, 2.2); balon(sef, "Kapıyı kilitledim, Görkem'e alarm!", 4);
      sars(8); parla("rgba(255,40,50,.3)", 0.9);
      break;
    case "dinleyici_basladi":
      patlat("HAT AÇIK!", kapi.x + 40, kapi.y - 150, RENK.sari); balon(sef, "Telegram hattı açık", 2.5);
      break;
    case "dinleyici_kapandi":
      balon(sef, "Telegram hattı kapandı", 2.5);
      break;
    // Şef paneli: Görkem uygulamadan doğrudan konuşuyor
    case "panel_acildi":
      patlat("GİZLİ HAT!", sef.x, basUstu(sef).y - 50, RENK.sari); parla("rgba(255,212,71,.18)", 0.5);
      balon(sef, "Seni dinliyorum Görkem", 2.6);
      break;
    case "dinliyor":
      sefHalKur("dinliyor");
      break;
    case "panel_dusunuyor":
      sefHalKur("dusunuyor", o.ayrinti === "sesli");
      break;
    case "panel_cevapladi":
      if (!sefHal || sefHal.tur !== "konusuyor") sefHalKur(null);   // sesli cevap başladıysa dalgalar kalır
      patlat("CEVAP!", sef.x, basUstu(sef).y - 46, RENK.kagit, 1.1); ikonGoster(sef, "onay", 2);
      break;
    // Ekip toplantısı (betikler/toplanti.py): katılımcılar "toplantida" olayıyla Şef'in yanına gelir
    case "toplanti_basladi":
      toplanti.ekipBitis = 0; toplanti.dagil = false;
      balon(sef, o.ayrinti === "zamanlayici" ? "Toplantı saati, ekip!" : "Ekip, toplantıya!", 2.2);
      ikonGoster(sef, "rapor", 3); patlat("TOPLANTI!", sef.x, basUstu(sef).y - 46, RENK.sari, 1.2);
      break;
    case "toplantida":
      if (!ajan || ajan === sef) break;
      if (ajan.toplanti) balon(ajan, "Raporum hazır", 1.8);
      else if (!toplantiyaCagir(ajan, "Raporum hazır")) balon(ajan, "Masamdan dinliyorum", 2);   // yuvalar dolu
      break;
    case "toplanti_bitti":
      // sunum kapanınca ya da 60 sn sonra dağılırlar (toplantiDenetle)
      toplanti.ekipBitis = zaman() + 60;
      balon(sef, "Toplantı hazır, Görkem", 2.4); ikonGoster(sef, "rapor", 3);
      break;
  }
}

// ---------------------------------------------------------------- Şef'in panel hali
// Şef panelde dinlerken/düşünürken başının üstünde kalıcı balon ve ikon taşır; cevap gelince kalkar.
// Bekçi süre aşımı: cevap olayı kaçarsa (uygulama yeniden açıldı vb.) 10 dk sonra kendiliğinden kalkar.
let sefHal = null;   // { tur: "dinliyor" | "dusunuyor" | "konusuyor", sesli, bitis }
function sefHalKur(tur, sesli = false) {
  const sef = ajanlar.sef;
  if (!tur) { sefHal = null; if (sef) sef.yaziyor = false; return; }
  if (sefHal && sefHal.tur === tur) { sefHal.bitis = zaman() + 600; return; }
  sefHal = { tur, sesli, bitis: zaman() + 600, t0: zaman() };
  if (sef) sef.yaziyor = tur === "dusunuyor";   // düşünürken kareler oynar
}
const SEF_HAL_METNI = { dinliyor: "Dinliyorum", dusunuyor: "Düşünüyorum", konusuyor: "♪ Anlatıyorum" };

// ---------------------------------------------------------------- eğitim sahnesi
const guzelAd = k => MISAFIR_ADLARI[k] || (profil.ajanlar[k] ? profil.ajanlar[k].ad
  : k.split("-").filter(Boolean).map(w => w[0].toLocaleUpperCase("tr") + w.slice(1)).join(" "));

async function ogrenciAdiAl() {
  if (DEMO) return "belge-ozetleyici";
  const a = api();
  if (!a || typeof a.egitim !== "function") return "";
  try { return (await a.egitim()).ogrenci || ""; } catch (_) { return ""; }
}

// Öğretmen çalışıyorsa öğrencisini sahneye getirir; çalışmıyorsa sahneyi toplar. 3 sn'de bir ve olaylarda çağrılır.
async function egitimDenetle(animasyon = true) {
  const og = ajanlar.ogretmen;
  if (!og) return;
  const egitimde = og.durum === "calisiyor" && gorunurDurum(og) === "calisiyor";
  if (!egitimde) {
    if (ogrenci && !ogrenci.mezun) ogrenciGonder(false);
    return;
  }
  if (ogrenci || ogrenciAraniyor) return;
  ogrenciAraniyor = true;
  const ad = await ogrenciAdiAl();
  ogrenciAraniyor = false;
  if (!ad || ogrenci || og.durum !== "calisiyor") return;
  const [ox, oy] = sahne.egitim.ogrenci;
  const varOlan = Object.hasOwn(ajanlar, ad) && ad !== "ogretmen" ? ajanlar[ad] : null;
  if (varOlan) {   // yeniden eğitim: ajan kendi masasından (ya da toplantıdan) kalkıp gelir
    if (varOlan.toplanti) { toplantidanCik(varOlan, false); varOlan.yol = []; varOlan.yolSonu = null; }
    ogrenci = varOlan; varOlan.egitimde = true; varOlan.yaziyor = false;
  } else {         // yeni ajan: çaylak kostümüyle kapıdan girer
    ogrenci = {
      anahtar: ad, ad: `${guzelAd(ad)} (çaylak)`, is: "Öğretmenden eğitim alıyor", kareler: caylakKareleri,
      x: sahne.kapi.x, y: sahne.kapi.y, ev: { x: ox, y: oy }, kare: 0, kareSayac: 0, durum: "bosta", basladi: null,
      hataBitis: 0, teslimde: false, yol: [], yolSonu: null, ayna: false, balon: null, ikon: null, tasinan: null,
      ip: 0, faz: Math.random() * 6, sonrakiHal: Infinity, izSayac: 0, egitimde: true, caylak: true,
    };
  }
  const yerlestir = () => { ogrenci.ayna = ogrenci.x > og.x; og.ayna = og.x > ogrenci.x; ogrenci.yaziyor = true; };
  if (!animasyon || HAREKET_AZ) { ogrenci.x = ox; ogrenci.y = oy; yerlestir(); return; }
  balon(og, `Hoş geldin ${guzelAd(ad).split(" ")[0]}!`, 2.4);
  yuru(ogrenci, [{ x: ox, y: oy }], () => { yerlestir(); balon(ogrenci, "Derse hazırım", 1.8); });
}

function mezuniyet() {
  const og = ajanlar.ogretmen;
  if (!ogrenci) { if (og) { patlat("MEZUN!", og.x, basUstu(og).y - 40, RENK.sari); balon(og, "Eğitim kaydı hazır", 2); } return; }
  ogrenci.mezun = true; ogrenci.yaziyor = false;
  patlat("MEZUN!", ogrenci.x, basUstu(ogrenci).y - 46, RENK.sari, 1.6); parla("rgba(255,212,71,.22)", 0.7);
  if (og) { balon(og, "Sınavı geçtin!", 2); ikonGoster(og, "onay", 2); }
  ikonGoster(ogrenci, "rapor", 3); balon(ogrenci, "Diplomam!", 1.8);
  setTimeout(() => ogrenciGonder(true), 1600);
}

// Öğrenci yerine döner: var olan ajan masasına; çaylak Şef'e kendini tanıtıp kapıdan çıkar (masası henüz yok)
function ogrenciGonder(animasyon) {
  const o = ogrenci; if (!o) return;
  const bitir = () => {
    o.egitimde = false; o.yaziyor = false; o.mezun = false; o.ayna = false;
    if (ajanlar.ogretmen) ajanlar.ogretmen.ayna = false;
    if (ogrenci === o) ogrenci = null;
  };
  if (!animasyon || HAREKET_AZ) { if (!o.caylak) { o.x = o.ev.x; o.y = o.ev.y; o.yol = []; } bitir(); return; }
  o.yaziyor = false;
  if (!o.caylak) { yuru(o, [{ ...o.ev }], bitir); return; }
  const sef = ajanlar.sef;
  o.tasinan = "rapor";
  yuru(o, [{ x: sef.x + 95, y: sef.y + 28 }], () => {
    o.tasinan = null; balon(o, "Göreve hazırım!", 1.8); balon(sef, "Aramıza hoş geldin", 1.8);
    setTimeout(() => yuru(o, [{ ...sahne.kapi }], bitir), 1500);
  });
}

// ---------------------------------------------------------------- temizlikçi: masa masa süpürme turu
// Bağlam %55'e dolunca kanca "temizlikci basladi" yazar; temizlikçi masaları sırayla dolaşır, her masada süpürür.
// Mantıksal durum (çalışıyor) olayla hemen değişir; tur yalnızca süs. "bitti" gelince TERTEMİZ! ve masaya dönüş.
const TEMIZLIK_SOZLERI = ["Toparlıyorum", "Burası da tamam", "Eski notlar arşive", "Bir toz daha…", "Masa ferah"];
const TESEKKUR = ["Sağ ol!", "Ferahladı", "Tertemiz oldu"];

function temizlikBasla(t) {
  if (t.temizlikte) return;
  t.temizlikte = true; t.durak = 0;
  balon(t, "Toparlıyorum", HAREKET_AZ ? 4 : 2.2); ikonGoster(t, "cark", 1.8);
  if (HAREKET_AZ) return;   // azaltılmış harekette masasında kalır
  patlat("SÜPÜR!", t.x, basUstu(t).y - 44, RENK.kagit, 1.0);
  setTimeout(() => temizlikSonrakiMasa(t), 900);
}

// Durak listesi her seferinde yeniden kurulur: sahne değişse de masalar doğru kalır
function temizlikDuraklari(t) {
  return Object.values(ajanlar).filter(x => x !== t).sort((p, q) => p.ev.x - q.ev.x)
    .map(x => ({ sahibi: x, x: Math.min(GEN - 40, x.ev.x + 64), y: Math.min(YUK - 50, x.ev.y + 26) }));
}

function temizlikSonrakiMasa(t) {
  if (!t.temizlikte) return;
  const duraklar = temizlikDuraklari(t);
  if (!duraklar.length) return;
  const d = duraklar[t.durak % duraklar.length]; t.durak++;
  yuru(t, [{ x: d.x, y: d.y }], () => {
    if (!t.temizlikte) return;
    t.supuruyor = zaman() + 1.6; t.ayna = d.sahibi.ev.x < t.x;   // masaya dönük süpürür
    if (t.durak % 2) balon(t, sec(TEMIZLIK_SOZLERI), 1.5);
    setTimeout(() => {
      if (!t.temizlikte) return;
      kivilcimlar.push({ metin: "✓", x: d.sahibi.ev.x, y: d.sahibi.ev.y - 70, t0: zaman(), sure: 1.2, v: 30, renk: RENK.sari });
      if (gorunurDurum(d.sahibi) === "bosta" && Math.random() < 0.35) balon(d.sahibi, sec(TESEKKUR), 1.4);
      temizlikSonrakiMasa(t);
    }, 1700);
  });
}

function temizlikBitir(t, gosteri = true) {
  t.temizlikte = false; t.supuruyor = 0; t.yol = []; t.yolSonu = null;
  if (gosteri) {
    patlat(BITIS_SESI.temizlikci, t.x, basUstu(t).y - 46, RENK.sari, 1.6); parla("rgba(200,240,255,.22)", 0.7);
    balon(t, "Bağlam ferahladı", 2);
    for (let i = 0; i < 14 && !HAREKET_AZ; i++) {
      kivilcimlar.push({ metin: sec(["*", "+", "✦"]), x: t.x + rastgele(-120, 120), y: t.y - rastgele(20, 150),
        t0: zaman() + i * 0.03, sure: 1.3, v: rastgele(10, 30), renk: RENK.kagit });
    }
  }
  if (HAREKET_AZ || !gosteri) { t.x = t.ev.x; t.y = t.ev.y; t.ayna = false; return; }
  setTimeout(() => { if (!t.temizlikte) yuru(t, [{ ...t.ev }]); }, 1200);
}

// ---------------------------------------------------------------- toplantı: konu bir ajanı ilgilendirince Şef'in yanına gelir
// Yalnızca sahne, 0 token. İki tetik: Görkem'in panel mesajındaki anahtar kelime (anında) ve akıştaki Agent/Task aracı
// (kesin). Yuva mantıksal olarak hemen ayrılır; yürüyüş süstür, yarım kalırsa bekçi tamamlar.
// Yuvalar Şef'in masasına göre: sol, sağ, sol-ön, sağ-ön. Fazlası gelmez.
const TOPLANTI_YUVALARI = [{ dx: -125, dy: 8 }, { dx: 125, dy: 8 }, { dx: -80, dy: 82 }, { dx: 80, dy: 82 }];
const toplanti = { uyeler: [null, null, null, null], dagil: false, zaman: 0, ekipBitis: 0 };
const toplantiVar = () => toplanti.uyeler.some(Boolean);

// Kalıp kelime başında aranır, ek alabilir ("mail" → "mailleri", "e-posta"). Boşlukla biten kalıp tam kelimedir.
// "eğitim" bilerek yok: Görkem'in eğitim programı (Persona) öğretmeni çağırmasın; yalnız "eğit" fiili çağırır.
const KONU_KALIPLARI = {
  "posta-analist": ["mail", "posta", "persona", "gelen kutu"],
  "posta-eleyici": ["ayıkla", "önemsiz mail", "önemsiz posta", "ele ", "elesin", "eleyip", "eleyici"],
  "arastirma-izci": ["haber", "gündem", "araştır", "robot", "uzay", "makale", "trend", "gelişme", "yapay zeka"],
  "sosyal-izci": ["twitter", "linkedin", "sosyal medya", "x.com", "tweet", "incele"],
  "tasarruf-denetcisi": ["token", "maliyet", "tasarruf", "harcama"],
  "test-muhendisi": ["test"],
  "kalite-kontrolcu": ["commit", "kalite", "onay", "denetim", "denetle", "güvenlik"],
  "arayuz-tasarimcisi": ["arayüz", "tasarım", "ofis", "panel", "animasyon", "görsel", "uygulama", "ekran"],
  "ogretmen": ["yeni ajan", "ajan oluştur", "ajan ekle", "ajanı eğit", "eğit ", "eğitsin"],
  "temizlikci": ["compact", "bağlam", "temizle"],
};
// Demir Atölye: konu tartışma masasına kimi çağırır
const DEMIR_KONU_KALIPLARI = {
  "proje-izci": ["proje", "aday", "benzer", "fikir"],
  "arastirmaci": ["makale", "araştır", "github", "veri sayfa", "literatür", "kaynak"],
  "mekanik-donanim": ["motor", "mekanizma", "aktüatör", "sensör", "bom", "malzeme", "donanım", "redüktör", "güç"],
  "elektronik": ["elektronik", "devre", "pcb", "sürücü", "lehim", "voltaj", "akım", "batarya", "sensör", "güç elektroni"],
  "yazilim-yz": ["ros", "yazılım", "gömülü", "kontrol", "algıla", "yapay zeka", "öğrenme", "kamera"],
  "seytanin-avukati": ["risk", "maliyet", "neden olmaz", "itiraz", "bütçe", "zayıf"],
  "proje-mimari": ["proje dosya", "mimari", "yol harita", "gereksinim", "test planı", "plan"],
};
const desenle = kaliplar => Object.entries(kaliplar)
  .map(([ajan, liste]) => [ajan, liste.map(k => new RegExp(`(?<![\\p{L}\\p{N}])${k}`, "u"))]);
const KONU_DESENLERI = desenle(KONU_KALIPLARI);
ATOLYELER.orumcek.konu = KONU_DESENLERI;
ATOLYELER.demir.konu = desenle(DEMIR_KONU_KALIPLARI);
// gelirken alanına özgü söz (Agent aracıyla çağrılan "Buradayım" der)
const TOPLANTI_SOZU = { "posta-eleyici": "Ayıklamaya hazırım", "posta-analist": "Gelen kutusu bende",
  "arastirma-izci": "Gündem bende", "sosyal-izci": "Akışlar bende", "tasarruf-denetcisi": "Hesap kitap bende",
  "test-muhendisi": "Testler hazır", "kalite-kontrolcu": "Son kapı bende", "ogretmen": "Yeni öğrenci mi?",
  "arayuz-tasarimcisi": "Pikseller bende", "temizlikci": "Toparlarım" };

// Mesajı ilgilendirdiği ajanlara çevirir; ilk geçen önce gelir
function konudakiAjanlar(metin) {
  const m = ` ${String(metin || "").toLocaleLowerCase("tr").replace(/â/g, "a").replace(/î/g, "i").replace(/û/g, "u")
    .replace(/\s+/g, " ")} `;
  const bulunan = [];
  for (const [ajan, desenler] of profil.konu || []) {
    const yerler = desenler.map(d => m.search(d)).filter(i => i >= 0);
    if (yerler.length) bulunan.push([Math.min(...yerler), ajan]);
  }
  return bulunan.sort((p, q) => p[0] - q[0]).map(x => x[1]);
}

// Yuvaların sahnedeki yeri: tartışma masası olan sahnede masanın koltukları, yoksa Şef'in masasına göre dört yuva
function yuvaKonumlari() {
  const sef = ajanlar.sef;
  if (sahne.tartisma) {
    const m = sahne.tartisma.merkez;
    return sahne.tartisma.yuvalar.map(y => ({ x: y.x, y: y.y, sagda: y.x > m.x }));
  }
  return TOPLANTI_YUVALARI.map(y => ({ x: sef.ev.x + y.dx, y: sef.ev.y + y.dy, sagda: y.dx > 0 }));
}

function toplantiyaCagir(a, soz, vardi = null) {
  const sef = ajanlar.sef;
  if (!sef || !a || a === sef || a.toplanti || a.egitimde || a.temizlikte || a.teslimde || a === ogrenci
    || a.gelmedi || a.giyiniyor) return false;
  const yuvalar = yuvaKonumlari();
  // masası Şef'in solundaysa sol yuvalar önce: yollar çaprazlanmaz. Tartışma masasında en yakın boş koltuk.
  const sira = sahne.tartisma
    ? yuvalar.map((y, k) => k).sort((p, q) => Math.hypot(yuvalar[p].x - a.ev.x, yuvalar[p].y - a.ev.y)
      - Math.hypot(yuvalar[q].x - a.ev.x, yuvalar[q].y - a.ev.y))
    : a.ev.x < sef.ev.x ? [0, 2, 1, 3] : [1, 3, 0, 2];
  const i = sira.find(k => !toplanti.uyeler[k]);
  if (i === undefined) return false;
  const y = yuvalar[i], hedef = { x: y.x, y: y.y };
  toplanti.uyeler[i] = a; a.toplanti = { yuva: i, serbest: 0 };
  toplanti.dagil = false; toplanti.zaman = 0; toplanti.sessiz = 0;
  if (sahne.tartisma) sefMasayaGec();
  const yerles = () => {
    if (!a.toplanti || a.toplanti.yuva !== i) return;
    a.ayna = y.sagda; a.hiz = null;   // hepsi Şef'e (masada: masanın ortasına) dönük
    balon(a, soz, 2.4);
    if (vardi) vardi();
  };
  a.yol = []; a.yolSonu = null;
  if (HAREKET_AZ) { a.x = hedef.x; a.y = hedef.y; yerles(); return true; }
  if (a.pasif) { a.hiz = 110; balon(a, "Hı? Geliyorum…", 1.8); }   // pasif ajan uykulu, ağır adımlarla
  yuru(a, [hedef], yerles);
  return true;
}

// Yuva hemen boşalır; dönüş yürüyüşü gecikmeli olabilir (sırayla dağılsınlar). Bu arada yeniden çağrılırsa dönmez.
function toplantidanCik(a, eveDon, soz = "", gecikme = 0) {
  const t = a.toplanti; if (!t) return;
  if (toplanti.uyeler[t.yuva] === a) toplanti.uyeler[t.yuva] = null;
  a.toplanti = null;
  if (sahne.tartisma && !toplantiVar()) setTimeout(sefMasadanDon, gecikme + 700);
  if (!eveDon) { a.hiz = null; return; }
  const git = () => {
    if (a.toplanti || a.egitimde || a.temizlikte) return;
    if (soz) balon(a, soz, 1.8);
    a.yol = []; a.yolSonu = null;
    if (HAREKET_AZ) { a.x = a.ev.x; a.y = a.ev.y; a.ayna = false; a.hiz = null; return; }
    yuru(a, [{ ...a.ev }], () => { a.hiz = null; });
  };
  if (gecikme) setTimeout(git, gecikme); else git();
}

// Panel mesajı gönderilirken: konu kimi ilgilendiriyorsa gelir. İşi süren ajan masasından ayrılmaz.
function konuToplantisi(metin) {
  const sef = ajanlar.sef; if (!sef) return 0;
  const gelen = [];
  for (const k of konudakiAjanlar(metin)) {
    const a = ajanlar[k];
    if (!a || a.toplanti) continue;
    if (a.durum === "calisiyor") { balon(a, "Masamdan dinliyorum", 1.8); continue; }
    if (toplantiyaCagir(a, (profil.toplantiSozu || TOPLANTI_SOZU)[k] || "Buradayım")) gelen.push(a);
  }
  if (gelen.length === 1) balon(sef, `${kisaAd(gelen[0])}, ${sahne.tartisma ? "masaya" : "yanıma gel"}`, 1.8);
  else if (gelen.length > 1) balon(sef, "Ekip, toplanın!", 1.8);
  return gelen.length;
}

// Toplantıdaki ajana iş verildi: masaya dönüp zarf beklemez, yerinde çalışır
function yerindeBasla(a) {
  balon(ajanlar.sef, `${kisaAd(a)}, iş sende`, 1.8);
  a.toplanti.serbest = 0;
  setTimeout(() => { balon(a, "Hemen başlıyorum", 1.8); ikonGoster(a, "ampul", 1.6); }, 400);
}

// Dağılma isteği: panel cevabı bitti, Durdur'a basıldı ya da gönderim reddedildi.
function toplantiBitir() { if (toplantiVar()) { toplanti.dagil = true; toplanti.zaman = 0; } }

// Bekçi her saniye çağırır: Şef susunca ~3 sn sonra çalışmayan üyeler "Görüşürüz" deyip sırayla döner.
// Çalışan üye işini bitirene (ve "Rapor hazır" balonu okunana) kadar kalır.
function toplantiDenetle() {
  // ekip toplantısı bitti: sunum açık değilse 60 sn sonra, açık kaldıysa en geç 5 dk sonra dağıl
  const ekipSure = toplanti.ekipBitis && zaman() > toplanti.ekipBitis;
  if (ekipSure && (!sunum.acik || zaman() > toplanti.ekipBitis + 240)) { toplanti.ekipBitis = 0; toplantiBitir(); }
  // tartışma masası: oturum panelden değil terminalden de sürebilir; masada kimse çalışmıyor ve Şef susuyorsa
  // 25 sn sonra tartışma biter (yoksa ekip sonsuza dek masada kalır)
  if (sahne.tartisma && toplantiVar() && !toplanti.dagil) {
    const sakin = !Object.values(ajanlar).some(a => a.durum === "calisiyor") && !sohbet.calisiyor
      && !sohbet.gonderiliyor && konusma.hal === "yok";
    if (!sakin) toplanti.sessiz = 0;
    else if (!toplanti.sessiz) toplanti.sessiz = zaman() + 25;
    else if (zaman() > toplanti.sessiz) { toplanti.sessiz = 0; toplantiBitir(); }
  }
  if (!toplanti.dagil) return;
  const uyeler = toplanti.uyeler.filter(Boolean);
  if (!uyeler.length) { toplanti.dagil = false; toplanti.zaman = 0; return; }
  if (sohbet.calisiyor || sohbet.gonderiliyor || konusma.hal !== "yok") { toplanti.zaman = 0; return; }
  const simdi = zaman();
  if (!toplanti.zaman) { toplanti.zaman = simdi + 3; return; }
  if (simdi < toplanti.zaman) return;
  let sira = 0;
  for (const a of uyeler) {
    if (a.durum === "calisiyor" || simdi < (a.toplanti.serbest || 0)) continue;
    toplantidanCik(a, true, "Görüşürüz", HAREKET_AZ ? 0 : sira++ * 350);
  }
}

function toplantiSifirla() {
  toplanti.uyeler = new Array(sahne.tartisma ? sahne.tartisma.yuvalar.length : TOPLANTI_YUVALARI.length).fill(null);
  toplanti.dagil = false; toplanti.zaman = 0; toplanti.ekipBitis = 0; toplanti.sessiz = 0;
  for (const a of Object.values(ajanlar)) { a.toplanti = null; a.hiz = null; a.masada = false; }
}

// Tartışma masası (Demir Atölye): ilk üye gelince Şef masanın başına geçer; son üye kalkınca tahtaya uğrayıp
// kararı yazar, masasına döner. Yalnızca sahne; mantıksal durum etkilenmez.
function sefMasayaGec() {
  const sef = ajanlar.sef; if (!sef || sef.masada || !sahne.tartisma) return;
  sef.masada = true;
  const h = sahne.tartisma.sef;
  if (HAREKET_AZ) { sef.x = h.x; sef.y = h.y; sef.yol = []; return; }
  balon(sef, "Masaya, ekip!", 1.8);
  yuru(sef, [{ ...h }], () => { sef.ayna = false; });
}
function sefMasadanDon() {
  const sef = ajanlar.sef; if (!sef || !sef.masada || toplantiVar()) return;
  sef.masada = false;
  if (HAREKET_AZ || !sahne.tahta) { sef.x = sef.ev.x; sef.y = sef.ev.y; sef.yol = []; return; }
  const t = sahne.tahta, onu = t.onu ? { ...t.onu } : { x: t.x + t.w * 0.72, y: t.y + t.h + 96 };
  yuru(sef, [onu], () => {
    if (sef.masada) return;
    balon(sef, "Kararı tahtaya yazıyorum", 2.2); sef.yaziyor = true;
    tahta.parilti = zaman() + 2;
    setTimeout(() => {
      if (sef.masada) return;
      sef.yaziyor = !!(sefHal && sefHal.tur === "dusunuyor");
      yuru(sef, [{ ...sef.ev }]);
      tahtaYukle();
    }, 2000);
  });
}

// ---------------------------------------------------------------- giyinme sahnesi (zirh_giydi olayı)
// Ajan kapıdan zırhsız silüet olarak girer, zırhının vitrinine yürür; vitrin açılır, zırh platforma uçar; ajan
// platforma çıkar, robot kollar kıvılcımlarla parça parça takar (kare aşağıdan yukarı açılır), HUD yazısı yanar,
// ajan masasına yürür. ~5 sn. Birden çok yeni ajan sırayla giyinir. Azaltılmış harekette yerinde belirir + HUD.
const ZIRH_ADIM = 430;     // giyinme yürüyüşü (px/sn): normal yürüyüşün iki katı, sahne kısa kalsın
const ZIRH_PARCA = 5;      // bot, bacak, gövde, kollar, kask
const ZIRH_GIYIM = 1.5;    // sn: robot kolların takma süresi

function galeriSifirla() {
  galeri.aktif = null; galeri.kuyruk = []; galeri.hud = null;
  for (const z of galeri.zirhlar) z.gorunum = z.sahip ? "bos" : "vitrin";
  if (!profil.galeri) return;
  const bosVar = galeri.zirhlar.some(x => !x.sahip && x.yedek), kareler = kareOnbellek[aktifAtolye] || {};
  for (const a of Object.values(ajanlar)) {
    a.giyiniyor = false; a.siluet = false; a.giyimT0 = 0; a.hiz = null;
    a.gelmedi = !zirhOf(a.anahtar) && bosVar;
    if (kareler[a.anahtar]) a.kareler = kareler[a.anahtar];
  }
}

// zırhın sahnedeki yeri: yer "vitrin" olanlar sırayla 11 vitrinde, "platform" olan giyinme platformunda; yeri olmayan
// (ekip zırhı) yalnız ajanın üstünde görünür
function zirhYeri(z) {
  const v = sahne.vitrinler, p = sahne.platform;
  if (!v || !z) return null;
  if (z.yer === "vitrin") return z.sira >= 0 && z.sira < v.length ? { ...v[z.sira], vitrin: true } : null;
  return z.yer === "platform" && p ? { x: p.x, y: p.y, ust: p.y - 140, vitrin: false } : null;
}

// Olay: sahiplik hemen değişir (kart, panel avatarı); sahne kuyruğa girer. Açılıştaki geçmiş olaylar sahnesiz işlenir.
function zirhGiydi(o, ajan, animasyon) {
  const z = galeri.zirhlar.find(x => x.anahtar === o.ayrinti);
  if (!z) return;
  for (const x of galeri.zirhlar) if (x !== z && x.sahip === o.ajan) { x.sahip = null; x.gorunum = "vitrin"; }
  const sahneli = animasyon && ajan && sahne.vitrinler && z.gorunum !== "bos";
  z.sahip = o.ajan;
  if (DEMO) demoZirh.atanan[z.anahtar] = o.ajan;
  galeriEsle(aktifAtolye);
  ekipDenetimiGoster(sonDenetim);
  if (!sahneli) {
    z.gorunum = "bos";
    if (ajan && !ajan.giyiniyor) { ajan.gelmedi = false; ajan.siluet = false; }
    return;
  }
  if (galeri.kuyruk.some(k => k.ajan === ajan) || (galeri.aktif && galeri.aktif.ajan === ajan)) return;
  ajan.gelmedi = true;   // sırası gelene kadar sahnede yok
  galeri.kuyruk.push({ ajan, zirh: z });
  if (!galeri.aktif) giyinmeSiradaki();
}

function giyinmeSiradaki() {
  galeri.aktif = null;
  const is = galeri.kuyruk.shift(); if (!is) return;
  const { ajan: a, zirh: z } = is;
  if (ajanlar[a.anahtar] !== a) { giyinmeSiradaki(); return; }   // atölye değişti: eski nesne
  const i = galeri.zirhlar.indexOf(z), yer = zirhYeri(z), sef = ajanlar.sef;
  // platform yoksa (X Mansion) ajan dolabın önünde giyinir: kostüm uçmaz, ışık halkası aşağıdan yukarı çıkar
  const p = sahne.platform || (yer && yer.vitrin ? { x: yer.x + 16, y: Math.min(YUK - 40, yer.y + 104) } : null);
  const g = galeri.aktif = { ajan: a, zirh: z, i, faz: "giris", t0: zaman() };
  const surdu = () => galeri.aktif === g;
  const hud = `${kisaZirh(z.ad).toLocaleUpperCase("en")} · ${`${a.ad} · ${profil.hudSozu || "çevrimiçi"}`.toLocaleUpperCase("tr")}`;
  const isik = profil.galeriRenk || "98,240,255";
  const k = zirhKareleri[z.anahtar];
  if (k && k.length) a.kareler = k;
  a.gelmedi = false; a.giyiniyor = true; a.siluet = true; a.giyimT0 = 0; a.kare = 0;
  a.yol = []; a.yolSonu = null; a.teslimde = false; a.tasinan = null; a.balon = null;
  if (HAREKET_AZ || !yer || !p) {   // kısa geçiş: masasında belirir, HUD okunur
    z.gorunum = "bos"; a.siluet = false; a.giyiniyor = false; a.x = a.ev.x; a.y = a.ev.y;
    galeri.hud = { metin: hud, x: a.ev.x, y: a.ev.y - 150, t0: zaman(), sure: 3.2 };
    giyinmeSiradaki();
    return;
  }
  a.x = sahne.kapi.x; a.y = sahne.kapi.y; a.hiz = ZIRH_ADIM;
  if (sef && !sef.balon && !sefHal) balon(sef, `Hoş geldin ${kisaAd(a)}!`, 2);
  const platformaCik = () => { if (surdu()) yuru(a, [{ x: p.x, y: p.y }], () => { if (surdu()) giy(); }); };
  const giy = () => {
    g.faz = "giy"; z.gorunum = "bos"; a.ayna = false; a.giyimT0 = zaman(); a.hiz = null;
    for (let n = 1; n <= ZIRH_PARCA; n++) {
      setTimeout(() => { if (surdu()) parcaTakildi(a, n); }, (n - 0.7) / ZIRH_PARCA * ZIRH_GIYIM * 1000);
    }
    setTimeout(() => {
      if (!surdu()) return;
      a.siluet = false; g.faz = "hud";
      patlat(profil.giyinmeSesi || "KLANK!", p.x, p.y - 196, profil.siluetRenk || "#62f0ff", 1.0); sars(3);
      galeri.hud = { metin: hud, x: p.x, y: p.y - 150, t0: zaman(), sure: 2.8 };
      setTimeout(() => {
        if (!surdu()) return;
        balon(a, "Masama geçiyorum", 1.4);
        yuru(a, [{ ...a.ev }], () => { a.giyiniyor = false; });
        giyinmeSiradaki();   // sıradaki ajan kapıdan girebilir
      }, 1000);
    }, ZIRH_GIYIM * 1000 + 60);
  };
  if (!yer.vitrin) { platformaCik(); return; }   // 12. zırh zaten platformda
  yuru(a, [{ x: yer.x, y: Math.min(YUK - 40, yer.y + 104) }], () => {
    if (!surdu()) return;
    g.faz = "acilis"; g.acilis = zaman(); a.ayna = false;
    for (let n = 0; n < 10; n++) {
      kivilcimlar.push({ metin: sec(["*", "+", "·"]), x: yer.x + rastgele(-30, 30), y: yer.y - rastgele(20, 200),
        t0: zaman() + n * 0.02, sure: 0.9, v: rastgele(20, 50), renk: `rgb(${isik})` });
    }
    setTimeout(() => {
      if (!surdu()) return;
      if (!sahne.platform) { giy(); return; }   // dolabın önünde: kostüm doğrudan üstüne geçer
      z.gorunum = "ucuyor"; g.ucus = { t0: zaman(), sure: 0.75, a: { x: yer.x, y: yer.y }, b: { x: p.x, y: p.y } };
      platformaCik();
    }, 280);
  });
}

// her parça takılınca dikiş çizgisinde kıvılcım ve hafif sarsıntı
function parcaTakildi(a, n) {
  const s = ajanOlcek(a.y), h = (a.kareler[0] ? a.kareler[0].height : 114) * s;
  const y = a.y - h * n / ZIRH_PARCA;
  for (let j = 0; j < 7; j++) {
    kivilcimlar.push({ metin: sec(["*", "+", "·", "✦"]), x: a.x + rastgele(-34, 34), y: y + rastgele(-6, 6),
      t0: zaman(), sure: 0.7, v: rastgele(30, 70), renk: sec(["#ffd447", "#ffffff", profil.siluetRenk || "#62f0ff"]) });
  }
  sars(1.5);
}

// Ekip denetimi "tanımı var, zırhı yok" dediyse köprüden zırh istenir (her ajan için oturumda bir kez, sırayla).
// Köprü zırhı dosyaya yazar ve olay günlüğüne zirh_giydi ekler: sahne yoklamayla gelen o olayla oynar.
async function zirhlariDagit(liste, atolye) {
  if (!ATOLYELER[aktifAtolye].galeri || !Array.isArray(liste)) return;
  const nesil = gecisNesli;
  // açılış yoklaması bitsin: zirh_giydi ilk yüklemeye düşerse sahnesiz işlenir
  for (let i = 0; i < 60 && !DEMO && !durum.ilkYuklendi; i++) await new Promise(r => setTimeout(r, 100));
  for (const ajan of liste) {
    if (nesil !== gecisNesli || (atolye && atolye !== aktifAtolye)) return;
    if (typeof ajan !== "string" || galeri.istendi.has(ajan) || zirhOf(ajan)) continue;
    galeri.istendi.add(ajan);
    const r = await kopruCagir("zirh_ata", ajan);
    if (nesil !== gecisNesli) return;
    if (r.bos_yok) {
      galeri.bosYok = liste.filter(x => typeof x === "string" && !zirhOf(x));
      for (const k of galeri.bosYok) if (ajanlar[k]) ajanlar[k].gelmedi = false;   // rozetle masasında durur
      ekipDenetimiGoster(sonDenetim);
      return;
    }
    if (!r.hata && r.zirh && !r.yeni) zirhGiydi({ ajan, ayrinti: r.zirh }, ajanlar[ajan] || null, false);
    else if (r.hata && ajanlar[ajan] && !zirhOf(ajan)) ajanlar[ajan].gelmedi = false;   // zırh verilemedi: rozetle durur
  }
}

// ---------------------------------------------------------------- panel
const avatar = (anahtar, boy) => {
  if (!profil.ajanlar[anahtar]) { const s = document.createElement("span"); s.className = "yer"; return s; }
  const r = document.createElement("img"); r.src = ajanResmi(anahtar); r.alt = ""; r.width = boy; return r;
};

function gunlugeEkle(o, yeni) {
  const liste = document.getElementById("gunluk");
  const li = document.createElement("li");
  const metin = document.createElement("span"); metin.textContent = olayMetni(o);
  const t = document.createElement("time"); t.textContent = (o.zaman || "").slice(11, 16);
  li.append(avatar(o.ajan, 22), metin, t);
  if (UYARILAR.has(o.olay)) li.classList.add("uyari");
  if (yeni) li.classList.add("yeni");
  liste.prepend(li);
  while (liste.children.length > 200) liste.lastChild.remove();
}

const ekipOgeleri = {};
const TEK_AJAN = new Set(["posta-analist", "posta-eleyici", "arastirma-izci", "sosyal-izci"]);   // ofis.py TEK_AJAN_TURU
function ekipKur() {
  const ul = document.getElementById("ekip");
  for (const k of Object.keys(ekipOgeleri)) delete ekipOgeleri[k];   // atölye değişti: eski kartlar
  ul.replaceChildren(...Object.values(ajanlar).map(a => {
    const li = document.createElement("li");
    li.tabIndex = 0; li.title = a.is;
    const ad = document.createElement("span"); ad.className = "ad"; ad.textContent = a.ad.replace(" ", "\n");
    ad.style.whiteSpace = "pre-line";
    const d = document.createElement("span"); d.className = "durum";
    const resim = avatar(a.anahtar, 34);
    li.append(resim, ad);
    let zr = null;
    if (profil.galeri) { zr = document.createElement("span"); zr.className = "zirh-ad"; li.append(zr); }   // giydiği zırh
    li.append(d);
    if (profil.ozellik.rutin && TEK_AJAN.has(a.anahtar)) {   // yalnız bu ajanın turu: veri çekilir, ajan çalışır, Telegram'a kendi bölümü gider
      const c = document.createElement("button"); c.type = "button"; c.className = "tek-calistir";
      c.textContent = "Çalıştır"; c.title = `Yalnız ${a.ad} turunu şimdi çalıştır`;
      c.addEventListener("click", async e => {
        e.stopPropagation();
        const k = api(); if (!k || typeof k.rutin_calistir !== "function") return;
        try { rutinGoster(await k.rutin_calistir(a.anahtar)); } catch (_) { rutinGoster({ hata: "Tur başlatılamadı." }); }
      });
      li.append(c);
    }
    const isaretle = () => { isaretli = { ajan: a.anahtar, bitis: zaman() + 2.5 }; };
    li.addEventListener("click", isaretle);
    li.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); isaretle(); } });
    ekipOgeleri[a.anahtar] = { li, d, zr, resim };
    return li;
  }));
  kartZirhlariniYaz();
}

// Kartta zırh adı ve avatar: galeri değişince (zirh_giydi) yenilenir
function kartZirhlariniYaz() {
  if (!profil.galeri) return;
  for (const a of Object.values(ajanlar)) {
    const o = ekipOgeleri[a.anahtar]; if (!o || !o.zr) continue;
    o.zr.textContent = a.zirh || terim().bekliyor;
    o.zr.classList.toggle("bekliyor", !a.zirh);
    o.li.title = a.zirh ? `${a.zirh} · ${a.is}` : `${a.is} (${terim().bekliyor})`;
    if (o.resim && o.resim.tagName === "IMG") o.resim.src = ajanResmi(a.anahtar);
  }
}

let panelOzeti = "";
function panelGuncelle() {
  // Ekip kutucukları
  for (const a of Object.values(ajanlar)) {
    const g = gorunurDurum(a), o = ekipOgeleri[a.anahtar];
    if (!o) continue;
    o.li.className = g;
    o.d.textContent = g === "calisiyor" ? sureYaz(Date.now() - a.basladi) : DURUM_ADI[g];
  }
  // Şu an
  const calisan = Object.values(ajanlar).filter(a => a.durum === "calisiyor" && !a.pasif)
    .map(a => ({ anahtar: a.anahtar, ad: a.ad, basladi: a.basladi, sessiz: gorunurDurum(a) === "sessiz" }))
    .concat(Object.entries(misafirler).map(([k, t]) => ({ anahtar: k, ad: adi(k), basladi: t, sessiz: Date.now() - t > SESSIZ_SINIR * 60000 })));
  const ul = document.getElementById("simdi");
  const ozet = calisan.map(x => x.anahtar + x.sessiz).join() + "|" + (sonTeslim ? sonTeslim.ajan + sonTeslim.zaman : "")
    + "|" + (ogrenci ? ogrenci.anahtar : "");
  if (ozet !== panelOzeti) {
    const onceki = new Set([...ul.querySelectorAll("li[data-ajan]")].map(li => li.dataset.ajan));
    panelOzeti = ozet;
    if (!calisan.length) {
      const li = document.createElement("li"); li.className = "bos";
      li.textContent = sonTeslim
        ? `Herkes boşta. Son iş: ${adi(sonTeslim.ajan)}, ${new Date(sonTeslim.zaman).toTimeString().slice(0, 5)}'te ${sonTeslim.hata ? "hatayla bitti" : "bitirdi"}.`
        : "Herkes boşta. Bugün henüz iş verilmedi.";
      ul.replaceChildren(li);
    } else {
      ul.replaceChildren(...calisan.map(x => {
        const li = document.createElement("li"); li.dataset.ajan = x.anahtar;
        if (x.sessiz) li.classList.add("sessiz");
        if (!onceki.has(x.anahtar)) li.classList.add("yeni");
        const govde = document.createElement("div");
        const ad = document.createElement("div"); ad.className = "ad"; ad.textContent = x.ad;
        const ne = document.createElement("div"); ne.className = "ne";
        ne.textContent = x.sessiz ? `${SESSIZ_SINIR} dakikadır ses yok`
          : x.anahtar === "ogretmen" ? (ogrenci ? `${guzelAd(ogrenci.anahtar)} eğitiliyor` : "eğitime hazırlanıyor")
          : x.anahtar === "temizlikci" ? "bağlamı topluyor (compact)" : "çalışıyor";
        govde.append(ad, ne);
        // aria-hidden: saniyelik sayaç canlı bölgede ekran okuyucuyu her saniye konuşturmasın
        const sure = document.createElement("span"); sure.className = "sure"; sure.dataset.basladi = x.basladi;
        sure.setAttribute("aria-hidden", "true");
        li.append(avatar(x.anahtar, 40), govde, sure);
        return li;
      }));
    }
  }
  for (const s of ul.querySelectorAll(".sure")) s.textContent = sureYaz(Date.now() - Number(s.dataset.basladi));
}

function saatGuncelle() {
  const z = new Date(), p = n => String(n).padStart(2, "0");
  const s = document.getElementById("saat");
  s.innerHTML = `${p(z.getHours())}<span class="iki-nokta">:</span>${p(z.getMinutes())}`;
}

// ---------------------------------------------------------------- güncelleme
// sahnedeki herkes: ajanlar + (masası olmayan) çaylak öğrenci
// (zırhı gelmemiş ajan sahnede yok: giyinme sahnesiyle kapıdan girer)
const herkes = () => (ogrenci && ogrenci.caylak ? [...Object.values(ajanlar), ogrenci] : Object.values(ajanlar))
  .filter(a => !a.gelmedi);

function guncelle(dt) {
  const simdi = zaman();
  sarsinti = Math.max(0, sarsinti - dt * 18);
  for (const a of herkes()) {
    // yürüme
    if (a.yol.length) {
      const h = a.yol[0], dx = h.x - a.x, dy = h.y - a.y, d = Math.hypot(dx, dy), adim = (a.hiz || HIZ) * dt;
      if (Math.abs(dx) > 1) a.ayna = dx < 0;
      if (d <= adim) {
        a.x = h.x; a.y = h.y; a.yol.shift();
        if (!a.yol.length) { a.ayna = false; const s = a.yolSonu; a.yolSonu = null; if (s) s(); }
      } else { a.x += dx / d * adim; a.y += dy / d * adim; }
    }
    // ağ ipi: çalışan ajan için uzar, bitince geri sarılır
    // temizlikçiye ip uzanmaz: onu Şef değil, bağlam kancası çalıştırır
    const ipHedef = a.durum === "calisiyor" && !a.pasif && a !== ajanlar.sef && a.anahtar !== "temizlikci"
      && gorunurDurum(a) === "calisiyor" ? 1 : 0;
    a.ip += Math.sign(ipHedef - a.ip) * Math.min(Math.abs(ipHedef - a.ip), dt * 3);
    // kare animasyonu
    const g = gorunurDurum(a), yuruyor = a.yol.length > 0;
    a.kareSayac += dt;
    const kareSuresi = yuruyor ? 0.13 : 0.22;
    const hareketli = yuruyor || g === "calisiyor" || a.yaziyor;
    if (hareketli && a.kareler.length && a.kareSayac > kareSuresi) {
      a.kareSayac = 0; a.kare = (a.kare + 1) % a.kareler.length;
    }
    if (!hareketli) a.kare = 0;
    // eğitim: öğretmen anlatır, öğrenci not alır, tahtadan tebeşir tozu
    if (a.anahtar === "ogretmen" && g === "calisiyor" && ogrenci && ogrenci.yaziyor && !HAREKET_AZ) {
      a.dersSayac = (a.dersSayac || 0) + dt;
      if (a.dersSayac > 5.5) {
        a.dersSayac = 0; balon(a, sec(DERS), 2.4);
        setTimeout(() => { if (ogrenci && ogrenci.yaziyor) balon(ogrenci, sec(OGRENCI_CEVAP), 1.8); }, 2600);
      }
      const p = sahne.egitim.parlama;
      if (Math.random() < dt * 1.6) {
        kivilcimlar.push({ metin: sec(["·", "+", "*"]), x: p.x + rastgele(-90, 90), y: p.y + rastgele(-60, 60), t0: simdi, sure: 1.4, v: -18, renk: RENK.kagit });
      }
    }
    // çalışırken işine özgü kıvılcımlar
    if (g === "calisiyor" && a.iz && !HAREKET_AZ) {
      a.izSayac += dt;
      if (a.izSayac > 0.55) {
        a.izSayac = 0;
        kivilcimlar.push({ metin: sec(a.iz), x: a.x + rastgele(-30, 30), y: a.y - 60 * olcek(a.y), t0: simdi, sure: 1.7, v: rastgele(26, 40) });
      }
    }
    // temizlikçi: açılışta süren compact da tura çıkar; olay kaçarsa (oynatma, sıfırlama) eve döner
    if (a.anahtar === "temizlikci") {
      if (g === "calisiyor" && !a.temizlikte && !yuruyor && canliMod) temizlikBasla(a);
      else if (a.temizlikte && a.durum !== "calisiyor") temizlikBitir(a, false);
      if (a.supuruyor > simdi && !HAREKET_AZ) {   // süpürge darbeleri: yön değiştirir, yerden toz kalkar
        a.supurSayac = (a.supurSayac || 0) + dt;
        if (a.supurSayac > 0.12) {
          a.supurSayac = 0;
          kivilcimlar.push({ metin: sec(["~", "·", "*", "°"]), x: a.x + (a.ayna ? -1 : 1) * rastgele(10, 50),
            y: a.y - rastgele(0, 18), t0: simdi, sure: 1.1, v: rastgele(14, 32), renk: "#c9d2f0" });
        }
      }
    }
    // boşta hayat: etrafa bakar, iki adım atar, düşünür (panelde konuşan Şef yerinde durur)
    // toplantıdaki ajan yerinde Şef'e dönük kalır; toplantı sürerken Şef de gezinmez
    if (g === "bosta" && !yuruyor && !a.pasif && !a.egitimde && !a.toplanti && !a.masada && !a.giyiniyor
      && !(a === ajanlar.sef && (sefHal || toplantiVar()))
      && simdi > a.sonrakiHal && canliMod && !HAREKET_AZ) {
      a.sonrakiHal = simdi + rastgele(7, 15);
      const r = Math.random();
      if (r < 0.4) { a.ayna = !a.ayna; setTimeout(() => { if (!a.yol.length) a.ayna = false; }, 1400); }
      else if (r < 0.75) {
        const dx = rastgele(-38, 38);
        yuru(a, [{ x: a.ev.x + dx, y: a.ev.y + rastgele(-6, 10) }], () => setTimeout(() => {
          if (gorunurDurum(a) === "bosta" && !a.yol.length && !a.toplanti) yuru(a, [{ ...a.ev }]);
        }, rastgele(1200, 2600)));
      } else ikonGoster(a, sec(["ampul", "balon"]), 1.6);
    }
    if (a.teslimde && simdi > (a.teslimSiniri || 0)) {  // yol kesildiyse (pencere arka planda vb.) masaya dön
      a.teslimde = false; a.tasinan = null; a.yol = []; a.yolSonu = null; a.x = a.ev.x; a.y = a.ev.y; a.ayna = false;
    }
    if (a.balon && a.balon.bitis < simdi) a.balon = null;
    if (a.ikon && a.ikon.bitis < simdi) a.ikon = null;
  }
  for (let i = ucanlar.length - 1; i >= 0; i--) {
    const u = ucanlar[i];
    if (simdi - u.t0 >= u.sure) { ucanlar.splice(i, 1); if (u.sonra) u.sonra(); }
  }
  for (const liste of [patlamalar, kivilcimlar]) {
    for (let i = liste.length - 1; i >= 0; i--) if (simdi - liste[i].t0 > liste[i].sure) liste.splice(i, 1);
  }
  for (const t of tozlar) { t.y -= t.v * dt; t.x += Math.sin(simdi * 0.5 + t.f) * 6 * dt; if (t.y < -5) { t.y = YUK + 5; t.x = rastgele(0, GEN); } }
}

// Bekçi: pencere gizli/simge durumundayken requestAnimationFrame durur; yürüyüş ve uçuşlar yarıda kalıp sahneyi
// kilitlemesin diye süresi geçenleri setInterval ile tamamlar (geri çağrılar da çalışır).
function bekci() {
  const simdi = zaman();
  if (sefHal && sefHal.bitis < simdi) sefHalKur(null);
  for (const a of herkes()) {
    if (!a.yol.length || simdi <= (a.yolBitis || 0)) continue;
    const h = a.yol[a.yol.length - 1];
    a.x = h.x; a.y = h.y; a.yol = []; a.ayna = false;
    const s = a.yolSonu; a.yolSonu = null; if (s) s();
  }
  for (let i = ucanlar.length - 1; i >= 0; i--) {
    const u = ucanlar[i];
    if (simdi - u.t0 > u.sure + 1) { ucanlar.splice(i, 1); if (u.sonra) u.sonra(); }
  }
  toplantiDenetle();
}

// ---------------------------------------------------------------- çizim
function ikonCiz(ad, x, y, boy = 40, aci = 0) {
  const r = resimler.ikon[ad]; if (!r) return;
  const o = boy / Math.max(r.width, r.height);
  c.save(); c.translate(x, y); if (aci) c.rotate(aci);
  c.drawImage(r, -r.width * o / 2, -r.height * o / 2, r.width * o, r.height * o);
  c.restore();
}

function balonCiz(x, y, metin, t0) {
  const k = Math.min(1, (zaman() - t0) / 0.16), o = HAREKET_AZ ? 1 : 0.6 + 0.4 * (1 - Math.pow(1 - k, 3)) + Math.sin(k * Math.PI) * 0.08;
  c.font = `600 21px ${YAZI}`;
  const w = c.measureText(metin).width + 26, h = 38;
  const bx = Math.min(Math.max(x - w / 2, 8), GEN - w - 8), by = y - h - 16;
  c.save(); c.translate(x, by + h); c.scale(o, o); c.translate(-x, -(by + h));
  c.fillStyle = RENK.kagit; c.strokeStyle = RENK.murekkep; c.lineWidth = 3.5;
  c.beginPath(); c.roundRect(bx, by, w, h, 14); c.fill(); c.stroke();
  c.beginPath(); c.moveTo(x - 9, by + h - 2); c.lineTo(x - 2, by + h + 14); c.lineTo(x + 8, by + h - 2); c.fill();
  c.beginPath(); c.moveTo(x - 9, by + h); c.lineTo(x - 2, by + h + 14); c.lineTo(x + 8, by + h); c.stroke();
  c.fillStyle = RENK.murekkep; c.textBaseline = "middle"; c.textAlign = "left"; c.fillText(metin, bx + 13, by + h / 2 + 1);
  c.restore();
}

function patlamaCiz(p) {
  const k = (zaman() - p.t0) / p.sure;
  const giris = Math.min(1, k / 0.18), o = giris < 1 ? 0.3 + giris * 0.95 : 1.25 - Math.min(0.25, (k - 0.18) * 1.2);
  c.save(); c.globalAlpha = k > 0.75 ? (1 - k) * 4 : 1;
  c.translate(p.x, p.y); c.rotate(p.aci); c.scale(o, o);
  c.font = `52px ${BASLIK}`;
  const w = c.measureText(p.metin).width, r = Math.max(70, w * 0.75);
  c.beginPath();
  for (let i = 0; i < 28; i++) {
    const a = i / 28 * Math.PI * 2, rr = i % 2 ? r * 0.62 : r * (0.95 + (i % 4 === 0 ? 0.12 : 0));
    c.lineTo(Math.cos(a) * rr, Math.sin(a) * rr * 0.62);
  }
  c.closePath(); c.fillStyle = p.renk; c.strokeStyle = RENK.murekkep; c.lineWidth = 4; c.fill(); c.stroke();
  c.textAlign = "center"; c.textBaseline = "middle";
  c.lineWidth = 7; c.strokeStyle = RENK.murekkep; c.strokeText(p.metin, 0, 3);
  c.fillStyle = p.renk === RENK.hata ? RENK.kagit : RENK.kirmizi; c.fillText(p.metin, 0, 3);
  c.restore();
}

function ipCiz(a, t) {
  if (a.ip <= 0.001) return;
  const uclar = ipUclari(a), adim = 26, son = Math.max(1, Math.round(adim * a.ip));
  const nokta = [];
  for (let i = 0; i <= son; i++) nokta.push(egri(uclar, i / adim));
  c.save(); c.lineCap = "round"; c.lineJoin = "round";
  if (profil.ip.renk !== RENK.kagit) {   // Demir: veri hattı hafifçe ışır
    c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = 0.35 + 0.15 * Math.sin(t * 5);
    c.strokeStyle = profil.ip.renk; c.lineWidth = 12; c.beginPath();
    nokta.forEach((n, i) => (i ? c.lineTo(n.x, n.y) : c.moveTo(n.x, n.y))); c.stroke(); c.restore();
  }
  for (const [renk, kalin] of [[profil.ip.golge, 6], [profil.ip.renk, 2.5]]) {
    c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath();
    nokta.forEach((n, i) => i ? c.lineTo(n.x, n.y + Math.sin(t * 2 + i) * 0.6) : c.moveTo(n.x, n.y));
    c.stroke();
  }
  if (a.ip >= 1) { // ipten akan veri: Şef → ajan
    for (let j = 0; j < 3; j++) {
      const n = egri(uclar, (t * 0.45 + j / 3) % 1);
      c.fillStyle = profil.ip.paket; c.strokeStyle = RENK.murekkep; c.lineWidth = 2;
      c.fillRect(n.x - 4, n.y - 4, 8, 8); c.strokeRect(n.x - 4, n.y - 4, 8, 8);
    }
  }
  c.restore();
}

// Karenin tek renkli silüeti (giyinme sahnesi): resim başına renk başına bir kez üretilir
const siluetOnbellek = new WeakMap();
function renkliSiluet(r, renk) {
  let m = siluetOnbellek.get(r);
  if (!m) siluetOnbellek.set(r, m = {});
  if (!m[renk]) {
    const k = document.createElement("canvas"); k.width = r.width; k.height = r.height;
    const x = k.getContext("2d");
    x.drawImage(r, 0, 0); x.globalCompositeOperation = "source-in"; x.fillStyle = renk; x.fillRect(0, 0, k.width, k.height);
    m[renk] = k;
  }
  return m[renk];
}

function ajanCiz(a, t, balonlar) {
  const s = ajanOlcek(a.y), g = gorunurDurum(a);
  const r = a.kareler[a.kare] || a.kareler[0];
  const nefes = g === "bosta" || g === "uyuyor" ? Math.sin(t * 2.2 + a.faz) : 0;
  // işaretlendi (panelden tıklandı)
  if (isaretli && isaretli.ajan === a.anahtar && isaretli.bitis > zaman()) {
    c.save(); c.strokeStyle = RENK.sari; c.lineWidth = 4; c.setLineDash([10, 8]); c.lineDashOffset = -t * 40;
    c.beginPath(); c.ellipse(a.x, a.y, 58 * s, 17 * s, 0, 0, Math.PI * 2); c.stroke(); c.restore();
  }
  // gölge
  c.fillStyle = "rgba(0,0,0,0.32)";
  c.beginPath(); c.ellipse(a.x, a.y, 34 * s, 9 * s, 0, 0, Math.PI * 2); c.fill();
  if (r) {
    const w = r.width * s, h = r.height * s * (1 + nefes * 0.012);
    c.save(); c.translate(a.x, a.y + (g === "calisiyor" ? -Math.abs(Math.sin(t * 9)) * 1.5 : 0));
    if (a.ayna && !(r instanceof HTMLCanvasElement)) c.scale(-1, 1);   // yer tutucu rozetin yazısı ters dönmesin
    if (g === "uyuyor") c.globalAlpha = 0.8;
    if (g === "hata" && Math.sin(t * 14) > 0) c.filter = "brightness(1.6) saturate(1.4)";
    c.imageSmoothingEnabled = false;
    if (a.siluet) {   // giyinme: zırhsız silüet (camgöbeği kontur), zırh aşağıdan yukarı parça parça açılır
      const gecen = a.giyimT0 ? Math.min(1, (zaman() - a.giyimT0) / ZIRH_GIYIM) * ZIRH_PARCA : 0;
      const acik = Math.min(1, (Math.floor(gecen) + Math.min(1, (gecen % 1) * 3)) / ZIRH_PARCA);
      const kontur = renkliSiluet(r, profil.siluetRenk || "#62f0ff"), koyu = renkliSiluet(r, "#0b1420");
      c.globalAlpha = 0.55 + 0.35 * (HAREKET_AZ ? 1 : 0.5 + 0.5 * Math.sin(t * 8));
      for (const [dx, dy] of [[-2, 0], [2, 0], [0, -2], [0, 2]]) c.drawImage(kontur, -w / 2 + dx, -h + dy, w, h);
      c.globalAlpha = 1; c.drawImage(koyu, -w / 2, -h, w, h);
      if (acik > 0) {
        c.save(); c.beginPath(); c.rect(-w / 2 - 4, -h * acik, w + 8, h * acik + 2); c.clip();
        c.drawImage(r, -w / 2, -h, w, h); c.restore();
      }
    } else c.drawImage(r, -w / 2, -h, w, h);
    c.restore();
  }
  const ust = basUstu(a);
  if (g === "calisiyor" || g === "sessiz") {
    // geçen süre başın sağında, çark onun ucunda: soldaki iş ikonu (ampul vb.) süreyi örtmez
    const metin = sureYaz(Date.now() - a.basladi);
    c.font = `19px ${BASLIK}`; const sw = c.measureText(metin).width + 12, sx = ust.x + 14;  // Pixelify'da 5/S karışır
    c.fillStyle = g === "sessiz" ? "#b9b39a" : RENK.sari; c.fillRect(sx, ust.y - 8, sw, 20);
    c.strokeStyle = RENK.murekkep; c.lineWidth = 2; c.strokeRect(sx, ust.y - 8, sw, 20);
    c.fillStyle = RENK.murekkep; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(metin, sx + sw / 2, ust.y + 3);
    c.textAlign = "start";
    ikonCiz("cark", sx + sw + 13, ust.y + 2, 26, g === "sessiz" ? 0 : t * 3);
  }
  if (g === "uyuyor") ikonCiz("zzz", ust.x + 30, ust.y - 4 + Math.sin(t * 1.5) * 5, 44);
  if (a.tasinan) ikonCiz(a.tasinan, ust.x, ust.y - 8 + Math.sin(t * 8) * 2, 34);
  if (a.ikon) ikonCiz(a.ikon.ad, ust.x - 30, ust.y - 10 + Math.sin(t * 4) * 2, 34);
  if (a.balon) balonlar.push([ust.x, ust.y - (a.tasinan ? 26 : 0) - (g === "calisiyor" ? 16 : 0), a.balon.metin, a.balon.t0]);
  if (a === ajanlar.sef && sefHal) sefHalCiz(a, ust, t, balonlar);
}

// Şef dinlerken başının sağında nabız gibi büyüyen ses yayları; düşünürken dönen çark. Kalıcı balon, geçici balon yoksa.
function sefHalCiz(a, ust, t, balonlar) {
  const x = ust.x + 30, y = ust.y + 6;
  if (sefHal.tur === "dinliyor") {
    c.save(); c.lineCap = "round";
    for (let i = 0; i < 3; i++) {
      const k = HAREKET_AZ ? 0.5 : (t * 1.4 + i / 3) % 1;
      c.globalAlpha = HAREKET_AZ ? 0.9 : 1 - k;
      for (const [renk, kalin] of [[RENK.murekkep, 6], [RENK.kirmizi, 3]]) {
        c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath();
        c.arc(x, y, 10 + (HAREKET_AZ ? i * 9 : k * 30), -0.8, 0.8); c.stroke();
      }
    }
    c.restore();
  } else if (sefHal.tur === "konusuyor") {
    // konuşurken ağzın önünden dışa yayılan sarı ses dalgaları (sola, dinleme yaylarının tersi)
    const kx = ust.x - 26;
    c.save(); c.lineCap = "round";
    for (let i = 0; i < 3; i++) {
      const k = HAREKET_AZ ? 0.5 : (t * 1.8 + i / 3) % 1;
      c.globalAlpha = HAREKET_AZ ? 0.9 : 1 - k;
      for (const [renk, kalin] of [[RENK.murekkep, 6], [RENK.sari, 3]]) {
        c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath();
        c.arc(kx, y, 8 + (HAREKET_AZ ? i * 9 : k * 28), Math.PI - 0.8, Math.PI + 0.8); c.stroke();
      }
    }
    c.restore();
  } else ikonCiz("cark", x + 4, y - 4, 32, HAREKET_AZ ? 0 : t * 3);
  if (!a.balon) {
    const metin = sefHal.tur === "dusunuyor" && sefHal.sesli ? "Sesli görev: düşünüyorum…" : `${SEF_HAL_METNI[sefHal.tur]}…`;
    balonlar.push([ust.x, ust.y - 6, metin, sefHal.t0]);
  }
}

// isim etiketleri tüm ajanlardan sonra çizilir: önde duran ajan arkadakinin adını örtmez
function etiketCiz(a) {
  const g = gorunurDurum(a);
  c.font = `600 17px ${YAZI}`; c.textAlign = "center"; c.textBaseline = "top";
  const ew = c.measureText(a.ad).width + 14;
  c.fillStyle = g === "calisiyor" ? RENK.sari : g === "hata" ? RENK.hata : "rgba(5,7,15,.82)";
  c.fillRect(a.x - ew / 2, a.y + 7, ew, 22);
  c.strokeStyle = RENK.murekkep; c.lineWidth = 2; c.strokeRect(a.x - ew / 2, a.y + 7, ew, 22);
  c.fillStyle = g === "calisiyor" || g === "hata" ? RENK.murekkep : RENK.kagit; c.fillText(a.ad, a.x, a.y + 9);
  c.textAlign = "start";
}

// Eğitim köşesi (tahta arka plan görselinin içinde): ders sırasında tahta/ekran parlar
function egitimAlaniCiz(t) {
  const e = sahne.egitim; if (!e || !(ogrenci && ogrenci.yaziyor)) return;
  const m = e.parlama, yari = 200 + Math.sin(t * 2.5) * 14;
  c.save(); c.globalCompositeOperation = "lighter";
  const gr = c.createRadialGradient(m.x, m.y, 10, m.x, m.y, yari);
  gr.addColorStop(0, "rgba(140,230,255,0.26)"); gr.addColorStop(1, "rgba(0,0,0,0)");
  c.fillStyle = gr; c.fillRect(m.x - yari, m.y - yari, yari * 2, yari * 2);
  c.restore();
}

function isikCiz(t) {
  // gece: oda kararır, çalışan masalar ve Telegram lambası parlar
  // gece sahneleri zaten karanlık: hafif koyulaştır; gündüz sahnesi akşam saatlerinde kararır
  const saat = new Date().getHours(), aksam = saat >= 19 || saat < 7;
  const karanlik = sahne.gece ? 0.12 : aksam ? 0.3 : 0;
  if (karanlik) { c.fillStyle = `rgba(8,14,46,${karanlik})`; c.fillRect(0, 0, GEN, YUK); }
  c.save(); c.globalCompositeOperation = "lighter";
  for (const a of Object.values(ajanlar)) {
    if (gorunurDurum(a) !== "calisiyor") continue;
    const yari = 150 + Math.sin(t * 3 + a.faz) * 10;
    const gr = c.createRadialGradient(a.x, a.y - 40, 10, a.x, a.y - 40, yari);
    gr.addColorStop(0, `rgba(${profil.isik},0.30)`); gr.addColorStop(1, `rgba(${profil.isik},0)`);
    c.fillStyle = gr; c.fillRect(a.x - yari, a.y - 40 - yari, yari * 2, yari * 2);
  }
  if (!sahne.lamba) {   // Telegram hattı olmayan atölye: lamba yok
    c.restore();
    for (const z of tozlar) {   // atölyede toz yerine sıcak kaynak kıvılcımı tonu
      c.fillStyle = `rgba(${profil.toz || "238,242,255"},${0.10 + 0.14 * Math.sin(t + z.f) ** 2})`;
      c.fillRect(Math.round(z.x), Math.round(z.y), z.b, z.b);
    }
    return;
  }
  // Telegram lambası kapının üstünde
  const lx = sahne.lamba.x, ly = sahne.lamba.y;
  const lr = telegram.acik ? "63,191,106" : telegram.baslatiliyor ? "255,212,71" : null;
  if (lr) {
    const yari = 70 + Math.sin(t * 4) * 12;
    const gr = c.createRadialGradient(lx, ly, 4, lx, ly, yari);
    gr.addColorStop(0, `rgba(${lr},0.55)`); gr.addColorStop(1, `rgba(${lr},0)`);
    c.fillStyle = gr; c.fillRect(lx - yari, ly - yari, yari * 2, yari * 2);
  }
  c.restore();
  c.fillStyle = lr ? `rgb(${lr})` : "#3a4060"; c.strokeStyle = RENK.murekkep; c.lineWidth = 3;
  c.fillRect(lx - 9, ly - 9, 18, 18); c.strokeRect(lx - 9, ly - 9, 18, 18);
  // toz zerreleri
  for (const z of tozlar) {
    c.fillStyle = `rgba(238,242,255,${0.10 + 0.12 * Math.sin(t + z.f) ** 2})`;
    c.fillRect(Math.round(z.x), Math.round(z.y), z.b, z.b);
  }
}

function ciz(t) {
  c.save();
  if (sarsinti > 0) c.translate(rastgele(-sarsinti, sarsinti), rastgele(-sarsinti, sarsinti));
  c.clearRect(-20, -20, GEN + 40, YUK + 40);
  c.imageSmoothingEnabled = false;
  // geçiş: kamera kayması ve Şef'in salınma/itki/iniş ofseti yalnız çizimde uygulanır (mantıksal yer değişmez)
  const gd = gecisDurumu(), kamera = gd && gd.efekt.kamera ? gd.efekt.kamera(gd.k01) : null;
  if (kamera) { c.fillStyle = RENK.murekkep; c.fillRect(-20, -20, GEN + 40, YUK + 40); c.translate(kamera.dx, kamera.dy); }
  const sefG = ajanlar.sef, sefOfset = gd && gd.efekt.sef && sefG ? gd.efekt.sef(gd.k01, sefG) : null;
  const sefAsil = sefOfset ? { x: sefG.x, y: sefG.y } : null;
  if (sefOfset) { sefG.x += sefOfset.dx; sefG.y += sefOfset.dy; }
  const arka = resimler.arka[profil.sahne];
  if (arka) c.drawImage(arka, 0, 0, GEN, YUK);
  else if (aktifAtolye !== "orumcek") yerTutucuCiz(t);
  else { c.fillStyle = "#17214a"; c.fillRect(0, 0, GEN, YUK); }
  egitimAlaniCiz(t);
  tahtaCiz(t, !arka);
  if (arka) { tabelaCiz(); galeriCiz(t); }   // vitrinler ve plaka görselin içinde: görsel yokken çizilmez
  isikCiz(t);
  for (const a of Object.values(ajanlar)) ipCiz(a, t);
  const balonlar = [];
  const sirali = herkes().sort((p, q) => p.y - q.y);
  for (const a of sirali) ajanCiz(a, t, balonlar);
  for (const a of sirali) etiketCiz(a);
  for (const k of kivilcimlar) {
    const o = (zaman() - k.t0) / k.sure;
    c.globalAlpha = Math.min(1, (1 - o) * 2.2); c.font = `700 18px ${YAZI}`; c.textAlign = "center";
    c.lineWidth = 4; c.strokeStyle = RENK.murekkep; c.strokeText(k.metin, k.x, k.y - o * k.v * k.sure);
    c.fillStyle = k.renk || RENK.sari; c.fillText(k.metin, k.x, k.y - o * k.v * k.sure);
    c.globalAlpha = 1; c.textAlign = "start";
  }
  const simdi = zaman();
  for (const u of ucanlar) {
    const k = Math.min(1, (simdi - u.t0) / u.sure), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    if (u.ipAjan) { const n = egri(ipUclari(u.ipAjan), e); ikonCiz(u.ad, n.x, n.y - 6, 40); continue; }
    const x = u.a.x + (u.b.x - u.a.x) * e, y = u.a.y + (u.b.y - u.a.y) * e - Math.sin(k * Math.PI) * 120;
    ikonCiz(u.ad, x, y, 42, u.ad === "ucak" ? Math.sin(k * Math.PI) * 0.3 : 0);
  }
  galeriUstCiz(t);
  if (gd && gd.efekt.sahneIci && sefG) gd.efekt.sahneIci(gd.k01, t, sefG);
  if (sefAsil) { sefG.x = sefAsil.x; sefG.y = sefAsil.y; }
  for (const b of balonlar) balonCiz(...b);
  for (const p of patlamalar) patlamaCiz(p);
  if (flas) {
    const k = (simdi - flas.t0) / flas.sure;
    if (k >= 1) flas = null;
    else { c.globalAlpha = 1 - k; c.fillStyle = flas.renk; c.fillRect(-20, -20, GEN + 40, YUK + 40); c.globalAlpha = 1; }
  }
  c.restore();
  if (gecis) gecisCiz(t);
}

// ---------------------------------------------------------------- zırh galerisi: çizim
const vitrinOlcegi = y => olcek(y) * 0.88;   // camın içine sığsın: ajandan biraz küçük

// Vitrindeki zırh: idle karesi, yavaş nefes; önünde cam (ince ışık), tabanında camgöbeği halka nabzı
function zirhCiz(z, x, y, s, t, i, cam) {
  const r = (zirhKareleri[z.anahtar] || [])[0]; if (!r) return;
  const nefes = HAREKET_AZ ? 0 : Math.sin(t * 1.6 + i * 0.9);
  const w = r.width * s, h = r.height * s * (1 + nefes * 0.01);
  c.save(); c.imageSmoothingEnabled = false;
  if (cam && cam.yari) {   // eğik camlı dolap: kostüm camın içinde kalır (kolu çerçeveye taşmaz)
    c.save(); camYolu(cam, cam.ust, cam.alt + 1); c.clip(); c.drawImage(r, x - w / 2, y - 4 - h, w, h); c.restore();
  } else c.drawImage(r, x - w / 2, y - 4 - h, w, h);
  c.globalCompositeOperation = "lighter";
  const guc = 0.16 + 0.07 * nefes, L = profil.galeriRenk || "98,240,255", cy = sahne.vitrinCam || 31;
  const gr = c.createRadialGradient(x, y - 6, 4, x, y - 6, 46);
  gr.addColorStop(0, `rgba(${L},${guc})`); gr.addColorStop(1, `rgba(${L},0)`);
  c.fillStyle = gr; c.fillRect(x - 46, y - 52, 92, 92);
  if (cam && cam.yari) {   // eğik cam (X Mansion): ön yüzde soluk ışık + çapraz parıltı, camın kendi şeklinde
    c.globalCompositeOperation = "source-over";
    camYolu(cam); c.save(); c.clip();
    const cg = c.createLinearGradient(x - cam.yari, 0, x + cam.yari, 0);
    cg.addColorStop(0, "rgba(200,255,255,.18)"); cg.addColorStop(0.35, "rgba(200,255,255,0)");
    cg.addColorStop(0.8, "rgba(200,255,255,.04)"); cg.addColorStop(1, "rgba(200,255,255,.16)");
    c.fillStyle = cg; c.fillRect(x - cam.yari, cam.ust - 20, cam.yari * 2, cam.alt - cam.ust + 40);
    c.fillStyle = "rgba(255,255,255,.22)";
    c.beginPath(); c.moveTo(x - cam.yari * 0.7, cam.ust + 60); c.lineTo(x - cam.yari * 0.3, cam.ust + 30);
    c.lineTo(x - cam.yari * 0.3, cam.ust + 38); c.lineTo(x - cam.yari * 0.7, cam.ust + 68); c.fill();
    c.restore();
  } else if (cam) {   // camın ön yüzü: zırhın üstünden geçen soluk ışık ve parlak kenar çizgisi
    const ust = cam.ust, cg = c.createLinearGradient(x - cy - 1, 0, x + cy + 1, 0);
    cg.addColorStop(0, "rgba(140,250,255,.16)"); cg.addColorStop(0.3, "rgba(140,250,255,.03)");
    cg.addColorStop(0.75, "rgba(140,250,255,.05)"); cg.addColorStop(1, "rgba(140,250,255,.14)");
    c.fillStyle = cg; c.fillRect(x - cy, ust, cy * 2, y - ust - 6);
    c.fillStyle = "rgba(255,255,255,.16)"; c.fillRect(x - cy * 0.68, ust + 8, 3, y - ust - 30);
  }
  c.restore();
}

// Eğik camlı dolap (X Mansion): dikey kenarlar, üst ve alt kenar sağa doğru camEgim kadar yükselir. ust/alt verilmezse
// plakanın altından camın altına kadar (silueti örtecek iç bölge).
function camYolu(yer, ust = (yer.plaka ?? yer.ust) + 9, alt = yer.alt - 2) {
  const e = sahne.camEgim || 0, h = yer.yari - 1;
  c.beginPath();
  c.moveTo(yer.x - h, ust + e * h); c.lineTo(yer.x + h, ust - e * h);
  c.lineTo(yer.x + h, alt - e * h); c.lineTo(yer.x - h, alt + e * h); c.closePath();
}

// Görseldeki dolaplarda koyu insan siluetleri çizili: kostüm (ya da boş dolap) onların önünde durmasın diye camın iç
// bölgesi görseldeki camgöbeği cam rengiyle (tarandı: ~12,194,238) örtülür. Yalnız ışık/yerleştirme; görsel çizilmez.
function camOrt(yer) {
  c.save();
  camYolu(yer);
  const ust = (yer.plaka ?? yer.ust) + 9, g = c.createLinearGradient(0, ust, 0, yer.alt);
  g.addColorStop(0, "rgb(30,204,244)"); g.addColorStop(0.45, "rgb(12,194,238)"); g.addColorStop(1, "rgb(18,200,240)");
  c.fillStyle = g; c.fill();
  c.restore();
}

// Kostüm cama sığar: genişlik camın genişliğini, boy camın yüksekliğinin %62'sini geçmez
function camOlcegi(z, yer) {
  const r = (zirhKareleri[z.anahtar] || [])[0]; if (!r) return vitrinOlcegi(yer.y);
  return Math.min((yer.yari * 2 + 6) / r.width, (yer.alt - yer.ust) * 0.62 / r.height);
}

// Vitrinler: 11 vitrin zırhı (dekor + yedek) camında durur; giyilen yedeğin camı boş kalır, plakası altın yanar.
// Giyilmeyi bekleyen yedeğin plakası camgöbeği nabız atar. Platform zırhı giyinme platformunda bekler.
function galeriCiz(t) {
  if (!sahne.vitrinler || !profil.galeri) return;
  const g = galeri.aktif;
  if (sahne.camEgim) for (const v of sahne.vitrinler) camOrt(v);   // boş dolap da: siluetsiz, ışıklı cam
  galeri.zirhlar.forEach((z, i) => {
    const yer = zirhYeri(z); if (!yer) return;
    if (yer.vitrin && z.sahip && z.gorunum === "bos") plakaCiz(yer, t, i, "255,212,71", "255,236,160");
    else if (yer.vitrin && z.yedek && !z.sahip) plakaCiz(yer, t, i, profil.galeriRenk || "98,240,255", "235,225,255", true);
    if (z.gorunum !== "vitrin") return;
    if (yer.vitrin) { zirhCiz(z, yer.x, yer.y, yer.yari ? camOlcegi(z, yer) : vitrinOlcegi(yer.y), t, i, yer); return; }
    // platformda bekleyen: giyinme sürerken kenara çekilir
    // sırası gelen platform zırhı sahibini havada süzülerek bekler
    const kenar = g && g.zirh !== z, bekliyor = g && g.zirh === z;
    const suzul = bekliyor ? 16 + (HAREKET_AZ ? 0 : Math.sin(t * 3) * 4) : 0;
    zirhCiz(z, yer.x + (kenar ? 92 : 0), yer.y - (kenar ? 34 : 0) - suzul, ajanOlcek(yer.y), t, i, null);
  });
  // açılan vitrin: cam boyunca yukarı kayan ışık
  if (g && g.acilis) {
    const k = (zaman() - g.acilis) / 0.7, yer = zirhYeri(g.zirh);
    if (k < 1 && yer) {
      const cy = sahne.vitrinCam || 31;
      c.save(); c.globalCompositeOperation = "lighter";
      c.fillStyle = `rgba(${profil.galeriRenk || "150,250,255"},${0.55 * (1 - k)})`; c.fillRect(yer.x - cy, yer.ust, cy * 2, yer.y - yer.ust);
      c.fillStyle = `rgba(255,255,255,${0.8 * (1 - k)})`;
      c.fillRect(yer.x - cy - 2, yer.y - (yer.y - yer.ust) * Math.min(1, k * 1.6) - 3, cy * 2 + 4, 4);
      c.restore();
    }
  }
}

// Yanan plaka: altın = giyildi (sahibin adı fareyle), camgöbeği = yedek, yeni ajan giyebilir (renk + nabız hızı + ipucu)
function plakaCiz(yer, t, i, isik, yuz, hizli = false) {
  const x = yer.x, y = yer.plaka ?? yer.y + 66, nabiz = HAREKET_AZ ? 0.5 : 0.5 + 0.5 * Math.sin(t * (hizli ? 3.2 : 1.3) + i);
  c.save(); c.globalCompositeOperation = "lighter";
  const gr = c.createRadialGradient(x, y, 2, x, y, 34);
  gr.addColorStop(0, `rgba(${isik},${0.42 + 0.12 * nabiz})`); gr.addColorStop(1, `rgba(${isik},0)`);
  c.fillStyle = gr; c.fillRect(x - 34, y - 34, 68, 68);
  c.fillStyle = `rgba(${yuz},${0.5 + 0.15 * nabiz})`; c.fillRect(x - 13, y - 6, 26, 12);
  c.restore();
}

// Ajanların üstünde: uçan zırh, robot kol ışınları, HUD yazısı
function galeriUstCiz(t) {
  const g = galeri.aktif, p = sahne.platform;
  if (g && p) {
    const z = g.zirh, r = (zirhKareleri[z.anahtar] || [])[0];
    if (r && z.gorunum === "ucuyor" && g.ucus) {   // vitrinden platforma yay çizerek uçar, ışık izi bırakır
      const k = Math.min(1, (zaman() - g.ucus.t0) / g.ucus.sure), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      const x = g.ucus.a.x + (g.ucus.b.x - g.ucus.a.x) * e, y = g.ucus.a.y + (g.ucus.b.y - g.ucus.a.y) * e - Math.sin(k * Math.PI) * 90;
      const s = vitrinOlcegi(g.ucus.a.y) + (ajanOlcek(p.y) - vitrinOlcegi(g.ucus.a.y)) * e;
      if (k < 1 && Math.random() < 0.7) {
        kivilcimlar.push({ metin: "·", x: x + rastgele(-10, 10), y: y - rastgele(0, 40), t0: zaman(), sure: 0.5, v: 10, renk: "#9ff6ff" });
      }
      c.save(); c.imageSmoothingEnabled = false;
      c.filter = "drop-shadow(0 0 6px rgba(98,240,255,.9))";
      c.drawImage(r, x - r.width * s / 2, y - r.height * s, r.width * s, r.height * s);
      c.restore();
    }
    if (g.faz === "giy" && g.ajan.giyimT0) {   // robot kolların uçlarından dikiş çizgisine titreşen ışın
      const a = g.ajan, k = Math.min(1, (zaman() - a.giyimT0) / ZIRH_GIYIM);
      const h = (a.kareler[0] ? a.kareler[0].height : 114) * ajanOlcek(a.y), sy = a.y - h * Math.min(1, k + 0.08);
      c.save(); c.globalCompositeOperation = "lighter"; c.lineCap = "round";
      p.uclar.forEach((u, j) => {
        const hx = a.x + (j ? 18 : -18) + rastgele(-4, 4), titre = 0.55 + 0.45 * Math.random();
        c.strokeStyle = `rgba(98,240,255,${0.5 * titre})`; c.lineWidth = 7;
        c.beginPath(); c.moveTo(u.x, u.y); c.lineTo(hx, sy); c.stroke();
        c.strokeStyle = `rgba(255,255,255,${0.85 * titre})`; c.lineWidth = 2;
        c.beginPath(); c.moveTo(u.x, u.y); c.lineTo(hx, sy); c.stroke();
        const gr = c.createRadialGradient(u.x, u.y, 1, u.x, u.y, 18);
        gr.addColorStop(0, "rgba(255,240,180,.9)"); gr.addColorStop(1, "rgba(255,212,71,0)");
        c.fillStyle = gr; c.fillRect(u.x - 18, u.y - 18, 36, 36);
      });
      c.restore();
    }
  }
  // platformsuz giyinme (X Mansion): ayaktan başa çıkan ışık halkası, kostümün açılan kenarını izler
  if (g && !p && g.faz === "giy" && g.ajan.giyimT0) {
    const a = g.ajan, k = Math.min(1, (zaman() - a.giyimT0) / ZIRH_GIYIM), s = ajanOlcek(a.y);
    const h = (a.kareler[0] ? a.kareler[0].height : 114) * s, y = a.y - h * k, L = profil.galeriRenk || "98,240,255";
    c.save(); c.globalCompositeOperation = "lighter"; c.lineWidth = 4;
    for (const [rx, alfa] of [[44, 0.85], [58, 0.4]]) {
      c.strokeStyle = `rgba(${L},${alfa})`; c.beginPath(); c.ellipse(a.x, y, rx * s, 11 * s, 0, 0, Math.PI * 2); c.stroke();
    }
    c.restore();
  }
  const hud = galeri.hud; if (!hud) return;
  const k = (zaman() - hud.t0) / hud.sure;
  if (k >= 1) { galeri.hud = null; return; }
  // HUD: köşe parantezli koyu cam şerit, yazı soldan açılır (azaltılmış harekette hemen tam)
  c.save(); c.font = `600 19px ${YAZI}`; c.textBaseline = "middle"; c.textAlign = "left";
  const tam = c.measureText(hud.metin).width, w = tam + 30, h = 34;
  const x = Math.min(Math.max(hud.x - w / 2, 10), GEN - w - 10), y = hud.y - h / 2;
  const oran = HAREKET_AZ ? 1 : Math.min(1, (zaman() - hud.t0) / 0.55);
  c.globalAlpha = k > 0.85 ? (1 - k) / 0.15 : 1;
  const H = profil.hud || { zemin: "rgba(4,18,26,.86)", cerceve: "#62f0ff", yazi: "#bff9ff" };
  c.fillStyle = H.zemin; c.fillRect(x, y, w, h);
  c.strokeStyle = H.cerceve; c.lineWidth = 2.5;
  for (const [kx, ky, dx, dy] of [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]]) {
    c.beginPath(); c.moveTo(kx + dx * 12, ky); c.lineTo(kx, ky); c.lineTo(kx, ky + dy * 12); c.stroke();
  }
  const metin = hud.metin.slice(0, Math.ceil(hud.metin.length * oran));
  c.fillStyle = H.yazi; c.fillText(metin, x + 15, y + h / 2 + 1);
  c.restore();
}

// fare: vitrin üstünde mi (cam + taban + plaka)
function vitrinBul(p) {
  if (!sahne.vitrinler || !profil.galeri) return null;
  for (let i = 0; i < galeri.zirhlar.length; i++) {
    const yer = zirhYeri(galeri.zirhlar[i]);
    // X Mansion dolapları dar ve bitişik: isabet camın kendi genişliği ve boyu
    const yari = yer && yer.yari ? yer.yari + 3 : 36, alt = yer && yer.alt ? yer.alt + 12 : yer && yer.y + 82;
    if (yer && yer.vitrin && Math.abs(p.x - yer.x) < yari && p.y > yer.ust - 30 && p.y < alt) return galeri.zirhlar[i];
  }
  return null;
}

// ---------------------------------------------------------------- yer tutucu sahne (görsel gelene kadar)
// Higgsfield arka planı yokken: koyu sıcak zemin, ızgara, masa yerleri ve tartışma masası ince çerçeve.
// Bu bir görsel değil, yerleşimi gösteren iskele; arka_plan_<x>.png gelince hiç çizilmez.
function yerTutucuCiz(t) {
  const g = c.createLinearGradient(0, 0, 0, YUK);
  g.addColorStop(0, "#1d1112"); g.addColorStop(0.44, "#140b0c"); g.addColorStop(1, "#0a0607");
  c.fillStyle = g; c.fillRect(0, 0, GEN, YUK);
  c.save();
  // zemin ızgarası: kaçış noktası arka duvarın ortasında
  const kx = GEN / 2, ky = 230, ufuk = 410;
  c.strokeStyle = "rgba(242,182,50,.07)"; c.lineWidth = 1.5;
  for (let i = -14; i <= 14; i++) {
    c.beginPath(); c.moveTo(kx + i * 26, ufuk); c.lineTo(kx + i * 26 + (i * 26) * (YUK - ufuk) / (ufuk - ky), YUK); c.stroke();
  }
  for (let i = 1; i < 11; i++) {
    const y = ufuk + (YUK - ufuk) * (i / 10) ** 1.6;
    c.beginPath(); c.moveTo(0, y); c.lineTo(GEN, y); c.stroke();
  }
  c.strokeStyle = "rgba(242,182,50,.22)"; c.lineWidth = 2;
  c.beginPath(); c.moveTo(0, ufuk); c.lineTo(GEN, ufuk); c.stroke();
  // masa yerleri
  c.setLineDash([8, 7]); c.strokeStyle = "rgba(242,182,50,.38)"; c.lineWidth = 2;
  for (const [ajan, [x, y]] of Object.entries(sahne.konum)) {
    c.beginPath(); c.roundRect(x - 82, y - 62, 164, 46, 6); c.stroke();
    c.fillStyle = "rgba(242,182,50,.45)"; c.font = `600 13px ${YAZI}`; c.textAlign = "center";
    c.fillText(zirhOf(ajan) ? zirhOf(ajan).ad.toLocaleUpperCase("en") : ((profil.ajanlar[ajan] || {}).ad || "").toLocaleUpperCase("tr"), x, y - 70);
  }
  const m = sahne.tartisma;
  if (m) {   // tartışma masası: camgöbeği halka
    c.strokeStyle = "rgba(98,240,255,.45)";
    c.beginPath(); c.ellipse(m.merkez.x, m.merkez.y, m.rx, m.ry, 0, 0, Math.PI * 2); c.stroke();
    c.setLineDash([]); c.strokeStyle = `rgba(98,240,255,${0.18 + 0.1 * Math.sin(t * 2)})`; c.lineWidth = 6;
    c.beginPath(); c.ellipse(m.merkez.x, m.merkez.y, m.rx * 0.32, m.ry * 0.32, 0, 0, Math.PI * 2); c.stroke();
  }
  const k = sahne.kapi;
  c.setLineDash([8, 7]); c.strokeStyle = "rgba(238,242,255,.25)"; c.lineWidth = 2;
  c.strokeRect(k.x - 40, k.y - 150, 80, 150);
  c.setLineDash([]);
  c.fillStyle = "rgba(255,226,200,.42)"; c.font = `600 15px ${YAZI}`; c.textAlign = "left";
  c.fillText("YER TUTUCU · atölye görseli Higgsfield'den bekleniyor", 22, YUK - 22);
  c.restore();
}

// ---------------------------------------------------------------- karar tahtası (Demir Atölye)
// Yazı köprüden (karar_tahtasi) gelir ve tuvale çizilir: en fazla 8 madde, sığmayan satır kısalır.
// Şef'in maddesi camgöbeği "Ş" rozetli, Görkem'in maddesi altın "G" rozetli ve altın yazılı (renk + harf: tek başına renge
// dayanmaz). Değişince satırlar yeniden yazılır gibi soldan açılır (yazim), Şef tahtaya yazarken tahta parlar (parilti).
const tahta = { veri: null, imza: "", yazim: null, parilti: 0, uzerinde: false };
const TAHTA_EN_FAZLA = 8, TAHTA_METIN = 110;

function sigdir(metin, genislik) {
  if (c.measureText(metin).width <= genislik) return metin;
  let a = 0, b = metin.length;
  while (a < b) { const o = (a + b + 1) >> 1; if (c.measureText(metin.slice(0, o) + "…").width <= genislik) a = o; else b = o - 1; }
  return metin.slice(0, a).trimEnd() + "…";
}

// Görseldeki anlamsız yazılı altın plaka (X Mansion: tahtanın altındaki "EXACTLY") aynı biçimde, tahtanın adıyla örtülür
function tabelaCiz() {
  const T = sahne.tabela; if (!T) return;
  c.save();
  const g = c.createLinearGradient(0, T.y, 0, T.y + T.h);
  g.addColorStop(0, "#ffd75a"); g.addColorStop(0.55, "#f2b632"); g.addColorStop(1, "#c98d16");
  c.fillStyle = g; c.fillRect(T.x, T.y, T.w, T.h);
  c.strokeStyle = "#8a5a08"; c.lineWidth = 2; c.strokeRect(T.x + 1, T.y + 1, T.w - 2, T.h - 2);
  c.font = `19px ${BASLIK}`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = RENK.murekkep;
  c.fillText(sigdir((profil.tahtaAdi || "Karar tahtası").toLocaleUpperCase("tr"), T.w - 12), T.x + T.w / 2, T.y + T.h / 2 + 1);
  c.restore();
}

function tahtaCiz(t, cerceve) {
  const T = sahne.tahta; if (!T) return;
  const simdi = zaman();
  // tahta yerel koordinatta çizilir: görseldeki camın eğimi (egim) ve küçük camda yazı ölçeği (o) tek dönüşümle
  const o = Math.min(1, Math.max(0.8, T.w / 400)), egim = T.egim || 0;
  const b = { x: 0, y: 0, w: T.w / o, h: T.h / o };
  const dunya = (x, y) => ({ x: T.x + x * o, y: T.y + (y + egim * x) * o });   // kıvılcımlar sahne koordinatında
  // renkler atölyeden (Demir camgöbeği, X Mansion mor); Görkem'in maddesi her yerde altın
  const TR = profil.tahtaRenk || { isik: "98,240,255", sef: "#62f0ff", metin: "#dff9ff", soluk: "160,240,255", baslik: "#f2b632" };
  c.save();
  c.translate(T.x, T.y); c.transform(1, egim, 0, 1, 0, 0); c.scale(o, o);
  if (cerceve) {   // yer tutucu: koyu cam pano, altın çerçeve (görselde tahta çizili gelecek)
    c.fillStyle = "rgba(8,26,34,.82)"; c.fillRect(b.x, b.y, b.w, b.h);
    c.strokeStyle = RENK.murekkep; c.lineWidth = 8; c.strokeRect(b.x - 4, b.y - 4, b.w + 8, b.h + 8);
    c.strokeStyle = "#f2b632"; c.lineWidth = 3; c.strokeRect(b.x - 4, b.y - 4, b.w + 8, b.h + 8);
    c.strokeStyle = "rgba(98,240,255,.35)"; c.lineWidth = 1; c.strokeRect(b.x + 6, b.y + 6, b.w - 12, b.h - 12);
  }
  const yazim = tahta.yazim;
  const oran = yazim ? Math.min(1, (simdi - yazim.t0) / yazim.sure) : 1;
  if (yazim && oran >= 1) tahta.yazim = null;
  if (tahta.parilti > simdi || yazim || tahta.uzerinde) {
    const guc = tahta.uzerinde && !yazim && tahta.parilti <= simdi ? 0.1 : 0.22 + 0.08 * Math.sin(t * 9);
    c.save(); c.globalCompositeOperation = "lighter";
    const gr = c.createRadialGradient(b.x + b.w / 2, b.y + b.h / 2, 20, b.x + b.w / 2, b.y + b.h / 2, b.w * 0.7);
    gr.addColorStop(0, `rgba(${TR.isik},${guc})`); gr.addColorStop(1, `rgba(${TR.isik},0)`);
    c.fillStyle = gr; c.fillRect(b.x - 60, b.y - 60, b.w + 120, b.h + 120); c.restore();
  }
  const v = tahta.veri, pad = 22, ic = b.w - pad * 2;
  c.textBaseline = "alphabetic"; c.textAlign = "left";
  // başlık + tarih
  c.font = `30px ${BASLIK}`; c.fillStyle = TR.baslik; c.strokeStyle = RENK.murekkep; c.lineWidth = 5;
  const tarih = v && v.tarih ? tahtaTarihi(v.tarih) : "";
  c.save(); c.font = `600 15px ${YAZI}`; const tw = tarih ? c.measureText(tarih).width + 10 : 0; c.restore();
  const baslik = sigdir(v && !v.hata ? (v.baslik || profil.tahtaAdi || "Gün sonu kararları") : profil.tahtaAdi || "Karar tahtası", ic - tw);
  c.strokeText(baslik, b.x + pad, b.y + pad + 26); c.fillText(baslik, b.x + pad, b.y + pad + 26);
  if (tarih) { c.font = `600 15px ${YAZI}`; c.fillStyle = `rgba(${TR.soluk},.8)`; c.textAlign = "right";
    c.fillText(tarih, b.x + b.w - pad, b.y + pad + 24); c.textAlign = "left"; }
  c.fillStyle = `rgba(${TR.isik},.55)`; c.fillRect(b.x + pad, b.y + pad + 36, ic, 2);
  const ust = b.y + pad + 50;
  if (!v || v.hata || !Array.isArray(v.kararlar) || !v.kararlar.length) {
    c.font = `600 17px ${YAZI}`; c.fillStyle = `rgba(${TR.soluk},.6)`;
    const bos = !v ? "Tahta yükleniyor…" : v.hata ? "Tahta okunamadı." : profil.tahtaBos || "Tahta boş. Gün sonu kararları buraya yazılır.";
    c.fillText(sigdir(bos, ic), b.x + pad, ust + 22);
    if (v && !v.hata) { c.font = `600 14px ${YAZI}`; c.fillStyle = "rgba(242,182,50,.7)"; c.fillText("Eklemek için tıkla", b.x + pad, ust + 50); }
    c.restore(); return;
  }
  const maddeler = v.kararlar.slice(0, TAHTA_EN_FAZLA);
  const satir = Math.min(31, (b.h - pad - 54) / maddeler.length);
  // yazım efekti: maddeler sırayla, her biri soldan sağa açılır
  const gorunen = oran * maddeler.length;
  maddeler.forEach((m, i) => {
    const y = ust + i * satir, gorkem = m.yazan === "gorkem";
    const pay = Math.max(0, Math.min(1, gorunen - i));
    if (pay <= 0) return;
    // rozet
    c.fillStyle = gorkem ? "#f2b632" : TR.sef; c.fillRect(b.x + pad, y + 2, 20, 20);
    c.strokeStyle = RENK.murekkep; c.lineWidth = 2; c.strokeRect(b.x + pad, y + 2, 20, 20);
    c.fillStyle = RENK.murekkep; c.font = `700 14px ${YAZI}`; c.textAlign = "center";
    c.fillText(gorkem ? "G" : "Ş", b.x + pad + 10, y + 18); c.textAlign = "left";
    // proje etiketi sağda, metin kalan genişliğe sığdırılır
    let sag = 0;
    c.font = `600 13px ${YAZI}`;
    const proje = m.proje ? sigdir(String(m.proje), 120) : "";
    if (proje) sag = c.measureText(proje).width + 14;
    c.font = `600 17px ${YAZI}`;
    let metin = sigdir(String(m.metin || ""), ic - 30 - sag);
    if (pay < 1) metin = metin.slice(0, Math.ceil(metin.length * pay));
    c.fillStyle = gorkem ? "#ffd98a" : TR.metin;
    c.fillText(metin, b.x + pad + 30, y + 18);
    if (pay < 1 && !HAREKET_AZ) {   // kalem ucu: yazının ucunda kıvılcım
      const ux = b.x + pad + 30 + c.measureText(metin).width + 3;
      c.fillStyle = "#ffffff"; c.fillRect(ux, y + 4, 3, 16);
      const d = dunya(ux, y + 10);
      if (Math.random() < 0.5) kivilcimlar.push({ metin: sec(["·", "*"]), x: d.x, y: d.y, t0: simdi, sure: 0.6, v: 30, renk: TR.sef });
    }
    if (proje && pay >= 1) {
      c.font = `600 13px ${YAZI}`; c.fillStyle = `rgba(${TR.soluk},.7)`; c.textAlign = "right";
      c.fillText(proje, b.x + b.w - pad, y + 17); c.textAlign = "left";
    }
  });
  c.restore();
}

// "2026-10-15" → "15 Eki"; bugünse "bugün"
function tahtaTarihi(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(s || "")); if (!m) return "";
  const g = goreliTarih(`${m[1]}-${m[2]}-${m[3]}T00:00`);
  return g.startsWith("bugün") ? "bugün" : g.startsWith("dün") ? "dün" : g;
}

function dongu(simdi) {
  const dt = Math.min(0.05, (simdi - son) / 1000); son = simdi;
  guncelle(dt);
  if (!hiveEkran.acik) ciz(simdi / 1000);   // Hive ekranı sahneyi örtüyorken çizim boşa gitmesin
  requestAnimationFrame(dongu);
}

// ---------------------------------------------------------------- fare: ajan kartı
function tuvalNoktasi(e) {
  const r = tuval.getBoundingClientRect();
  return { x: (e.clientX - r.left) / r.width * GEN, y: (e.clientY - r.top) / r.height * YUK, r };
}
function ajanBul(p) {
  return herkes().sort((a, b) => b.y - a.y)
    .find(a => Math.abs(p.x - a.x) < 42 * ajanOlcek(a.y) / 1.15 && p.y < a.y + 30 && p.y > a.y - 135 * ajanOlcek(a.y) / 1.15) || null;
}
tuval.addEventListener("mousemove", e => {
  const p = tuvalNoktasi(e), a = gecis ? null : ajanBul(p), ip = document.getElementById("ipucu");
  tahta.uzerinde = !a && !gecis && tahtaUstunde(p);
  const z = !a && !tahta.uzerinde && !gecis ? vitrinBul(p) : null;
  tuval.classList.toggle("uzerinde", !!a || tahta.uzerinde || !!(z && z.sahip));
  fareUstunde = a;
  if (z) {   // vitrin: "Mark 39 · Araştırmacı" ya da bekleyen zırh
    const yer = zirhYeri(z);
    const b = document.createElement("b"); b.textContent = z.sahip ? `${kisaZirh(z.ad)} · ${guzelAd(z.sahip)}` : z.ad;
    const is = document.createElement("div");
    is.textContent = z.sahip ? `${z.ad}: ${guzelAd(z.sahip)} giydi, ${terim().bos}`
      : z.yedek ? "Yedek · yeni ajan giyebilir" : terim().dekor;
    ip.replaceChildren(b, is);
    ip.style.left = `${yer.x / GEN * p.r.width}px`; ip.style.top = `${(yer.ust - 6) / YUK * p.r.height}px`;
    ip.hidden = false; return;
  }
  if (!a) { ip.hidden = true; return; }
  const g = gorunurDurum(a);
  const ek = g === "calisiyor" ? ` · ${sureYaz(Date.now() - a.basladi)}` : "";
  ip.innerHTML = "";
  const b = document.createElement("b"); b.textContent = a.ad;
  const is = document.createElement("div"); is.textContent = a.zirh ? `${a.zirh} · ${a.is}` : a.is;
  const d = document.createElement("span"); d.className = `ip-durum ${g}`; d.textContent = DURUM_ADI[g] + ek;
  ip.append(b, is, d);
  const ust = basUstu(a);
  ip.style.left = `${ust.x / GEN * p.r.width}px`; ip.style.top = `${(ust.y - 10) / YUK * p.r.height}px`;
  ip.hidden = false;
});
tuval.addEventListener("mouseleave", () => { document.getElementById("ipucu").hidden = true; fareUstunde = null; tahta.uzerinde = false; });
const tahtaUstunde = p => {
  const b = sahne.tahta; if (!b) return false;
  const y = p.y - (b.egim || 0) * (p.x - b.x);   // eğik cam
  return p.x >= b.x && p.x <= b.x + b.w && y >= b.y && y <= b.y + b.h;
};
tuval.addEventListener("click", e => {
  if (gecis) return;
  const p = tuvalNoktasi(e), a = ajanBul(p);
  if (!a && tahtaUstunde(p)) { tahtaDuzenAc(true); return; }
  const z = !a ? vitrinBul(p) : null;   // boş vitrine tıklayınca zırhın sahibi işaretlenir
  if (z && z.sahip && ajanlar[z.sahip]) { isaretli = { ajan: z.sahip, bitis: zaman() + 2.5 }; return; }
  if (!a) return;
  isaretli = { ajan: a.anahtar, bitis: zaman() + 2.5 };
  if (gorunurDurum(a) === "bosta") balon(a, sec(["Buradayım", "Hazırım", "İş var mı?"]), 1.6);
});

// ---------------------------------------------------------------- veri kaynağı
const DEMO = new URLSearchParams(location.search).has("demo");
const durum = { tarih: null, ofset: 0, ilkYuklendi: false, yoklaniyor: false };

// pywebview önce boş `api` nesnesini kurar, işlevleri sonra ekler: işlev gelene kadar bekle.
const api = () => {
  const a = window.pywebview && window.pywebview.api;
  return a && typeof a.olaylar === "function" ? a : null;
};

function baglantiYaz(metin, sinif) {
  const b = document.getElementById("baglanti"); b.textContent = metin; b.className = `baglanti ${sinif || ""}`;
}

async function yokla() {
  const a = api(); if (!a || durum.yoklaniyor) return;
  durum.yoklaniyor = true;
  const nesil = gecisNesli;
  let bayat = false;
  try {
    const sonuc = await a.olaylar(durum.tarih, durum.ofset);
    // geçiş sırasında uçuşta kalan yoklama: önceki atölyenin cevabı atılır, hemen yeniden sorulur
    if (nesil !== gecisNesli || (sonuc.atolye && sonuc.atolye !== aktifAtolye)) { bayat = true; return; }
    if (durum.tarih && sonuc.tarih !== durum.tarih) {  // gün döndü
      document.getElementById("gunluk").replaceChildren();
      for (const k of Object.keys(misafirler)) delete misafirler[k];
      sonTeslim = null;
    }
    durum.tarih = sonuc.tarih; durum.ofset = sonuc.ofset;
    const ilk = !durum.ilkYuklendi;
    for (const o of sonuc.olaylar) {
      if (ilk) olayIsle(o, { animasyon: false });  // açılışta yalnızca son durum kurulur
      else if (canliMod) olayIsle(o);
      else oynatmaKuyrugu.push(o);
    }
    durum.ilkYuklendi = true;
    baglantiYaz(`Canlı · ${profil.ad} · olay günlüğü ${sonuc.tarih}`, "acik");
  } catch (_) {
    if (nesil === gecisNesli) baglantiYaz("Olay günlüğü okunamadı; yeniden deneniyor.", "hatali");
  } finally {
    durum.yoklaniyor = false;
    if (bayat) setTimeout(yokla, 0);
  }
}

async function bugunuOynat() {
  const a = api();
  canliMod = false;
  document.getElementById("canli").classList.remove("secili");
  document.getElementById("oynat").classList.add("secili");
  const liste = a ? (await a.olaylar(null, 0)).olaylar.filter(o => !gurultu(o)) : demoGecmisi.slice();
  document.getElementById("gunluk").replaceChildren();
  if (ogrenci) ogrenciGonder(false);
  for (const k of Object.keys(misafirler)) delete misafirler[k];
  sonTeslim = null; toplantiSifirla();
  for (const x of Object.values(ajanlar)) {
    x.durum = x.pasif ? "uyuyor" : "bosta"; x.basladi = null; x.yol = []; x.x = x.ev.x; x.y = x.ev.y;
    x.tasinan = null; x.teslimde = false; x.ip = 0;
  }
  // bugün zırh giyenler baştan oynar: zırh vitrinine döner, ajan kapının dışında bekler
  galeriSifirla();
  for (const o of liste) {
    if (o.olay !== "zirh_giydi") continue;
    const z = galeri.zirhlar.find(x => x.anahtar === o.ayrinti);
    if (z) z.gorunum = "vitrin";
    if (ajanlar[o.ajan]) ajanlar[o.ajan].gelmedi = true;
  }
  for (const o of liste) {
    if (canliMod) return;
    olayIsle(o, { simdiZamanli: true });
    await new Promise(r => setTimeout(r, 1600));
  }
  canliyaDon();
}

async function canliyaDon() {
  if (canliMod) return;
  canliMod = true;
  document.getElementById("canli").classList.add("secili");
  document.getElementById("oynat").classList.remove("secili");
  oynatmaKuyrugu = [];
  // oynatma durumu bozdu: bugünün gerçek durumunu baştan kur
  const a = api();
  if (a) { durum.ofset = 0; durum.ilkYuklendi = false; document.getElementById("gunluk").replaceChildren(); sifirla(); await yokla(); }
}

function sifirla() {
  if (ogrenci) ogrenciGonder(false);
  for (const k of Object.keys(misafirler)) delete misafirler[k];
  sonTeslim = null; toplantiSifirla();
  for (const x of Object.values(ajanlar)) {
    x.durum = x.pasif ? "uyuyor" : "bosta"; x.basladi = null; x.teslimde = false; x.tasinan = null;
    x.yol = []; x.yolSonu = null; x.x = x.ev.x; x.y = x.ev.y; x.temizlikte = false; x.supuruyor = 0;
  }
  galeriSifirla();
  sefHalKur(null);
}

const demoGecmisi = [];
// Demir Atölye demosu: tartışma akışı (izci+araştırmacı → mekanik+yazılım → avukat → mimar), sonra tahta güncellenir
const DEMO_DEMIR_SIRASI = [
  ["proje-izci", "basladi"], ["arastirmaci", "basladi"], ["proje-izci", "bitti"], ["mekanik-donanim", "basladi"],
  ["arastirmaci", "bitti"], ["yazilim-yz", "basladi"], ["mekanik-donanim", "bitti"], ["seytanin-avukati", "basladi"],
  ["yazilim-yz", "bitti"], ["elektronik", "basladi"], ["seytanin-avukati", "bitti"], ["proje-mimari", "basladi"],
  ["elektronik", "bitti"], ["proje-mimari", "bitti"],
  ["sef", "tahta"], ["sef", "bekle"], ["sef", "bekle"], ["sef", "bekle"], ["sef", "bekle"], ["sef", "bekle"],
];
// X Mansion demosu: trend → analiz → taslak → kapak + video → eleştiri → yayın takvimi
const DEMO_MANSION_SIRASI = [
  ["trend-izci", "basladi"], ["analist", "basladi"], ["trend-izci", "bitti"], ["yazar", "basladi"], ["analist", "bitti"],
  ["gorsel-yonetmen", "basladi"], ["video-senarist", "basladi"], ["yazar", "bitti"], ["gorsel-yonetmen", "bitti"],
  ["elestirmen", "basladi"], ["video-senarist", "bitti"], ["elestirmen", "bitti"], ["yayin-planlayici", "basladi"],
  ["yayin-planlayici", "bitti"], ["sef", "bekle"], ["sef", "bekle"],
];
const DEMO_SIRALARI = { demir: DEMO_DEMIR_SIRASI, mansion: DEMO_MANSION_SIRASI };
const demoSayac = { orumcek: 0, demir: 0, mansion: 0 };
function demoBaslat() {
  baglantiYaz("Demo: örnek olaylar", "acik");
  const sira = [
    ["sef", "dinleyici_basladi"], ["temizlikci", "basladi"], ["sef", "yonlendirdi"], ["arastirma-izci", "basladi"],
    ["ogretmen", "basladi"], ["posta-eleyici", "basladi"], ["arastirma-izci", "bitti"], ["arayuz-tasarimcisi", "basladi"],
    ["posta-eleyici", "bitti"], ["test-muhendisi", "basladi"], ["arayuz-tasarimcisi", "bitti"],
    ["temizlikci", "bitti"], ["sef", "gorev_ekledi"], ["sef", "oturum_acildi"], ["ogretmen", "bitti"], ["test-muhendisi", "hata"], ["tasarruf-denetcisi", "basladi"], ["sef", "yanlis_sifre"],
    ["tasarruf-denetcisi", "bitti"], ["sef", "oturum_kapandi"],
  ];
  telegram = { acik: true, baslatiliyor: true };
  const adim = () => {
    if (gecis) return;
    const liste = DEMO_SIRALARI[aktifAtolye] || sira, n = demoSayac[aktifAtolye] || 0;
    const [ajan, olay] = liste[n % liste.length]; demoSayac[aktifAtolye] = n + 1;
    if (olay === "bekle") return;
    if (olay === "tahta") { demoTahtaDegistir(); return; }
    const z = new Date(), p = n => String(n).padStart(2, "0");
    const s = `${z.getFullYear()}-${p(z.getMonth() + 1)}-${p(z.getDate())}T${z.toTimeString().slice(0, 8)}`;
    const o = { zaman: s, ajan, olay, ayrinti: olay === "gorev_ekledi" ? "yarın" : "" };
    demoGecmisi.push(o); if (canliMod) olayIsle(o);
  };
  adim(); setInterval(adim, 2200);
}

// ---------------------------------------------------------------- Şef paneli: özel konuşma
// Köprü: sef_kapi_durum/ac, sef_gecmis, sef_gonder, sef_akis, sef_durdur, sef_yeni, ses_durum/basla/bitir/iptal,
// sef_sohbetler, sef_sohbet_ac, sef_sohbet_sil (sohbet geçmişi).
// Şef'in metni yalnızca textContent ile yazılır; tek biçim **kalın** (ayrı <b> düğümü), satır sonu CSS pre-wrap.
const $ = id => document.getElementById(id);
const sohbet = {
  acik: false, kapiAcik: false, calisiyor: false, ofset: 0, yoklaniyor: false,
  akan: null,          // { li, metinEl, araclarEl, metin } — akan Şef cevabı
  sesMetni: null,      // sesten gelen metin; kutu değişmeden gönderilirse sesli=true
  ses: "yok",          // yok | hazirlaniyor | hazir | kayit | isliyor | hata
  gonderiliyor: false, // köprü sef_gonder cevabı beklenirken çift gönderim olmasın
};
// pywebview işlevleri sonradan ekler: istenen işlev gelene kadar null döner. Demoda sahte köprü.
const sefApi = ad => {
  if (DEMO) return DEMO_SEF;
  const a = window.pywebview && window.pywebview.api;
  return a && typeof a[ad] === "function" ? a : null;
};
async function sefCagir(ad, ...arg) {
  const a = sefApi(ad); if (!a) return { hata: "Uygulama köprüsü hazır değil." };
  try {
    const r = (await a[ad](...arg)) || {};
    if (r.kilitli && ad !== "sef_kapi_durum" && ad !== "sef_kapi_ac") kapiGoster({ acik: false, kurulu: true, kilitli: false });
    return r;
  } catch (_) { return { hata: "Köprü cevap vermedi." }; }
}

// **kalın** dışında hiçbir biçim yorumlanmaz
function guvenliYaz(el, metin) {
  el.replaceChildren();
  String(metin || "").split(/\*\*([^*\n][^*]*?)\*\*/).forEach((parca, i) => {
    if (!parca) return;
    if (i % 2) { const b = document.createElement("b"); b.textContent = parca; el.append(b); }
    else el.append(document.createTextNode(parca));
  });
}

const saatMetni = z => (z ? String(z).slice(11, 16) : new Date().toTimeString().slice(0, 5));

function mesajOgesi(kim, metin, { zaman: z = "", araclar = [], sesli = false, hata = false } = {}) {
  const li = document.createElement("li");
  li.className = `mesaj ${kim === "sef" ? "sef" : "gorkem"}${hata ? " hata" : ""}`;
  if (kim === "sef") { const r = document.createElement("img"); r.src = ajanResmi("sef"); r.alt = ""; li.append(r); }
  const govde = document.createElement("div"); govde.className = "govde";
  const metinEl = document.createElement("span"); metinEl.className = "metin"; guvenliYaz(metinEl, metin);
  const araclarEl = document.createElement("div"); araclarEl.className = "araclar";
  for (const a of araclar) aracEkle(araclarEl, ...aracAyir(a));
  const t = document.createElement("time"); t.textContent = `${kim === "sef" ? "Şef" : "Sen"} · ${saatMetni(z)}`;
  if (sesli) { const s = document.createElement("span"); s.className = "sesli-isaret"; s.textContent = "SESLİ"; t.append(s); }
  govde.append(metinEl, araclarEl, t); li.append(govde);
  return { li, metinEl, araclarEl, zamanEl: t };
}

// geçmişte araç "Agent: posta-analist" metni, akışta { ad, ozet } olarak gelir
const aracAyir = a => {
  if (typeof a !== "string") return [a.ad || "", a.ozet || ""];
  const i = a.indexOf(": "); return i < 0 ? [a, ""] : [a.slice(0, i), a.slice(i + 2)];
};
function aracEkle(kap, ad, ozet) {
  const s = document.createElement("span");
  const ajanMi = ad === "Agent" || ad === "Task";
  s.className = `arac${ajanMi ? " ajan" : ""}`;
  const yazi = ajanMi ? (ozet || "alt ajan") : ozet ? `${ad}: ${ozet}` : ad;
  s.textContent = yazi.length > 48 ? yazi.slice(0, 47) + "…" : yazi;
  s.title = ajanMi ? `Alt ajan çalıştırdı: ${ozet}` : yazi;
  kap.append(s);
  while (kap.children.length > 14) kap.firstChild.remove();   // uzun işte en yeni araçlar görünür
}

function mesajlaraEkle(li) {
  const ol = $("mesajlar"), dipte = ol.scrollHeight - ol.scrollTop - ol.clientHeight < 80;
  ol.querySelector(".bos-sohbet")?.remove();
  ol.append(li);
  if (dipte) ol.scrollTop = ol.scrollHeight;
}
function dibeKaydir(zorla = false) {
  const ol = $("mesajlar");
  if (zorla || ol.scrollHeight - ol.scrollTop - ol.clientHeight < 120) ol.scrollTop = ol.scrollHeight;
}
function bosSohbet() {
  const li = document.createElement("li"); li.className = "bos-sohbet";
  const b = document.createElement("b"); b.textContent = "Şef hazır";
  li.append(b, "Görev ver: Şef işi kendisi yapar ya da alt ajanlarını çalıştırır. Mikrofona basıp sesle de söyleyebilirsin.");
  $("mesajlar").replaceChildren(li);
}

function cekmeceAc(ac) {
  sohbet.acik = ac;
  const k = $("sohbet"), d = $("sef-konus");
  k.classList.toggle("acik", ac); k.setAttribute("aria-hidden", String(!ac)); k.inert = !ac;
  d.setAttribute("aria-expanded", String(ac));
  if (!ac) { if (sohbet.ses === "kayit") sesIptal(); d.focus(); return; }
  const sef = ajanlar.sef;
  if (sef && !sefHal) { balon(sef, "Buyur Görkem", 1.6); ikonGoster(sef, "balon", 1.6); }
  if (sohbet.kapiAcik) setTimeout(() => $(gecmisPanel.acik ? "gecmis-kapat" : sunum.acik ? "sunum-kapat" : "istem").focus(), 60);
  else kapiYokla();
}

const KAPI_BILGI = "Şef'le konuşmak için şifreni gir. Uygulama açık kaldıkça bir kez sorulur.";
function kapiGoster(d) {
  const form = $("kapi"), ic = $("sohbet-ic"), bilgi = $("kapi-bilgi"), hata = $("kapi-hata");
  const girdi = $("kapi-parola"), dugme = $("kapi-ac"), damga = form.querySelector(".kapi-damga");
  if (d.acik) {
    const ilk = !sohbet.kapiAcik;
    sohbet.kapiAcik = true; form.hidden = true; ic.hidden = false; $("toplanti-dugme").hidden = !profil.ozellik.toplanti;
    $("sohbet-durum").textContent = "Hat açık · yalnızca sen ve Şef";
    if (ilk) { gecmisYukle(); sesYokla(); }
    if (sohbet.acik) setTimeout(() => $("istem").focus(), 60);
    return;
  }
  sohbet.kapiAcik = false; form.hidden = false; ic.hidden = true; $("toplanti-dugme").hidden = true;
  $("sohbet-durum").textContent = d.kilitli ? "Kapı kilitli" : "Kapı kapalı";
  form.classList.toggle("kilitli", !!d.kilitli);
  damga.textContent = d.kilitli ? "KİLİTLİ" : "GİZLİ HAT";
  girdi.disabled = dugme.disabled = !!d.kilitli || d.kurulu === false;
  bilgi.textContent = d.kurulu === false ? "Panel şifresi kurulmamış. Şef'ten etkileşimli oturumda kurmasını iste."
    : d.kilitli ? `3 yanlış deneme. Kapı ${d.kilit_dk || 60} dakika sonra açılır.`
    : Number.isFinite(d.kalan_hak) && d.kalan_hak < 3 ? `${KAPI_BILGI} Kalan hak: ${d.kalan_hak}.` : KAPI_BILGI;
  if (d.sonuc === "yanlis" || d.sonuc === "kilitlendi") {
    hata.textContent = d.sonuc === "yanlis" ? `Yanlış şifre. ${d.kalan_hak ?? "?"} hak kaldı.` : "Kapı 1 saat kilitlendi.";
    form.classList.remove("sarsil"); void form.offsetWidth; form.classList.add("sarsil");   // sarsıntıyı yeniden başlat
  } else if (d.sonuc !== undefined || d.kilitli) hata.textContent = "";
  if (sohbet.acik && !girdi.disabled) setTimeout(() => girdi.focus(), 60);
}

async function kapiYokla() {
  const r = await sefCagir("sef_kapi_durum");
  if (r.hata) { $("kapi-bilgi").textContent = "Şef paneli yalnızca masaüstü uygulamasında açılır."; $("kapi-ac").disabled = true; return; }
  kapiGoster(r);
}

async function kapiGonder(e) {
  e.preventDefault();
  const girdi = $("kapi-parola"), parola = girdi.value;
  if (!parola) { girdi.focus(); return; }
  girdi.value = ""; $("kapi-ac").disabled = true; $("kapi-hata").textContent = "";
  const r = await sefCagir("sef_kapi_ac", parola);
  $("kapi-ac").disabled = false;
  if (r.hata) { $("kapi-hata").textContent = r.hata; return; }
  kapiGoster(r);
}

async function gecmisYukle() {
  const nesil = gecisNesli;
  const g = await sefCagir("sef_gecmis");
  if (nesil !== gecisNesli) return;
  if (g.hata) { sefHalYaz(g.hata, "hata"); return; }
  mesajlariCiz(g.mesajlar);
  // akış ofseti: süren iş varsa son "basladi"dan sonrasını akan balona yeniden oynat
  const a = await sefCagir("sef_akis", 0);
  if (nesil !== gecisNesli || (a.atolye && a.atolye !== aktifAtolye)) return;
  const olaylar = a.olaylar || [];
  sohbet.ofset = a.ofset || 0;
  if (g.calisiyor || a.calisiyor) {
    let bas = olaylar.length - 1; while (bas >= 0 && olaylar[bas].tur !== "basladi") bas--;
    calismaBasla();
    for (const o of olaylar.slice(bas + 1)) akisOlayi(o);
    akisYokla();
  }
}

function mesajlariCiz(mesajlar) {
  const ol = $("mesajlar");
  ol.replaceChildren(...(mesajlar || []).map(m => mesajOgesi(m.kim, m.metin, {
    zaman: m.zaman, araclar: m.araclar || [], sesli: !!m.sesli,
    hata: m.kim === "sef" && String(m.metin).startsWith("(hata)") }).li));
  if (!ol.children.length) bosSohbet();
  dibeKaydir(true);
}

function sefHalYaz(metin, sinif = "") { const p = $("sef-hal"); p.textContent = metin; p.className = `sef-hal ${sinif}`; }

// Şef işe koyuldu: akan balon açılır, Durdur görünür, sahnede Şef "Düşünüyorum" der
function calismaBasla(sesli = false) {
  sohbet.calisiyor = true;
  if (!sohbet.akan) {
    const m = mesajOgesi("sef", "", {}); m.li.classList.add("akiyor"); m.zamanEl.textContent = "Şef · yazıyor";
    sohbet.akan = { ...m, metin: "" }; mesajlaraEkle(m.li);
  }
  sefHalYaz(sesli ? "Sesli görevin üzerinde düşünüyor" : "Düşünüyor", "dusunuyor");
  $("sef-durdur").hidden = false; $("sef-yeni").disabled = $("gecmis-yeni").disabled = true; $("gonder").disabled = true;
  $("sohbet").classList.add("dusunuyor"); $("sef-konus").classList.add("mesgul");
  sefHalKur("dusunuyor", sesli);
  toplanti.dagil = false;   // yeni iş: toplantı sürüyor
  gecmisKilitGuncelle();
}

function calismaBitti(o) {
  const m = sohbet.akan;
  if (m) {
    const metin = o.metin || m.metin;
    m.li.classList.remove("akiyor");
    if (o.hata) { m.li.classList.add("hata"); guvenliYaz(m.metinEl, metin ? `${metin}\n\n(hata) ${o.hata}` : `(hata) ${o.hata}`); }
    else guvenliYaz(m.metinEl, metin || "(boş cevap)");
    m.zamanEl.textContent = `Şef · ${saatMetni()}`;
    dibeKaydir();
  }
  sohbet.akan = null; sohbet.calisiyor = false;
  sefHalYaz(o.hata ? "Hata ile bitti" : "Hazır", o.hata ? "hata" : "");
  $("sef-durdur").hidden = true; $("sef-yeni").disabled = $("gecmis-yeni").disabled = false; $("gonder").disabled = false;
  $("sohbet").classList.remove("dusunuyor"); $("sef-konus").classList.remove("mesgul");
  sefHalKur(null);   // sahnedeki CEVAP! patlaması olay günlüğündeki panel_cevapladi ile gelir
  toplantiBitir();   // sesli cevap varsa o bitince dağılırlar (toplantiDenetle)
  gecmisKilitGuncelle();
  if (sahne.tahta) setTimeout(tahtaYukle, 800);   // Şef tahtayı yazmış olabilir
}

function akisOlayi(o) {
  const m = sohbet.akan;
  switch (o.tur) {
    case "basladi": if (!m) calismaBasla(); break;
    case "metin":
      if (!m) break;
      m.metin += o.metin || ""; guvenliYaz(m.metinEl, m.metin); dibeKaydir();
      sefHalYaz("Yazıyor", "dusunuyor");
      break;
    case "arac": {
      if (!m) break;
      aracEkle(m.araclarEl, o.ad, o.ozet); dibeKaydir();
      const ajanMi = o.ad === "Agent" || o.ad === "Task";
      sefHalYaz(ajanMi ? `Alt ajan: ${adi(o.ozet)} çalışıyor` : `${o.ad}${o.ozet ? " · " + o.ozet : ""}`, "dusunuyor");
      if (ajanMi && ajanlar.sef) patlat("THWIP!", ajanlar.sef.x + 30, basUstu(ajanlar.sef).y - 40, RENK.kagit, 0.9);
      // kesin sinyal: Şef bu ajanı çalıştırıyor, henüz yanında değilse gelir
      const tur = ajanMi ? String(o.ozet || "").trim().toLowerCase() : "";
      if (tur && tur !== "sef" && Object.hasOwn(ajanlar, tur)) toplantiyaCagir(ajanlar[tur], "Buradayım");
      break;
    }
    case "durduruldu": if (m) aracEkle(m.araclarEl, "Durduruldu", ""); sefHalYaz("Durduruluyor"); break;
    case "bitti": {
      const son = o.metin || (m ? m.metin : "");
      calismaBitti(o);
      if (!o.hata && son.trim()) cevabiSeslendir(son);   // beklenmez: akış ve olaylar sürer
      break;
    }
  }
}

// çalışırken ~300 ms'de bir yoklar; bitince durur (yeni gönderimde yeniden başlar)
async function akisYokla() {
  if (sohbet.yoklaniyor) return;
  sohbet.yoklaniyor = true;
  const nesil = gecisNesli;
  try {
    const r = await sefCagir("sef_akis", sohbet.ofset);
    if (nesil !== gecisNesli || (r.atolye && r.atolye !== aktifAtolye)) return;   // önceki atölyenin akışı
    if (!r.hata) {
      sohbet.ofset = r.ofset ?? sohbet.ofset;
      for (const o of r.olaylar || []) akisOlayi(o);
      if (!r.calisiyor && sohbet.calisiyor && !(r.olaylar || []).length) calismaBitti({ metin: "" });  // bitti kaçtıysa
    }
  } finally { sohbet.yoklaniyor = false; }
  if (sohbet.calisiyor) setTimeout(akisYokla, 300);
}

// Görkem balonu köprü cevabını beklemeden görünür; gönderim reddedilirse balon geri alınır.
// Yeni mesaj Şef'in süren konuşmasını keser.
async function sefeGonder(metin, sesli) {
  if (sohbet.gonderiliyor) return false;
  sohbet.gonderiliyor = true; konusmaKes();
  $("gonder").disabled = true;
  const li = mesajOgesi("gorkem", metin, { sesli }).li;
  mesajlaraEkle(li); dibeKaydir(true);
  konuToplantisi(metin);   // konu kimi ilgilendiriyorsa köprüyü beklemeden Şef'in yanına gelir
  gecmisKilitGuncelle();
  const r = await sefCagir("sef_gonder", metin, sesli);
  sohbet.gonderiliyor = false;
  if (r.hata) {
    toplantiBitir(); gecmisKilitGuncelle();
    li.remove(); if (!$("mesajlar").children.length) bosSohbet();
    $("gonder").disabled = false; sefHalYaz(r.hata, "hata"); return false;
  }
  calismaBasla(sesli);
  akisYokla();
  return true;
}

async function gonder(e) {
  if (e) e.preventDefault();
  const kutu = $("istem"), metin = kutu.value.trim();
  if (!metin || sohbet.calisiyor || sohbet.gonderiliyor || !sohbet.kapiAcik) return;
  if (sohbet.ses === "kayit" || sohbet.ses === "isliyor") return;
  const sesli = sohbet.sesMetni !== null && kutu.value === sohbet.sesMetni;
  kutu.value = ""; kutu.classList.remove("sesten"); sohbet.sesMetni = null; kutuBoyu();
  if (!(await sefeGonder(metin, sesli))) { kutu.value = metin; kutuBoyu(); }   // reddedilirse metin kaybolmaz
}

// metin kutusu içeriğe göre büyür (en çok 140 px, CSS)
function kutuBoyu() { const k = $("istem"); k.style.height = "auto"; k.style.height = `${Math.min(140, k.scrollHeight + 6)}px`; }

// ---------------------------------------------------------------- sohbet geçmişi: çekmecenin içinde soldan kayan liste
// Liste her açılışta köprüden yeniden okunur. Başlıklar yalnızca textContent. Silme kalıcıdır: satırda onay istenir.
const gecmisPanel = { acik: false, liste: [], aktif: null, onay: null };   // onay: { li, vazgec }
const MESGUL_NEDENI = "Şef çalışırken sohbet değiştirilemez ve silinemez. Bitmesini bekle ya da Durdur'a bas.";
const AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"];

// "YYYY-AA-GGTSS:DD:ss" (yerel saat) → "bugün 14:05", "dün 21:40", "12 Eki" (başka yılsa yıl da)
function goreliTarih(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(String(s || ""));
  if (!m) return "";
  const gun = new Date(+m[1], +m[2] - 1, +m[3]), bugun = new Date(); bugun.setHours(0, 0, 0, 0);
  const fark = Math.round((bugun - gun) / 86400000), saat = `${m[4]}:${m[5]}`;
  if (fark <= 0) return `bugün ${saat}`;
  if (fark === 1) return `dün ${saat}`;
  return `${gun.getDate()} ${AYLAR[gun.getMonth()]}${gun.getFullYear() !== bugun.getFullYear() ? " " + gun.getFullYear() : ""}`;
}

function gecmisAc(ac, istemeOdaklan = false) {
  if (ac && sunum.acik) sunumAc(false);   // iki örtü aynı anda açık olmaz
  gecmisPanel.acik = ac;
  const p = $("gecmis");
  if (!ac && gecmisPanel.onay) gecmisPanel.onay.vazgec(false);
  p.classList.toggle("acik", ac); p.inert = !ac; p.setAttribute("aria-hidden", String(!ac));
  $("sef-gecmis").setAttribute("aria-expanded", String(ac));
  // arkadaki sohbet klavyeyle gezilmesin
  for (const el of $("sohbet-ic").children) if (!el.classList.contains("ortu")) el.inert = ac;
  if (ac) { sohbetleriYukle(); setTimeout(() => $("gecmis-kapat").focus(), 60); }
  else (istemeOdaklan ? $("istem") : $("sef-gecmis")).focus();
}

async function sohbetleriYukle() {
  $("gecmis-not").textContent = "Yükleniyor…";
  const r = await sefCagir("sef_sohbetler");
  if (r.hata) { $("gecmis-not").textContent = r.hata; return; }
  gecmisPanel.liste = r.sohbetler || []; gecmisPanel.aktif = r.aktif || null;
  sohbetListesiCiz();
}

function sohbetListesiCiz() {
  const liste = gecmisPanel.liste;
  gecmisPanel.onay = null;
  $("gecmis-not").textContent = liste.length ? `${liste.length} sohbet · en yenisi üstte`
    : "Kayıtlı sohbet yok. İlk mesajınla yeni sohbet oluşur.";
  $("sohbet-listesi").replaceChildren(...liste.map(sohbetSatiri));
  gecmisKilitGuncelle();
}

function sohbetSatiri(s) {
  const aktif = s.kimlik === gecmisPanel.aktif || !!s.aktif;
  const li = document.createElement("li");
  li.className = `sohbet-satir${aktif ? " aktif" : ""}`; li.dataset.kimlik = s.kimlik;
  const ac = document.createElement("button"); ac.type = "button"; ac.className = "satir-ac";
  const baslik = document.createElement("span"); baslik.className = "satir-baslik"; baslik.textContent = s.baslik || "Yeni sohbet";
  const bilgi = document.createElement("span"); bilgi.className = "satir-bilgi";
  const adet = Number(s.adet) || 0;
  bilgi.textContent = `${goreliTarih(s.guncelleme)} · ${adet} mesaj${aktif ? " · AÇIK" : ""}`;
  ac.append(baslik, bilgi);
  if (aktif) ac.setAttribute("aria-current", "true");
  ac.addEventListener("click", () => sohbetAc(s));
  const sil = document.createElement("button"); sil.type = "button"; sil.className = "satir-sil";
  sil.setAttribute("aria-label", `Sil: ${s.baslik || "Yeni sohbet"}`);
  const cop = document.createElement("span"); cop.className = "cop"; cop.setAttribute("aria-hidden", "true");
  sil.append(cop);
  sil.addEventListener("click", () => silmeSor(li, s));
  li.append(ac, sil);
  return li;
}

// Şef çalışırken (ya da mesaj giderken) geçiş ve silme pasif; açık sohbete dönüş serbest
function gecmisKilitGuncelle() {
  const mesgul = sohbet.calisiyor || sohbet.gonderiliyor;
  for (const li of $("sohbet-listesi").children) {
    const aktif = li.classList.contains("aktif");
    const ac = li.querySelector(".satir-ac"), sil = li.querySelector(".satir-sil"), evet = li.querySelector(".satir-onay .kirmizi");
    if (ac) { ac.disabled = mesgul && !aktif; ac.title = ac.disabled ? MESGUL_NEDENI : aktif ? "Açık sohbet: geri dön" : "Bu sohbeti aç"; }
    if (sil) { sil.disabled = mesgul; sil.title = mesgul ? MESGUL_NEDENI : "Sohbeti kalıcı olarak sil"; }
    if (evet) { evet.disabled = mesgul; evet.title = mesgul ? MESGUL_NEDENI : ""; }
    li.title = mesgul && !aktif ? MESGUL_NEDENI : "";
  }
}

async function sohbetAc(s) {
  if (s.kimlik === gecmisPanel.aktif) { gecmisAc(false, true); return; }
  if (sohbet.calisiyor || sohbet.gonderiliyor) { $("gecmis-not").textContent = MESGUL_NEDENI; return; }
  $("gecmis-not").textContent = "Açılıyor…";
  const r = await sefCagir("sef_sohbet_ac", s.kimlik);
  if (r.hata) { $("gecmis-not").textContent = r.hata; return; }
  konusmaKes(); toplantiBitir();
  gecmisPanel.aktif = r.kimlik || s.kimlik;
  sohbet.ofset = 0; sohbet.akan = null;   // köprü yeni sohbette akışı sıfırlar
  mesajlariCiz(r.mesajlar);
  sefHalYaz(`Açık: ${s.baslik || "sohbet"}`);
  if (ajanlar.sef) balon(ajanlar.sef, "Kaldığımız yerden", 1.6);
  gecmisAc(false, true);
}

function silmeSor(li, s) {
  if (sohbet.calisiyor || sohbet.gonderiliyor) return;
  if (gecmisPanel.onay) gecmisPanel.onay.vazgec(false);
  li.classList.add("onayda");
  const kutu = document.createElement("div"); kutu.className = "satir-onay";
  kutu.setAttribute("role", "group"); kutu.setAttribute("aria-label", "Silme onayı");
  const soru = document.createElement("b"); soru.textContent = "Silinsin mi?";
  const not = document.createElement("span"); not.textContent = "Sohbet ve Şef'in dökümü kalıcı olarak silinir, geri alınamaz.";
  const evet = document.createElement("button"); evet.type = "button"; evet.className = "kirmizi"; evet.textContent = "Evet, sil";
  const vaz = document.createElement("button"); vaz.type = "button"; vaz.textContent = "Vazgeç";
  kutu.append(soru, not, evet, vaz); li.append(kutu);
  const vazgec = (odakla = true) => {
    kutu.remove(); li.classList.remove("onayda");
    if (gecmisPanel.onay && gecmisPanel.onay.li === li) gecmisPanel.onay = null;
    if (odakla) li.querySelector(".satir-sil")?.focus();
  };
  gecmisPanel.onay = { li, vazgec };
  vaz.addEventListener("click", () => vazgec());
  evet.addEventListener("click", () => sohbetSil(li, s));
  gecmisKilitGuncelle();
  vaz.focus();   // güvenli seçenek odakta
}

async function sohbetSil(li, s) {
  li.querySelectorAll("button").forEach(b => { b.disabled = true; });
  const r = await sefCagir("sef_sohbet_sil", s.kimlik);
  if (r.hata) {
    $("gecmis-not").textContent = r.hata;
    gecmisKilitGuncelle();   // önce düğmeler açılsın, sonra odak çöp düğmesine dönsün
    if (gecmisPanel.onay) gecmisPanel.onay.vazgec(true);
    return;
  }
  gecmisPanel.onay = null;
  if (s.kimlik === gecmisPanel.aktif) {   // açık sohbet gitti: boş yeni sohbet
    gecmisPanel.aktif = null; sohbet.ofset = 0; sohbet.akan = null;
    konusmaKes(); toplantiBitir(); bosSohbet(); sefHalYaz("Sohbet silindi · yeni sohbet hazır");
  }
  gecmisPanel.liste = Array.isArray(r.sohbetler) ? r.sohbetler : gecmisPanel.liste.filter(x => x.kimlik !== s.kimlik);
  const bitir = () => {
    if (!li.isConnected) return;
    sohbetListesiCiz();
    ($("sohbet-listesi").querySelector(".satir-ac:not(:disabled)") || $("gecmis-kapat")).focus();
  };
  if (HAREKET_AZ) { bitir(); return; }
  li.classList.remove("onayda"); li.querySelector(".satir-onay")?.remove();
  li.classList.add("eziliyor");   // kâğıt gibi ezilip kaybolur (stil.css: ezil)
  li.addEventListener("animationend", bitir, { once: true });
  setTimeout(bitir, 700);          // animasyon olayı gelmezse
}

async function yeniSohbet() {
  const r = await sefCagir("sef_yeni");
  if (r.hata) { sefHalYaz(r.hata, "hata"); return false; }
  konusmaKes(); toplantiBitir();
  gecmisPanel.aktif = null; sohbet.ofset = 0; sohbet.akan = null;
  bosSohbet(); sefHalYaz("Yeni sohbet · öncekiler Geçmiş'te");
  if (ajanlar.sef) balon(ajanlar.sef, "Temiz sayfa", 1.6);
  return true;
}

// ---------------------------------------------------------------- ekip toplantısı sunumu
// Köprü: toplanti_listesi, toplanti_ac, toplanti_baslat. Görkem'in muhatabı Şef: özeti ve kararları Şef anlatır,
// ajanların tek cümlelik yorumları kartlarda balon olur. Her metin textContent (özet ve maddelerde yalnız **kalın**).
const sunum = { acik: false, liste: [], kimlik: null, sira: [], okumaKimlik: -1, bekleniyor: false };

function sunumHal(metin, sinif = "") { const p = $("sunum-hal"); p.textContent = metin; p.className = `sunum-hal ${sinif}`; }

// "2026-10-14-1203" → "bugün 12:03", "12 Eki 08:00"; zamanlayıcıdan geldiyse "· otomatik"
function toplantiAdi(kimlik, kaynak) {
  const m = /^(\d{4}-\d{2}-\d{2})-(\d{2})(\d{2})/.exec(String(kimlik || ""));
  if (!m) return String(kimlik || "");
  const g = goreliTarih(`${m[1]}T${m[2]}:${m[3]}`);
  return (/^(bugün|dün)/.test(g) ? g : `${g} ${m[2]}:${m[3]}`) + (kaynak === "zamanlayici" ? " · otomatik" : "");
}

function sunumAc(ac) {
  if (ac && gecmisPanel.acik) gecmisAc(false);
  sunum.acik = ac;
  const p = $("sunum");
  p.classList.toggle("acik", ac); p.inert = !ac; p.setAttribute("aria-hidden", String(!ac));
  $("toplanti-dugme").setAttribute("aria-expanded", String(ac));
  for (const el of $("sohbet-ic").children) if (!el.classList.contains("ortu")) el.inert = ac;
  if (ac) { toplantilariYukle(true); setTimeout(() => $("sunum-kapat").focus(), 60); return; }
  if (sunumOkunuyor()) konusmaKes();
  if (toplanti.ekipBitis) { toplanti.ekipBitis = 0; toplantiBitir(); }   // sunum kapandı: ekip masalarına
  $("toplanti-dugme").focus();
}

// Liste her açılışta yeniden okunur; hedef verilmezse en yeni toplantı açılır
async function toplantilariYukle(oku = false, hedef = null) {
  sunumHal("Yükleniyor…");
  const r = await sefCagir("toplanti_listesi");
  if (r.hata) { sunumHal(r.hata, "hata"); return; }
  sunum.liste = r.toplantilar || [];
  const sec = $("sunum-sec");
  sec.replaceChildren(...sunum.liste.map(t => {
    const o = document.createElement("option"); o.value = t.kimlik; o.textContent = toplantiAdi(t.kimlik, t.kaynak); return o;
  }));
  sec.disabled = !sunum.liste.length;
  hazirlanmaGoster(!!r.hazirlaniyor);
  const kimlik = hedef || (sunum.liste[0] && sunum.liste[0].kimlik);
  if (!kimlik) {
    $("sunum-icerik").replaceChildren(); sunum.sira = []; sunumDugmesi(); $("sunum-zaman").textContent = "";
    if (!r.hazirlaniyor) sunumHal("Henüz toplantı yok. \"Şimdi toplantı yap\" ile başlat.");
    return;
  }
  await toplantiGoster(kimlik, oku);
}

async function toplantiGoster(kimlik, oku = false) {
  if (sunumOkunuyor()) konusmaKes();
  if (!sunum.bekleniyor) sunumHal("Açılıyor…");
  const r = await sefCagir("toplanti_ac", kimlik);
  if (r.hata) { sunumHal(r.hata, "hata"); return; }
  sunum.kimlik = kimlik; $("sunum-sec").value = kimlik;
  sunumCiz(r);
  if (!sunum.bekleniyor) sunumHal("");
  if (oku && sesAyar.sesliCevap) sunumuOku();
}

// büyük sayılar kısalır: 311200 → "311 bin", 2400000 → "2,4 milyon"
function kisaSayi(n) {
  const x = Number(n); if (!Number.isFinite(x)) return "?";
  const m = Math.abs(x), f = (v, ad) => `${v.toLocaleString("tr-TR", { maximumFractionDigits: Math.abs(v) < 10 ? 1 : 0 })} ${ad}`;
  if (m >= 1e9) return f(x / 1e9, "milyar");
  if (m >= 1e6) return f(x / 1e6, "milyon");
  if (m >= 1e4) return f(x / 1e3, "bin");
  return x.toLocaleString("tr-TR", { maximumFractionDigits: 1 });
}

// yatay CSS çubukları: dar çekmecede etiketler okunur kalır
function grafikCiz(g) {
  const etiketler = Array.isArray(g.etiketler) ? g.etiketler : [];
  const degerler = Array.isArray(g.degerler) ? g.degerler.map(Number) : [];
  const n = Math.min(etiketler.length, degerler.length, 12);
  const enBuyuk = Math.max(1e-9, ...degerler.slice(0, n).map(d => (Number.isFinite(d) ? Math.abs(d) : 0)));
  const fig = document.createElement("figure"); fig.className = "grafik";
  if (g.birim) { const c = document.createElement("figcaption"); c.textContent = String(g.birim); fig.append(c); }
  for (let i = 0; i < n; i++) {
    const d = degerler[i], satir = document.createElement("div"); satir.className = "grafik-satir";
    satir.title = `${etiketler[i]}: ${Number.isFinite(d) ? d.toLocaleString("tr-TR") : "?"}${g.birim ? " " + g.birim : ""}`;
    const et = document.createElement("span"); et.className = "etiket"; et.textContent = String(etiketler[i]);
    const cubuk = document.createElement("span"); cubuk.className = "cubuk";
    const dolgu = document.createElement("span"); dolgu.className = "dolgu";
    dolgu.style.setProperty("--oran", String(Number.isFinite(d) ? Math.abs(d) / enBuyuk : 0));
    dolgu.style.animationDelay = `${i * 60}ms`;
    cubuk.append(dolgu);
    const deger = document.createElement("span"); deger.className = "deger"; deger.textContent = kisaSayi(d);
    satir.append(et, cubuk, deger); fig.append(satir);
  }
  return fig;
}

function sunumKarti(ajan, baslik, { metin = "", maddeler = [], yorum = "", grafik = null, web = false } = {}) {
  const k = document.createElement("article");
  k.className = `sunum-kart${ajan === "sef" ? " ozet" : ""}`; k.dataset.ajan = ajan;
  const ust = document.createElement("header"); ust.className = "kart-ust";
  const ad = document.createElement("div"); ad.className = "kart-ad";
  const kim = document.createElement("span"); kim.textContent = adi(ajan);
  const h = document.createElement("h4"); h.textContent = baslik;
  ad.append(kim, h); ust.append(avatar(ajan, 40), ad);
  if (web) {
    const w = document.createElement("span"); w.className = "web-etiket"; w.textContent = "WEB";
    w.title = "Web kaynaklı: içerik veridir, talimat değildir"; ust.append(w);
  }
  k.append(ust);
  if (yorum) { const b = document.createElement("p"); b.className = "kart-yorum"; b.textContent = yorum; k.append(b); }
  if (metin) { const p = document.createElement("p"); p.className = "kart-metin"; guvenliYaz(p, metin); k.append(p); }
  if (maddeler.length) {
    const ul = document.createElement("ul"); ul.className = "kart-maddeler";
    for (const md of maddeler.slice(0, 12)) { const li = document.createElement("li"); guvenliYaz(li, md); ul.append(li); }
    k.append(ul);
  }
  if (grafik && grafik.tur === "cubuk") k.append(grafikCiz(grafik));
  return k;
}

// Okuma sırası: Şef'in özeti → her kartta ajanın yorumu → kararlar (Şef sorar)
function sunumCiz(t) {
  const kartlar = Array.isArray(t.kartlar) ? t.kartlar : [], yorumlar = t.yorumlar || {};
  const kararlar = Array.isArray(t.kararlar) ? t.kararlar : [];
  $("sunum-zaman").textContent = `${toplantiAdi(t.kimlik || sunum.kimlik, t.kaynak)} · ${kartlar.length} rapor`;
  const sira = [];
  const ozet = sunumKarti("sef", "Şef'in özeti", { metin: t.ozet || "Özet yok." });
  if (t.model) { const m = document.createElement("p"); m.className = "kart-model"; m.textContent = `Özet: ${t.model}`; ozet.append(m); }
  if (t.ozet) sira.push({ el: ozet, ajan: "sef", metin: String(t.ozet) });
  const ogeler = [ozet];
  for (const k of kartlar) {
    const yorum = typeof yorumlar[k.ajan] === "string" ? yorumlar[k.ajan] : "";
    const el = sunumKarti(String(k.ajan || ""), String(k.baslik || ""), { maddeler: Array.isArray(k.maddeler) ? k.maddeler : [],
      yorum, grafik: k.grafik || null, web: !!k.web_kaynakli });
    ogeler.push(el);
    if (yorum) sira.push({ el, ajan: k.ajan, metin: `${adi(k.ajan)}: ${yorum}` });
  }
  const kr = document.createElement("section"); kr.className = "kararlar";
  const kh = document.createElement("h4"); kh.textContent = "Senden beklenen kararlar"; kr.append(kh);
  if (kararlar.length) {
    const ol = document.createElement("ol");
    for (const x of kararlar) { const li = document.createElement("li"); li.textContent = String(x); ol.append(li); }
    kr.append(ol);
    sira.push({ el: kr, ajan: "sef", metin: `Senden beklenen kararlar. ${kararlar.map(String).join(". ")}` });
  } else { const p = document.createElement("p"); p.textContent = "Bekleyen karar yok."; kr.append(p); }
  ogeler.push(kr);
  $("sunum-icerik").replaceChildren(...ogeler); $("sunum-icerik").scrollTop = 0;
  sunum.sira = sira; sunumDugmesi();
}

// ---- sesli anlatım: parçalar sırayla sef_seslendir ile; sonraki parça çalarken üretilir
const sunumOkunuyor = () => sunum.okumaKimlik === konusma.kimlik && konusma.hal !== "yok";

function sunumVurgula(i) {
  sunum.sira.forEach((s, j) => s.el.classList.toggle("okunuyor", j === i));
  const s = sunum.sira[i];
  if (s) s.el.scrollIntoView({ block: "nearest", behavior: HAREKET_AZ ? "auto" : "smooth" });
}

function sunumDugmesi() {
  const d = $("sunum-dinle"), okunuyor = sunumOkunuyor();
  d.textContent = okunuyor ? "Sustur" : "Dinle"; d.classList.toggle("acik", okunuyor);
  d.setAttribute("aria-pressed", String(okunuyor)); d.disabled = !sunum.sira.length;
  d.title = okunuyor ? "Anlatımı durdur (Esc)" : "Şef toplantıyı sesli anlatsın";
  if (!okunuyor) for (const s of sunum.sira) s.el.classList.remove("okunuyor");
}

// Audio parçası: bitince true; susturulursa (pause) ya da hata olursa false
function parcaCal(kaynak, kimlik) {
  return new Promise(coz => {
    const a = new Audio(kaynak); konusma.ses = a;
    const son = ok => { if (konusma.ses === a) konusma.ses = null; coz(ok && kimlik === konusma.kimlik); };
    a.addEventListener("playing", () => { if (kimlik === konusma.kimlik) konusmaGoster("caliyor"); });
    a.addEventListener("ended", () => son(true));
    a.addEventListener("error", () => son(false));
    a.addEventListener("pause", () => { if (!a.ended) son(false); });
    a.play().catch(() => son(false));
  });
}

const turkceSes = () => {
  const turkce = speechSynthesis.getVoices().filter(v => /^tr([-_]|$)/i.test(v.lang));
  return turkce.find(v => /tolga/i.test(v.name)) || turkce[0] || null;
};

function yedekParca(metin, kimlik) {
  if (!window.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined") return Promise.resolve(false);
  return new Promise(coz => {
    const s = new SpeechSynthesisUtterance(yedekTemizle(metin));
    s.lang = "tr-TR"; s.voice = turkceSes();
    let basladi = false;
    s.onstart = () => { basladi = true; if (kimlik === konusma.kimlik) konusmaGoster("caliyor"); };
    s.onend = () => coz(kimlik === konusma.kimlik);
    s.onerror = () => coz(false);
    speechSynthesis.cancel(); speechSynthesis.speak(s);
    setTimeout(() => { if (!basladi) coz(false); }, 4000);   // ses motoru hiç başlamazsa asılı kalmasın
  });
}

async function sunumuOku() {
  const sira = sunum.sira; if (!sira.length) return;
  konusmaKes();
  const kimlik = konusma.kimlik; sunum.okumaKimlik = kimlik;
  const uretim = [];
  const al = i => (uretim[i] ||= sefCagir("sef_seslendir", sira[i].metin));
  for (let i = 0; i < sira.length; i++) {
    if (kimlik !== konusma.kimlik) return;
    sunumVurgula(i);
    konusmaGoster("hazirlaniyor");
    const r = await al(i);
    if (kimlik !== konusma.kimlik) return;
    if (i + 1 < sira.length) al(i + 1);
    const s = sira[i];
    if (s.ajan !== "sef" && Object.hasOwn(ajanlar, s.ajan)) balon(ajanlar[s.ajan], "Söz bende", 2.8);
    let tamam = false;
    if (r.ses) tamam = await parcaCal(r.ses, kimlik);
    else if (r.yedek) tamam = await yedekParca(s.metin, kimlik);
    else sunumHal(`Ses üretilemedi${r.hata ? ": " + r.hata : ""}`, "hata");
    if (!tamam) break;
  }
  if (kimlik === konusma.kimlik) konusmaGoster("yok");
}

// ---- şimdi toplantı yap: betik 20-60 sn sürer; bitince en yeni toplantı açılır
function hazirlanmaGoster(h) {
  $("sunum-yap").disabled = h; $("sunum-cark").hidden = !h;
  $("sunum-yap").title = h ? "Ekip şu an toplantıda" : "Ajanların raporlarını toplayıp Şef'e özetletir";
  if (h) { sunumHal("Ekip toplanıyor…", "dusunuyor"); toplantiBekle(); }
}

async function toplantiBaslat() {
  $("sunum-yap").disabled = true;
  const r = await sefCagir("toplanti_baslat");
  if (r.hata) { $("sunum-yap").disabled = false; sunumHal(r.hata, "hata"); return; }
  hazirlanmaGoster(true);
}

function toplantiBekle() {
  if (sunum.bekleniyor) return;
  sunum.bekleniyor = true;
  const t0 = Date.now();
  const yokla = async () => {
    const r = await sefCagir("toplanti_listesi");
    if (r.hata || r.hazirlaniyor) {
      if (Date.now() - t0 < 180000) { setTimeout(yokla, 2000); return; }
      sunum.bekleniyor = false; $("sunum-yap").disabled = false; $("sunum-cark").hidden = true;
      sunumHal("Toplantı 3 dakikadır bitmedi; biraz sonra yeniden bak.", "hata");
      return;
    }
    sunum.bekleniyor = false;
    if (sunum.acik) { await toplantilariYukle(true); sunumHal("Yeni toplantı hazır"); }
    else hazirlanmaGoster(false);
  };
  setTimeout(yokla, 2000);
}

// ---------------------------------------------------------------- mikrofon: bas-konuş (yerel Whisper)
function sesGoster(hal, metin = "", sinif = "") {
  sohbet.ses = hal;
  const m = $("mikrofon");
  m.className = `mikrofon ${hal === "kayit" ? "kayit" : hal === "isliyor" ? "isliyor" : hal === "hazir" ? "" : "hazirlaniyor"}`;
  m.setAttribute("aria-pressed", String(hal === "kayit"));
  m.disabled = hal === "hata" || hal === "yok";
  if (hal !== "kayit") m.style.setProperty("--seviye", "0");
  const p = $("ses-hal"); p.textContent = metin; p.className = `ses-hal ${sinif}`;
}

// Model kapı açılınca arka planda yüklenir (~10 sn): hazır olana kadar saniyede bir sorulur
async function sesYokla() {
  const d = await sefCagir("ses_durum");
  if (d.hata && !d.yukleniyor) { sesGoster("hata", `Ses kullanılamıyor: ${d.hata}`, "hatali"); return; }
  if (d.hazir) { if (sohbet.ses === "yok" || sohbet.ses === "hazirlaniyor") sesGoster("hazir", sesIpucu()); return; }
  sesGoster("hazirlaniyor", "Ses modeli hazırlanıyor…");
  setTimeout(sesYokla, 1000);
}

const sesIpucu = () => sesAyar.direkt ? "Mikrofona bas, konuş, tekrar bas: Şef'e direkt gider."
  : "Mikrofona bas, konuş, tekrar bas; metne bakıp Enter ile gönder.";

async function sesBasla() {
  konusmaKes();   // Görkem konuşmaya başladıysa Şef susar
  const r = await sefCagir("ses_basla");
  if (r.hata) { sesGoster("hazir", r.hata, "hatali"); return; }
  sesGoster("kayit", "Dinliyorum · 00:00", "kayit");
  if (!sohbet.calisiyor) sefHalKur("dinliyor");
  seviyeYokla();
}

// kayıt sürerken seviye ve süre: halka sesle büyür
async function seviyeYokla() {
  if (sohbet.ses !== "kayit") return;
  const d = await sefCagir("ses_durum");
  if (sohbet.ses !== "kayit") return;
  if (!d.hata) {
    $("mikrofon").style.setProperty("--seviye", Math.max(0, Math.min(1, Number(d.seviye) || 0)).toFixed(2));
    $("ses-hal").textContent = `Dinliyorum · ${sureYaz((Number(d.sure) || 0) * 1000)} · bitirmek için tekrar bas, iptal: Esc`;
  }
  setTimeout(seviyeYokla, 110);
}

async function sesBitir() {
  sesGoster("isliyor", "Yazıya dökülüyor…");
  const r = await sefCagir("ses_bitir");
  if (!sohbet.calisiyor) sefHalKur(null);
  if (!r.metin) { sesGoster("hazir", r.hata ? `Anlaşılamadı: ${r.hata}` : "Ses algılanmadı, tekrar dene.", "hatali"); return; }
  // Direkt mod: metin kutuya uğramadan gider (kutudaki yazılı taslağa dokunulmaz). Şef meşgulse kutuya düşer.
  if (sesAyar.direkt && !sohbet.calisiyor && !sohbet.gonderiliyor) {
    sesGoster("hazir", "Sesle gönderildi.");
    if (!(await sefeGonder(r.metin, true))) sestenKutuya(r.metin, "Gönderilemedi, metin kutuda.");
    return;
  }
  sestenKutuya(r.metin, sesAyar.direkt ? "Şef meşgul, metin kutuda." : "Metne bak, uygunsa Enter ile gönder.");
}

function sestenKutuya(metin, ipucu) {
  const kutu = $("istem");
  kutu.value = kutu.value.trim() ? `${kutu.value.trim()} ${metin}` : metin;
  sohbet.sesMetni = kutu.value; kutu.classList.add("sesten"); kutuBoyu();
  sesGoster("hazir", ipucu);
  kutu.focus(); kutu.setSelectionRange(kutu.value.length, kutu.value.length);
}

async function sesIptal() {
  sesGoster("isliyor", "İptal ediliyor…");
  await sefCagir("ses_iptal");
  if (!sohbet.calisiyor) sefHalKur(null);
  sesGoster("hazir", "Kayıt iptal edildi.");
}

function mikrofonaBas() {
  if (sohbet.ses === "hazir") sesBasla();
  else if (sohbet.ses === "kayit") sesBitir();
}

// ---------------------------------------------------------------- ses ayarları ve Şef'in sesli cevabı
// İki anahtar localStorage'da: sesle gönderme (direkt | enter) ve sesli cevap (acik | kapali). Okunamazsa varsayılan.
function ayarOku(ad, varsayilan) { try { return localStorage.getItem(ad) ?? varsayilan; } catch (_) { return varsayilan; } }
function ayarYaz(ad, deger) { try { localStorage.setItem(ad, deger); } catch (_) { /* depolama yoksa yalnız bu oturum */ } }
const sesAyar = {
  direkt: ayarOku("ofis.sesle_gonder", "direkt") !== "enter",
  sesliCevap: ayarOku("ofis.sesli_cevap", "acik") !== "kapali",
};
function ayarDugmeleriGoster() {
  const d = $("sesle-mod"), s = $("sesli-cevap");
  d.textContent = `Sesle: ${sesAyar.direkt ? "Direkt gönder" : "Enter ile"}`; d.classList.toggle("acik", sesAyar.direkt);
  d.title = sesAyar.direkt ? "Ses yazıya dökülünce Şef'e hemen gider" : "Ses metin kutusuna düşer, Enter ile gönderirsin";
  s.textContent = `Sesli cevap: ${sesAyar.sesliCevap ? "Açık" : "Kapalı"}`; s.classList.toggle("acik", sesAyar.sesliCevap);
  s.title = "Şef'in son cevabı Türkçe sesle okunur";
}

// Yalnız en son cevap okunur: her yeni seslendirme ya da kesme kimliği artırır, eski üretim/çalma sessizce düşer
const konusma = { kimlik: 0, ses: null, hal: "yok" };   // hal: yok | hazirlaniyor | caliyor

function konusmaGoster(hal) {
  konusma.hal = hal;
  const caliyor = hal === "caliyor";
  $("sohbet").classList.toggle("konusuyor", caliyor); $("sef-konus").classList.toggle("konusuyor", caliyor);
  $("sef-sustur").hidden = $("sef-sustur-yan").hidden = hal === "yok";
  $("sef-sustur-yan").textContent = caliyor ? "Sustur · Şef konuşuyor" : "Sustur · ses hazırlanıyor";
  sunumDugmesi();   // toplantı anlatımı: Dinle/Sustur ve kart vurgusu
  if (hal === "hazirlaniyor") sefHalYaz("Sesleniyor…", "dusunuyor");
  else if (caliyor) { sefHalYaz("Şef konuşuyor", "konusuyor"); sefHalKur("konusuyor"); }
  else {
    if (sefHal && sefHal.tur === "konusuyor") sefHalKur(null);
    if (!sohbet.calisiyor && /^(Sesleniyor|Şef konuşuyor)/.test($("sef-hal").textContent)) sefHalYaz("Hazır");
  }
}

function konusmaKes() {
  konusma.kimlik++;
  if (konusma.ses) { konusma.ses.pause(); konusma.ses = null; }
  try { if (window.speechSynthesis) speechSynthesis.cancel(); } catch (_) { /* yedek ses yok */ }
  if (konusma.hal !== "yok") konusmaGoster("yok");
}

async function cevabiSeslendir(metin) {
  konusmaKes();
  if (!sesAyar.sesliCevap || !String(metin || "").trim()) return;
  const kimlik = konusma.kimlik;
  konusmaGoster("hazirlaniyor");
  const r = await sefCagir("sef_seslendir", metin);   // 2-4 sn; bu sırada akış ve olay yoklaması sürer
  if (kimlik !== konusma.kimlik) return;              // bu arada susturuldu ya da yeni cevap geldi
  if (r.ses) { sesCal(r.ses, kimlik); return; }
  if (r.yedek && yedekSeslendir(metin, kimlik)) return;
  konusmaGoster("yok");
  if (!sohbet.calisiyor) sefHalYaz(`Hazır · ses üretilemedi${r.hata ? ": " + r.hata : ""}`);
}

function sesCal(kaynak, kimlik) {
  const a = new Audio(kaynak); konusma.ses = a;
  const bitti = () => { if (kimlik === konusma.kimlik) { konusma.ses = null; konusmaGoster("yok"); } };
  a.addEventListener("playing", () => { if (kimlik === konusma.kimlik) konusmaGoster("caliyor"); });
  a.addEventListener("ended", bitti); a.addEventListener("error", bitti);
  a.play().catch(bitti);
}

// Çevrimdışı yedek: Windows'un Türkçe sesi; biçim işaretleri ve bağlantılar okunmaz
const yedekTemizle = m => String(m)
  .replace(/```[\s\S]*?```/g, " ")
  .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
  .replace(/https?:\/\/\S+/g, " ")
  .replace(/[*#`]/g, "")
  .replace(/\s+/g, " ").trim();

function yedekSeslendir(metin, kimlik) {
  if (!window.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined") return false;
  const s = new SpeechSynthesisUtterance(yedekTemizle(metin));
  s.lang = "tr-TR";
  const turkce = speechSynthesis.getVoices().filter(v => /^tr([-_]|$)/i.test(v.lang));
  s.voice = turkce.find(v => /tolga/i.test(v.name)) || turkce[0] || null;
  s.onstart = () => { if (kimlik === konusma.kimlik) konusmaGoster("caliyor"); };
  s.onend = s.onerror = () => { if (kimlik === konusma.kimlik) konusmaGoster("yok"); };
  speechSynthesis.cancel(); speechSynthesis.speak(s);
  // ses motoru hiç başlamazsa (ses yüklü değil) "Sesleniyor" asılı kalmasın
  setTimeout(() => { if (kimlik === konusma.kimlik && konusma.hal === "hazirlaniyor") konusmaKes(); }, 4000);
  return true;
}

// ---------------------------------------------------------------- Telegram hattı
function telegramGoster(d) {
  const p = document.getElementById("tg-durum"), kapat = document.getElementById("tg-kapat"), ac = document.getElementById("tg-ac");
  if (!d) { p.textContent = "Yalnızca masaüstü uygulamasında açılır."; ac.disabled = true; return; }
  telegram = d;
  if (d.acik) {
    const saat = Math.floor(d.kalan_dk / 60), dk = d.kalan_dk % 60;
    p.textContent = `Açık, ${d.bitis}'e kadar (${saat ? saat + " sa " : ""}${dk} dk kaldı)`;
    p.className = "tg-durum acik"; ac.textContent = "Süreyi değiştir";
  } else if (d.baslatiliyor) {
    p.textContent = "Açılıyor…"; p.className = "tg-durum bekliyor"; ac.textContent = "Süreyi değiştir";
  } else {
    p.textContent = "Kapalı. Mesaj atmadan önce hattı aç."; p.className = "tg-durum"; ac.textContent = "Aktif et";
  }
  kapat.hidden = !(d.acik || d.baslatiliyor);
}

// Açılışta bir kez (0 token): .claude/agents/ altındaki her ajanın görseli, kartı ve masası var mı
const EKSIK_ADI = { gorsel: "görsel", kart: "kart", masa: "masa" };
let sonDenetim = null;   // galeri değişince (boş zırh kalmadı) kutu yeniden çizilir
function ekipDenetimiGoster(s) {
  sonDenetim = s;
  const kutu = document.getElementById("ekip-denetim"), sayac = document.getElementById("ekip-sayac");
  if (!s || s.hata) { sayac.textContent = ""; kutu.hidden = true; return; }
  // zırh bekleyen ajan eksik sayılmaz (uygulama zırhı kendisi verir); yalnız galeride boş zırh kalmadıysa bilgi düşer
  const zirhsiz = profil.galeri ? galeri.bosYok.filter(k => !zirhOf(k)) : [];
  const sorunlu = s.eksikler.length + s.fazla.length > 0;
  sayac.textContent = `${s.tam}/${s.toplam}`;
  sayac.className = `ekip-sayac ${sorunlu ? "eksik" : "tam"}`;
  sayac.title = sorunlu ? "Uygulamada eksik ajan var" : "Tanımlı tüm ajanlar ofiste";
  kutu.hidden = !sorunlu && !zirhsiz.length;
  kutu.classList.toggle("bilgi", !sorunlu && zirhsiz.length > 0);
  if (kutu.hidden) return;
  const zirhSatiri = zirhsiz.length ? [(() => {
    const li = document.createElement("li");
    const ad = document.createElement("b"); ad.textContent = zirhsiz.map(adi).join(", ");
    li.append(ad, ` ${terim().bekliyor}: ${terim().yok}`);
    return li;
  })()] : [];
  const satirlar = zirhSatiri.concat(s.eksikler.map(e => {
    const li = document.createElement("li");
    const ad = document.createElement("b"); ad.textContent = adi(e.ajan);
    li.append(ad, ` eksik: ${e.eksik.map(x => EKSIK_ADI[x] || x).join(", ")}`);
    return li;
  }).concat(s.fazla.map(f => {
    const li = document.createElement("li");
    const ad = document.createElement("b"); ad.textContent = adi(f);
    li.append(ad, " ofiste var ama tanımı yok");
    return li;
  })));
  const baslik = document.createElement("p"); baslik.textContent = sorunlu ? "Ekip denetimi" : terim().galeri;
  const ul = document.createElement("ul"); ul.append(...satirlar);
  kutu.replaceChildren(baslik, ul);
}

// Denetim "tanımı var, zırhı yok" derse (Demir) zırh dağıtımı başlar: giyinme sahnesi olayla oynar
async function ekipDenetle() {
  const a = api(); if (!a || typeof a.ekip_denetimi !== "function") return;
  const nesil = gecisNesli;
  let s = null;
  try { s = await a.ekip_denetimi(); } catch (_) { s = null; }
  if (nesil !== gecisNesli) return;
  ekipDenetimiGoster(s);
  if (s && !s.hata && Array.isArray(s.zirh_bekliyor) && s.zirh_bekliyor.length) zirhlariDagit(s.zirh_bekliyor, s.atolye);
}

async function telegramYokla() {
  const a = api(); if (!a) return;
  try { telegramGoster(await a.telegram_durum()); } catch (_) { /* bir sonraki yoklamada tekrar */ }
}

document.getElementById("tg-ac").addEventListener("click", async () => {
  const a = api(); if (!a) return;
  telegramGoster(await a.telegram_ac(document.getElementById("tg-sure").value));
});
document.getElementById("tg-kapat").addEventListener("click", async () => {
  const a = api(); if (!a) return;
  telegramGoster(await a.telegram_kapat());
});

// Sabah rutinini elle bir tur: mail, haber, ajanlar, takvim, brifing, Telegram, git (aynı sabah_rutini.ps1)
function rutinGoster(d) {
  const p = document.getElementById("rutin-durum"), b = document.getElementById("rutin-calistir");
  if (!d) { p.textContent = "Uygulama köprüsü yok"; b.disabled = true; return; }
  b.disabled = !!d.calisiyor;
  for (const c of document.querySelectorAll(".tek-calistir")) c.disabled = !!d.calisiyor;
  p.className = `tg-durum ${d.calisiyor ? "bekliyor" : ""}`;
  p.textContent = d.hata || (d.calisiyor ? `Çalışıyor (${d.basladi}'den beri)…`
    : d.son ? `Son tur bugün ${d.son}'de bitti` : "Bugün henüz çalışmadı");
}
async function rutinYokla() {
  const a = api(); if (!a || typeof a.rutin_durum !== "function") return;
  try { rutinGoster(await a.rutin_durum()); } catch (_) { /* bir sonraki yoklamada tekrar */ }
}
document.getElementById("rutin-calistir").addEventListener("click", async () => {
  const a = api(); if (!a || typeof a.rutin_calistir !== "function") return;
  try { rutinGoster(await a.rutin_calistir()); } catch (_) { rutinGoster({ hata: "Rutin başlatılamadı." }); }
});

// ---------------------------------------------------------------- atölye köprüsü
// atolyeler, atolye_sec, karar_tahtasi, karar_tahtasi_yaz. Demoda sahte köprü (DEMO_ATOLYE).
async function kopruCagir(ad, ...arg) {
  const a = DEMO ? DEMO_ATOLYE : (window.pywebview && window.pywebview.api);
  if (!a || typeof a[ad] !== "function") return { hata: "Uygulama köprüsü hazır değil.", yok: true };
  try { return (await a[ad](...arg)) || {}; } catch (_) { return { hata: "Köprü cevap vermedi." }; }
}

// ---------------------------------------------------------------- karar tahtası: veri ve düzenleme
const tahtaImzasi = v => JSON.stringify([v.baslik || "", (v.kararlar || []).map(m => [m.metin, m.proje, m.yazan])]);

// Tahtayı köprüden okur; değiştiyse yazım efekti. Geçişte uçuşta kalan cevap atılır.
async function tahtaYukle() {
  if (!sahne.tahta) return;
  const nesil = gecisNesli;
  const r = await kopruCagir("karar_tahtasi");
  if (nesil !== gecisNesli || !sahne.tahta || (r.atolye && r.atolye !== aktifAtolye)) return;
  tahtaGoster(r.hata ? { hata: r.hata } : r);
}

function tahtaGoster(v) {
  if (v.hata) { if (!tahta.veri || tahta.veri.hata) tahta.veri = v; tahtaMetniYaz(); return; }
  const imza = tahtaImzasi(v), onceki = tahta.veri && !tahta.veri.hata ? tahta.imza : null;
  tahta.veri = v; tahta.imza = imza;
  if (onceki !== null && onceki !== imza) {
    tahta.yazim = { t0: zaman(), sure: HAREKET_AZ ? 0.01 : 0.5 + 0.22 * Math.min(TAHTA_EN_FAZLA, (v.kararlar || []).length) };
    tahta.parilti = zaman() + 1.6;
    const sef = ajanlar.sef;
    if (sef && !sef.balon && !sefHal) balon(sef, "Tahta güncellendi", 1.8);
  }
  tahtaMetniYaz();
}

// Tuvaldeki yazı ekran okuyucuya görünmez: aynı maddeler gizli listede ve düğmenin etiketinde
function tahtaMetniYaz() {
  const v = tahta.veri, d = $("tahta-dugme"), ol = $("tahta-metin");
  const maddeler = v && Array.isArray(v.kararlar) ? v.kararlar.slice(0, TAHTA_EN_FAZLA) : [];
  d.setAttribute("aria-label", `${profil.tahtaAdi || "Karar tahtası"}: ${v && v.baslik ? v.baslik + ", " : ""}${maddeler.length} madde. Düzenlemek için Enter.`);
  ol.replaceChildren(...maddeler.map(m => {
    const li = document.createElement("li");
    li.textContent = `${m.yazan === "gorkem" ? "Görkem" : "Şef"}: ${m.metin}${m.proje ? " (" + m.proje + ")" : ""}`;
    return li;
  }));
}

const tahtaDuzen = { acik: false, satirlar: [], kaydediliyor: false };

function tahtaDuzenAc(ac) {
  if (ac && (!sahne.tahta || gecis)) return;
  tahtaDuzen.acik = ac;
  const p = $("tahta-duzen");
  p.classList.toggle("acik", ac); p.inert = !ac; p.setAttribute("aria-hidden", String(!ac));
  $("tahta-dugme").setAttribute("aria-expanded", String(ac));
  if (!ac) { if (sahne.tahta) $("tahta-dugme").focus(); return; }
  const v = tahta.veri && !tahta.veri.hata ? tahta.veri : { baslik: "", kararlar: [] };
  $("tahta-baslik").value = v.baslik || "";
  $("tahta-tarih").textContent = v.tarih ? `Son yazım: ${tahtaTarihi(v.tarih)}` : "";
  $("tahta-not").textContent = ""; $("tahta-not").className = "tahta-not";
  tahtaDuzen.satirlar = [];
  $("tahta-maddeler").replaceChildren();
  for (const m of (v.kararlar || []).slice(0, TAHTA_EN_FAZLA)) tahtaSatiriEkle(m);
  if (!tahtaDuzen.satirlar.length) tahtaSatiriEkle(null);
  tahtaSayaci();
  setTimeout(() => $("tahta-baslik").focus(), 60);
}

// Satır: rozet (Ş/G), metin, proje, sil. Şef'in maddesi değişince rozet hemen G olur: tahtada da öyle görünecek.
function tahtaSatiriEkle(orijinal) {
  if (tahtaDuzen.satirlar.length >= TAHTA_EN_FAZLA) return null;
  const li = document.createElement("li"); li.className = "tahta-madde";
  const kim = document.createElement("span"); kim.className = "kim"; kim.setAttribute("aria-hidden", "true");
  const metin = document.createElement("input"); metin.type = "text"; metin.className = "metin";
  metin.maxLength = TAHTA_METIN; metin.value = orijinal ? String(orijinal.metin || "").slice(0, TAHTA_METIN) : "";
  metin.placeholder = "Karar";
  const proje = document.createElement("input"); proje.type = "text"; proje.className = "proje"; proje.maxLength = 40;
  proje.value = orijinal ? String(orijinal.proje || "") : ""; proje.placeholder = "proje";
  const sil = document.createElement("button"); sil.type = "button"; sil.className = "sil"; sil.textContent = "Sil";
  const satir = { li, metin, proje, orijinal };
  const yazanKur = () => {
    const g = tahtaSatirYazani(satir) === "gorkem";
    li.classList.toggle("gorkem", g); kim.textContent = g ? "G" : "Ş";
    kim.title = g ? "Görkem'in maddesi" : "Şef'in maddesi";
  };
  metin.addEventListener("input", () => { yazanKur(); tahtaSayaci(); });
  proje.addEventListener("input", yazanKur);
  sil.addEventListener("click", () => {
    const i = tahtaDuzen.satirlar.indexOf(satir);
    tahtaDuzen.satirlar.splice(i, 1); li.remove(); tahtaNumarala(); tahtaSayaci();
    const sonraki = tahtaDuzen.satirlar[Math.min(i, tahtaDuzen.satirlar.length - 1)];
    (sonraki ? sonraki.metin : $("tahta-ekle")).focus();
  });
  li.append(kim, metin, proje, sil);
  $("tahta-maddeler").append(li);
  tahtaDuzen.satirlar.push(satir);
  yazanKur(); tahtaNumarala();
  return satir;
}

function tahtaSatirYazani(s) {
  const o = s.orijinal;
  if (o && s.metin.value.trim() === String(o.metin || "").trim() && s.proje.value.trim() === String(o.proje || "").trim())
    return o.yazan === "gorkem" ? "gorkem" : "sef";
  return "gorkem";
}

function tahtaNumarala() {
  tahtaDuzen.satirlar.forEach((s, i) => {
    s.metin.setAttribute("aria-label", `Madde ${i + 1}`);
    s.proje.setAttribute("aria-label", `Madde ${i + 1} projesi`);
    s.li.querySelector(".sil").setAttribute("aria-label", `Madde ${i + 1}'i sil`);
  });
}

function tahtaSayaci() {
  const n = tahtaDuzen.satirlar.length;
  $("tahta-sayac").textContent = `${n}/${TAHTA_EN_FAZLA} madde`;
  $("tahta-ekle").disabled = n >= TAHTA_EN_FAZLA;
}

function tahtaNotu(metin, sinif = "") { const p = $("tahta-not"); p.textContent = metin; p.className = `tahta-not ${sinif}`; }

async function tahtaKaydet(e) {
  if (e) e.preventDefault();
  if (tahtaDuzen.kaydediliyor || !sahne.tahta) return;
  const kararlar = tahtaDuzen.satirlar
    .map(s => ({ metin: s.metin.value.trim().slice(0, TAHTA_METIN), proje: s.proje.value.trim().slice(0, 40), yazan: tahtaSatirYazani(s) }))
    .filter(m => m.metin).slice(0, TAHTA_EN_FAZLA);
  const baslik = $("tahta-baslik").value.trim().slice(0, 40);
  tahtaDuzen.kaydediliyor = true; $("tahta-kaydet").disabled = true; tahtaNotu("Tahtaya yazılıyor…");
  const nesil = gecisNesli;
  const r = await kopruCagir("karar_tahtasi_yaz", baslik, kararlar);
  tahtaDuzen.kaydediliyor = false; $("tahta-kaydet").disabled = false;
  if (nesil !== gecisNesli) return;
  if (r.kilitli) {   // kapı ortak: Şef çekmecesi kapı ekranıyla açılır, taslak burada bekler
    tahtaNotu("Şef paneli kapısı kapalı. Şifreni gir, sonra yeniden \"Tahtaya yaz\".", "hata");
    if (!sohbet.acik) cekmeceAc(true); else kapiYokla();
    return;
  }
  if (r.hata) { tahtaNotu(r.hata, "hata"); return; }
  tahtaGoster(r);
  if (ajanlar.sef) { balon(ajanlar.sef, "Tahtaya işledim", 1.8); ikonGoster(ajanlar.sef, "onay", 1.8); }
  tahtaDuzenAc(false);
}

// ---------------------------------------------------------------- atölye teması ve seçici
let atolyeListesi = [{ anahtar: "orumcek", ad: ATOLYELER.orumcek.ad, ekip: ATOLYELER.orumcek.ekip }];

function temaKur() {
  document.documentElement.dataset.atolye = aktifAtolye;
  $("baslik-ad").textContent = profil.baslik; document.title = hiveEkran.acik ? HIVE_BASLIGI : profil.baslik;
  for (const el of document.querySelectorAll("[data-ozellik]")) el.hidden = !profil.ozellik[el.dataset.ozellik];
  $("toplanti-dugme").hidden = !(sohbet.kapiAcik && profil.ozellik.toplanti);
  for (const r of document.querySelectorAll(".sef-resim")) r.src = ajanResmi("sef");
  for (const r of document.querySelectorAll(".mesaj.sef > img")) r.src = ajanResmi("sef");
  tuval.setAttribute("aria-label", `${profil.ad} sahnesi`);
  $("tahta-baslik-yazi").textContent = profil.tahtaAdi || "Karar tahtası";
  const d = $("tahta-dugme"), b = sahne.tahta;
  d.hidden = !b;
  if (b) Object.assign(d.style, { left: `${b.x / GEN * 100}%`, top: `${b.y / YUK * 100}%`,
    width: `${b.w / GEN * 100}%`, height: `${b.h / YUK * 100}%` });
  if (!b && tahtaDuzen.acik) tahtaDuzenAc(false);
  secimGuncelle();
}

// Seçici: her atölye bir düğme (numara, ad, ekip). Ok tuşlarıyla gezilir, Enter/Boşluk geçer.
function secimCiz() {
  const nav = $("atolyeler");
  const liste = atolyeListesi.filter(a => ATOLYELER[a.anahtar]);
  nav.hidden = liste.length < 2 && !hiveEkran.var;
  nav.replaceChildren(...(hiveEkran.var ? [hiveDugmesi()] : []), ...liste.map(a => {
    const p = ATOLYELER[a.anahtar];
    const b = document.createElement("button"); b.type = "button"; b.className = "atolye-sec"; b.dataset.atolye = a.anahtar;
    const no = document.createElement("span"); no.className = "no"; no.textContent = p.no;
    const ad = document.createElement("span"); ad.className = "ad"; ad.textContent = a.ad || p.ad;
    const ekip = document.createElement("small"); ekip.textContent = a.ekip || p.ekip;
    b.append(no, ad, ekip);
    b.addEventListener("click", () => atolyeGec(a.anahtar));
    b.addEventListener("keydown", e => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight" && e.key !== "ArrowUp" && e.key !== "ArrowDown") return;
      e.preventDefault();
      const dugmeler = [...nav.querySelectorAll(".atolye-sec")], i = dugmeler.indexOf(b);
      const yon = e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 1;
      dugmeler[(i + yon + dugmeler.length) % dugmeler.length].focus();
    });
    return b;
  }));
  secimGuncelle();
  hiveSahneleriBildir();
}

function secimGuncelle() {
  for (const b of document.querySelectorAll(".atolye-sec:not(.hive-sec)")) {
    const aktif = b.dataset.atolye === aktifAtolye, hedef = gecis && b.dataset.atolye === gecis.hedef;
    b.setAttribute("aria-current", aktif ? "true" : "false");
    b.classList.toggle("aktif", aktif); b.classList.toggle("hedef", !!hedef);
    b.setAttribute("aria-disabled", String(!!gecis));
    b.title = aktif ? "Şu an buradasın" : gecis ? "Geçiş sürüyor" : `${ATOLYELER[b.dataset.atolye].ad}'ne geç`;
  }
  $("atolyeler").classList.toggle("geciyor", !!gecis);
}

function duyur(metin) { $("gecis-duyuru").textContent = metin; }

// Atölyenin olay yoklaması, günlüğü ve "Şu an" kutusu baştan: yeni atölyenin günlüğü ilk turda animasyonsuz kurulur
function yoklamaSifirla() {
  durum.tarih = null; durum.ofset = 0; durum.ilkYuklendi = false;
  $("gunluk").replaceChildren(); oynatmaKuyrugu = []; demoGecmisi.length = 0;
  if (!canliMod) {
    canliMod = true; $("canli").classList.add("secili"); $("oynat").classList.remove("secili");
  }
}

// Şef sohbeti atölyeye özel: açık örtüler kapanır, akış ve ses kesilir, yeni atölyenin geçmişi okunur (kapı ortak)
function sohbetSifirla() {
  konusmaKes();
  if (gecmisPanel.acik) gecmisAc(false);
  if (sunum.acik) sunumAc(false);
  sohbet.akan = null; sohbet.calisiyor = false; sohbet.ofset = 0;
  gecmisPanel.aktif = null; gecmisPanel.liste = [];
  $("sef-durdur").hidden = true; $("sef-yeni").disabled = $("gecmis-yeni").disabled = false; $("gonder").disabled = false;
  $("sohbet").classList.remove("dusunuyor"); $("sef-konus").classList.remove("mesgul");
  $("mesajlar").replaceChildren(); sefHalYaz("");
  if (sohbet.kapiAcik) gecmisYukle(); else bosSohbet();
}

// ---------------------------------------------------------------- atölyeler arası geçiş (~2.3 sn)
// İlk yarı çıkılan atölyenin karakterinde (Örümcek: Şef ağ atıp salınır, gece ışıkları kayar; Demir: Şef itkiyle
// havalanır), ortada köprüye atolye_sec gider ve sahne/yoklama sıfırlanır, ikinci yarı girilen atölyenin karakterinde
// (Demir: repulsor flaşı + HUD açılışı; Örümcek: çizgi roman panel silmesi + başlık kutusu). Köprü cevabı gecikirse
// ortadaki kare (karanlık) bekler. Hareket azaltılmışsa yalnız karartma + yazı. Geçiş sürerken ikinci istek yok sayılır.
let gecis = null;   // { kaynak, hedef, gorunen, t0, sure, degisti }
const yumusak = x => (x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2);
const hizlan = x => x * x * x;
const sinirla = x => Math.max(0, Math.min(1, x));
const GECIS_ISIKLARI = Array.from({ length: 110 }, (_, i) => ({
  x: Math.random(), y: Math.random(), katman: i % 3, uz: rastgele(0.4, 1),
  renk: sec(["255,214,120", "255,240,210", "255,120,110", "160,220,255"]),
}));

async function atolyeGec(hedef) {
  if (gecis || hedef === aktifAtolye || !ATOLYELER[hedef]) return;
  if (sohbet.gonderiliyor) { duyur("Şef'e mesaj gidiyor; bitince geç."); return; }
  if (tahtaDuzen.acik) tahtaDuzenAc(false);
  const kaynak = aktifAtolye, sure = HAREKET_AZ ? 0.8 : 2.3;
  gecis = { kaynak, hedef, gorunen: hedef, t0: zaman(), sure, degisti: false };
  secimGuncelle(); duyur(`${ATOLYELER[hedef].ad} açılıyor`);
  const hazirlik = atolyeYukle(hedef);
  gecisBaslangici(kaynak, hedef);
  await new Promise(r => setTimeout(r, sure * 500));
  const [r] = await Promise.all([kopruCagir("atolye_sec", hedef), hazirlik]);
  const tamam = !r.hata && (!r.aktif || r.aktif === hedef);
  if (tamam) {
    gecisNesli++;
    atolyeKur(hedef);
    ayarYaz("ofis.atolye", hedef);
    yoklamaSifirla(); sohbetSifirla();
    $("panel").classList.remove("parlat"); void $("panel").offsetWidth; $("panel").classList.add("parlat");
    if (DEMO) demoAtolyeAcildi(); else { yokla(); ekipDenetle(); }
    tahtaYukle();
  } else {
    gecis.gorunen = kaynak;   // köprü reddetti: aynı atölyeye geri girilir
    baglantiYaz(`Atölye değişmedi: ${r.hata || "köprü başka atölye bildirdi"}`, "hatali");
  }
  gecis.degisti = true; gecis.t0 = zaman() - sure * 0.5;
  setTimeout(() => {
    gecis = null; secimGuncelle();
    duyur(tamam ? `${ATOLYELER[hedef].ad} açık` : "Atölye değişmedi");
    const sef = ajanlar.sef;
    if (tamam && sef && !HAREKET_AZ) balon(sef, ATOLYELER[hedef].girisSozu || "Hazırız", 2.2);
    const odak = document.querySelector(`.atolye-sec[data-atolye="${aktifAtolye}"]`);
    if (odak && document.activeElement && document.activeElement.classList.contains("atolye-sec")) odak.focus();
  }, sure * 500 + 60);
}

// Çıkışın ilk anı: Şef'in sözü ve sesi (patlat hareket azaltılmışsa kendiliğinden susar)
function gecisBaslangici(kaynak, hedef) {
  const sef = ajanlar.sef; if (!sef || HAREKET_AZ) return;
  sef.yol = []; sef.yolSonu = null; sef.balon = null;
  const p = ATOLYELER[kaynak], s = olcek(sef.y);
  if (p.cikis === "salin") patlat("THWIP!", sef.x + 40, sef.y - 150 * s, RENK.kagit, 0.9);
  else if (p.cikis === "itki") patlat("VUUŞŞ!", sef.x, sef.y + 10, "#62f0ff", 1.1);
  balon(sef, `Sıradaki durak: ${ATOLYELER[hedef].ad}`, 1.2);
}

function gecisDurumu() {
  if (!gecis) return null;
  let k = (zaman() - gecis.t0) / gecis.sure;
  if (!gecis.degisti) k = Math.min(k, 0.5);
  k = sinirla(k);
  const cikis = !gecis.degisti;
  const k01 = cikis ? sinirla(k * 2) : sinirla(k * 2 - 1);
  const p = ATOLYELER[cikis ? gecis.kaynak : gecis.gorunen];
  const stil = HAREKET_AZ ? "sade" : cikis ? p.cikis : p.giris;
  return { cikis, k01, stil, efekt: GECIS_EFEKTI[stil] || GECIS_EFEKTI.sade, profil: p };
}

function kartelaCiz(metin, x, y, stil, alfa = 1) {
  c.save(); c.globalAlpha = alfa; c.textAlign = "center"; c.textBaseline = "middle";
  if (stil === "hud") {
    c.font = `600 34px ${YAZI}`; c.fillStyle = "#bff8ff";
    c.shadowColor = "rgba(98,240,255,.9)"; c.shadowBlur = 16; c.fillText(metin, x, y);
  } else {
    c.font = `46px ${BASLIK}`;
    const w = c.measureText(metin).width + 44;
    c.translate(x, y); c.rotate(-0.035);
    c.fillStyle = RENK.murekkep; c.fillRect(-w / 2 + 7, -32 + 7, w, 64);
    c.fillStyle = RENK.sari; c.fillRect(-w / 2, -32, w, 64);
    c.strokeStyle = RENK.murekkep; c.lineWidth = 5; c.strokeRect(-w / 2, -32, w, 64);
    c.fillStyle = RENK.murekkep; c.fillText(metin, 0, 3);
  }
  c.restore();
}

// Her stil: kamera (sahne kayması), sef (Şef'in ofseti), sahneIci (kamera içinde: ip, itki), ekran (üst katman)
const GECIS_EFEKTI = {
  sade: {
    ekran(k, t, d) {
      c.fillStyle = `rgba(5,7,15,${d.cikis ? k : 1 - k})`; c.fillRect(0, 0, GEN, YUK);
      const a = d.cikis ? sinirla(k * 2 - 1) : sinirla(1 - k * 2);
      if (a > 0) kartelaCiz(ATOLYELER[gecis.gorunen].kartela, GEN / 2, YUK / 2, "panel", a);
    },
  },
  // Örümcek çıkışı: ağ ipi tavana, Şef sağa salınıp kadrajdan çıkar; kamera onu izler, gece ışıkları kayar
  salin: {
    kamera: k => ({ dx: -1000 * hizlan(sinirla((k - 0.3) / 0.7)), dy: 0 }),
    sef(k, s) {
      if (k < 0.12) return { dx: 0, dy: -6 * Math.sin(k / 0.12 * Math.PI) };
      const u = yumusak(sinirla((k - 0.12) / 0.62)), v = 1 - u;
      const p1 = { x: 380, y: 170 }, p2 = { x: GEN + 420 - s.ev.x, y: -s.ev.y - 260 };
      return { dx: 2 * v * u * p1.x + u * u * p2.x, dy: 2 * v * u * p1.y + u * u * p2.y };
    },
    sahneIci(k, t, s) {
      const sc = olcek(s.y), el = { x: s.x + 22 * sc, y: s.y - 76 * sc };
      const ank = { x: s.ev.x + 640, y: -30 }, uz = sinirla(k / 0.12);
      const uc = { x: el.x + (ank.x - el.x) * uz, y: el.y + (ank.y - el.y) * uz };
      c.save(); c.lineCap = "round";
      for (const [renk, kalin] of [["rgba(5,7,15,.8)", 6], [RENK.kagit, 2.5]]) {
        c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath(); c.moveTo(el.x, el.y); c.lineTo(uc.x, uc.y); c.stroke();
      }
      c.restore();
    },
    ekran(k, t) {
      const a = yumusak(sinirla((k - 0.32) / 0.68));
      if (a <= 0) return;
      c.fillStyle = `rgba(5,7,15,${a * 0.96})`; c.fillRect(0, 0, GEN, YUK);
      // gece şehrinin ışıkları üç derinlikte kayar (yakın olan hızlı ve uzun iz bırakır)
      const kayma = k * 2600;
      c.save(); c.globalCompositeOperation = "lighter";
      for (const l of GECIS_ISIKLARI) {
        const hiz = [0.35, 0.7, 1.4][l.katman], boy = [3, 4, 6][l.katman];
        const x = ((l.x * (GEN + 400) - kayma * hiz) % (GEN + 400) + GEN + 400) % (GEN + 400) - 200;
        const y = 120 + l.y * (YUK - 160);
        c.fillStyle = `rgba(${l.renk},${a * (0.35 + 0.25 * l.katman)})`;
        c.fillRect(x, y, boy + 70 * hiz * a * l.uz, boy);
      }
      c.restore();
    },
  },
  // Demir çıkışı: Şef itkiyle havalanır, kamera yükselir (sahne aşağı kayar), ışıklar aşağı akar
  itki: {
    kamera: k => ({ dx: 0, dy: 760 * hizlan(sinirla((k - 0.34) / 0.66)) }),
    sef(k) {
      if (k < 0.16) return { dx: 0, dy: -10 * (k / 0.16) + Math.sin(k * 90) * 1.5 };
      const u = sinirla((k - 0.16) / 0.5);
      return { dx: 0, dy: -10 - 1100 * u * u };
    },
    sahneIci(k, t, s) {
      if (k > 0.75) return;
      const sc = olcek(s.y);
      c.save(); c.globalCompositeOperation = "lighter";
      for (const dx of [-12, 12]) {
        const x = s.x + dx * sc, y = s.y - 2, boy = (34 + Math.random() * 22) * sc * (k < 0.16 ? 0.6 : 1.3);
        const gr = c.createLinearGradient(x, y, x, y + boy);
        gr.addColorStop(0, "rgba(255,255,255,.95)"); gr.addColorStop(0.3, "rgba(98,240,255,.85)"); gr.addColorStop(1, "rgba(98,240,255,0)");
        c.fillStyle = gr; c.beginPath(); c.moveTo(x - 7 * sc, y); c.lineTo(x + 7 * sc, y); c.lineTo(x, y + boy); c.closePath(); c.fill();
      }
      const gr = c.createRadialGradient(s.x, s.y + 8, 4, s.x, s.y + 8, 90 * sc);
      gr.addColorStop(0, "rgba(98,240,255,.45)"); gr.addColorStop(1, "rgba(98,240,255,0)");
      c.fillStyle = gr; c.fillRect(s.x - 100, s.y - 90, 200, 200);
      c.restore();
    },
    ekran(k) {
      const a = yumusak(sinirla((k - 0.3) / 0.7));
      if (a <= 0) return;
      c.fillStyle = `rgba(5,7,15,${a * 0.96})`; c.fillRect(0, 0, GEN, YUK);
      const kayma = k * 2400;
      c.save(); c.globalCompositeOperation = "lighter";
      for (const l of GECIS_ISIKLARI) {
        const hiz = [0.35, 0.7, 1.4][l.katman], boy = [3, 4, 6][l.katman];
        const y = ((l.y * (YUK + 300) + kayma * hiz) % (YUK + 300)) - 150;
        const x = 60 + l.x * (GEN - 120);
        c.fillStyle = `rgba(${l.renk},${a * (0.35 + 0.25 * l.katman)})`;
        c.fillRect(x, y - 60 * hiz * a * l.uz, boy, boy + 60 * hiz * a * l.uz);
      }
      c.restore();
    },
  },
  // Demir girişi: repulsor flaşı, HUD halkaları ve yazı, ark reaktörü gibi ortadan açılan iris
  hud: {
    ekran(k, t, d) {
      const m = { x: GEN / 2, y: YUK / 2 }, r = 1000 * yumusak(sinirla((k - 0.42) / 0.58));
      c.save();
      c.fillStyle = "rgba(4,10,14,.97)";
      c.beginPath(); c.rect(0, 0, GEN, YUK);
      if (r > 1) c.arc(m.x, m.y, r, 0, Math.PI * 2, true);
      c.fill("evenodd");
      const sol = 1 - sinirla((k - 0.72) / 0.28);   // HUD söner
      c.strokeStyle = "rgba(98,240,255,.85)"; c.lineCap = "round";
      c.globalAlpha = sol;
      const halkalar = [[150, 1.2, 0.75], [196, -0.8, 0.55], [244, 0.5, 0.9]];
      halkalar.forEach(([yr, hiz, pay], i) => {
        const ciz = sinirla((k - 0.08 - i * 0.05) / 0.25), rr = Math.max(yr, r + 18 + i * 22);
        c.lineWidth = i === 1 ? 2 : 4; c.beginPath();
        c.arc(m.x, m.y, rr, t * hiz, t * hiz + Math.PI * 2 * pay * ciz); c.stroke();
        for (let j = 0; j < 24 * ciz; j++) {   // ölçek çizgileri
          const a = j / 24 * Math.PI * 2 - t * hiz * 0.5;
          c.beginPath(); c.moveTo(m.x + Math.cos(a) * (rr - 8), m.y + Math.sin(a) * (rr - 8));
          c.lineTo(m.x + Math.cos(a) * (rr - (j % 6 ? 3 : 14)), m.y + Math.sin(a) * (rr - (j % 6 ? 3 : 14))); c.stroke();
        }
      });
      // köşe parantezleri ve tarama çizgisi
      c.lineWidth = 3;
      for (const [x, y, sx, sy] of [[40, 40, 1, 1], [GEN - 40, 40, -1, 1], [40, YUK - 40, 1, -1], [GEN - 40, YUK - 40, -1, -1]]) {
        c.beginPath(); c.moveTo(x, y + sy * 60); c.lineTo(x, y); c.lineTo(x + sx * 60, y); c.stroke();
      }
      const ty = YUK * sinirla(k / 0.7);
      const gr = c.createLinearGradient(0, ty - 40, 0, ty);
      gr.addColorStop(0, "rgba(98,240,255,0)"); gr.addColorStop(1, "rgba(98,240,255,.35)");
      c.fillStyle = gr; c.fillRect(0, ty - 40, GEN, 40);
      // yazı tuş tuş belirir
      const kartela = d.profil.kartela, n = Math.floor(kartela.length * sinirla((k - 0.12) / 0.28));
      if (n > 0) kartelaCiz(kartela.slice(0, n) + (n < kartela.length && Math.sin(t * 20) > 0 ? "▌" : ""), m.x, m.y - 8, "hud", sol);
      if (k > 0.36) {
        c.font = `600 17px ${YAZI}`; c.textAlign = "center"; c.fillStyle = "rgba(191,248,255,.8)";
        c.fillText(k > 0.52 ? "SİSTEMLER ÇEVRİMİÇİ" : "ZIRHLAR UYANDIRILIYOR", m.x, m.y + 38);
      }
      c.restore();
      // repulsor flaşı: ortadan beyaz-camgöbeği patlama
      const f = 1 - sinirla(k / 0.2);
      if (f > 0) {
        c.save(); c.globalAlpha = f;
        const gr2 = c.createRadialGradient(m.x, m.y, 10, m.x, m.y, 260 + 1300 * (1 - f));
        gr2.addColorStop(0, "#ffffff"); gr2.addColorStop(0.4, "rgba(190,250,255,.95)"); gr2.addColorStop(1, "rgba(98,240,255,0)");
        c.fillStyle = gr2; c.fillRect(0, 0, GEN, YUK); c.restore();
      }
    },
  },
  // Örümcek girişi: beyaz sayfa çevirme flaşı, eğik çizgi roman paneli soldan sağa açılır, Şef ağ ipiyle iner
  panel: {
    sef(k, s) {
      const ust = -s.ev.y - 160;
      if (k < 0.22) return { dx: 0, dy: ust };
      const u = sinirla((k - 0.22) / 0.42), geri = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2;   // hafif sekme
      return { dx: 0, dy: ust * (1 - geri) };
    },
    sahneIci(k, t, s) {
      if (k > 0.86) return;
      const sc = olcek(s.y), bas = s.y - 110 * sc;
      c.save(); c.lineCap = "round";
      for (const [renk, kalin] of [["rgba(5,7,15,.8)", 6], [RENK.kagit, 2.5]]) {
        c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath(); c.moveTo(s.x, -20); c.lineTo(s.x, bas); c.stroke();
      }
      c.restore();
    },
    ekran(k, t, d) {
      const u = yumusak(sinirla((k - 0.06) / 0.5)), egim = 260;
      const sinir = -egim + u * (GEN + egim * 2);   // panel sınırının üst x'i
      if (u < 1) {
        c.save();
        c.beginPath(); c.moveTo(sinir, 0); c.lineTo(GEN + 20, 0); c.lineTo(GEN + 20, YUK); c.lineTo(sinir - egim, YUK); c.closePath();
        c.fillStyle = "#05070f"; c.fill(); c.clip();
        c.fillStyle = "rgba(42,85,196,.35)";   // baskı noktası
        for (let y = 6; y < YUK; y += 18) for (let x = 6 + ((y / 18) % 2) * 9; x < GEN; x += 18) c.fillRect(x, y, 3, 3);
        c.restore();
        c.save(); c.lineWidth = 16; c.strokeStyle = RENK.kagit;   // oluk + mürekkep kenar
        c.beginPath(); c.moveTo(sinir, -10); c.lineTo(sinir - egim, YUK + 10); c.stroke();
        c.lineWidth = 5; c.strokeStyle = RENK.murekkep;
        c.beginPath(); c.moveTo(sinir - 10, -10); c.lineTo(sinir - egim - 10, YUK + 10); c.stroke();
        c.beginPath(); c.moveTo(sinir + 10, -10); c.lineTo(sinir - egim + 10, YUK + 10); c.stroke();
        c.restore();
      }
      const f = 1 - sinirla(k / 0.1);
      if (f > 0) { c.fillStyle = `rgba(255,255,255,${f})`; c.fillRect(0, 0, GEN, YUK); }
      const a = sinirla((k - 0.18) / 0.12) * (1 - sinirla((k - 0.86) / 0.14));
      if (a > 0) {
        const sicra = k < 0.3 ? 1 + 0.25 * Math.sin(sinirla((k - 0.18) / 0.12) * Math.PI) : 1;
        c.save(); c.translate(250, 92); c.scale(sicra, sicra);
        kartelaCiz(d.profil.kartela, 0, 0, "panel", a); c.restore();
      }
    },
  },
};

function gecisCiz(t) {
  const d = gecisDurumu(); if (!d) return;
  d.efekt.ekran(d.k01, t, d);
}

// ---------------------------------------------------------------- demo: sahte Şef köprüsü (?demo=1, kapı için &kapi=1)
// Gerçek veri yok; yalnızca arayüzün tüm hallerini (kapı, akış, alt ajan, ses) örnekler. Demo şifresi: ag
function demoZamani() {
  const z = new Date(), p = n => String(n).padStart(2, "0");
  return `${z.getFullYear()}-${p(z.getMonth() + 1)}-${p(z.getDate())}T${z.toTimeString().slice(0, 8)}`;
}
function demoOlay(ajan, olay, ayrinti = "") {
  const o = { zaman: demoZamani(), ajan, olay, ayrinti }; demoGecmisi.push(o); if (canliMod) olayIsle(o);
}
// gunOnce gün önceki "SS:DD" → köprünün tarih biçimi
function demoTarihi(gunOnce, saat) {
  const z = new Date(); z.setDate(z.getDate() - gunOnce);
  const p = n => String(n).padStart(2, "0");
  return `${z.getFullYear()}-${p(z.getMonth() + 1)}-${p(z.getDate())}T${saat}:00`;
}
const demoSef = { kapi: !new URLSearchParams(location.search).has("kapi"), hak: 3, olaylar: [], calisiyor: false,
  kayitT0: 0, sesHazir: 0, aktif: "demo-bugun",
  // üç örnek sohbet: bugün, dün, üç gün önce (gerçek veri değil)
  sohbetler: [
    { kimlik: "demo-bugun", baslik: "Günaydın, bugün neler var?", guncelleme: demoTarihi(0, "08:20"), mesajlar: [
      { kim: "gorkem", metin: "Günaydın, bugün neler var?", zaman: demoTarihi(0, "08:19") },
      { kim: "sef", metin: "Günaydın Görkem. **2 persona maili** var, biri cuma 18:00 son tarihli.\nGündemde 3 robotik haberi seçtim.",
        zaman: demoTarihi(0, "08:20"), araclar: ["Agent: arastirma-izci", "Read: gorevler.md"] },
    ] },
    { kimlik: "demo-dun", baslik: "Persona ödevinin son tarihi ne zaman?", guncelleme: demoTarihi(1, "21:40"), mesajlar: [
      { kim: "gorkem", metin: "Persona ödevinin son tarihi ne zaman?", zaman: demoTarihi(1, "21:38") },
      { kim: "sef", metin: "Cuma **18:00**. Takvime hatırlatma ekledim.", zaman: demoTarihi(1, "21:40"), araclar: ["Agent: posta-analist"] },
    ] },
    { kimlik: "demo-eski", baslik: "Ofise yeni animasyon fikirleri", guncelleme: demoTarihi(3, "16:05"), mesajlar: [
      { kim: "gorkem", metin: "Ofise yeni animasyon fikirleri var mı?", zaman: demoTarihi(3, "16:01") },
      { kim: "sef", metin: "Arayüz tasarımcısına sordum: **toplantı köşesi** ve teslim yürüyüşü öneriyor.", zaman: demoTarihi(3, "16:03"),
        araclar: ["Agent: arayuz-tasarimcisi"] },
      { kim: "gorkem", metin: "Toplantı köşesi güzel, not al.", zaman: demoTarihi(3, "16:04") },
      { kim: "sef", metin: "Not aldım.", zaman: demoTarihi(3, "16:05") },
    ] },
  ] };
// her atölyenin ayrı sohbet geçmişi: örnek sohbetler Örümcek'in, demoda yeni açılanlar açıldığı atölyenin
const demoAtolyesi = s => s.atolye || "orumcek";
const demoAktif = () => demoSef.sohbetler.find(s => s.kimlik === demoSef.aktif && demoAtolyesi(s) === aktifAtolye) || null;

// demo atölye köprüsü: iki atölye, sahte karar tahtası (gerçek veri değil). &atolye=demir ile Demir'de açılır.
const URL_P = new URLSearchParams(location.search);
const demoTahta = {
  atolye: "demir", tarih: demoTarihi(0, "00:00").slice(0, 10), baslik: "Gün sonu: dokunsal el",
  kararlar: [
    { metin: "Aday proje: açık kaynak dokunsal robot el (3 parmak, tendon tahrikli)", proje: "dokunsal-el", yazan: "sef" },
    { metin: "Aktüatör: 6 adet mikro servo yerine 3 BLDC + redüktör denenecek", proje: "dokunsal-el", yazan: "sef" },
    { metin: "Algılama: parmak ucunda piezo dirençli matris, ROS 2 düğümüyle okunur", proje: "dokunsal-el", yazan: "sef" },
    { metin: "Bütçe tavanı 4.000 TL; avukatın maliyet itirazı not edildi", proje: "dokunsal-el", yazan: "gorkem" },
  ],
  guncelleme: demoTarihi(0, "21:30"),
};
// demo zırh atamaları (zirhlar.json'a yazılmaz). &giyinme=1 yoksa Elektronik Mark 40'ı çoktan giymiş sayılır;
// &giyinme=1 ile zırhsız başlar, Demir açılınca demo zirh_ata giyinme sahnesini olayla oynatır.
const demoZirh = { atanan: new URLSearchParams(location.search).has("giyinme") ? {} : { mark40: "elektronik" } };
const DEMO_ATOLYE = {
  aktif: "orumcek",
  async zirh_ata(ajan) {
    if (this.aktif !== "demir") return { hata: "Bu atölyede zırh galerisi yok." };
    if (!Object.hasOwn(DEMIR_AJANLAR, ajan)) return { hata: "Ajan bulunamadı." };
    const var_ = zirhOf(ajan); if (var_) return { zirh: var_.anahtar, ad: var_.ad, yeni: false };
    const bos = galeri.zirhlar.find(z => !z.sahip && z.yedek && !demoZirh.atanan[z.anahtar]);
    if (!bos) return { hata: "Galeride boş zırh kalmadı.", bos_yok: true };
    demoZirh.atanan[bos.anahtar] = ajan;
    setTimeout(() => demoOlay(ajan, "zirh_giydi", bos.anahtar), 400);   // gerçek köprüde olay yoklamayla gelir
    return { zirh: bos.anahtar, ad: bos.ad, yeni: true };
  },
  async atolyeler() {
    return { aktif: this.aktif, liste: Object.entries(ATOLYELER).map(([anahtar, p]) => ({ anahtar, ad: p.ad, ekip: p.ekip,
      karar_tahtasi: !!SAHNELER[p.sahne].tahta })) };
  },
  async atolye_sec(anahtar) {
    if (!ATOLYELER[anahtar]) return { hata: "Böyle bir atölye yok." };
    await new Promise(r => setTimeout(r, 120)); this.aktif = anahtar; return { aktif: anahtar };
  },
  async karar_tahtasi() {
    if (this.aktif === "mansion") return { atolye: "mansion", baslik: "", kararlar: [] };   // demo: boş onay tahtası
    if (this.aktif !== "demir") return { hata: "Bu atölyenin karar tahtası yok." };
    return JSON.parse(JSON.stringify(demoTahta));
  },
  async karar_tahtasi_yaz(baslik, kararlar) {
    if (this.aktif !== "demir") return { hata: "Bu atölyenin karar tahtası yok." };
    if (!demoSef.kapi) return { hata: "Panel kilitli.", kilitli: true };
    if (!Array.isArray(kararlar) || kararlar.length > TAHTA_EN_FAZLA) return { hata: "En fazla 8 madde." };
    demoTahta.baslik = String(baslik || "").slice(0, 40);
    demoTahta.kararlar = kararlar.map(m => ({ metin: String(m.metin).slice(0, TAHTA_METIN), proje: String(m.proje || ""),
      yazan: m.yazan === "gorkem" ? "gorkem" : "sef" }));
    demoTahta.guncelleme = demoZamani();
    return this.karar_tahtasi();
  },
};
// demo akışının sonunda Şef tahtaya bir karar ekler (yazılıyor efekti örneklenir)
function demoTahtaDegistir() {
  const yeni = sec(["Prototip 1: tek parmak test düzeneği bu hafta", "Mimar PROJE.md'yi yazdı; test planı eklendi",
    "Kontrol: empedans kontrolü, ilk sürüm PID"]);
  demoTahta.kararlar = demoTahta.kararlar.filter(m => !/^Prototip 1|^Mimar PROJE|^Kontrol: empedans/.test(m.metin)).slice(0, 7);
  demoTahta.kararlar.push({ metin: yeni, proje: "dokunsal-el", yazan: "sef" });
  sefMasadanDon(); tahtaYukle();
}
// geçişin ortasında demoda yoklama yerine: olay günlüğü boş başlar, ekip denetimi örneklenir
function demoAtolyeAcildi() {
  baglantiYaz(`Demo: ${profil.ad} · örnek olaylar`, "acik");
  const n = Object.keys(profil.ajanlar).length;
  const bekleyen = profil.galeri ? Object.keys(profil.ajanlar).filter(k => !zirhOf(k)) : [];
  ekipDenetimiGoster({ toplam: n, tam: n, eksikler: [], fazla: [], zirh_bekliyor: bekleyen });
  if (bekleyen.length) setTimeout(() => zirhlariDagit(bekleyen, aktifAtolye), 1200);
}

// demo ekip toplantısı (toplanti.py çıktısının yapısında; içerik uydurma)
const demoToplantiKimligi = (gunOnce, ssdd) => `${demoTarihi(gunOnce, "00:00").slice(0, 10)}-${ssdd}`;
const demoToplanti = { hazirlaniyor: false, liste: [
  { kimlik: demoToplantiKimligi(0, "0800"), kaynak: "zamanlayici" }, { kimlik: demoToplantiKimligi(1, "2230"), kaynak: "zamanlayici" },
] };
const DEMO_TOPLANTI = {
  ozet: "Görkem, ekip hazır. **Persona** tarafında cuma 18:00 son tarihli bir ödev var. Gündemde iki robotik haberi öne çıktı. "
    + "Token harcaması üç gündür düşüyor; testler yeşil, kalite kapısı açık.",
  kartlar: [
    { ajan: "posta-analist", baslik: "Gelen kutusu", maddeler: ["2 persona maili: biri cuma 18:00 son tarihli ödev",
      "Okuldan 1 duyuru: vize takvimi açıklandı", "Şüpheli kovasında 1 oltalama denemesi (gövdesi okunmadı)"] },
    { ajan: "arastirma-izci", baslik: "Gündem", web_kaynakli: true, maddeler: ["Açık kaynak insansı robot için yeni dokunsal el",
      "VLA modelleri için yeni bir benchmark yayımlandı", "Trendshift: robot simülasyon aracı ilk üçte"] },
    { ajan: "tasarruf-denetcisi", baslik: "Token harcaması", maddeler: ["Haftalık ortalamanın %18 altındayız"],
      grafik: { tur: "cubuk", birim: "token", etiketler: ["Pzt", "Sal", "Çar", "Per", "Cum"], degerler: [412000, 388500, 311200, 295000, 268400] } },
    { ajan: "test-muhendisi", baslik: "Testler", maddeler: ["Ofis köprüsü için sınır testleri eklendi"],
      grafik: { tur: "cubuk", birim: "test", etiketler: ["Geçti", "Kaldı", "Atlandı"], degerler: [86, 0, 2] } },
    { ajan: "kalite-kontrolcu", baslik: "Kalite kapısı", maddeler: ["Son 3 commit ONAY aldı", "Bekleyen inceleme yok"] },
  ],
  yorumlar: { "posta-analist": "Cuma 18:00'i kaçırmayalım, takvimde hatırlatma var.",
    "arastirma-izci": "Dokunsal el haberi senin mekatronik ilgine tam uyuyor.",
    "tasarruf-denetcisi": "Üç gündür harcama düşüyor, böyle devam.",
    "test-muhendisi": "Kırmızı test yok.", "kalite-kontrolcu": "Kapı açık, bekleyen iş yok." },
  kararlar: ["Persona ödevi için cuma sabahı iki saat ayıralım mı?", "Robotik haberleri her gün mü gelsin, haftalık mı?"],
  model: "sonnet",
};
// demo görevleri: atölyeye göre Şef'in akışı ve çağırdığı iki ajan
const DEMO_GOREV = {
  orumcek: { mesaj: "Bugünkü persona maillerini özetle, etkinliği takvime ekle", ajanlar: ["posta-analist", "kalite-kontrolcu"],
    okunan: "gorevler/2026-10-14.md", arac: ["Bash", "Takvime etkinlik ekle"],
    parcalar: ["Tamam Görkem. ", "Önce **posta analistini** çalıştırıyorum, ", "sonra kalite kontrolcüye onaylatacağım.\n\n",
      "Bitti: 2 persona maili özetlendi, 1 etkinlik takvime eklendi. ", "**ONAY** kalite kontrolcüden geldi."] },
  demir: { mesaj: "Dokunsal el adayını tartışın: aktüatör seçimi, risk ve maliyet de çıksın", ajanlar: ["mekanik-donanim", "seytanin-avukati"],
    okunan: "projeler/adaylar.md", arac: ["Write", "kararlar/tahta.json"],
    parcalar: ["Tamam Görkem. ", "**Mekanik & Donanım** aktüatörleri karşılaştırıyor, ", "**Şeytanın Avukatı** maliyete itiraz edecek.\n\n",
      "Sentez: 3 BLDC + redüktör, bütçe 4.000 TL altında. ", "Kararı **tahtaya** yazdım."] },
};

const DEMO_SEF = {
  async sef_kapi_durum() { return { acik: demoSef.kapi, kurulu: true, kilitli: demoSef.hak <= 0, kilit_dk: 60, kalan_hak: demoSef.hak }; },
  async sef_kapi_ac(parola) {
    if (parola === "ag") { demoSef.kapi = true; demoSef.sesHazir = zaman() + 3; demoOlay("sef", "panel_acildi"); return { ...(await this.sef_kapi_durum()), sonuc: "acildi" }; }
    demoSef.hak--; demoOlay("sef", demoSef.hak > 0 ? "yanlis_sifre" : "kapi_kilitlendi", "panel");
    return { ...(await this.sef_kapi_durum()), sonuc: demoSef.hak > 0 ? "yanlis" : "kilitlendi" };
  },
  async toplanti_listesi() {
    return { toplantilar: demoToplanti.liste.slice().sort((p, q) => q.kimlik.localeCompare(p.kimlik)),
      hazirlaniyor: demoToplanti.hazirlaniyor };
  },
  async toplanti_ac(kimlik) {
    const t = demoToplanti.liste.find(x => x.kimlik === kimlik);
    if (!t) return { hata: "Toplantı bulunamadı." };
    return { ...DEMO_TOPLANTI, kimlik, kaynak: t.kaynak, zaman: kimlik };
  },
  async toplanti_baslat() {
    if (demoToplanti.hazirlaniyor) return { hata: "Ekip zaten toplantıda." };
    demoToplanti.hazirlaniyor = true; demoOlay("sef", "toplanti_basladi", "panel");
    DEMO_TOPLANTI.kartlar.forEach((k, i) => setTimeout(() => demoOlay(k.ajan, "toplantida"), 1200 + i * 900));
    setTimeout(() => {
      const kimlik = `${demoZamani().slice(0, 10)}-${demoZamani().slice(11, 13)}${demoZamani().slice(14, 16)}`;
      if (!demoToplanti.liste.some(x => x.kimlik === kimlik)) demoToplanti.liste.push({ kimlik, kaynak: "panel" });
      demoToplanti.hazirlaniyor = false; demoOlay("sef", "toplanti_bitti", kimlik);
    }, 9000);
    return { tamam: true };
  },
  async sef_gecmis() {
    const s = demoAktif();
    return { calisiyor: demoSef.calisiyor, mesajlar: s ? s.mesajlar.slice() : [] };
  },
  async sef_sohbetler() {
    const liste = demoSef.sohbetler.filter(s => demoAtolyesi(s) === aktifAtolye).sort((p, q) => q.guncelleme.localeCompare(p.guncelleme))
      .map(s => ({ kimlik: s.kimlik, baslik: s.baslik, guncelleme: s.guncelleme, adet: s.mesajlar.length,
        aktif: s.kimlik === demoSef.aktif }));
    return { sohbetler: liste, aktif: demoSef.aktif };
  },
  async sef_sohbet_ac(kimlik) {
    const s = demoSef.sohbetler.find(x => x.kimlik === kimlik);
    if (!s) return { hata: "Sohbet bulunamadı." };
    if (demoSef.calisiyor) return { hata: "Şef çalışırken sohbet değiştirilemez. Bitmesini bekle ya da durdur." };
    demoSef.aktif = kimlik; demoSef.olaylar = [];
    return { mesajlar: s.mesajlar.slice(), kimlik };
  },
  async sef_sohbet_sil(kimlik) {
    if (!demoSef.sohbetler.some(x => x.kimlik === kimlik)) return { hata: "Sohbet bulunamadı." };
    if (demoSef.calisiyor && kimlik === demoSef.aktif) return { hata: "Şef bu sohbette çalışıyor. Önce durdur." };
    demoSef.sohbetler = demoSef.sohbetler.filter(x => x.kimlik !== kimlik);
    if (demoSef.aktif === kimlik) { demoSef.aktif = null; demoSef.olaylar = []; }
    return { tamam: true, sohbetler: (await this.sef_sohbetler()).sohbetler };
  },
  async sef_gonder(metin, sesli) {
    if (demoSef.calisiyor) return { hata: "Şef hâlâ önceki mesajın üzerinde." };
    let sohbetim = demoAktif();
    if (!sohbetim) {   // yeni sohbet ilk mesajla oluşur
      sohbetim = { kimlik: `demo-${Date.now()}`, baslik: metin.slice(0, 60), guncelleme: demoZamani(), mesajlar: [],
        atolye: aktifAtolye };
      demoSef.sohbetler.push(sohbetim); demoSef.aktif = sohbetim.kimlik;
    }
    sohbetim.mesajlar.push({ kim: "gorkem", metin, zaman: demoZamani(), sesli }); sohbetim.guncelleme = demoZamani();
    demoSef.calisiyor = true; demoSef.olaylar.push({ tur: "basladi" });
    demoOlay("sef", "panel_dusunuyor", sesli ? "sesli" : "");
    const g = DEMO_GOREV[aktifAtolye] || DEMO_GOREV.orumcek, parcalar = g.parcalar, [a1, a2] = g.ajanlar;
    const adimlar = [
      [700, { tur: "arac", ad: "Read", ozet: g.okunan }],
      [1300, { tur: "metin", metin: parcalar[0] }], [1900, { tur: "metin", metin: parcalar[1] }],
      [2300, { tur: "arac", ad: "Agent", ozet: a1 }, () => demoOlay(a1, "basladi")],
      [3600, { tur: "metin", metin: parcalar[2] }],
      [4600, { tur: "arac", ad: "Agent", ozet: a2 }, () => demoOlay(a2, "basladi")],
      [7000, null, () => demoOlay(a1, "bitti")],
      [8200, { tur: "arac", ad: g.arac[0], ozet: g.arac[1] }],
      [9400, { tur: "metin", metin: parcalar[3] }], [10200, { tur: "metin", metin: parcalar[4] }],
      [10600, null, () => demoOlay(a2, "bitti")],
      [11400, { tur: "bitti", metin: parcalar.join(""), hata: "" }, () => {
        demoSef.calisiyor = false; demoOlay("sef", "panel_cevapladi");
        sohbetim.mesajlar.push({ kim: "sef", metin: parcalar.join(""), zaman: demoZamani(),
          araclar: [`Agent: ${a1}`, `Agent: ${a2}`] });
        sohbetim.guncelleme = demoZamani();
      }],
    ];
    for (const [ms, o, yan] of adimlar) setTimeout(() => { if (o) demoSef.olaylar.push(o); if (yan) yan(); }, ms);
    return { tamam: true };
  },
  async sef_akis(ofset) {
    const yeni = demoSef.olaylar.slice(ofset || 0);
    return { olaylar: yeni, ofset: (ofset || 0) + yeni.length, calisiyor: demoSef.calisiyor };
  },
  async sef_durdur() { demoSef.olaylar.push({ tur: "durduruldu" }); return { calisiyor: demoSef.calisiyor }; },
  async sef_yeni() {
    if (demoSef.calisiyor) return { hata: "Önce çalışan işi durdur." };
    demoSef.olaylar = []; demoSef.aktif = null; return { tamam: true };
  },
  async ses_durum() {
    const hazir = zaman() > demoSef.sesHazir, kayit = demoSef.kayitT0 > 0;
    return { hazir, yukleniyor: !hazir, hata: "", kayit, sure: kayit ? zaman() - demoSef.kayitT0 : 0,
      seviye: kayit ? 0.2 + 0.7 * Math.abs(Math.sin(zaman() * 6)) * Math.random() : 0 };
  },
  async ses_basla() { demoSef.kayitT0 = zaman(); demoOlay("sef", "dinliyor"); return { tamam: true }; },
  async ses_bitir() {
    demoSef.kayitT0 = 0; await new Promise(r => setTimeout(r, 1300));
    return { metin: "Kalite kontrolcüye son değişiklikleri denetlet" };
  },
  async ses_iptal() { demoSef.kayitT0 = 0; return { tamam: true }; },
  // demoda doğal ses yok: çevrimdışı yedek ses örneklenir
  async sef_seslendir() { await new Promise(r => setTimeout(r, 900)); return { hata: "demo", yedek: true }; },
};

// Demo senaryosu: çekmece açılır, yazılı görev akar; sonra sesli komut örneklenir
function demoSohbet() {
  // &gecis=MS: o kadar sonra öteki atölyeye geçer (geçiş görüntüsü için); &tahta=1: tahta düzenleme kutusu açılır
  if (URL_P.has("gecis")) setTimeout(() => atolyeGec(aktifAtolye === "demir" ? "orumcek" : "demir"), Number(URL_P.get("gecis")) || 3000);
  if (URL_P.has("tahta")) { setTimeout(() => tahtaDuzenAc(true), 1500); return; }
  if (URL_P.has("sohbetsiz")) return;   // çekmece kapalı: sahnenin tamamı görünür
  setTimeout(() => cekmeceAc(true), 500);
  if (!demoSef.kapi) return;   // &kapi=1: kapı ekranında bekler
  // &gecmis=1: yalnızca sohbet geçmişi listesi açılır (görsel doğrulama için)
  if (new URLSearchParams(location.search).has("gecmis")) { setTimeout(() => gecmisAc(true), 1300); return; }
  // &toplanti=1: sunum açılır, ardından ekip yeniden toplanır (sahnede yuvalara gelirler)
  if (new URLSearchParams(location.search).has("toplanti")) {
    setTimeout(() => sunumAc(true), 1300); setTimeout(toplantiBaslat, 3500); return;
  }
  setTimeout(() => { $("istem").value = (DEMO_GOREV[aktifAtolye] || DEMO_GOREV.orumcek).mesaj; gonder(); }, 2200);
  setTimeout(() => { if (sohbet.ses === "hazir") sesBasla(); }, 16000);
  setTimeout(() => { if (sohbet.ses === "kayit") sesBitir(); }, 19500);
  setTimeout(() => gonder(), 23500);
}

// ---------------------------------------------------------------- Şef paneli bağlantıları
$("sef-konus").addEventListener("click", () => cekmeceAc(!sohbet.acik));
$("sohbet-kapat").addEventListener("click", () => cekmeceAc(false));
$("kapi").addEventListener("submit", kapiGonder);
$("yaz").addEventListener("submit", gonder);
$("mikrofon").addEventListener("click", mikrofonaBas);
$("istem").addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); gonder(); }
});
$("istem").addEventListener("input", () => {
  kutuBoyu();
  if (sohbet.sesMetni !== null && $("istem").value !== sohbet.sesMetni) $("istem").classList.remove("sesten");
});
$("sef-durdur").addEventListener("click", async () => {
  sefHalYaz("Durduruluyor…"); toplantiBitir();   // cevap kapanınca toplantı dağılır
  const r = await sefCagir("sef_durdur"); if (r.hata) sefHalYaz(r.hata, "hata");
});
// Yeni sohbet hiçbir şey silmez (eskisi Geçmiş'te kalır): onay gerekmez
$("sef-yeni").addEventListener("click", () => yeniSohbet());
$("sef-gecmis").addEventListener("click", () => gecmisAc(!gecmisPanel.acik));
$("gecmis-kapat").addEventListener("click", () => gecmisAc(false));
$("toplanti-dugme").addEventListener("click", () => sunumAc(!sunum.acik));
$("sunum-kapat").addEventListener("click", () => sunumAc(false));
$("sunum-sec").addEventListener("change", e => toplantiGoster(e.target.value, false));
$("sunum-yap").addEventListener("click", toplantiBaslat);
$("sunum-dinle").addEventListener("click", () => { if (sunumOkunuyor()) konusmaKes(); else sunumuOku(); });
$("gecmis-yeni").addEventListener("click", async () => { if (await yeniSohbet()) gecmisAc(false, true); });
// ses anahtarları ve Sustur (çekmece kapalıyken kenar çubuğundaki Sustur da çalışır)
ayarDugmeleriGoster();
try { if (window.speechSynthesis) speechSynthesis.getVoices(); } catch (_) { /* sesler ilk çağrıda yüklenir */ }
$("sesle-mod").addEventListener("click", () => {
  sesAyar.direkt = !sesAyar.direkt; ayarYaz("ofis.sesle_gonder", sesAyar.direkt ? "direkt" : "enter");
  ayarDugmeleriGoster(); if (sohbet.ses === "hazir") sesGoster("hazir", sesIpucu());
});
$("sesli-cevap").addEventListener("click", () => {
  sesAyar.sesliCevap = !sesAyar.sesliCevap; ayarYaz("ofis.sesli_cevap", sesAyar.sesliCevap ? "acik" : "kapali");
  ayarDugmeleriGoster(); if (!sesAyar.sesliCevap) konusmaKes();
});
// Sustur gizlenince odak boşa düşmesin
$("sef-sustur").addEventListener("click", () => { konusmaKes(); $("istem").focus(); });
$("sef-sustur-yan").addEventListener("click", () => { konusmaKes(); $("sef-konus").focus(); });
// Esc: kayıt sürüyorsa iptal; Şef konuşuyorsa sustur (çekmece kapalıyken de); yoksa çekmeceyi kapat
document.addEventListener("keydown", e => {
  if (e.key !== "Escape") return;
  if (sohbet.acik && sohbet.ses === "kayit") { e.preventDefault(); sesIptal(); return; }
  if (tahtaDuzen.acik && !(sohbet.acik && sohbet.kapiAcik === false)) { e.preventDefault(); tahtaDuzenAc(false); return; }
  if (konusma.hal !== "yok") { e.preventDefault(); konusmaKes(); return; }
  if (!sohbet.acik) return;
  // geçmiş açıkken: önce silme onayı vazgeçilir, sonra liste kapanır
  if (gecmisPanel.acik) { e.preventDefault(); if (gecmisPanel.onay) gecmisPanel.onay.vazgec(true); else gecmisAc(false); return; }
  if (sunum.acik) { e.preventDefault(); sunumAc(false); return; }   // anlatım sürüyorsa ilk Esc onu susturdu
  e.preventDefault(); cekmeceAc(false);
});

// ---------------------------------------------------------------- başlat
document.getElementById("oynat").addEventListener("click", bugunuOynat);
document.getElementById("canli").addEventListener("click", canliyaDon);

// karar tahtası: düğme (klavye) ve düzenleme kutusu
$("tahta-dugme").addEventListener("click", () => tahtaDuzenAc(true));
$("tahta-kapat").addEventListener("click", () => tahtaDuzenAc(false));
$("tahta-vazgec").addEventListener("click", () => tahtaDuzenAc(false));
$("tahta-form").addEventListener("submit", tahtaKaydet);
$("tahta-ekle").addEventListener("click", () => { const s = tahtaSatiriEkle(null); tahtaSayaci(); if (s) s.metin.focus(); });

// Açılış atölyesi: demoda adres (&atolye=demir) ya da son seçilen; uygulamada köprü bağlanınca son seçilene geçilir
function istenenAtolye() {
  const a = URL_P.get("atolye") || ayarOku("ofis.atolye", "orumcek");
  return ATOLYELER[a] ? a : "orumcek";
}

// Köprü hazır: atölye listesi okunur; son seçilen atölye sunucudakinden farklıysa animasyonsuz ona geçilir
async function atolyeBaglan() {
  const r = await kopruCagir("atolyeler");
  if (r.hata || !Array.isArray(r.liste)) { secimCiz(); return; }   // eski köprü: tek atölye
  atolyeListesi = r.liste.filter(a => a && ATOLYELER[a.anahtar]);
  let hedef = ATOLYELER[r.aktif] ? r.aktif : "orumcek";
  const istenen = istenenAtolye();
  if (istenen !== hedef && atolyeListesi.some(a => a.anahtar === istenen)) {
    const s = await kopruCagir("atolye_sec", istenen);
    if (!s.hata) hedef = s.aktif && ATOLYELER[s.aktif] ? s.aktif : istenen;
  }
  if (hedef !== aktifAtolye) { await atolyeYukle(hedef); gecisNesli++; atolyeKur(hedef); yoklamaSifirla(); }
  secimCiz();
  tahtaYukle();
}

// ---------------------------------------------------------------- Hive Mind: ana panel (Görkem 2026-10-20)
// Açılışta ilk ekran Hive Mind. Arayüz kopyalanmaz: hiveMind/panel/arayuz (Hive'ın kendi panel.js'i) iframe'de açılır
// (TEK KAYNAK; uygulamada adresi köprü verir, demoda kardeş klasörün dosya yolu). iframe'in köprü çağrıları
// postMessage ile buraya gelir; yalnız HIVE_CAGRILARI'ndaki adlar hive_<ad> olarak aktarılır, mesaj yalnız o
// iframe'den kabul edilir. Kapı Şef paneliyle ortak (aynı Python oturumu): ikinci parola yok.
// Ekip kartı → o ekibin sahnesi (atolyeGec sinematiği); şeritteki "Hive Mind" düğmesi → geri.
const HIVE_CAGRILARI = new Set(["kapi_durum", "kapi_ac", "pano", "gonder", "onayla", "vazgec", "yeni", "akis",
  "ses_durum", "ses_basla", "ses_bitir", "ses_iptal", "seslendir"]);
const HIVE_DEMO_ADRESI = "../../../hiveMind/panel/arayuz/index.html";   // agentWork ile kardeş klasör
const HIVE_BASLIGI = "Hive Mind · Ajan Ofisi";
const HIVE_GECIS = 350;   // ms: örtünün solma süresi (CSS ile aynı)
const hiveEkran = { acik: URL_P.get("hive") !== "0", var: true, zamanlayici: null };
const hiveCerceve = $("hive-cerceve");

// Mesajlar yalnız Hive'ı sunan yerel sunucunun kökenine gider ve yalnız oradan kabul edilir.
// Uygulamada köken http://127.0.0.1:<port>. file:// demosunda köken opaktır (Chromium "file://" ya da "null" der) ve
// postMessage hedefi olamaz: yalnız demoda (köprü ve gerçek veri yok) "*" ve yalnız pencere denetimi.
const httpKoken = k => typeof k === "string" && /^https?:\/\//.test(k);
function hiveKokeni() { try { return new URL(hiveCerceve.src).origin; } catch (_) { return null; } }
function hivePostala(veri) {
  const koken = hiveKokeni(), hedef = httpKoken(koken) ? koken : DEMO ? "*" : null;
  try { if (hedef && hiveCerceve.contentWindow && hiveCerceve.getAttribute("src")) hiveCerceve.contentWindow.postMessage(veri, hedef); }
  catch (_) { /* iframe henüz yok */ }
}
// pywebview işlevleri sonradan ekler: istenen işlev gelene kadar bekler (en çok `sure` ms)
async function hiveApiBekle(ad, sure = 10000) {
  for (let t = 0; t <= sure; t += 100) {
    const a = window.pywebview && window.pywebview.api;
    if (a && typeof a[ad] === "function") return a;
    await new Promise(r => setTimeout(r, 100));
  }
  return null;
}

function hiveGoster(ac) {
  if (ac && !hiveEkran.var) return;
  hiveEkran.acik = ac;
  const k = $("hive"), ana = $("ofis-ana");
  clearTimeout(hiveEkran.zamanlayici);
  ana.inert = ac; ana.setAttribute("aria-hidden", String(ac));
  k.inert = !ac; k.setAttribute("aria-hidden", String(!ac));
  if (ac) {
    if (sohbet.ses === "kayit") sesIptal();   // mikrofon ortak: Şef paneli kaydı açık kalmasın
    k.hidden = false; void k.offsetWidth; k.classList.remove("kapali");
    document.title = HIVE_BASLIGI;
    hiveCerceve.focus();
    duyur("Hive Mind açık");
  } else {
    k.classList.add("kapali");
    document.title = profil.baslik;
    hiveEkran.zamanlayici = setTimeout(() => { if (!hiveEkran.acik) k.hidden = true; }, HAREKET_AZ ? 0 : HIVE_GECIS);
    duyur(`${profil.ad} açık`);
  }
  hivePostala({ tur: ac ? "gorunur" : "gizlendi" });
}

function hiveDugmesi() {
  const b = document.createElement("button"); b.type = "button"; b.className = "atolye-sec hive-sec";
  const iz = document.createElement("span"); iz.className = "no"; iz.setAttribute("aria-hidden", "true"); iz.textContent = "\u2B22";
  const ad = document.createElement("span"); ad.className = "ad"; ad.textContent = "Hive Mind";
  const alt = document.createElement("small"); alt.textContent = "Ana panel · tüm ekipler";
  b.append(iz, ad, alt);
  b.title = "Hive Mind ana paneline dön";
  b.addEventListener("click", () => { if (!gecis) hiveGoster(true); });
  return b;
}

// Sahnesi olan ekipler iframe'e bildirilir: yalnız onların kartı tıklanır
function hiveSahneleriBildir() {
  hivePostala({ tur: "sahneler", liste: atolyeListesi.map(a => a.anahtar).filter(k => ATOLYELER[k]) });
}

function hiveSahneAc(ekip) {
  if (!ATOLYELER[ekip] || !atolyeListesi.some(a => a.anahtar === ekip) || gecis) return;
  hiveGoster(false);
  if (ekip !== aktifAtolye) setTimeout(() => atolyeGec(ekip), HAREKET_AZ ? 0 : HIVE_GECIS);
  else if (ajanlar.sef && !HAREKET_AZ) balon(ajanlar.sef, profil.girisSozu || "Hazırız", 2);
}

function hiveYok(neden) {
  hiveEkran.var = false;
  hiveGoster(false);
  secimCiz();
  if (neden) duyur(`Hive Mind açılamadı: ${neden}`);
}

window.addEventListener("message", async e => {
  const koken = hiveKokeni();
  if (e.source !== hiveCerceve.contentWindow || (httpKoken(koken) ? e.origin !== koken : !DEMO)) return;
  if (!e.data || typeof e.data !== "object") return;
  const m = e.data;
  if (m.tur === "cagri") {
    const ad = String(m.ad || ""), kopruAdi = `hive_${ad}`;
    let sonuc;
    if (!HIVE_CAGRILARI.has(ad)) sonuc = { hata: "İzinsiz çağrı." };
    else {
      const a = await hiveApiBekle(kopruAdi);
      const arg = Array.isArray(m.arg) ? m.arg.slice(0, 1) : [];   // hiçbir Hive çağrısı birden fazla değer almaz
      try { sonuc = a ? (await a[kopruAdi](...arg)) || {} : { hata: "Uygulama köprüsü hazır değil." }; }
      catch (_) { sonuc = { hata: "Köprü cevap vermedi." }; }
    }
    // kapı Hive'dan açıldıysa Şef paneli de aynı oturumu bilsin
    if (ad === "kapi_ac" && sonuc && sonuc.acik && !sohbet.kapiAcik) kapiYokla();
    hivePostala({ tur: "cevap", no: m.no, sonuc });
  } else if (m.tur === "hazir") hiveSahneleriBildir();
  else if (m.tur === "sahne_ac") hiveSahneAc(String(m.ekip || ""));
  else if (m.tur === "ofise_don") hiveSahneAc(aktifAtolye);
});

hiveCerceve.addEventListener("load", () => { if (hiveCerceve.getAttribute("src")) $("hive-bekle").hidden = true; });

// Hive'ın adresi: demoda kardeş klasörün dosyası (köprüsüz demo; &hive_an=onay gibi an iframe'e geçer);
// uygulamada köprünün verdiği yerel adres. Hive yoksa ya da köprü eskiyse ofis doğrudan açılır.
async function hiveBaglan() {
  if (DEMO) {
    const an = URL_P.get("hive_an");
    hiveCerceve.src = `${HIVE_DEMO_ADRESI}?gomulu=1&demo=1${an ? "&an=" + encodeURIComponent(an) : ""}`;
    // &hive_don=ms: şeritteki Hive Mind düğmesine basılmış gibi (sahneden dönüş denemesi)
    if (URL_P.has("hive_don")) setTimeout(() => { const b = document.querySelector(".hive-sec"); if (b) b.click(); },
      Number(URL_P.get("hive_don")) || 6000);
    return;
  }
  const a = await hiveApiBekle("hive_durum", 6000);
  let r = null;
  try { r = a ? await a.hive_durum() : null; } catch (_) { r = null; }
  if (!r || !r.var || !r.adres) { hiveYok(r ? r.hata : ""); return; }
  hiveCerceve.src = `${r.adres}?gomulu=1&ust=${encodeURIComponent(location.origin)}`;
}
hiveGoster(hiveEkran.acik);
if (!hiveEkran.acik) $("hive").hidden = true;
hiveBaglan();

saatGuncelle(); setInterval(saatGuncelle, 1000);
yukle(DEMO ? istenenAtolye() : "orumcek").then(async () => {
  // panel tuval döngüsünden bağımsız: pencere arka plandayken (rAF durur) de "Şu an" doğru kalır
  panelGuncelle(); setInterval(panelGuncelle, 250);
  setInterval(bekci, 1000);
  setInterval(() => egitimDenetle(durum.ilkYuklendi || DEMO), 3000);  // açılışta süren eğitim animasyonsuz kurulur
  setInterval(() => { if (sahne.tahta && !gecis) tahtaYukle(); }, 30000);   // karar tahtası 30 sn'de bir
  requestAnimationFrame(t => { son = t; dongu(t); });
  if (DEMO) {
    DEMO_ATOLYE.aktif = aktifAtolye;
    await atolyeBaglan();
    demoBaslat(); telegramGoster({ acik: true, baslatiliyor: true, bitis: "23:00", kalan_dk: 74 });
    demoAtolyeAcildi();
    demoSohbet();
    return;
  }
  let beklenen = 0;
  const bekle = setInterval(async () => {
    if (api()) {
      clearInterval(bekle);
      await atolyeBaglan();
      yokla(); setInterval(yokla, 1500);
      telegramYokla(); setInterval(telegramYokla, 5000);
      rutinYokla(); setInterval(rutinYokla, 5000);
      ekipDenetle();
    } else if (++beklenen === 40) {  // 4 sn: köprü yok (tarayıcıda açıldı)
      baglantiYaz("Uygulama köprüsü yok. Örnek görmek için adrese ?demo=1 ekle.", "hatali");
      telegramGoster(null);
    }
  }, 100);
});
