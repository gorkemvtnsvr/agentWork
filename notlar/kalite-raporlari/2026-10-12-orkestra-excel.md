# Kalite raporu — 2026-10-12 — Orkestra + posta_hazirla + excel_takvim

Kapsam: `git diff` (11 izlenen dosya) + yeni `betikler/posta_hazirla.py`, `betikler/excel_takvim.py`. Tek tur.

KARAR: RED

## Kritik (commit'i engeller)
1. **Bölmeler arası sızıntı / enjeksiyon yolu — betikler/sabah_rutini.ps1:38-41 (Orkestra fonksiyonu).**
   Ajan adı regex'i `(posta-eleyici|posta-analist|arastirma-izci|sosyal-izci|kalite-kontrolcu)` iki orkestra için de ORTAK.
   Posta orkestratörünün çıktısında `sosyal-izci: ...`, `arastirma-izci: ...` veya `kalite-kontrolcu: ...` satırı olursa
   bu satır web ajanlarının not dosyasına yazılır. Yol: zararlı mail → posta-analist (tam gövde okur) dönüşüne
   ek satır sokar → orkestratör aynen aktarır (istemler/posta.md:8-10 "ajanın dönüş satırı") → kod
   `notlar/ajanlar/sosyal-izci.md`'ye ekler → Pazar web oturumunda kalite-kontrolcu `notlar/ajanlar/*.md`
   (posta-* hariç) okur (istemler/haftalik.md:9) ve bu oturumda WebFetch var. WebYasak yalnızca
   `notlar/ajanlar/posta-*.md`'yi engellediği için (sabah_rutini.ps1:24) mail türevi metin web bölmesine geçer.
   Bölme ilkesi ihlali + dışarı veri sızdırma kanalı.
   Düzeltme: Orkestra'ya bölmeye özel izinli ajan listesi ver (posta → yalnız `posta-eleyici|posta-analist`;
   web → `arastirma-izci|sosyal-izci|kalite-kontrolcu`). Ek olarak posta satırlarını kodda katı biçimle doğrula
   (ör. `^Eleme bitti: \d+ önemli, \d+ etkinlik, \d+ önemsiz` / `^\d+ persona, \d+ önemli, \d+ etkinlik, \d+ şüpheli`);
   biçime uymayan satırı not dosyasına yazma, yalnız "biçim dışı dönüş" kaydet.

## Önemli (yakında düzelt)
2. **Mail türevi serbest metin GitHub'a gidiyor — sabah_rutini.ps1:40 + git adımı (`git add notlar`).**
   Posta notlarına 300 karaktere kadar serbest metin yazılıyor ve commitleniyor. Kritik #1'deki biçim
   doğrulaması bunu da kapatır (yalnız sayılar yazılsın).
3. **Opus gereksiz çağrılıyor (token) — istemler/posta.md:7, posta_hazirla.py:50-55.**
   Analiz sayısı eleme ÖNCESİ hesaplanıyor; belirsizler "bekliyor" ile sayıldığı için yalnız belirsiz mail olan
   günlerde eleme tümünü `onemsiz` etiketlese bile posta-analist (Opus) çağrılır. Eski davranış
   ("eleme sonucunda onemli/etkinlik çıktıysa çağır") kayboldu. Öneri: eleme ayrı oturum/adım olsun ya da
   orkestratör eleme sonucundaki önemli+etkinlik sayısına göre karar versin.
4. **Takvim tekrar kontrolü çakışmaya bakıyor, aynı başlangıca değil — takvim_ekle.py:87-96.**
   `events.list(timeMin=bas, timeMax=bas+1dk)` o dakikayla ÖRTÜŞEN tüm etkinlikleri döndürür. Asistanın eklediği
   tüm gün etkinlikleri (ör. excel_takvim.py:81-84 "… başlıyor" işaretleri) veya uzun etkinlikler aynı gündeki
   farklı saatli yeni etkinliği yanlışlıkla atlatır. `o["start"].get("dateTime")` ile başlangıç eşitliğini karşılaştır.
   Ayrıca naive saatte sabit `+03:00` ekleniyor; `saat_dilimi` farklıysa yanlış pencere (takvim_ekle.py:89).
5. **Posta bölmesinde Agent ile web'e çıkış yalnızca deny kuralına dayanıyor — sabah_rutini.ps1:21-23.**
   PostaIzin'de `Agent,Task` var; orkestratör tanımda WebFetch olan `arastirma-izci`/`sosyal-izci`'yi veya
   general-purpose'u çağırabilir. `--disallowedTools WebSearch,WebFetch` alt ajanlara da uygulanmalı;
   bunu doğrulayan bir test yok. Öneri: testler/test_sabah_rutini.py'ye posta istemi/izinlerinde web ajanı
   adının geçmediğini ve PostaYasak'ta Web* bulunduğunu doğrulayan kontrol; mümkünse headless.json'da
   da Web* deny.
6. **posta_hazirla çağrıları kayıtsız ve kırılgan — sabah_rutini.ps1:57-58.**
   `[int](python ...)` Adim dışında; hata/uyarı stdout'a düşerse dönüşüm hata verir, değişken boş kalır ve posta
   orkestrası sessizce atlanır, kayıtta iz kalmaz. Hata durumunu kayda yaz.

## Öneri
- excel_takvim.py:46 başlık bulunamazsa `StopIteration`; :48 `.upper()` "Tarih"i "TARIH" yapar (Türkçe İ), "TARİH" ile
  eşleşmez; :58/:62 OTURUM/SAAT sütunu yoksa KeyError. Anlaşılır hata mesajı ver.
- excel_takvim.py:66-67 ters aralıkta (bitiş < başlangıç) `gunler` boş → :82 IndexError.
- excel_takvim.py:28 zoom deseni `\S+` sondaki noktalama/parantezi linke katar.

## Uygun bulunanlar (tek satır)
Web bölmesi `veri/posta/**` (eleme-girdi/analiz-girdi dahil), `veri/etkinlik/**`, `veri/ajan/posta/**` okuyamıyor;
posta bölmesinde WebSearch/WebFetch yasak; şüpheli mailler analiz girdisine girmiyor; eleme çıktısı kodda doğrulanıyor;
silme/gönderme/takvim değişikliği yok (yalnız insert + list); izin modu atlatılmıyor; .xlsx gitignore'da; Türkçe kuralı uygun.
