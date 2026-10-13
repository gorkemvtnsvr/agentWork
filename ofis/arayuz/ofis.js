// Ajan Ofisi sahnesi: veri/olaylar/<bugün>.jsonl'deki olayları piksel-art animasyona çevirir.
// Görseller Higgsfield üretimidir (ofis/varliklar); bu dosya yalnızca yerleştirir ve hareket ettirir.
"use strict";

const GEN = 1600, YUK = 900;
const KAPI = { x: 150, y: 470 };
const AJANLAR = {
  "sef":                { ad: "Şef",                x: 470,  y: 565 },
  "posta-eleyici":      { ad: "Posta Eleyici",      x: 220,  y: 815 },
  "posta-analist":      { ad: "Posta Analist",      x: 530,  y: 815 },
  "arastirma-izci":     { ad: "Araştırma İzci",     x: 1055, y: 815 },
  "sosyal-izci":        { ad: "Sosyal İzci",        x: 1360, y: 815, pasif: true },
  "tasarruf-denetcisi": { ad: "Tasarruf Denetçisi", x: 335,  y: 500 },
  "test-muhendisi":     { ad: "Test Mühendisi",     x: 1300, y: 505 },
  "kalite-kontrolcu":   { ad: "Kalite Kontrolcü",   x: 790,  y: 715 },
};
const IKONLAR = ["alarm", "ampul", "balon", "cark", "onay", "rapor", "ucak", "zarf", "zzz"];
const HIZ = 210;          // yürüme hızı (px/sn)
const KARE_SURESI = 0.16; // animasyon karesi (sn)

const tuval = document.getElementById("sahne");
const c = tuval.getContext("2d");
c.imageSmoothingEnabled = false;

const resimler = { ikon: {}, sprite: {} };
let arkaPlan = null;
const ajanlar = {};
const ucanlar = [];   // tuval üzerinde uçan ikonlar
const patlayanlar = []; // kısa süre görünen ikonlar
let canliMod = true, oynatmaKuyrugu = [], son = performance.now();
let durum = { tarih: null, ofset: 0 };

// ---------------------------------------------------------------- yükleme
function resimYukle(yol) {
  return new Promise(coz => { const r = new Image(); r.onload = () => coz(r); r.onerror = () => coz(null); r.src = yol; });
}

async function yukle() {
  arkaPlan = await resimYukle("arka_plan.png");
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
      anahtar, ...tanim, ev: { x: tanim.x, y: tanim.y }, kareler, kare: 0, kareSayac: 0,
      durum: tanim.pasif ? "uyuyor" : "bosta", yol: [], ayna: false, balon: null, ikon: null,
      faz: Math.random() * 6,
    };
  }
  ekipCiz();
}

// ---------------------------------------------------------------- yardımcılar
const olcek = y => 0.95 + (y - 450) / 450 * 0.3; // derinlik: arkadakiler küçük

function balon(ajan, metin, sure = 3) { ajan.balon = { metin, bitis: zaman() + sure }; }
function ikonGoster(ajan, ad, sure = 2.5) { ajan.ikon = { ad, bitis: zaman() + sure }; }
function zaman() { return performance.now() / 1000; }

function yuru(ajan, hedefler, sonra) {
  ajan.yol.push(...hedefler.map(h => ({ ...h })));
  ajan.yolSonu = sonra || null;
}

function ucur(ad, nereden, nereye, sure, sonra) {
  ucanlar.push({ ad, a: { ...nereden }, b: { ...nereye }, t0: zaman(), sure, sonra });
}

function patlat(ad, x, y, sure = 1.6) { patlayanlar.push({ ad, x, y, t0: zaman(), sure }); }

function basUstu(ajan) { return { x: ajan.x, y: ajan.y - 118 * olcek(ajan.y) }; }

// ---------------------------------------------------------------- olaylar
const METINLER = {
  basladi: a => `${a} işe başladı`,
  bitti: a => `${a} raporunu teslim etti`,
  hata: a => `${a} hata verdi`,
  alarm: a => `${a}: bütünlük alarmı, değişiklik geri alındı`,
  yonlendirdi: () => "Şef mesajı değerlendirip yönlendirdi",
  gorev_ekledi: (_, ay) => `Görev eklendi (${ay})`,
  takvim_onayi: () => "Takvim onayı işlendi",
  oturum_acildi: () => "Görkem Telegram'dan bağlandı",
  oturum_kapandi: () => "Telegram oturumu kapandı",
  yanlis_sifre: () => "Kapıda yanlış şifre denemesi",
  kapi_kilitlendi: () => "Kapı 1 saat kilitlendi",
  dinleyici_basladi: () => "Telegram hattı açıldı",
  dinleyici_kapandi: () => "Telegram hattı kapandı",
};
const UYARILAR = new Set(["hata", "alarm", "yanlis_sifre", "kapi_kilitlendi"]);

function olayMetni(o) {
  const a = (AJANLAR[o.ajan] || { ad: o.ajan || "?" }).ad;
  const f = METINLER[o.olay];
  return f ? f(a, o.ayrinti) : `${a}: ${o.olay}`;
}

function olayIsle(o, animasyon = true) {
  gunlugeEkle(o);
  const sef = ajanlar["sef"];
  const ajan = ajanlar[o.ajan] || null;
  if (!animasyon || !sef) { durumUygula(o); return; }
  switch (o.olay) {
    case "basladi":
      if (!ajan) break;
      if (ajan === sef) { ajan.durum = "calisiyor"; break; }
      balon(sef, `${ajan.ad.split(" ")[0]}, işin var!`, 2.2);
      ucur("zarf", basUstu(sef), basUstu(ajan), 1.1, () => {
        ajan.durum = "calisiyor"; balon(ajan, "Üzerindeyim", 2);
      });
      break;
    case "bitti":
      if (!ajan || ajan === sef) { if (ajan) ajan.durum = "bosta"; break; }
      ajan.durum = "yuruyor";
      ajan.tasinan = "rapor";
      yuru(ajan, [{ x: sef.x + 90, y: sef.y + 25 }], () => {
        ajan.tasinan = null; balon(ajan, "Rapor hazır", 1.8);
        patlat("onay", sef.x, basUstu(sef).y - 20);
        balon(sef, "Teşekkürler", 1.8);
        setTimeout(() => yuru(ajan, [{ ...ajan.ev }], () => { ajan.durum = "bosta"; }), 1200);
      });
      break;
    case "hata":
      if (!ajan) break;
      ajan.durum = "hata"; ikonGoster(ajan, "alarm", 4); balon(ajan, "Bir sorun çıktı", 3);
      setTimeout(() => { if (ajan.durum === "hata") ajan.durum = "bosta"; }, 4000);
      break;
    case "alarm":
      for (const a of Object.values(ajanlar)) ikonGoster(a, "alarm", 3);
      balon(sef, "Bütünlük alarmı! Geri aldım.", 3.5);
      break;
    case "yonlendirdi":
      ikonGoster(sef, "ampul", 2); balon(sef, "Değerlendiriyorum...", 2);
      break;
    case "gorev_ekledi":
      patlat("rapor", 335, 330); balon(sef, "Görev listeye yazıldı", 2.2);
      break;
    case "takvim_onayi":
      ikonGoster(sef, "onay", 2.5); balon(sef, "Takvime eklendi", 2.2);
      break;
    case "oturum_acildi":
      ucur("ucak", KAPI, basUstu(sef), 1.3, () => balon(sef, "Görkem bağlandı", 2.5));
      break;
    case "oturum_kapandi":
      ucur("ucak", basUstu(sef), KAPI, 1.3); balon(sef, "Görüşürüz Görkem", 2);
      break;
    case "yanlis_sifre":
      patlat("alarm", KAPI.x, KAPI.y - 60, 2.5); balon(sef, "Yanlış şifre!", 2);
      break;
    case "kapi_kilitlendi":
      patlat("alarm", KAPI.x, KAPI.y - 60, 6); balon(sef, "Kapıyı kilitledim, Görkem'e alarm!", 4);
      break;
    case "dinleyici_basladi":
      patlat("ucak", KAPI.x, KAPI.y - 60, 2); balon(sef, "Telegram hattı açık", 2.5);
      break;
    case "dinleyici_kapandi":
      patlat("zzz", KAPI.x, KAPI.y - 60, 2.5); balon(sef, "Telegram hattı kapandı", 2.5);
      break;
  }
  ekipCiz();
}

// Animasyonsuz ilk yükleme: yalnızca son durumu kur
function durumUygula(o) {
  const ajan = ajanlar[o.ajan];
  if (!ajan || ajan.pasif) return;
  if (o.olay === "basladi") ajan.durum = "calisiyor";
  else if (o.olay === "bitti" || o.olay === "hata") ajan.durum = "bosta";
}

// ---------------------------------------------------------------- panel
function gunlugeEkle(o) {
  const liste = document.getElementById("gunluk");
  const li = document.createElement("li");
  const t = document.createElement("time");
  t.textContent = (o.zaman || "").slice(11, 16);
  li.append(t, document.createTextNode(olayMetni(o)));
  if (UYARILAR.has(o.olay)) li.className = "uyari";
  liste.prepend(li);
  while (liste.children.length > 200) liste.lastChild.remove();
}

const DURUM_ADI = { bosta: "boşta", calisiyor: "çalışıyor", yuruyor: "rapor taşıyor", hata: "hata", uyuyor: "pasif" };
function ekipCiz() {
  const ul = document.getElementById("ekip");
  ul.replaceChildren(...Object.values(ajanlar).map(a => {
    const li = document.createElement("li");
    const ad = document.createElement("span"); ad.textContent = a.ad;
    const d = document.createElement("span"); d.className = `durum ${a.durum}`; d.textContent = DURUM_ADI[a.durum] || a.durum;
    li.append(ad, d);
    return li;
  }));
}

// ---------------------------------------------------------------- güncelleme ve çizim
let ekipSayac = 0, ekipOzeti = "";
function guncelle(dt) {
  const simdi = zaman();
  ekipSayac += dt;
  if (ekipSayac > 0.4) { // durumlar animasyon geri çağrılarında da değişir; panel yalnızca fark varsa çizilir
    ekipSayac = 0;
    const ozet = Object.values(ajanlar).map(a => a.durum).join();
    if (ozet !== ekipOzeti) { ekipOzeti = ozet; ekipCiz(); }
  }
  for (const a of Object.values(ajanlar)) {
    if (a.yol.length) {
      const h = a.yol[0], dx = h.x - a.x, dy = h.y - a.y, d = Math.hypot(dx, dy), adim = HIZ * dt;
      if (Math.abs(dx) > 1) a.ayna = dx < 0;
      if (d <= adim) { a.x = h.x; a.y = h.y; a.yol.shift(); if (!a.yol.length) { a.ayna = false; const s = a.yolSonu; a.yolSonu = null; if (s) s(); } }
      else { a.x += dx / d * adim; a.y += dy / d * adim; }
    }
    const hareketli = a.yol.length > 0 || a.durum === "calisiyor";
    a.kareSayac += dt;
    if (hareketli && a.kareler.length && a.kareSayac > KARE_SURESI) { a.kareSayac = 0; a.kare = (a.kare + 1) % a.kareler.length; }
    if (!hareketli) a.kare = 0;
    if (a.balon && a.balon.bitis < simdi) a.balon = null;
    if (a.ikon && a.ikon.bitis < simdi) a.ikon = null;
  }
  for (let i = ucanlar.length - 1; i >= 0; i--) {
    const u = ucanlar[i];
    if ((simdi - u.t0) >= u.sure) { ucanlar.splice(i, 1); if (u.sonra) u.sonra(); }
  }
  for (let i = patlayanlar.length - 1; i >= 0; i--) if (simdi - patlayanlar[i].t0 > patlayanlar[i].sure) patlayanlar.splice(i, 1);
}

function ikonCiz(ad, x, y, boy = 40, aci = 0) {
  const r = resimler.ikon[ad]; if (!r) return;
  const o = boy / Math.max(r.width, r.height);
  c.save(); c.translate(x, y); if (aci) c.rotate(aci);
  c.drawImage(r, -r.width * o / 2, -r.height * o / 2, r.width * o, r.height * o);
  c.restore();
}

function balonCiz(x, y, metin) {
  c.font = "bold 20px Consolas, monospace";
  const w = c.measureText(metin).width + 22, h = 34, bx = Math.min(Math.max(x - w / 2, 8), GEN - w - 8), by = y - h - 14;
  c.fillStyle = "#fffdf5"; c.strokeStyle = "#16171d"; c.lineWidth = 3;
  c.beginPath(); c.rect(bx, by, w, h); c.fill(); c.stroke();
  c.beginPath(); c.moveTo(x - 8, by + h); c.lineTo(x, by + h + 12); c.lineTo(x + 8, by + h); c.fill(); c.stroke();
  c.fillStyle = "#16171d"; c.textBaseline = "middle"; c.fillText(metin, bx + 11, by + h / 2 + 1);
}

function ajanCiz(a, t) {
  const s = olcek(a.y) * 1.15;
  const r = a.kareler[a.kare] || a.kareler[0];
  const ziplama = a.durum === "bosta" || a.durum === "uyuyor" ? Math.sin(t * 2 + a.faz) * 1.5 : 0;
  // gölge
  c.fillStyle = "rgba(0,0,0,0.28)";
  c.beginPath(); c.ellipse(a.x, a.y, 34 * s, 9 * s, 0, 0, Math.PI * 2); c.fill();
  if (r) {
    const w = r.width * s, h = r.height * s;
    c.save(); c.translate(a.x, a.y + ziplama);
    if (a.ayna) c.scale(-1, 1);
    if (a.durum === "uyuyor") c.globalAlpha = 0.85;
    c.drawImage(r, -w / 2, -h, w, h);
    c.restore();
  }
  // isim etiketi
  c.font = "bold 15px Consolas, monospace"; c.textAlign = "center"; c.textBaseline = "top";
  c.fillStyle = "rgba(13,14,19,0.75)";
  const etiketG = c.measureText(a.ad).width + 10;
  c.fillRect(a.x - etiketG / 2, a.y + 6, etiketG, 20);
  c.fillStyle = a.durum === "calisiyor" ? "#f2c14e" : a.durum === "hata" ? "#ff6b6b" : "#e8e6df";
  c.fillText(a.ad, a.x, a.y + 8); c.textAlign = "start";
  const ust = basUstu(a);
  if (a.durum === "calisiyor") ikonCiz("cark", ust.x + 34, ust.y + 6, 30, t * 3);
  if (a.durum === "uyuyor") ikonCiz("zzz", ust.x + 30, ust.y - 4 + Math.sin(t * 1.5) * 5, 44);
  if (a.tasinan) ikonCiz(a.tasinan, ust.x, ust.y - 8 + Math.sin(t * 8) * 2, 34);
  if (a.ikon) ikonCiz(a.ikon.ad, ust.x - 30, ust.y - 6, 34);
  if (a.balon) balonCiz(ust.x, ust.y - (a.tasinan ? 26 : 0), a.balon.metin);
}

function ciz(t) {
  c.clearRect(0, 0, GEN, YUK);
  if (arkaPlan) c.drawImage(arkaPlan, 0, 0, GEN, YUK);
  else { c.fillStyle = "#2a2d3a"; c.fillRect(0, 0, GEN, YUK); }
  const sirali = Object.values(ajanlar).sort((a, b) => a.y - b.y);
  for (const a of sirali) ajanCiz(a, t);
  const simdi = zaman();
  for (const u of ucanlar) {
    const k = Math.min(1, (simdi - u.t0) / u.sure), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    const x = u.a.x + (u.b.x - u.a.x) * e, y = u.a.y + (u.b.y - u.a.y) * e - Math.sin(k * Math.PI) * 120;
    ikonCiz(u.ad, x, y, 42, u.ad === "ucak" ? Math.sin(k * Math.PI) * 0.3 : 0);
  }
  for (const p of patlayanlar) {
    const k = (simdi - p.t0) / p.sure;
    c.globalAlpha = k > 0.75 ? (1 - k) * 4 : 1;
    ikonCiz(p.ad, p.x, p.y - k * 30, 44 + Math.sin(k * 20) * 2);
    c.globalAlpha = 1;
  }
}

function dongu(simdi) {
  const dt = Math.min(0.05, (simdi - son) / 1000); son = simdi;
  guncelle(dt); ciz(simdi / 1000);
  requestAnimationFrame(dongu);
}

// ---------------------------------------------------------------- veri kaynağı
const DEMO = new URLSearchParams(location.search).has("demo");

async function olaylariAl() {
  if (window.pywebview && window.pywebview.api) return window.pywebview.api.olaylar(durum.tarih, durum.ofset);
  return null;
}

async function yokla(ilk = false) {
  try {
    const sonuc = await olaylariAl();
    if (!sonuc) return;
    const gunDegisti = durum.tarih && sonuc.tarih !== durum.tarih;
    if (gunDegisti) document.getElementById("gunluk").replaceChildren();
    durum = { tarih: sonuc.tarih, ofset: sonuc.ofset };
    const b = document.getElementById("baglanti");
    b.textContent = `canlı · ${sonuc.tarih}`; b.className = "baglanti acik";
    for (const o of sonuc.olaylar) {
      if (ilk) olayIsle(o, false);
      else if (canliMod) olayIsle(o, true);
      else oynatmaKuyrugu.push(o);
    }
    if (ilk) ekipCiz();
  } catch (hata) {
    document.getElementById("baglanti").textContent = "olay günlüğü okunamadı";
  }
}

let tumOlaylar = [];
async function bugunuOynat() {
  canliMod = false;
  document.getElementById("canli").classList.remove("secili");
  document.getElementById("oynat").classList.add("secili");
  let liste = tumOlaylar;
  if (window.pywebview && window.pywebview.api) liste = (await window.pywebview.api.olaylar(null, 0)).olaylar;
  document.getElementById("gunluk").replaceChildren();
  for (const a of Object.values(ajanlar)) { a.durum = a.pasif ? "uyuyor" : "bosta"; a.yol = []; a.x = a.ev.x; a.y = a.ev.y; a.tasinan = null; }
  for (let i = 0; i < liste.length; i++) {
    if (canliMod) return;
    olayIsle(liste[i], true);
    await new Promise(r => setTimeout(r, 1700));
  }
  canliyaDon();
}

function canliyaDon() {
  canliMod = true;
  document.getElementById("canli").classList.add("secili");
  document.getElementById("oynat").classList.remove("secili");
  for (const o of oynatmaKuyrugu.splice(0)) olayIsle(o, true);
}

function demoBaslat() {
  const b = document.getElementById("baglanti");
  b.textContent = "demo modu"; b.className = "baglanti acik";
  const sira = [
    ["sef", "dinleyici_basladi"], ["sef", "oturum_acildi"], ["sef", "yonlendirdi"], ["arastirma-izci", "basladi"],
    ["posta-eleyici", "basladi"], ["arastirma-izci", "bitti"], ["posta-analist", "basladi"], ["posta-eleyici", "bitti"],
    ["kalite-kontrolcu", "basladi"], ["test-muhendisi", "basladi"], ["posta-analist", "bitti"], ["sef", "gorev_ekledi"],
    ["kalite-kontrolcu", "bitti"], ["test-muhendisi", "hata"], ["tasarruf-denetcisi", "basladi"], ["sef", "yanlis_sifre"],
    ["tasarruf-denetcisi", "bitti"], ["sef", "oturum_kapandi"],
  ];
  let i = 0;
  const adim = () => {
    const [ajan, olay] = sira[i % sira.length]; i++;
    const z = new Date(); const s = `${z.toISOString().slice(0, 11)}${z.toTimeString().slice(0, 8)}`;
    const o = { zaman: s, ajan, olay, ayrinti: olay === "gorev_ekledi" ? "yarın" : "" };
    tumOlaylar.push(o); olayIsle(o, true);
  };
  adim(); setInterval(adim, 1800);
}

// ---------------------------------------------------------------- Telegram hattı
const api = () => (window.pywebview && window.pywebview.api) || null;

function telegramGoster(d) {
  const p = document.getElementById("tg-durum");
  const kapat = document.getElementById("tg-kapat");
  const ac = document.getElementById("tg-ac");
  if (!d) { p.textContent = "yalnızca uygulamada"; ac.disabled = true; return; }
  if (d.acik) {
    const saat = Math.floor(d.kalan_dk / 60), dk = d.kalan_dk % 60;
    p.textContent = `açık · ${d.bitis}'e kadar (${saat ? saat + " sa " : ""}${dk} dk)`;
    p.className = "tg-durum acik"; ac.textContent = "Süreyi değiştir";
  } else if (d.baslatiliyor) {
    p.textContent = "açılıyor..."; p.className = "tg-durum bekliyor"; ac.textContent = "Süreyi değiştir";
  } else {
    p.textContent = "kapalı"; p.className = "tg-durum"; ac.textContent = "Aktif et";
  }
  kapat.hidden = !(d.acik || d.baslatiliyor);
}

async function telegramYokla() {
  const a = api();
  if (!a) { telegramGoster(null); return; }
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

// ---------------------------------------------------------------- başlat
document.getElementById("oynat").addEventListener("click", bugunuOynat);
document.getElementById("canli").addEventListener("click", canliyaDon);

yukle().then(() => {
  requestAnimationFrame(t => { son = t; dongu(t); });
  if (DEMO) { demoBaslat(); telegramGoster(null); return; }
  const basla = () => { yokla(true); setInterval(yokla, 1500); telegramYokla(); setInterval(telegramYokla, 5000); };
  if (window.pywebview && window.pywebview.api) basla();
  else window.addEventListener("pywebviewready", basla);
});
