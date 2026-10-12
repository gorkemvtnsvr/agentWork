# Tasarruf Planı

Yaşayan plan. Önceliğe göre sıralı (kazanç yüksek, risk düşük üstte). `onaylandı` olmayan hiçbir öneri uygulanmaz. Son güncelleme: 2026-10-12.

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

### Ö-4: Şef kod yazımını gerektiğinde Sonnet'e devret
- Durum: öneri — karar bekliyor (şefin görüşü: kısmen; güvenlik kodu şefte kalmalı)
- Sorun: Şef oturumu Opus, 111 mesaj, ~19,54M token (%66); 46 Write + 39 Edit; Opus çıktısı 186k (günün çıktısının %84'ü).
- Öneri: Şef planlama/karar/entegrasyonda Opus kalsın; kalıp (boilerplate) ve mekanik dosya yazımı Sonnet alt-ajana verilsin. Uzun oturumları bir iş bitince yeni oturumla başlat (bağlam sıfırlama) ve gereksiz dosya okumalarını azalt.
- Tahmini kazanç: ~%20-30 Opus kullanımı (~4-5M token/gün, maliyette daha yüksek pay çünkü Opus daha pahalı)
- Risk: Orta; devir bağlamı kaybı ve kalite farkı olabilir. Görkem'in modele ilişkin tercihi sorulmalı.

### Ö-5: Günlük sabah Sonnet oturumlarını betiğe taşı ve birleştir
- Durum: öneri — 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Rutin her sabah 1-2 headless Sonnet oturumu çalıştırıyor (tahmini). Tarih/dosya toplama, sıralama, biçimlendirme gibi işler modelsiz yapılabilir. Henüz günlük rutin verisi yok, tahmin.
- Öneri: Veri toplama (feed çekme, tekilleştirme, tarih filtreleme) Python'da yapılsın; model yalnızca önceden süzülmüş kısa özet girdisini alsın. İki oturum tek oturumda birleşsin. Rutin ilk haftada ölçülsün.
- Tahmini kazanç: ~%30-50 rutin tokenı (ölçüm sonrası netleşir)
- Risk: Düşük; betik hataları kayıt/uyarıyla yakalanmalı.

### Ö-6: Posta-analist (Opus) için ön eleme ve model düşürme
- Durum: öneri — 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Posta-analist Opus, persona/önemli mail varsa çalışıyor; "önemli" kararı net değilse gereksiz tetiklenebilir. Henüz ölçüm yok, tahmin.
- Öneri: Gönderici/anahtar kelime/persona eşleşmesi kuralını Python'da uygula; eşleşme yoksa ajan çağrılmasın. Rutin sınıflandırma için Sonnet, yalnızca belirsiz/üst düzey önemli maillerde Opus. Mail gövdesini kırp (ör. ilk 2000 karakter, alıntı zincirlerini at).
- Tahmini kazanç: ~%40-60 posta maliyeti
- Risk: Orta; yanlış ön eleme önemli bir maili kaçırabilir. Kaçırılan mailler için günlük "elenenler" listesi tutulmalı.

### Ö-7: Araştırma ve sosyal izcilerde efor düşür, girdiyi kırp, tekrarı engelle
- Durum: öneri — 1 haftalık ölçümden sonra Görkem'le konuşulacak
- Sorun: Araştırma ve sosyal izciler her gün çalışıyor (tahmin); web sonuçları büyük girdi taşır, aynı kaynaklar tekrar işlenebilir. Henüz ölçüm yok.
- Öneri: Daha önce işlenmiş URL/ID listesi tutulup tekrar eden içerik atlansın; sayfa metni sınırlansın; Sonnet düşük efor; yeni içerik yoksa ajan hiç çağrılmasın.
- Tahmini kazanç: ~%25-40 izci maliyeti
- Risk: Düşük; yeni içerik eşiği çok sıkı olursa nadir bir gelişme gecikebilir.

### Ö-8: Önbelleği koru: sabit istem başlığı ve oturum sürekliliği
- Durum: uygulandı (Görkem onayı 2026-10-12)
- Sorun: İsabet oranı %97,5 (iyi) ama önbellek yazma 732k; alt-ajan af8b56a7'de yazma 218k, okuma 1,6M (oran %88, oturumlardan düşük). Her yeni ajan sıfırdan yazıyor.
- Öneri: Ajan istemlerinin sabit kısmını başa, değişkenleri (tarih, görev) sona koy; ajanları kısa aralıklarla ve mümkünse aynı ajanın devamı (SendMessage) olarak çalıştır ama bağlam şişmesine karşı Ö-3 ile dengele. Rutin oturumlarını art arda tetikle ki 5 dk önbellek sıcak kalsın.
- Tahmini kazanç: ~%5-10 (küçük ama risksiz)
- Risk: Düşük.
