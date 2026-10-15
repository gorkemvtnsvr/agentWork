# Zırh galerisi testi (2026-10-15)
Testler: testler/test_atolyeler.py (GaleriOkuTest, ZirhKopruTest, SpriteHazirlaTest; 57 yeni test). Tüm paket: 821 çalıştı, 816 geçti, 3 kaldı, 2 atlandı.
Gerçek zirhlar.json, veri/ ve demirAtolye/ içine yazılmadı (test sonunda gerçek galeri baytları karşılaştırılır).

## ❌ Kalan (üretim hatası, düzeltilmedi)
1. ofis/ofis.py:66 galeri_oku: `str(z.get("anahtar") or "")` yüzünden sayısal anahtar (55, 100) desene uyar ve int olarak kabul edilir. Beklenen: reddedilir. Gerçekleşen: `{"anahtar": 55}` listeye girer; zirh_ata `"zirh": 55` döner. Test: GaleriOkuTest.test_sayisal_anahtar_reddedilir. Çözüm: `isinstance(z.get("anahtar"), str)` ekle.
2. ofis/ofis.py:75 galeri_oku: `z.get("ad") or z["anahtar"]` temizlikten ÖNCE çalışır; "   " ya da yalnız görünmez karakterli ad boş ("") kalır, anahtara düşmez. Test: GaleriOkuTest.test_ad_yoksa_bossa_anahtara_duser. Çözüm: `_tek_satir(z.get("ad"), 30) or z["anahtar"]`.

## ✅ Kapsanan
galeri_oku (bozuk JSON, anahtar deseni, tekrar, ikinci zırh, ad 30/görünmez), zirhlar/zirh_ata (demir dışı, geçersiz ad, tanım yok/klasör, yeni:false dosyaya dokunmaz, ilk boş zırh, diğer alanlar korunur, olay atölye klasörüne, bos_yok, yazma hatası, bozuk galeri ezilmez), spritelari_hazirla (sentetik sayfa, kare yok → atla, liste.json, DISLA rescue, kenara kesik/kırıntı, yeniden çalıştırma), demir eşlemeleri, main alt klasör.

## Kapsanmayan riskler
- zirh_ata'da eşzamanlı çağrı (kilit yok; iki çağrı aynı zırhı alabilir).
- Gerçek Higgsfield ham görselleri; arayüz (ofis.js) zırh giyme sahnesi.
- zirh_ata kapı (parola) gerektirmiyor; kasıtlı kabul edilip test_ata_kapi_gerektirmez ile sabitlendi.
