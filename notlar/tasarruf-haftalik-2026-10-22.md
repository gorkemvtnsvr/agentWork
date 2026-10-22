# Haftalık tasarruf raporu: 2026-10-15 .. 2026-10-22

Kaynak: `veri/kullanim/*.json`. 17 ve 18 Ekim için kayıt yok. Yalnızca plan; hiçbir öneri uygulanmadı.

## 1. Günlük toplam

| Tarih | Mesaj | input | output | cache_creation | cache_read |
|---|---|---|---|---|---|
| 10-15 | 754 | 1.532 | 576.130 | 3.570.847 | 153.135.939 |
| 10-16 | 174 | 348 | 105.184 | 901.970 | 24.987.006 |
| 10-19 | 122 | 264 | 71.597 | 561.189 | 11.838.193 |
| 10-20 | 431 | 900 | 171.027 | 2.182.706 | 74.153.262 |
| 10-21 | 30 | 60 | 52.414 | 288.492 | 651.330 |
| 10-22 | 160 | 324 | 99.373 | 655.597 | 19.811.207 |
| **Hafta** | 1.671 | 3.428 | 1.075.725 | 8.160.801 | 284.576.937 |

Önbellek isabeti yüksek (22 Ekim: %96,8). Sorun önbellek kaçırma değil, önbellekten okunan bağlamın büyüklüğü.

## 2. Model bazında (haftalık, veride olan günler toplamı)

| Model | output | cache_creation | cache_read |
|---|---|---|---|
| Opus | ~878.000 (%82) | ~6,2 M (%76) | ~270 M (%95) |
| Sonnet | ~192.000 | ~1,75 M | ~14 M |
| Haiku | ~5.000 (15, 16, 20, 22 günleri) | ~0,17 M | ~0,2 M |

Opus çıktının %82'sini ve önbellek okumanın %95'ini üretiyor.

## 3. En pahalı 5 oturum/iş

1. 10-15 `oturum:f5ccebca`: 305 mesaj, 223K output, 103M cache_read. Uzun, tek şişen şef oturumu (büyük arayüz/ofis işi olasılığı); her mesajda ~340K bağlam yeniden okundu.
2. 10-20 `oturum:ca34b83f`: 125 mesaj, 115K output, 765K cache_creation, 40,8M cache_read. Uzun şef oturumu; bağlam şişmesi.
3. 10-15 `alt-ajan:agent-af5937739c54172c5`: 74 mesaj, 117K output, 16,6M cache_read. Tek alt ajan, çok tur (muhtemelen arayüz tasarım/kod işi).
4. 10-15 `alt-ajan:agent-ad45895e1b8a72dd4`: 80 mesaj, 797K cache_creation, 15,2M cache_read. Çok tur, çok dosya okuma.
5. 10-22 `alt-ajan:agent-a8c26ca8dcb07553c`: 96 mesaj, 72K output, 16,8M cache_read. Tek alt ajan, ~175K bağlamla 96 tur (Opus ağırlıklı).

Not: alt ajan kimlikleri rol adı içermiyor; hangi ajan olduğu verilerden kesin çıkmıyor (bkz. Ö-6).

## 4. Kök nedenler

- Opus ağırlığı: çıktı ve okumanın büyük kısmı Opus'ta (şef + Opus ajanları).
- Uzun oturumlar: tek oturumda 125-305 mesaj; her mesaj tüm bağlamı yeniden okuyor (cache_read tek günde 153M).
- Tek alt ajanın 70-100 tur çalışması (arayüz/sprite/ofis işleri); her turda büyük bağlam.
- Yoğun günler (15 ve 20 Ekim) iş yoğunluğu: 15 Ekim hafta output'unun %54'ü.
- Cache_creation'ın yüksekliği: yeni oturum/ajan başlangıçlarında 50-100K'lık ilk bağlam (CLAUDE.md + SEF.md + hafıza) tekrar yazılıyor.

## 5. Öneriler (en fazla 6, uygulanmaz)

1. Ö-1: Şef oturumlarını bağlam %55'te kapatma/compact disiplini; 100+ mesajlık oturumları bölmek. Tahmini kazanç: %20-30 (cache_read).
2. Ö-2: Alt ajan tur sınırı ve net görev tanımı (tek ajan en fazla ~40 tur; dosya aralığı belirtilerek okuma). Tahmini kazanç: %10-15.
3. Ö-3: Arayüz/kod işlerinde Opus yerine Sonnet (yüksek efor) denemesi; yalnızca mimari kararlar ve QC Opus'ta. Tahmini kazanç: %15-25 (maliyet), kalite riski orta.
4. Ö-4: CLAUDE.md ve SEF.md'yi kısaltmak (ayrıntıyı EKIP.md'ye taşımak, hafıza dizinini daraltmak); her oturum/ajan başlangıcı küçülür. Tahmini kazanç: %5-8.
5. Ö-5: Test ve kalite turlarını yalnızca kod değiştiyse ve topluca çalıştırmak (SEF.md zaten söylüyor); QC'yi tek turla sınırlamak. Tahmini kazanç: %5-10.
6. Ö-6: `token_kullanim.py` çıktısına alt ajan rolünü (agent_type/ad) yazdırmak; böylece ajan bazlı maliyet görülür (koda taşınacak iş, 0 token). Doğrudan kazanç yok, sonraki önerilerin isabetini artırır.

Toplam gerçekçi potansiyel: ~%30-45 (öneriler çakışıyor, toplanamaz). Hepsi Görkem onayı bekliyor.
