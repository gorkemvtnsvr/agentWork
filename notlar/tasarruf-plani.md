# Tasarruf Planı

Yaşayan plan. Önceliğe göre sıralı (kazanç yüksek, risk düşük üstte). `onaylandı` olmayan hiçbir öneri uygulanmaz. Son güncelleme: 2026-10-14 oturum sonu (veri: 2026-10-14, 639 mesaj, çıktı 544k, önbellek okuma 117,3M, yazma 2,86M, isabet %97,6; Opus okumanın %98,9'u (116M); şef oturumu 9e0c1e7b tek başına 103M okuma, 372 mesaj; Sonnet 1,18M, Haiku 0,09M).

### Ö-4: Şef oturumunu böl, mekanik işi Sonnet'e devret (EN YÜKSEK KAZANÇ)
- Durum: öneri, karar bekliyor (şefin görüşü: kısmen; güvenlik kodu şefte kalmalı)
- Sorun: Günlük okuma 10-12: 58,2M, 10-13: 30,6M, 10-14: 103M (3,4 kat). Şef oturumu 372 mesaj, mesaj başı ~277k okuma (10-13'te ~220k): bağlam şişiyor. 173 Edit + 122 PowerShell + 67 Read + 48 Bash şefin kendisinde. Tek mesajda 398k token (günün en büyük kalemi) görüldü. Oturum Şef paneli, ses, toplantı, haber paralelleştirme, Kaggle, Apify, sosyal gibi ilgisiz 6 işi tek bağlamda taşıdı.
- Öneri: Her büyük özellik bitince yeni oturum (bağlam %55-60 kuralı sıkı). Kalıp/mekanik düzenleme (arayüz, çoklu Edit) Sonnet alt-ajana; şef planlama ve güvenlikte Opus. Çok küçük Edit'leri toplu düzenlemeye çevir.
- Tahmini kazanç: ~%30-40 Opus okuması (~30-40M token/gün bu tür günlerde)
- Risk: Orta; devir bağlamı kaybı. Görkem'in model tercihi sorulmalı.

### Ö-15: Tek mesajda dev çıktı/girdi patlamalarını sınırla
- Durum: öneri
- Sorun: En pahalı 10 kalemin 2'si: şef oturumu tek mesaj 398.652 token; alt-ajan a6eba615 tek mesaj 197.219 (aynı ajan 91k çıktı, 59 Edit, 389k önbellek yazma, 5,3M okuma; tek ajanın 4 kalemi top 10'da). Büyük dosya yazımı/okuması (Write/Read tam dosya) şüphesi.
- Öneri: Büyük dosyaları parça parça yaz (iskelet + bölüm Edit'leri) ya da kodla üret; Read için offset/limit; dev çıktılı ajanlara görev başına dosya sınırı koy. Nedenini bir sonraki veride mesaj düzeyinde ölçmek için `token_kullanim.py` en pahalı mesajın araç adını da yazsın.
- Tahmini kazanç: ~%10-15 günlük çıktı (~50-80k token)
- Risk: Düşük.

### Ö-16: Apify çağrılarına bütçe tavanı ve seyreklik
- Durum: öneri
- Sorun: Yeni kalem (token değil, dolar). X Kaito 1000 tweet ~0,18 $; takip listesi 1000 hesap ~0,1 $ (haftalık); LinkedIn gönderi başı 0,002 $; çağrı başına tavan 0,06 $. Her sabah koşarsa X ~5,4 $/ay + LinkedIn değişken; sosyal-izci Sonnet/low ek token harcar. Sosyal öncelik listesinde en sonda (madde 5).
- Öneri: `sosyal_cek.py` günlük/aylık dolar sayacı tutsun (ör. ay 6 $), aşımda dursun ve Telegram'a tek satır uyarı; tweet limiti kullanım verisine göre 1000'den düşürülsün; yeni gönderi yoksa (kimlik/zaman damgası karşılaştırma) sosyal-izci çağrılmasın; sosyal-izci girdisi kırpılsın (gönderi başı en fazla ~500 karakter). `/incele` çağrıları günde en fazla N.
- Tahmini kazanç: Aylık Apify gideri sınırlanır (~%30-50 düşürülebilir); sosyal-izci token ~%30
- Risk: Düşük; eşik sıkı olursa nadir gönderi gecikebilir.

### Ö-1: Test mühendisine tur ve kapsam sınırı
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: Sonnet alt-ajan 54 mesaj, ~7,52M token (günün %26'sı); test-mühendisi 4 tur, ~135k→207k artan; 28 Bash çağrısı. Görkem gereksiz test istemiyor.
- Öneri: Yalnızca değişen kod için test; en fazla 2 tur (ikinci tur yalnızca başarısız testler). Tüm paket yerine ilgili testleri çalıştır. Görev başına test listesi şef tarafından önceden verilsin. Efor yüksek yerine orta.
- Tahmini kazanç: test maliyetinde ~%40-50 (~3M token/gün kurulum günlerinde)
- Risk: Düşük; regresyon yalnızca dokunulmayan alanlarda gözden kaçabilir, kritik betikler için bir tam çalıştırma sonda yapılabilir.

### Ö-2: Test ve kalite çıktılarını koda taşı (özet/kırpma)
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: Kalite alt-ajanında tek mesaj 96.416 token (10-12); ajanlar ham test çıktısı ve tam dosya okuyor olabilir.
- Öneri: Betik testi çalıştırıp yalnızca başarısız/özet satırlarını (ör. son 40 satır) üretsin; kalite-kontrolcü tam dosya yerine değişen bölümü ve satır aralığını okusun. Okuma kırpma sınırı (ör. 300 satır).
- Tahmini kazanç: ~%15-25 alt-ajan girdisi (~0,5M token/gün)
- Risk: Düşük-orta; kırpma hata kaçırabilir, değişen bölüm çevresiyle verilmeli.

### Ö-3: Kalite kontrolü tek tura indir, ikinci tur koşullu olsun
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: Kalite-kontrolcü (Opus) 3 tur, ~95k, 115k, 125k; 10-13: 4 tur (~18-52k); yöntem işliyor.
- Öneri: Varsayılan 1 tur. İkinci tur yalnızca ilk turda "kritik" bulgu varsa ve yalnızca düzeltilen kısımlar için. SendMessage ile bağlam yeniden kurulmasın.
- Tahmini kazanç: ~%30-40 kalite maliyeti (~0,5-0,7M token/gün)
- Risk: Orta-düşük; kritik değişikliklerde (güvenlik, veri silme) 2. tur korunur.

### Ö-17: Alt-ajan sayısı ve ajan başına bağlam kurulumunu azalt
- Durum: öneri
- Sorun: 10-14'te ~38 alt-ajan çalıştı; alt-ajanlar toplam ~1,2M önbellek yazma (kurulum) ve ~13M okuma üretti. Şef oturumundan 16 Agent + 6 SendMessage çağrısı. Birçoğu 3-6 mesajlık küçük işler (ajan başına 20-80k önbellek yazma). Ayrıca 20'ye yakın ayrı tek mesajlık `oturum:` kaydı (Haiku/Sonnet çağrıları), her biri 8-26k yazdı.
- Öneri: Küçük işi (3 mesajdan az, tek dosya) şef yapsın ya da ilgili işleri tek ajanda birleştir. Telegram/niyet çağrılarının ortak sabit istemi aynı kalsın (Ö-8, Ö-13).
- Tahmini kazanç: ~%10-20 alt-ajan kurulum maliyeti (~0,2M yazma/gün)
- Risk: Düşük; şef bağlamı biraz şişebilir (Ö-4 ile dengele).

### Ö-12: Gün içi Telegram sohbet maliyetini sınırla
- Durum: öneri (Görkem'le konuşulacak)
- Sorun: Sohbet Sonnet medium, `--resume` ile, mesaj başına ~0,05 $ (bildirilen). `--resume` her mesajda tüm geçmişi önbellekten okutur; günlük üst sınır yok. 10-14 Sonnet çıktısı 35k, okuma 1,18M (düşük hacim); risk kullanım artarsa büyür (ör. 40 mesaj/gün ~2 $/gün).
- Öneri (hepsi seçmeli):
  1. Kapı oturumu kapanınca (30 dk hareketsizlik) `--resume` kimliği sıfırlansın.
  2. Oturum başına en fazla N mesaj (ör. 15), `--max-turns` düşük (ör. 3).
  3. Günlük sohbet bütçesi (ör. 30 mesaj ya da ~1,5 $); aşılınca Telegram'da tek satır uyarı, devam için onay.
  4. Cevap uzunluğu istemle sınırlansın.
  5. Basit sorular (saat, görev, antrenman, takvim) kodla yanıtlansın.
  6. Sade soru-cevapta Haiku; araştırmalı sohbet Sonnet.
- Tahmini kazanç: 1+2 ile uzun sohbetlerde mesaj başı ~%30-50; 3 ile üst sınır; 5 ile ~%20-30 mesaj sayısı
- Risk: Düşük-orta; bağlam sıfırlanınca süreklilik kaybolur (bilgi profil dosyasından gelir).

### Ö-13: Haiku niyet sınıflandırmasının önüne kod kuralları koy
- Durum: öneri
- Sorun: Komutsuz her mesajda Haiku çağrısı. 10-14 Haiku: 66k önbellek yazma, 86k okuma, 5,6k çıktı; sistem istemi her çağrıda yeniden yazılıyor gibi (10-13: 7,8k sabit).
- Öneri: Önce anahtar kelime/regex kuralı (görev cevabı, "ekle N", selamlaşma); yalnızca belirsizde Haiku. Haiku isteminin sabit kısmı kısa (<2k) ve ardışık çağrılarla önbellek sıcak kalsın. Aynı mesaj sonucunu önbelleğe al.
- Tahmini kazanç: Haiku çağrılarında ~%50-70, mesaj başı ~3 sn gecikme
- Risk: Düşük; belirsizde Haiku güvenli varsayılan; güvenlik kapısı değişmez.

### Ö-14: Higgsfield kredi harcamasına üst sınır
- Durum: öneri
- Sorun: 10 görsel için 1,5 kredi (7 generate_image + 2 batch, 6 jobs_wait, 3 balance, 3 models_explore). Deneme çağrıları tekrar ediyor.
- Öneri: Üretim yalnızca Görkem'in isteğiyle; oturum başına kredi tavanı (ör. 3 kredi) ve üretim öncesi tutar bildirimi. Model seçimi bir kez bakılıp `notlar`a yazılsın. Toplu üretimde batch.
- Tahmini kazanç: Belirsiz; kredi aşımını sınırlar
- Risk: Düşük.

### Ö-9: Test turlarını oturum sonunda topla, tek tur ve kapsamı sınırlı olsun
- Durum: uygulandı (Görkem kuralı); alt sınırlar öneri
- Sorun: 10-12: büyük test turu ~118k token (7 üretim hatası buldu, değerli); yeniden test ~2k.
- Öneri: Toplu turda tek ajan; ilgili testler önce, tüm paket sonda. İkinci tur yalnızca başarısız testler.
- Tahmini kazanç: ~%20-30 test maliyeti
- Risk: Düşük-orta; hatalar geç bulunur. Güvenlik kodunda test erken yapılabilir.

### Ö-10: Kalite denetimini oturumda tek ajanda birleştir, diff ile sınırla
- Durum: öneri
- Sorun: 10-12: 3 ayrı denetim (~90k); 10-13: 4 tur, her biri bağlamı yeniden kurdu (~50k yazma/ajan).
- Öneri: Oturum sonunda tek kalite denetimi; sonrakiler yalnızca düzeltilen diff için. Girdi: git diff + test özeti. Yakın değişiklikler tek turda.
- Tahmini kazanç: ~40-60k token/oturum
- Risk: Düşük; güvenlik değişikliğinde ayrı denetim korunur.

### Ö-11: Araştırma-izci limit artışını (WebFetch 8, WebSearch 4) ölç
- Durum: öneri (ölçüm)
- Sorun: 10-14 alt-ajanlarında 8-11 WebFetch görüldü (a4d59e5: 11, acac251: 10, a093809: 8); limit (8) aşılmış görünüyor, ajan başına 5-9k çıktı. Bir haftalık ölçüm gerekli; limitin gerçekten uygulandığı doğrulanmalı.
- Öneri: 1 hafta ölç; sayfa metni kırp (ör. 6000 karakter); yeterli içerikte erken dur. Yeni içerik yoksa ajan çağrılmaz.
- Tahmini kazanç: ~%10-20 izci girdisi
- Risk: Düşük.

### Ö-5: Günlük sabah Sonnet oturumlarını betiğe taşı ve birleştir
- Durum: öneri, 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Rutin her sabah 1-2 headless Sonnet oturumu çalıştırıyor. Tarih/dosya toplama, sıralama, biçimlendirme modelsiz yapılabilir.
- Öneri: Veri toplama Python'da; model yalnızca süzülmüş kısa girdiyi alsın. İki oturum birleşsin.
- Tahmini kazanç: ~%30-50 rutin tokenı
- Risk: Düşük.

### Ö-6: Posta-analist (Opus) için ön eleme ve model düşürme
- Durum: öneri, 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Persona/önemli mail varsa Opus çalışıyor; "önemli" net değilse gereksiz tetiklenebilir.
- Öneri: Gönderici/anahtar kelime eşleşmesi Python'da; eşleşme yoksa çağırma. Rutin sınıflandırma Sonnet, yalnızca üst düzey önemlide Opus. Gövdeyi kırp (ilk 2000 karakter, alıntı zincirleri at).
- Tahmini kazanç: ~%40-60 posta maliyeti
- Risk: Orta; yanlış eleme önemli maili kaçırabilir. Günlük "elenenler" listesi tutulmalı.

### Ö-7: Araştırma ve sosyal izcilerde efor düşür, girdiyi kırp, tekrarı engelle
- Durum: kısmen uygulandı (haber yoksa web oturumu açılmıyor; sosyal-izci 10-14'te Apify ile aktif, bkz. Ö-16); kalan kısım ölçümden sonra
- Sorun: Web sonuçları büyük girdi taşır, aynı kaynaklar tekrar işlenebilir.
- Öneri: İşlenmiş URL/ID listesi tutulup tekrar atlansın; sayfa metni sınırlansın; Sonnet düşük efor.
- Tahmini kazanç: ~%25-40 izci maliyeti
- Risk: Düşük.

### Ö-8: Önbelleği koru: sabit istem başlığı ve oturum sürekliliği
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: İsabet %97,6 (10-13: %98,1; hafif düştü); önbellek yazma 2,86M (10-13: 615k), çoğu şef oturumu 1,07M ve alt-ajanlar ~1,2M.
- Öneri: Ajan istemlerinde sabit kısım başa, değişken sona; rutin oturumları art arda (5 dk sıcak). Tek mesajlık çağrıların ortak sabit istemi aynı olsun (Ö-13, Ö-17).
- Tahmini kazanç: ~%5-10
- Risk: Düşük.

### Ö-18: Bağlam yöneticisi ve tur bütçeleri (2026-10-22)
- Durum: uygulandı (Görkem onayı 2026-10-22)
- Sorun: 10-22'de alt ajan okumasının %78'i (20,4M / 26M) arayuz-tasarimcisi'nde: 110 tur, tur başına ~186k bağlam. Haftada 284,6M okuma, %95'i Opus.
- Uygulanan: arayuz-tasarimcisi Sonnet/medium; compact %55; CLAUDE.md/SEF.md ~%22-25 kısa; `ayarlar/devir_karti.md` (geçmiş yerine özet + dosya:satır); ajan başına `maxTurns` (8-50; posta-analist 25, gözetimsiz çalışır); `BASH_MAX_OUTPUT_LENGTH=15000`; `token_kullanim.py` artık `rol_bazli` özet yazıyor.
- Ölçüm (1 hafta, 2026-10-29): `veri/kullanim/*.json > rol_bazli` ile ajan başına tur ve okuma; günlük cache_read; tavana çarpan ajan sayısı (yarım iş = kalite kaybı sinyali); QC RED oranı. Hedef: okuma %30 düşüş, RED oranı ve tavan çarpması artmamalı. Tavana sık çarpan ajanın tavanı yükseltilir.
