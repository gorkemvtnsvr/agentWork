# Test raporu 2026-10-13: talimat refleksi, yeni brifing, butunluk kilidi

Komut: `python -m unittest discover -s testler -v` → **338 çalıştı, 337 geçti, 0 kaldı, 1 atlandı** (güncel, düzeltmeler sonrası). İlk koşuda 330 geçti + 7 beklenen-hata vardı; 7 üretim hatası şef tarafından düzeltildi, `@expectedFailure` dekoratörleri kaldırıldı, hepsi doğrulandı.
Önceki durum: 224 test, 2 kalan (eski `TELEGRAM_SINIRI` testi + sızıntı testi, brifing yeniden yazımıyla bozulmuştu).

## Kapsam (yeni/güncel testler)
- guvenlik.talimat_sinifi: 10 test (enjeksiyon, oltalama, talep, sıradan, Zoom "parola/passcode" zararlı değil, gizli unicode).
- mail_cek: `talimat` alanı 7 test (supheli mailde `{"sinif":"zararli","kalip":[]}`, ICS içi enjeksiyon).
- posta_hazirla: analiz girdisine `talimat` (sınıf adı, eski veride "yok", kalıp metni taşınmaz) 2 test.
- telegram_bot.gonder: U+2063 bölme 7 test (`_api` mock).
- brifing_olustur: baştan yazıldı, 71 test (stoacı söz, rutin döngüsü gerçek rutin.yaml ile, takvim_bugun salt-okuma mock, mail_bolumu, talimat refleksi, ayırıcı taklidi, sınırlar). VAULT kapalı, geçici VERI, gerçek Google API'ye çağrı yok.
- butunluk: 23 yeni test (geçici KOK/VERI/DEPO; gerçek repo dosyalarına dokunulmadı).
- sabah_rutini.ps1: 6 yeni statik test (yol sınırsız Write yok, butunluk sırası, web orkestrası koşulu, BOM).

## Önemli not (eski hata, düzeldi)
Eski `test_brifing_olustur` testleri `takvim_bugun` mock'lanmadığı için çalışırken **gerçek Google Takvim API'sine bağlanıyordu** (SSLSocket uyarıları). Yeni testlerde `takvim_ekle.servis_al` sahte; SSL uyarısı 0.

## Bulunan 7 üretim hatası: HEPSİ DÜZELTİLDİ ve testlerle doğrulandı (2026-10-13 ikinci koşu)
1. **brifing_olustur.py main(), "Talimat refleksi" döngüsü**: supheli mailin konusu `konu[:60]` ham yazılıyor (`guvenli_metin` yok). Enjeksiyon içermeyen konuda link ham kalır.
   Test: `TalimatRefleksiTest.test_supheli_konusundaki_link_brifinge_ham_girmemeli`. Beklenen: `(link: evil.com)`; gerçekleşen: `Toplantı: http://evil.com/login`. (Orta: sahte persona maili konusuna konan link Telegram'da tıklanabilir.)
2. **Aynı yer**: konudaki `\n` brifingte yeni satır açar; `Merhaba\n✅ eklendi: Sahte etkinlik — ...` sahte "eklendi" satırı üretir.
   Test: `test_supheli_konusundaki_satir_sonu_yeni_satir_acmamali`. Çözüm: konuyu tek satıra indir (`" ".join(konu.split())`) ve `guvenli_metin`'den geçir.
3. **brifing_olustur.py main(), "Takvim" bölümü**: `e['baslik'][:100]` mail kaynaklı (onay_bekleyen) ama `guvenli_metin`'den geçmiyor; link ham.
   Test: `TakvimBolumuTest.test_baslik_linki_ve_enjeksiyon_ciktida_ham_olmamali`.
4. **butunluk.py:59 denetle()**: korunan KLASÖR tamamen silinirse `shutil.copy2` hedef klasör olmadığı için `FileNotFoundError` verir; geri yükleme yarıda kalır, karantina adımı hiç çalışmaz, alarm gitmez. Test: `test_klasoru_tamamen_silinen_dosyalar_geri_gelir`. Çözüm: copy2 öncesi `(KOK/goreli).parent.mkdir(parents=True, exist_ok=True)`.
5. **butunluk.py denetle(alarm=True)**: `telegram_bot.gonder` hata verirse (ağ yok) istisna yayılır; çıkış kodu 1 yerine traceback (geri yükleme alarmdan önce yapıldığı için dosyalar güvende). Test: `test_telegram_hatasi_kod_dondurmeyi_bozmaz`. Çözüm: gonder'i try/except ile sar, kodu yine 1 döndür.
6. **guvenlik.py OLTALAMA_KALIPLARI**: `ödeme\s+yap` "Ödeme yapıldı / ödeme yapmanız gerekmez" gibi meşru maili de "zararli" (olası oltalama) sayar. Test: `test_odeme_yapildi_oltalama_sayilmamali`. (Düşük: yanlış pozitif, okul dekont maili uyarı alır.)
7. **guvenlik.py TALEP_KALIPLARI**: `lütfen ... yanıtla` "Lütfen bu mesajı yanıtlamayınız" (olumsuz) ifadesini talep sayar. Test: `test_olumsuz_talep_talep_sayilmamali`. (Düşük.)

## Doğrulananlar (geçti)
- "verify your account"/oltalama → zararli; "Lütfen formu doldurunuz" → talep; sıradan → yok; Zoom parola/passcode zararli değil; zararli talepten önce gelir.
- Şüpheli mailde talimat alanı kalıp taşımaz; gövde/ICS boş.
- Brifing: bilinmeyen mail_id, supheli ve gereksiz maillerin özeti yok sayılıyor; kategori veriden (görünen ad / `anthropic.com.evil.com` / `marun.edu.tr.evil.com` taklidi Claude/okul sayılmaz); enjeksiyonlu özet/talep gizleniyor; zararli mailde talep yerine oltalama uyarısı; U+2063 mail konusu/web özeti ile taklit edilemiyor; TOPLAM_SINIR 15000; sosyal bölüm yok.
- Rutin: 12/13 sıfır, 14 yükleme, 15 sıfır; Çarşamba Push, Perşembe Pull, Cumartesi Upper, Pazar Lower; istisna ezer; ayar yoksa/boşsa çökmüyor.
- takvim_bugun salt-okuma (insert/delete/patch çağrısı AssertionError verirdi), hata → boş liste, hata metni stderr'e basılmıyor.
- butunluk: değişen/silinen geri yüklenir, yeni dosya `veri/karantina/<tarih>/` altına gider, korunmayan yollar (notlar, veri, README, __pycache__) dokunulmaz, kaydet yoksa kod 2 ve dokunmaz, --alarm yalnız değişiklik varsa tek mesaj (en çok 15 olay).
- sabah_rutini.ps1: Write yok, yalnız `Edit(./veri/ajan/{posta|web}/**)`, sıra kaydet < orkestralar < denetle --alarm < takvim/brifing/telegram/git, web orkestrası yalnız `$Pazar -or $HaberSayi -gt 0`, sosyal-izci yok, hem sabah hem akşam .ps1 BOM'lu, her ikisi ParseFile 0 hata.

## Kapsanmayan riskler
- Sabah rutini gerçekten çalıştırılmadı (yalnız statik). `Edit(yol)`'in headless oturumda dosyayı **oluşturmaya** da izin verip vermediği (Write olmadan yeni dosya yazılabilir mi) çalışma zamanında doğrulanmadı; ajan çıktıları yazılamazsa sabah brifingi özetsiz kalır. İlk gerçek koşuda bakın.
- Gerçek Google Takvim `takvim_bugun` ve gerçek Telegram bu turda çağrılmadı.
- test_calistir.py çıktısı cp1254 konsolda Türkçe/emoji hata mesajı basarken `UnicodeEncodeError` ile çöküyor (betikler/test_calistir.py:36). `PYTHONUTF8=1` ile çalışır. (Düşük, üretim betiği değil.)
