# Oturum sonu toplu test - 2026-10-13

Kapsam: brifing_olustur.ONAY_TAKLIDI (ozet_suz), sabah_rutini.ps1 (08:15 bekleme, BOM).

## Eklenen testler
- testler/test_brifing_olustur.py: test_ozet_suz_onay_taklidi
  - Gizlenir: "- ❓ [1] x", "**✅** eklendi", "> ekle 1 2", "Eklemek için cevapla"
  - Gizlenmez: "Normal paragraf, ✅ ortada", "ekleme yapıldı", "Kaynak: https://nasa.gov/a"
- testler/test_sabah_rutini.py: test_telegramdan_once_0815_bekleme_blogu
  - Get-Date -Hour 8 -Minute 15 < Start-Sleep < Adim "telegram"; brifing adımından sonra; yalnız 1 Start-Sleep; geçmişse beklemez, üst sınır var.
- BOM kontrolü zaten vardı: test_dosyalar_utf8_bom_ile (sabah + akşam rutini) geçti.

## Sonuç
Tüm paket (PYTHONUTF8=1 python -m unittest discover -s testler): 340 test, hepsi geçti, 1 atlandı, 0 hata.
("HATA alarm gönderilemedi" çıktısı bir testin beklenen günlük satırı, hata değil.)

## Kapsanmayan riskler
- 08:15 beklemesi gerçek zamanda çalıştırılmadı (yalnız metin tabanlı).
- Start-Sleep sınırı: Bekle >= 3600 sn ise (gece 07:00'den önce çalışırsa) beklemez; bu kasıtlı.

---

# İkinci bölüm: Telegram kapısı, dinleyici, ofis (akşam turu)

Kapsam (yeni/değişen kod): telegram_kapi, telegram_dinleyici, telegram_bot (topla/gorev_tarihi), butunluk (depo + HARIC),
brifing_olustur.gundem_numarala, olay_kancasi, ofis/ofis.py Kopru, bolmeler.json <-> sabah_rutini.ps1.
Gerçek ağ, claude, Telegram ve veri/ yazması yok: gonder/_api/olay_yaz/isle/takvim_onayla/Popen/aktiflik_yaz mock, yollar geçici dizinde.

## Sonuç
Tüm paket (`python betikler/test_calistir.py`): 483 test, 480 geçti, 2 kaldı, 1 atlandı. Önceki 340 -> 143 yeni test.
Kalan 2 test gerçek üretim hatasıdır (aşağıda); testler bilerek başarısız bırakıldı (üretim koduna dokunulmadı).

## Yeni test dosyaları / eklenenler
- testler/test_telegram_kapi.py (30): ozet_olustur/parola_dogru (bozuk kayıt), yetkili_mi, sifre_dene, oturum_acik sınırı, oturumu_kapat.
- testler/test_telegram_dinleyici.py (51): niyet_coz beyaz liste, izin listeleri, claude_calistir (stdin), kilitli_calistir (ayrı depo),
  mesaj_isle (yabancı, ekle N, akşam cevabı, şifre beklerken görev dosyasına yazılmama, bekletme, doğru/yanlış şifre, kilit,
  hat_kapaliyken), aktiflik_bitisi.
- testler/test_telegram_bot.py (+11): topla dinleyici aktifken atlar, soru öncesi mesaj görev değil, gorev_tarihi, aksam_sorusu_zamani.
- testler/test_butunluk.py (+8): depo parametresi, ayarlar/gorevler/ hariç ama komşu dosyalar korunur.
- testler/test_brifing_olustur.py (+8): gundem_numarala (+ gündem dosyasında/brifingte numaralı, enjeksiyon gizli).
- testler/test_olay_kancasi.py (15): olay eşlemesi, ajan adı süzme, bozuk girdide 0 çıkış, içerik yazmama (gerçek süreç dahil, zararsız girdi).
- testler/test_ofis.py (17): Kopru.olaylar (yol enjeksiyonu, ofset), telegram_ac (geçersiz süre, Popen mock), telegram_kapat. pywebview yoksa sahte.
- testler/test_sabah_rutini.py (+3): bolmeler.json dizgileri ps1 ile birebir aynı; bölme yazma güvenliği; dinleyici izinleri sabah izinlerinin içinde.

## Hatalar (2, ikisi de düşük önem)
1. betikler/telegram_kapi.py:60 parola_dogru: özet dosyasında son alan (hex) bozuksa `bytes.fromhex` try dışında kaldığı için
   ValueError fırlıyor (dönmesi beklenen: False).
   - Beklenen: bozuk kayıt -> False. Gerçekleşen: ValueError. Test: test_telegram_kapi.OzetTest.test_bozuk_beklenen_ozet_hex_degil_false
   - Etki: yine güvenli tarafta (erişim verilmez; dinleyici mesaj başına istisnayı yakalıyor), ama Görkem'e "Mesaj işlenirken hata: ValueError" gider.
   - Tekrar: `python betikler/test_calistir.py telegram_kapi`. Çözüm: `bytes.fromhex(beklenen)` satırını try içine al.
2. ofis/ofis.py:55 Kopru.olaylar: günlük satırı geçerli JSON ama sözlük değilse (`5`, `[]`, `null`) `o.get` AttributeError veriyor
   (yalnızca ValueError yakalanıyor); tüm olay beslemesi o çağrıda düşer.
   - Beklenen: satır atlanır. Gerçekleşen: AttributeError. Test: test_ofis.OlaylarTest.test_sozluk_olmayan_json_satirlari_cokertmez
   - Etki: olay_yaz yalnızca sözlük yazdığı için pratikte tetiklenmez; el ile bozulan günlükte arayüz olay çekemez.
   - Çözüm: json.loads sonrası `if not isinstance(o, dict): continue`.

## Gözlemler (hata değil, test yazılmadı ya da bilinçli tasarım)
- telegram_dinleyici.aktiflik_bitisi: dosyada `{"bitis": NaN}` ya da `Infinity` varsa float olarak kabul edilir; NaN için `nan <= time.time()` False,
  hat hiç kapanmaz. Dosyayı yalnızca kod yazıyor; yine de `math.isfinite` denetimi eklenebilir.
- Her yanlış şifreden sonra şifre isteği düşüyor: sonraki mesaj yeniden şifre ister. 3 yanlış kilidi için 6 mesaj gerekir (brute-force'u yavaşlatır, bilinçli).
- Akşam sorusundan sonraki 12 saat içinde, oturum açık olsa bile "/" ile başlamayan ilk mesaj görev sayılır (bayrak tüketilir). Tasarım gereği; Görkem akşam
  sorusundan sonra ilk mesajda sohbet başlatırsa görev listesine düşer.
- web_izinleri `--tools` listesinde Write,Edit var, izin listesinde yalnız Edit(./veri/ajan/web/**). Edit(yol) kuralının Write aracını da kapsadığı
  kod yorumuna dayanıyor; gerçek CLI davranışı bu turda doğrulanmadı (claude çağrısı yasak).

## Kapsanmayan riskler
- telegram_dinleyici.dongu / _tek_kopya / _kapat (gerçek getUpdates döngüsü, kilit dosyası, ağ hatası geri çekilmesi).
- isle() komut yönlendirmesi, sohbet/posta/gorev işleyicileri, durum_metni, niyet_belirle (Haiku çağrısı), _kayda_yonlendir.
- telegram_kapi.main/parola_belirle (etkileşimli getpass), ofis.main ve webview penceresi, JS arayüzü.
- brifing main() tüm akışı gerçek takvim olmadan yalnızca mock ile sınandı.
