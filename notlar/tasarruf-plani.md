# Tasarruf Planı

Yaşayan plan. Önceliğe göre sıralı (kazanç yüksek, risk düşük üstte). `onaylandı` olmayan hiçbir öneri uygulanmaz. Son güncelleme: 2026-10-13 oturum sonu (veri: 2026-10-13, 185 mesaj, çıktı 189k, önbellek okuma 31,3M, isabet %98,1; Opus okumanın %99'u: şef oturumu 6422984f tek başına 30,6M; Sonnet 0,29M, Haiku 8k).

### Ö-1: Test mühendisine tur ve kapsam sınırı
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: Sonnet alt-ajan 54 mesaj, ~7,52M token (günün %26'sı); test-mühendisi 4 tur, ~135k→207k artan; 28 Bash çağrısı. Görkem gereksiz test istemiyor.
- Öneri: Yalnızca değişen kod için test; en fazla 2 tur (ikinci tur yalnızca başarısız testler). Tüm paket yerine ilgili testleri çalıştır. Görev başına test listesi şef tarafından önceden verilsin. Efor yüksek yerine orta.
- Tahmini kazanç: test maliyetinde ~%40-50 (~3M token/gün kurulum günlerinde)
- Risk: Düşük; regresyon yalnızca dokunulmayan alanlarda gözden kaçabilir, kritik betikler için bir tam çalıştırma sonda yapılabilir.

### Ö-2: Test ve kalite çıktılarını koda taşı (özet/kırpma)
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: Kalite alt-ajanında tek mesaj 96.416 token (günün en büyük kalemi); 19 Read. Ajanlar ham test çıktısı ve tam dosya okuyor olabilir.
- Öneri: Betik testi çalıştırıp yalnızca başarısız/özet satırlarını (ör. son 40 satır) üretsin; kalite-kontrolcü tam dosya yerine `git diff` benzeri değişen bölümü ve satır aralığı okusun. Okuma kırpma sınırı (ör. 300 satır) tanımla.
- Tahmini kazanç: ~%15-25 alt-ajan girdisi (~0,5M token/gün)
- Risk: Düşük-orta; bağlamsız kırpma hata kaçırabilir, bu yüzden değişen bölüm çevresiyle verilmeli.

### Ö-3: Kalite kontrolü tek tura indir, ikinci tur koşullu olsun
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: Kalite-kontrolcü (Opus) 3 tur, ~95k, 115k, 125k; her tur bağlam büyüyor ve aynı dosyalar yeniden okunuyor. 10-13: 4 tur (~18-52k), turlar önceki güne göre küçük; yöntem işliyor.
- Öneri: Varsayılan 1 tur. İkinci tur yalnızca ilk turda "kritik" bulgu varsa ve yalnızca düzeltilen kısımlar için. Aynı oturumda devam (SendMessage) ile bağlam yeniden kurulmasın.
- Tahmini kazanç: ~%30-40 kalite maliyeti (~0,5-0,7M token/gün)
- Risk: Orta-düşük; düzeltme sonrası doğrulama atlanabilir. Kritik değişikliklerde (güvenlik, veri silme) 2. tur korunur.

### Ö-12: Gün içi Telegram sohbet maliyetini sınırla
- Durum: öneri (Görkem'le konuşulacak)
- Sorun: Yeni kalem. Sohbet Sonnet medium, `--resume` ile, mesaj başına ~0,05 $ (bildirilen). `--resume` her mesajda tüm geçmişi önbellekten yeniden okutur; geçmiş büyüdükçe mesaj başı maliyet artar. Günlük üst sınır yok; 30 dk oturum yalnızca kapıyı kapatıyor, bağlamı değil. 10-13 verisinde ayrı Sonnet toplamı küçük (12k çıktı, 0,29M okuma), yani şimdilik düşük hacim; risk kullanım artarsa büyür (ör. 40 mesaj/gün ~2 $/gün).
- Öneri (sırayla, hepsi seçmeli):
  1. Kapı oturumu kapanınca (30 dk hareketsizlik) `--resume` kimliği sıfırlansın; yeni oturum temiz başlasın (bağlam tavanı).
  2. Oturum başına en fazla N mesaj (ör. 15) ve `--max-turns` düşük (ör. 3); sınıra gelince Görkem'e kısa bilgi ver, yeni oturum aç.
  3. Günlük sohbet bütçesi (ör. 30 mesaj ya da ~1,5 $) betikte sayılsın; aşılınca Telegram'dan tek satır uyarı, devam için Görkem onayı.
  4. Cevap uzunluğu istemle sınırlansın (zaten en fazla 10 madde kuralı; çıktıyı ~300 token ile kısıtla).
  5. Basit sorular (saat, bugünkü görev, antrenman, takvim) `/komut` ya da kodla yanıtlansın; model çağrılmasın.
  6. Sohbet modelini Haiku'ya düşürme yalnızca sade soru-cevap için; araştırmalı sohbet Sonnet kalsın.
- Tahmini kazanç: 1+2 ile uzun sohbetlerde mesaj başı maliyette ~%30-50; 3 ile üst sınır garantisi; 5 ile ~%20-30 mesaj sayısı
- Risk: Düşük-orta; bağlam sıfırlanınca sohbet sürekliliği kaybolur (gerekli bilgi profil dosyasından gelir). Bütçe sınırı gerçek bir ihtiyacı geciktirebilir; bu yüzden uyarı + onay biçiminde olmalı.

### Ö-13: Haiku niyet sınıflandırmasının önüne kod kuralları koy
- Durum: öneri
- Sorun: Komutsuz her mesajda Haiku çağrısı (~3,5 sn). 10-13 Haiku: 14 istek, 45,8k önbellek yazma, 7,8k okuma; çağrılar önbelleğe pek yazılmış: sistem istemi her çağrıda yeniden yazılıyor gibi (7,8k sabit). Tek çağrı küçük, ama her mesaja eklenen sabit maliyet ve gecikme.
- Öneri: Önce anahtar kelime/regex kuralı (görev listesi cevabı, "ekle N", selamlaşma, bilinen anahtarlar); yalnızca belirsizde Haiku. Haiku isteminin sabit kısmı başa, kısa tutulsun (7,8k çok; hedef <2k) ve ardışık çağrılarla önbellek sıcak kalsın. Aynı mesaj için sonucu önbelleğe al.
- Tahmini kazanç: Haiku çağrılarında ~%50-70, mesaj başı ~3 sn gecikme
- Risk: Düşük; kural yanlış eşleşirse Haiku'ya düşme güvenli varsayılan olsun. Güvenlik kapısı (şifre, izin listesi) değişmez.

### Ö-14: Higgsfield kredi harcamasına üst sınır
- Durum: öneri
- Sorun: Yeni kalem. 10 görsel için 1,5 kredi harcandı (7 generate_image + 2 batch çağrısı, 6 jobs_wait, 3 balance, 3 models_explore). Token olarak küçük; asıl kalem kredi. Deneme çağrıları (balance/models_explore) tekrar ediyor.
- Öneri: Görsel üretimi her zaman Görkem'in isteğiyle; oturum başına kredi tavanı (ör. 3 kredi) ve üretim öncesi tahmini tutar söylenmesi. Model seçimi bir kez bakılıp `notlar`a yazılsın (models_explore tekrarı yok). Toplu üretimde batch tercih edilsin.
- Tahmini kazanç: Belirsiz; kredi aşımı riskini sınırlar, ~5-10 tool çağrısı/oturum
- Risk: Düşük.

### Ö-4: Şef kod yazımını gerektiğinde Sonnet'e devret, uzun oturumu böl
- Durum: öneri, karar bekliyor (şefin görüşü: kısmen; güvenlik kodu şefte kalmalı)
- Sorun: 10-13: şef oturumu (Opus, 6422984f) 140 mesaj, 30,6M önbellek okuma (günün %98'i), 175k çıktı; 70 Edit + 57 Bash + 21 Write + 22 Read + 13 PowerShell. 10-12: 218 mesaj, 58,2M (%69). Oturum uzadıkça her mesaj tüm bağlamı yeniden okuyor (mesaj başı ortalama ~220k okuma); maliyet bağlam uzunluğuyla büyüyor. Bugünkü iş (dinleyici, kapı, Ajan Ofisi uygulaması) tek uzun oturumda yapıldı.
- Öneri: Şef planlama/karar/entegrasyonda Opus kalsın; kalıp ve mekanik dosya yazımı (Ajan Ofisi arayüz dosyaları gibi) Sonnet alt-ajana verilsin. Bağlam %60 kuralı sıkı uygulansın, büyük özellik bitince yeni oturum aç. Birden çok küçük Edit yerine toplu düzenleme.
- Tahmini kazanç: ~%20-30 Opus kullanımı (~6-9M okuma/gün, Opus daha pahalı olduğu için maliyette daha yüksek pay)
- Risk: Orta; devir bağlamı kaybı ve kalite farkı olabilir. Görkem'in modele ilişkin tercihi sorulmalı.

### Ö-9: Test turlarını oturum sonunda topla, tek tur ve kapsamı sınırlı olsun
- Durum: uygulandı (Görkem kuralı: testler oturum sonunda topluca); alt sınırlar öneri
- Sorun: 10-12: büyük test turu ~118k token (7 üretim hatası buldu, yani değerli), yeniden test ~2k, küçük tur çalışıyor. Yeniden testin ucuzluğu (başarısız testlerle sınırlı) doğru yöntem.
- Öneri: Toplu turda tek ajan; ilgili testler önce, tüm paket yalnızca sonda. İkinci tur yalnızca başarısız testler. Çıktı betikte kırpılsın (Ö-2).
- Tahmini kazanç: ~%20-30 test maliyeti (ajan bağlamı tekrar kurulmaz)
- Risk: Düşük-orta; hatalar geç bulunur, üst üste binen değişiklikte kaynağı ayırmak zorlaşır. Güvenlik kodunda test erken yapılabilir.

### Ö-10: Kalite denetimini oturumda tek ajanda birleştir, diff ile sınırla
- Durum: öneri
- Sorun: 10-12: 3 ayrı kalite denetimi (~49k, ~22k, ~19k = ~90k); ilki Opus bağlamını sıfırdan kurdu. 10-13: 4 tur (en büyük tek mesajlar 15-28k); toplam daha düşük ama 4 ayrı bağlam kuruluyor (ortalama ~50k önbellek yazma/ajan).
- Öneri: Oturum sonunda toplu testle birlikte tek kalite denetimi; sonraki denetimler yalnızca düzeltilen diff için (Ö-3 ile uyumlu). Girdi: git diff + test özeti, tam dosya yok. Birbirine yakın değişiklikler tek turda toplansın.
- Tahmini kazanç: ~40-60k token/oturum
- Risk: Düşük; güvenlik değişikliğinde ayrı denetim korunur.

### Ö-11: Araştırma-izci limit artışını (WebFetch 8, WebSearch 4) ölç
- Durum: öneri (ölçüm)
- Sorun: Limit 5→8 fetch, 3→4 search. 10-13: web alt-ajanı a80ca7 8 WebFetch, 4 mesaj, 7,8k çıktı, tek mesaj 27,9k (günün en pahalı tek kalemi). Artış etkisi görünüyor: bir haftalık ölçüm hâlâ gerekli.
- Öneri: 1 hafta ölçülsün; sayfa başına metin kırpma (ör. 6000 karakter) ve yeterli içerik toplanınca erken durma. Yeni içerik yoksa ajan çağrılmaz kuralı korunsun.
- Tahmini kazanç: artış maliyetini dengeler (~%10-20 izci girdisi)
- Risk: Düşük.

### Ö-5: Günlük sabah Sonnet oturumlarını betiğe taşı ve birleştir
- Durum: öneri, 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Rutin her sabah 1-2 headless Sonnet oturumu çalıştırıyor (tahmini). Tarih/dosya toplama, sıralama, biçimlendirme gibi işler modelsiz yapılabilir. Henüz günlük rutin verisi yok.
- Öneri: Veri toplama Python'da yapılsın; model yalnızca önceden süzülmüş kısa özet girdisini alsın. İki oturum tek oturumda birleşsin. Rutin ilk haftada ölçülsün.
- Tahmini kazanç: ~%30-50 rutin tokenı (ölçüm sonrası netleşir)
- Risk: Düşük; betik hataları kayıt/uyarıyla yakalanmalı.

### Ö-6: Posta-analist (Opus) için ön eleme ve model düşürme
- Durum: öneri, 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Posta-analist Opus, persona/önemli mail varsa çalışıyor; "önemli" kararı net değilse gereksiz tetiklenebilir. Henüz ölçüm yok.
- Öneri: Gönderici/anahtar kelime/persona eşleşmesi kuralını Python'da uygula; eşleşme yoksa ajan çağrılmasın. Rutin sınıflandırma için Sonnet, yalnızca belirsiz/üst düzey önemli maillerde Opus. Mail gövdesini kırp (ilk 2000 karakter, alıntı zincirlerini at).
- Tahmini kazanç: ~%40-60 posta maliyeti
- Risk: Orta; yanlış ön eleme önemli bir maili kaçırabilir. Günlük "elenenler" listesi tutulmalı.

### Ö-7: Araştırma ve sosyal izcilerde efor düşür, girdiyi kırp, tekrarı engelle
- Durum: kısmen uygulandı (haber yoksa web oturumu açılmıyor, sosyal-izci pasif); kalan kısım ölçümden sonra konuşulacak
- Sorun: Web sonuçları büyük girdi taşır, aynı kaynaklar tekrar işlenebilir.
- Öneri: İşlenmiş URL/ID listesi tutulup tekrar eden içerik atlansın; sayfa metni sınırlansın; Sonnet düşük efor.
- Tahmini kazanç: ~%25-40 izci maliyeti
- Risk: Düşük; yeni içerik eşiği çok sıkı olursa nadir bir gelişme gecikebilir.

### Ö-8: Önbelleği koru: sabit istem başlığı ve oturum sürekliliği
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: İsabet oranı %98,1 (iyi); önbellek yazma 615k. Her yeni ajan/oturum sıfırdan yazıyor; 10-13'te ~12 küçük tek mesajlı oturum (Haiku/Sonnet çağrıları) her biri ~7-8k yazdı.
- Öneri: Ajan istemlerinin sabit kısmını başa, değişkenleri sona koy; rutin oturumlarını art arda tetikle ki 5 dk önbellek sıcak kalsın. Ö-3 ile dengele. Tek mesajlık çağrıların ortak sabit istemi aynı olsun (Ö-13).
- Tahmini kazanç: ~%5-10 (küçük ama risksiz)
- Risk: Düşük.
