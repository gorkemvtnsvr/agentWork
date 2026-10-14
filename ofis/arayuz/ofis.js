// Ajan Ofisi sahnesi: veri/olaylar/<bugün>.jsonl'deki olayları piksel-art animasyona çevirir.
// Görseller Higgsfield üretimidir (ofis/varliklar); bu dosya yalnızca yerleştirir, ışıklandırır ve hareket ettirir.
"use strict";

const GEN = 1600, YUK = 900;

// Sahneler: her arka plan kendi masa konumlarını taşır. Yeni ofis = yeni görsel + konum listesi.
const SAHNELER = {
  // Ana ofis (Görkem 2026-10-13): geniş hologram atölyesi; öğretmenin tahtası ve masası görselin içinde.
  atolye: {
    ad: "Hologram atölyesi", resim: "arka_plan_atolye.png", gece: true,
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
};

const AJANLAR = {
  "sef":                { ad: "Şef",                is: "Ekibi yönetir, Telegram'dan gelen işi dağıtır" },
  "posta-eleyici":      { ad: "Posta Eleyici",      is: "Kuralların karar veremediği mailleri ayıklar", iz: ["@", "?", "✉"] },
  "posta-analist":      { ad: "Posta Analist",      is: "Persona ve önemli mailleri derinlemesine okur", iz: ["@", "!", "✉"] },
  "arastirma-izci":     { ad: "Araştırma İzci",     is: "AI, robotik ve uzay gündemini izler, seninle sohbet eder", iz: ["AI", "?", "★"] },
  "sosyal-izci":        { ad: "Sosyal İzci",        is: "X ve LinkedIn takibi (henüz bağlanmadı)", pasif: true },
  "tasarruf-denetcisi": { ad: "Tasarruf Denetçisi", is: "Token harcamasını inceler, tasarruf planı yazar", iz: ["%", "Σ", "$"] },
  "test-muhendisi":     { ad: "Test Mühendisi",     is: "Testleri yazar ve çalıştırır", iz: ["OK", "1", "0", "{}"] },
  "kalite-kontrolcu":   { ad: "Kalite Kontrolcü",   is: "Commit öncesi son kapı: onay ya da ret", iz: ["OK", "!", "?"] },
  "ogretmen":           { ad: "Öğretmen",           is: "Yeni ajanı eğitim dokümanıyla eğitir, sınavdan geçirir", iz: ["A+", "?", "!"] },
  "arayuz-tasarimcisi": { ad: "Arayüz Tasarımcısı", is: "Ajan Ofisi'nin ve her arayüzün tasarımı ve ön yüzü", iz: ["px", "#", "✎"] },
  "temizlikci":         { ad: "Temizlikçi",         is: "Bağlam %60'a dolunca compact atar, masaları toplar (kod, 0 token)", iz: ["~", "*", "✓"] },
};
// İş bitince ajana özgü çizgi roman sesi (varsayılan TAMAM!)
const BITIS_SESI = { "test-muhendisi": "YEŞİL!", "kalite-kontrolcu": "ONAY!", "posta-eleyici": "AYIKLANDI!",
  "posta-analist": "OKUNDU!", "arastirma-izci": "BULDUM!", "tasarruf-denetcisi": "TASARRUF!", "ogretmen": "MEZUN!",
  "arayuz-tasarimcisi": "PİKSEL PİKSEL!", "temizlikci": "TERTEMİZ!" };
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
const resimler = { ikon: {}, arka: {} };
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
const rastgele = (a, b) => a + Math.random() * (b - a);
const sec = dizi => dizi[Math.floor(Math.random() * dizi.length)];

// ---------------------------------------------------------------- yükleme
function resimYukle(yol) {
  return new Promise(coz => { const r = new Image(); r.onload = () => coz(r); r.onerror = () => coz(null); r.src = yol; });
}

async function yukle() {
  try { await Promise.all([document.fonts.load(`20px ${YAZI}`), document.fonts.load(`40px ${BASLIK}`)]); } catch (_) { /* yedek yazı */ }
  for (const [anahtar, s] of Object.entries(SAHNELER)) resimler.arka[anahtar] = await resimYukle(s.resim);
  for (const ad of IKONLAR) resimler.ikon[ad] = await resimYukle(`ikon/${ad}.png`);
  let liste = {};
  try { liste = await (await fetch("sprite/liste.json")).json(); } catch (_) { liste = {}; }
  for (const [anahtar, tanim] of Object.entries(AJANLAR)) {
    const kareler = [];
    for (let i = 0; i < (liste[anahtar] || 0); i++) {
      const r = await resimYukle(`sprite/${anahtar}/${i}.png`);
      if (r) kareler.push(r);
    }
    ajanlar[anahtar] = {
      anahtar, ...tanim, x: 0, y: 0, ev: { x: 0, y: 0 }, kareler, kare: 0, kareSayac: 0,
      durum: tanim.pasif ? "uyuyor" : "bosta", basladi: null, hataBitis: 0, teslimde: false,
      yol: [], yolSonu: null, ayna: false, balon: null, ikon: null, tasinan: null,
      ip: 0, faz: Math.random() * 6, sonrakiHal: zaman() + rastgele(4, 10), izSayac: 0,
    };
  }
  for (let i = 0; i < (liste.caylak || 0); i++) { const r = await resimYukle(`sprite/caylak/${i}.png`); if (r) caylakKareleri.push(r); }
  let kayitli = new URLSearchParams(location.search).get("sahne");
  try { kayitli = kayitli || localStorage.getItem("ofis-sahne-2"); } catch (_) { /* yerel depo kapalı */ }
  sahneSec(SAHNELER[kayitli] && resimler.arka[kayitli] ? kayitli : "atolye");
  for (let i = 0; i < 34; i++) tozlar.push({ x: rastgele(0, GEN), y: rastgele(0, YUK), v: rastgele(4, 14), b: rastgele(1.5, 3.5), f: rastgele(0, 6) });
  ekipKur();
}

function sahneSec(anahtar) {
  sahne = SAHNELER[anahtar];
  for (const a of Object.values(ajanlar)) {
    const [x, y] = sahne.konum[a.anahtar];
    a.ev = { x, y }; a.x = x; a.y = y; a.yol = []; a.yolSonu = null; a.teslimde = false; a.tasinan = null;
  }
  if (ogrenci) { const [x, y] = sahne.egitim.ogrenci; ogrenci.x = x; ogrenci.y = y; ogrenci.yol = []; }
  try { localStorage.setItem("ofis-sahne-2", anahtar); } catch (_) { /* yerel depo kapalı */ }
}

// ---------------------------------------------------------------- durum
const olcek = y => 0.95 + (y - 450) / 450 * 0.3; // derinlik: arkadakiler küçük
const basUstu = a => ({ x: a.x, y: a.y - 118 * olcek(a.y) });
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
  a.yolBitis = zaman() + uzunluk / HIZ + 1.5;  // bekçi bu süreyi aşan yürüyüşü tamamlar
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
  const k = { x: (p0.x + p2.x) / 2, y: Math.min(p0.y, p2.y) - 70 - Math.hypot(p2.x - p0.x, p2.y - p0.y) * 0.12 };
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
};
// Aynı olay adı bazı ajanlarda başka bir şey anlatır
const OZEL_METIN = {
  "temizlikci:basladi": "Temizlikçi masaları topluyor (bağlam %60, compact)",
  "temizlikci:bitti": "Temizlikçi bitirdi, bağlam ferahladı",
};
const UYARILAR = new Set(["hata", "alarm", "yanlis_sifre", "kapi_kilitlendi"]);
// Ofiste masası olmayan ajanlar yalnızca panelde görünür (avatarı Higgsfield'den üretilince sahneye eklenir)
const MISAFIR_ADLARI = { "arayuz-tasarimcisi": "Arayüz Tasarımcısı", "explore": "Kâşif", "general-purpose": "Genel ajan",
  "plan": "Planlayıcı" };
const adi = anahtar => (AJANLAR[anahtar] || { ad: MISAFIR_ADLARI[anahtar] || anahtar || "?" }).ad;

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
  switch (o.olay) {
    case "basladi": {
      if (!ajan || ajan === sef || ajan.pasif) break;
      if (ajan.anahtar === "temizlikci") { temizlikBasla(ajan); break; }   // kod kancası: Şef zarf göndermez
      const kisa = ajan.ad.split(" ")[0];
      balon(sef, `${kisa}, işin var!`, 2.2);
      const el = ipUclari(ajan)[0];
      patlat("THWIP!", el.x - 10, el.y - 40, RENK.kagit, 1.0);
      setTimeout(() => ucur("zarf", null, null, 0.9, () => {
        balon(ajan, ajan.anahtar === "ogretmen" ? "Sınıf hazır" : "Üzerindeyim", 2); ikonGoster(ajan, "ampul", 1.6);
      }, ajan), 380);
      break;
    }
    case "bitti": {
      if (!ajan || ajan === sef || ajan.pasif) break;
      if (ajan.anahtar === "ogretmen") { mezuniyet(); break; }
      if (ajan.anahtar === "temizlikci") { temizlikBitir(ajan); break; }
      ajan.teslimde = true; ajan.tasinan = "rapor"; ajan.teslimSiniri = zaman() + 15;
      const hedef = { x: sef.x + (ajan.ev.x < sef.x ? -95 : 95), y: sef.y + 28 };
      yuru(ajan, [hedef], () => {
        ajan.tasinan = null; balon(ajan, "Rapor hazır", 1.8);
        patlat(BITIS_SESI[ajan.anahtar] || "TAMAM!", sef.x, basUstu(sef).y - 40, RENK.sari);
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
const guzelAd = k => MISAFIR_ADLARI[k] || (AJANLAR[k] ? AJANLAR[k].ad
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
  if (varOlan) {   // yeniden eğitim: ajan kendi masasından kalkıp gelir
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
// Bağlam %60'a dolunca kanca "temizlikci basladi" yazar; temizlikçi masaları sırayla dolaşır, her masada süpürür.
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

// ---------------------------------------------------------------- panel
const avatar = (anahtar, boy) => {
  if (!AJANLAR[anahtar]) { const s = document.createElement("span"); s.className = "yer"; return s; }
  const r = document.createElement("img"); r.src = `sprite/${anahtar}/0.png`; r.alt = ""; r.width = boy; return r;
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
function ekipKur() {
  const ul = document.getElementById("ekip");
  ul.replaceChildren(...Object.values(ajanlar).map(a => {
    const li = document.createElement("li");
    li.tabIndex = 0; li.title = a.is;
    const ad = document.createElement("span"); ad.className = "ad"; ad.textContent = a.ad.replace(" ", "\n");
    ad.style.whiteSpace = "pre-line";
    const d = document.createElement("span"); d.className = "durum";
    li.append(avatar(a.anahtar, 34), ad, d);
    const isaretle = () => { isaretli = { ajan: a.anahtar, bitis: zaman() + 2.5 }; };
    li.addEventListener("click", isaretle);
    li.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); isaretle(); } });
    ekipOgeleri[a.anahtar] = { li, d };
    return li;
  }));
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
const herkes = () => (ogrenci && ogrenci.caylak ? [...Object.values(ajanlar), ogrenci] : Object.values(ajanlar));

function guncelle(dt) {
  const simdi = zaman();
  sarsinti = Math.max(0, sarsinti - dt * 18);
  for (const a of herkes()) {
    // yürüme
    if (a.yol.length) {
      const h = a.yol[0], dx = h.x - a.x, dy = h.y - a.y, d = Math.hypot(dx, dy), adim = HIZ * dt;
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
    if (g === "bosta" && !yuruyor && !a.pasif && !a.egitimde && !(a === ajanlar.sef && sefHal)
      && simdi > a.sonrakiHal && canliMod && !HAREKET_AZ) {
      a.sonrakiHal = simdi + rastgele(7, 15);
      const r = Math.random();
      if (r < 0.4) { a.ayna = !a.ayna; setTimeout(() => { if (!a.yol.length) a.ayna = false; }, 1400); }
      else if (r < 0.75) {
        const dx = rastgele(-38, 38);
        yuru(a, [{ x: a.ev.x + dx, y: a.ev.y + rastgele(-6, 10) }], () => setTimeout(() => {
          if (gorunurDurum(a) === "bosta" && !a.yol.length) yuru(a, [{ ...a.ev }]);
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
  for (const [renk, kalin] of [["rgba(5,7,15,.75)", 6], ["#eef2ff", 2.5]]) {
    c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath();
    nokta.forEach((n, i) => i ? c.lineTo(n.x, n.y + Math.sin(t * 2 + i) * 0.6) : c.moveTo(n.x, n.y));
    c.stroke();
  }
  if (a.ip >= 1) { // ipten akan veri: Şef → ajan
    for (let j = 0; j < 3; j++) {
      const n = egri(uclar, (t * 0.45 + j / 3) % 1);
      c.fillStyle = RENK.sari; c.strokeStyle = RENK.murekkep; c.lineWidth = 2;
      c.fillRect(n.x - 4, n.y - 4, 8, 8); c.strokeRect(n.x - 4, n.y - 4, 8, 8);
    }
  }
  c.restore();
}

function ajanCiz(a, t, balonlar) {
  const s = olcek(a.y) * 1.15, g = gorunurDurum(a);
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
    if (a.ayna) c.scale(-1, 1);
    if (g === "uyuyor") c.globalAlpha = 0.8;
    if (g === "hata" && Math.sin(t * 14) > 0) c.filter = "brightness(1.6) saturate(1.4)";
    c.imageSmoothingEnabled = false;
    c.drawImage(r, -w / 2, -h, w, h);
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
    gr.addColorStop(0, "rgba(255,212,71,0.30)"); gr.addColorStop(1, "rgba(255,212,71,0)");
    c.fillStyle = gr; c.fillRect(a.x - yari, a.y - 40 - yari, yari * 2, yari * 2);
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
  const arka = resimler.arka[Object.keys(SAHNELER).find(k => SAHNELER[k] === sahne)];
  if (arka) c.drawImage(arka, 0, 0, GEN, YUK); else { c.fillStyle = "#17214a"; c.fillRect(0, 0, GEN, YUK); }
  egitimAlaniCiz(t);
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
  for (const b of balonlar) balonCiz(...b);
  for (const p of patlamalar) patlamaCiz(p);
  if (flas) {
    const k = (simdi - flas.t0) / flas.sure;
    if (k >= 1) flas = null;
    else { c.globalAlpha = 1 - k; c.fillStyle = flas.renk; c.fillRect(-20, -20, GEN + 40, YUK + 40); c.globalAlpha = 1; }
  }
  c.restore();
}

function dongu(simdi) {
  const dt = Math.min(0.05, (simdi - son) / 1000); son = simdi;
  guncelle(dt); ciz(simdi / 1000);
  requestAnimationFrame(dongu);
}

// ---------------------------------------------------------------- fare: ajan kartı
function tuvalNoktasi(e) {
  const r = tuval.getBoundingClientRect();
  return { x: (e.clientX - r.left) / r.width * GEN, y: (e.clientY - r.top) / r.height * YUK, r };
}
function ajanBul(p) {
  return herkes().sort((a, b) => b.y - a.y)
    .find(a => Math.abs(p.x - a.x) < 42 * olcek(a.y) && p.y < a.y + 30 && p.y > a.y - 135 * olcek(a.y)) || null;
}
tuval.addEventListener("mousemove", e => {
  const p = tuvalNoktasi(e), a = ajanBul(p), ip = document.getElementById("ipucu");
  tuval.classList.toggle("uzerinde", !!a);
  fareUstunde = a;
  if (!a) { ip.hidden = true; return; }
  const g = gorunurDurum(a);
  const ek = g === "calisiyor" ? ` · ${sureYaz(Date.now() - a.basladi)}` : "";
  ip.innerHTML = "";
  const b = document.createElement("b"); b.textContent = a.ad;
  const is = document.createElement("div"); is.textContent = a.is;
  const d = document.createElement("span"); d.className = `ip-durum ${g}`; d.textContent = DURUM_ADI[g] + ek;
  ip.append(b, is, d);
  const ust = basUstu(a);
  ip.style.left = `${ust.x / GEN * p.r.width}px`; ip.style.top = `${(ust.y - 10) / YUK * p.r.height}px`;
  ip.hidden = false;
});
tuval.addEventListener("mouseleave", () => { document.getElementById("ipucu").hidden = true; fareUstunde = null; });
tuval.addEventListener("click", e => {
  const a = ajanBul(tuvalNoktasi(e)); if (!a) return;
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
  try {
    const sonuc = await a.olaylar(durum.tarih, durum.ofset);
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
    baglantiYaz(`Canlı · olay günlüğü ${sonuc.tarih}`, "acik");
  } catch (_) {
    baglantiYaz("Olay günlüğü okunamadı; yeniden deneniyor.", "hatali");
  } finally { durum.yoklaniyor = false; }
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
  sonTeslim = null;
  for (const x of Object.values(ajanlar)) {
    x.durum = x.pasif ? "uyuyor" : "bosta"; x.basladi = null; x.yol = []; x.x = x.ev.x; x.y = x.ev.y;
    x.tasinan = null; x.teslimde = false; x.ip = 0;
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
  sonTeslim = null;
  for (const x of Object.values(ajanlar)) {
    x.durum = x.pasif ? "uyuyor" : "bosta"; x.basladi = null; x.teslimde = false; x.tasinan = null;
    x.yol = []; x.yolSonu = null; x.x = x.ev.x; x.y = x.ev.y; x.temizlikte = false; x.supuruyor = 0;
  }
  sefHalKur(null);
}

const demoGecmisi = [];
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
  let i = 0;
  const adim = () => {
    const [ajan, olay] = sira[i % sira.length]; i++;
    const z = new Date(), p = n => String(n).padStart(2, "0");
    const s = `${z.getFullYear()}-${p(z.getMonth() + 1)}-${p(z.getDate())}T${z.toTimeString().slice(0, 8)}`;
    const o = { zaman: s, ajan, olay, ayrinti: olay === "gorev_ekledi" ? "yarın" : "" };
    demoGecmisi.push(o); if (canliMod) olayIsle(o);
  };
  adim(); setInterval(adim, 2200);
}

// ---------------------------------------------------------------- Şef paneli: özel konuşma
// Köprü: sef_kapi_durum/ac, sef_gecmis, sef_gonder, sef_akis, sef_durdur, sef_yeni, ses_durum/basla/bitir/iptal.
// Şef'in metni yalnızca textContent ile yazılır; tek biçim **kalın** (ayrı <b> düğümü), satır sonu CSS pre-wrap.
const $ = id => document.getElementById(id);
const sohbet = {
  acik: false, kapiAcik: false, calisiyor: false, ofset: 0, yoklaniyor: false,
  akan: null,          // { li, metinEl, araclarEl, metin } — akan Şef cevabı
  sesMetni: null,      // sesten gelen metin; kutu değişmeden gönderilirse sesli=true
  ses: "yok",          // yok | hazirlaniyor | hazir | kayit | isliyor | hata
  yeniOnay: 0,         // "Yeni sohbet" iki basışta: ilk basış onay ister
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
  if (kim === "sef") { const r = document.createElement("img"); r.src = "sprite/sef/0.png"; r.alt = ""; li.append(r); }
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
  if (sohbet.kapiAcik) setTimeout(() => $("istem").focus(), 60);
  else kapiYokla();
}

const KAPI_BILGI = "Şef'le konuşmak için şifreni gir. Uygulama açık kaldıkça bir kez sorulur.";
function kapiGoster(d) {
  const form = $("kapi"), ic = $("sohbet-ic"), bilgi = $("kapi-bilgi"), hata = $("kapi-hata");
  const girdi = $("kapi-parola"), dugme = $("kapi-ac"), damga = form.querySelector(".kapi-damga");
  if (d.acik) {
    const ilk = !sohbet.kapiAcik;
    sohbet.kapiAcik = true; form.hidden = true; ic.hidden = false;
    $("sohbet-durum").textContent = "Hat açık · yalnızca sen ve Şef";
    if (ilk) { gecmisYukle(); sesYokla(); }
    if (sohbet.acik) setTimeout(() => $("istem").focus(), 60);
    return;
  }
  sohbet.kapiAcik = false; form.hidden = false; ic.hidden = true;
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
  const g = await sefCagir("sef_gecmis");
  if (g.hata) { sefHalYaz(g.hata, "hata"); return; }
  const ol = $("mesajlar");
  ol.replaceChildren(...(g.mesajlar || []).map(m => mesajOgesi(m.kim, m.metin, {
    zaman: m.zaman, araclar: m.araclar || [], hata: m.kim === "sef" && String(m.metin).startsWith("(hata)") }).li));
  if (!ol.children.length) bosSohbet();
  dibeKaydir(true);
  // akış ofseti: süren iş varsa son "basladi"dan sonrasını akan balona yeniden oynat
  const a = await sefCagir("sef_akis", 0);
  const olaylar = a.olaylar || [];
  sohbet.ofset = a.ofset || 0;
  if (g.calisiyor || a.calisiyor) {
    let bas = olaylar.length - 1; while (bas >= 0 && olaylar[bas].tur !== "basladi") bas--;
    calismaBasla();
    for (const o of olaylar.slice(bas + 1)) akisOlayi(o);
    akisYokla();
  }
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
  $("sef-durdur").hidden = false; $("sef-yeni").disabled = true; $("gonder").disabled = true;
  $("sohbet").classList.add("dusunuyor"); $("sef-konus").classList.add("mesgul");
  sefHalKur("dusunuyor", sesli);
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
  $("sef-durdur").hidden = true; $("sef-yeni").disabled = false; $("gonder").disabled = false;
  $("sohbet").classList.remove("dusunuyor"); $("sef-konus").classList.remove("mesgul");
  sefHalKur(null);   // sahnedeki CEVAP! patlaması olay günlüğündeki panel_cevapladi ile gelir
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
  try {
    const r = await sefCagir("sef_akis", sohbet.ofset);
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
  const r = await sefCagir("sef_gonder", metin, sesli);
  sohbet.gonderiliyor = false;
  if (r.hata) {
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
function ekipDenetimiGoster(s) {
  const kutu = document.getElementById("ekip-denetim"), sayac = document.getElementById("ekip-sayac");
  if (!s || s.hata) { sayac.textContent = ""; kutu.hidden = true; return; }
  const sorunlu = s.eksikler.length + s.fazla.length > 0;
  sayac.textContent = `${s.tam}/${s.toplam}`;
  sayac.className = `ekip-sayac ${sorunlu ? "eksik" : "tam"}`;
  sayac.title = sorunlu ? "Uygulamada eksik ajan var" : "Tanımlı tüm ajanlar ofiste";
  kutu.hidden = !sorunlu;
  if (!sorunlu) return;
  const satirlar = s.eksikler.map(e => {
    const li = document.createElement("li");
    const ad = document.createElement("b"); ad.textContent = adi(e.ajan);
    li.append(ad, ` eksik: ${e.eksik.map(x => EKSIK_ADI[x] || x).join(", ")}`);
    return li;
  }).concat(s.fazla.map(f => {
    const li = document.createElement("li");
    const ad = document.createElement("b"); ad.textContent = adi(f);
    li.append(ad, " ofiste var ama tanımı yok");
    return li;
  }));
  const baslik = document.createElement("p"); baslik.textContent = "Ekip denetimi";
  const ul = document.createElement("ul"); ul.append(...satirlar);
  kutu.replaceChildren(baslik, ul);
}

async function ekipDenetle() {
  const a = api(); if (!a || typeof a.ekip_denetimi !== "function") return;
  try { ekipDenetimiGoster(await a.ekip_denetimi()); } catch (_) { ekipDenetimiGoster(null); }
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

// ---------------------------------------------------------------- demo: sahte Şef köprüsü (?demo=1, kapı için &kapi=1)
// Gerçek veri yok; yalnızca arayüzün tüm hallerini (kapı, akış, alt ajan, ses) örnekler. Demo şifresi: ag
function demoZamani() {
  const z = new Date(), p = n => String(n).padStart(2, "0");
  return `${z.getFullYear()}-${p(z.getMonth() + 1)}-${p(z.getDate())}T${z.toTimeString().slice(0, 8)}`;
}
function demoOlay(ajan, olay, ayrinti = "") {
  const o = { zaman: demoZamani(), ajan, olay, ayrinti }; demoGecmisi.push(o); if (canliMod) olayIsle(o);
}
const demoSef = { kapi: !new URLSearchParams(location.search).has("kapi"), hak: 3, olaylar: [], calisiyor: false,
  kayitT0: 0, sesHazir: 0 };
const DEMO_SEF = {
  async sef_kapi_durum() { return { acik: demoSef.kapi, kurulu: true, kilitli: demoSef.hak <= 0, kilit_dk: 60, kalan_hak: demoSef.hak }; },
  async sef_kapi_ac(parola) {
    if (parola === "ag") { demoSef.kapi = true; demoSef.sesHazir = zaman() + 3; demoOlay("sef", "panel_acildi"); return { ...(await this.sef_kapi_durum()), sonuc: "acildi" }; }
    demoSef.hak--; demoOlay("sef", demoSef.hak > 0 ? "yanlis_sifre" : "kapi_kilitlendi", "panel");
    return { ...(await this.sef_kapi_durum()), sonuc: demoSef.hak > 0 ? "yanlis" : "kilitlendi" };
  },
  async sef_gecmis() {
    return { calisiyor: demoSef.calisiyor, mesajlar: [
      { kim: "gorkem", metin: "Günaydın, bugün neler var?", zaman: demoZamani() },
      { kim: "sef", metin: "Günaydın Görkem. **2 persona maili** var, biri cuma 18:00 son tarihli.\nGündemde 3 robotik haberi seçtim.",
        zaman: demoZamani(), araclar: ["Agent: arastirma-izci", "Read: 2026-10-14.json"] },
    ] };
  },
  async sef_gonder(metin, sesli) {
    if (demoSef.calisiyor) return { hata: "Şef hâlâ önceki mesajın üzerinde." };
    demoSef.calisiyor = true; demoSef.olaylar.push({ tur: "basladi" });
    demoOlay("sef", "panel_dusunuyor", sesli ? "sesli" : "");
    const parcalar = ["Tamam Görkem. ", "Önce **posta analistini** çalıştırıyorum, ", "sonra kalite kontrolcüye onaylatacağım.\n\n",
      "Bitti: 2 persona maili özetlendi, 1 etkinlik takvime eklendi. ", "**ONAY** kalite kontrolcüden geldi."];
    const adimlar = [
      [700, { tur: "arac", ad: "Read", ozet: "gorevler/2026-10-14.md" }],
      [1300, { tur: "metin", metin: parcalar[0] }], [1900, { tur: "metin", metin: parcalar[1] }],
      [2300, { tur: "arac", ad: "Agent", ozet: "posta-analist" }, () => demoOlay("posta-analist", "basladi")],
      [3600, { tur: "metin", metin: parcalar[2] }],
      [4600, { tur: "arac", ad: "Agent", ozet: "kalite-kontrolcu" }, () => demoOlay("kalite-kontrolcu", "basladi")],
      [7000, null, () => demoOlay("posta-analist", "bitti")],
      [8200, { tur: "arac", ad: "Bash", ozet: "Takvime etkinlik ekle" }],
      [9400, { tur: "metin", metin: parcalar[3] }], [10200, { tur: "metin", metin: parcalar[4] }],
      [10600, null, () => demoOlay("kalite-kontrolcu", "bitti")],
      [11400, { tur: "bitti", metin: parcalar.join(""), hata: "" }, () => { demoSef.calisiyor = false; demoOlay("sef", "panel_cevapladi"); }],
    ];
    for (const [ms, o, yan] of adimlar) setTimeout(() => { if (o) demoSef.olaylar.push(o); if (yan) yan(); }, ms);
    return { tamam: true };
  },
  async sef_akis(ofset) {
    const yeni = demoSef.olaylar.slice(ofset || 0);
    return { olaylar: yeni, ofset: (ofset || 0) + yeni.length, calisiyor: demoSef.calisiyor };
  },
  async sef_durdur() { demoSef.olaylar.push({ tur: "durduruldu" }); return { calisiyor: demoSef.calisiyor }; },
  async sef_yeni() { if (demoSef.calisiyor) return { hata: "Önce çalışan işi durdur." }; demoSef.olaylar = []; return { tamam: true }; },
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
  setTimeout(() => cekmeceAc(true), 500);
  if (!demoSef.kapi) return;   // &kapi=1: kapı ekranında bekler
  setTimeout(() => { $("istem").value = "Bugünkü persona maillerini özetle, etkinliği takvime ekle"; gonder(); }, 2200);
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
  sefHalYaz("Durduruluyor…"); const r = await sefCagir("sef_durdur"); if (r.hata) sefHalYaz(r.hata, "hata");
});
// Yeni sohbet bağlamı siler: ilk basış onay ister, 3 sn içinde ikinci basış uygular
$("sef-yeni").addEventListener("click", async () => {
  const d = $("sef-yeni");
  if (Date.now() > sohbet.yeniOnay) {
    sohbet.yeniOnay = Date.now() + 3000; d.textContent = "Emin misin?"; d.classList.add("kirmizi");
    setTimeout(() => { if (Date.now() > sohbet.yeniOnay) { d.textContent = "Yeni sohbet"; d.classList.remove("kirmizi"); } }, 3100);
    return;
  }
  sohbet.yeniOnay = 0; d.textContent = "Yeni sohbet"; d.classList.remove("kirmizi");
  const r = await sefCagir("sef_yeni");
  if (r.hata) { sefHalYaz(r.hata, "hata"); return; }
  sohbet.ofset = 0; sohbet.akan = null; bosSohbet(); sefHalYaz("Yeni sohbet: bağlam temiz");
  if (ajanlar.sef) balon(ajanlar.sef, "Temiz sayfa", 1.6);
});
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
  if (konusma.hal !== "yok") { e.preventDefault(); konusmaKes(); return; }
  if (!sohbet.acik) return;
  e.preventDefault(); cekmeceAc(false);
});

// ---------------------------------------------------------------- başlat
document.getElementById("oynat").addEventListener("click", bugunuOynat);
document.getElementById("canli").addEventListener("click", canliyaDon);

saatGuncelle(); setInterval(saatGuncelle, 1000);
yukle().then(() => {
  // panel tuval döngüsünden bağımsız: pencere arka plandayken (rAF durur) de "Şu an" doğru kalır
  panelGuncelle(); setInterval(panelGuncelle, 250);
  setInterval(bekci, 1000);
  setInterval(() => egitimDenetle(durum.ilkYuklendi || DEMO), 3000);  // açılışta süren eğitim animasyonsuz kurulur
  requestAnimationFrame(t => { son = t; dongu(t); });
  if (DEMO) {
    demoBaslat(); telegramGoster({ acik: true, baslatiliyor: true, bitis: "23:00", kalan_dk: 74 });
    ekipDenetimiGoster({ toplam: 11, tam: 11, eksikler: [], fazla: [] });
    demoSohbet();
    return;
  }
  let beklenen = 0;
  const bekle = setInterval(() => {
    if (api()) {
      clearInterval(bekle);
      yokla(); setInterval(yokla, 1500);
      telegramYokla(); setInterval(telegramYokla, 5000);
      ekipDenetle();
    } else if (++beklenen === 40) {  // 4 sn: köprü yok (tarayıcıda açıldı)
      baglantiYaz("Uygulama köprüsü yok. Örnek görmek için adrese ?demo=1 ekle.", "hatali");
      telegramGoster(null);
    }
  }, 100);
});
