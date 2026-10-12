# Tasarruf Planı

Yaşayan plan. Önceliğe göre sıralı (kazanç yüksek, risk düşük üstte). `onaylandı` olmayan hiçbir öneri uygulanmaz. Son güncelleme: 2026-10-13 (veri: 2026-10-12, 489 mesaj, çıktı 452k, önbellek okuma 84,9M, isabet %98,2; Opus okumanın %86'sı, Sonnet %14).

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
- Sorun: Kalite-kontrolcü (Opus) 3 tur, ~95k, 115k, 125k; her tur bağlam büyüyor ve aynı dosyalar yeniden okunuyor.
- Öneri: Varsayılan 1 tur. İkinci tur yalnızca ilk turda "kritik" bulgu varsa ve yalnızca düzeltilen kısımlar için. Aynı oturumda devam (SendMessage) ile bağlam yeniden kurulmasın.
- Tahmini kazanç: ~%30-40 kalite maliyeti (~0,5-0,7M token/gün)
- Risk: Orta-düşük; düzeltme sonrası doğrulama atlanabilir. Kritik değişikliklerde (güvenlik, veri silme) 2. tur korunur.

### Ö-4: Şef kod yazımını gerektiğinde Sonnet'e devret, uzun oturumu böl
- Durum: öneri, karar bekliyor (şefin görüşü: kısmen; güvenlik kodu şefte kalmalı)
- Sorun: 10-12 verisi: şef oturumu (Opus, a266a6a0) 218 mesaj, 58,2M önbellek okuma (günün %69'u), 278k çıktı; 66 Write + 66 Edit + 121 shell çağrısı. Önceki ölçüm: 111 mesaj, 19,5M (%66). Oturum uzadıkça her mesaj tüm bağlamı yeniden okuyor; maliyet bağlam uzunluğuyla büyüyor.
- Öneri: Şef planlama/karar/entegrasyonda Opus kalsın; kalıp ve mekanik dosya yazımı Sonnet alt-ajana verilsin. Bağlam %60 kuralı sıkı uygulansın, iş bitince yeni oturum aç. Gereksiz dosya okumalarını azalt.
- Tahmini kazanç: ~%20-30 Opus kullanımı (~10-15M okuma/gün, Opus daha pahalı olduğu için maliyette daha yüksek pay)
- Risk: Orta; devir bağlamı kaybı ve kalite farkı olabilir. Görkem'in modele ilişkin tercihi sorulmalı.

### Ö-9: Test turlarını oturum sonunda topla, tek tur ve kapsamı sınırlı olsun
- Durum: uygulandı (Görkem kuralı: testler oturum sonunda topluca); alt sınırlar öneri
- Sorun: 10-12: büyük test turu ~118k token (7 üretim hatası buldu, yani değerli), yeniden test ~2k, küçük tur çalışıyor. Yeniden testin ucuzluğu (başarısız testlerle sınırlı) doğru yöntem.
- Öneri: Toplu turda tek ajan; ilgili testler önce, tüm paket yalnızca sonda. İkinci tur yalnızca başarısız testler. Çıktı betikte kırpılsın (Ö-2).
- Tahmini kazanç: ~%20-30 test maliyeti (ajan bağlamı tekrar kurulmaz)
- Risk: Düşük-orta; hatalar geç bulunur, üst üste binen değişiklikte kaynağı ayırmak zorlaşır. Güvenlik kodunda test erken yapılabilir.

### Ö-10: Kalite denetimini oturumda tek ajanda birleştir, diff ile sınırla
- Durum: öneri
- Sorun: 10-12: 3 ayrı kalite denetimi (~49k, ~22k, ~19k = ~90k); ilki Opus bağlamını sıfırdan kurdu (alt-ajan af8b56: önbellek yazma 218k, tek mesaj 96k). Test sonrası tek denetim yeterli olabilir.
- Öneri: Oturum sonunda toplu testle birlikte tek kalite denetimi; sonraki denetimler yalnızca düzeltilen diff için (Ö-3 ile uyumlu). Girdi: git diff + test özeti, tam dosya yok.
- Tahmini kazanç: ~40-60k token/oturum
- Risk: Düşük; güvenlik değişikliğinde ayrı denetim korunur.

### Ö-11: Araştırma-izci limit artışını (WebFetch 8, WebSearch 4) ölç
- Durum: öneri (ölçüm)
- Sorun: Limit 5→8 fetch, 3→4 search. Haber yoksa hafta içi web oturumu açılmaması ve sosyal-izci pasifliği iyi tasarruf. Artışın etkisi henüz ölçülmedi (web ajanı a4aaa1: 5 WebFetch, tek mesaj ~23k).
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
- Sorun: İsabet oranı %98,2 (iyi); önbellek yazma 1,59M. Her yeni ajan sıfırdan yazıyor (af8b56: 218k yazma, 1,6M okuma).
- Öneri: Ajan istemlerinin sabit kısmını başa, değişkenleri sona koy; rutin oturumlarını art arda tetikle ki 5 dk önbellek sıcak kalsın. Ö-3 ile dengele.
- Tahmini kazanç: ~%5-10 (küçük ama risksiz)
- Risk: Düşük.
