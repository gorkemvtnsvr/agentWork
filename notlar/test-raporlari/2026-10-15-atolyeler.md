# Test raporu: çok atölyeli Ajan Ofisi (2026-10-15)

Kapsam: ofis/atolyeler.py, ofis/ofis.py (Kopru atölye yöntemleri), ofis/sef_paneli.py (Sohbet(atolye)), betikler/ortak.py (olay_yaz klasor),
betikler/atolyeye_aktar.py, betikler/sabah_rutini.ps1 (atolyeye_aktar adımı), ofis/ekip_denetle.py (denetle(atolye)).

## Sonuç
- Yeni dosya: testler/test_atolyeler.py, 104 test (YukleTest, KopruAtolyeTest, OlayYazKlasorTest, SohbetAtolyeTest, AtolyeyeAktarTest, SabahRutiniAktarAdimiTest, EkipDenetleAtolyeTest).
- Var olan test güncellendi: testler/test_ofis.py `test_dosya_yoksa_bos` (olaylar() artık `atolye` alanı döndürüyor; beklenti buna uydu).
- Tüm paket (`python -m unittest discover -s testler`): 758 test, 756 geçti, 2 kaldı, 2 atlandı (ikisi de Windows'ta sembolik bağ yetkisi yok: test_sembolik_bag_atlanir yeni, test_sembolik_baglanti_sizdirmaz eski).
- Geçici dizin dışına yazılmadı: demirAtolye/veri oluşmadı, demirAtolye/kararlar/tahta.json ve gerçek veri/olaylar'a dokunulmadı (testle doğrulandı).

## Kalan 2 test (üretim hatası, düzeltme şefin)
1. ofis/atolyeler.py:17 `ANAHTAR_DESENI = re.compile(r"^[a-z]{2,20}$")`
   - Beklenen: "demir\n" anahtarı reddedilir. Gerçekleşen: `$` sondaki satır sonunu kabul eder; atölye "demir\n" anahtarıyla yüklenir.
   - Tekrar: `atolyeler.yukle()` ile anahtarı "demir\n" olan kayıt. Test: YukleTest.test_anahtar_sonunda_satir_sonu_reddedilir.
   - Etki: düşük (kayıt dosyası Görkem'in). Çözüm: `fullmatch` ya da `\Z`.
2. betikler/atolyeye_aktar.py:28 `TARIH_DESENI = re.compile(r"^\d{4}-\d{2}-\d{2}$")`
   - Beklenen: `--tarih "2026-10-15\n"` 1 döner. Gerçekleşen: 0 (kabul edilir).
   - Etki: düşük (tarih betiğe sabit gelir; yol dizgisinde satır sonu kalır). Çözüm: `fullmatch`.
   - Test: AtolyeyeAktarTest.test_tarih_sonunda_satir_sonu_reddedilir.

## Gözlemler (hata değil)
- `ekip_denetle.denetle("demir")` şu an 7/7 ajanda "görsel" eksik: ofis/arayuz/sprite/demir/ (liste.json ve ajan kareleri) yok. Tasarım tamamlanana kadar Demir Atölye'de ekip denetimi eksik gösterir.
- Kapsanan: kapı kapalıyken tahta yazma reddi, 8 madde, 110 karakter, görünmez/kontrol karakter temizliği, "sef" iddiasının yalnız birebir eski Şef maddesinde korunması, boş metin atlama, atölye başına ayrı Sohbet, Popen cwd + --append-system-prompt, aktarımda büyük/sembolik/güvensiz ad/posta/girdi:false.

## Kapsanmayan riskler
- Arayüz (ofis.js) tarafı ve gerçek pywebview köprüsü; geçiş animasyonu sırasında eşzamanlı çağrılar.
- Gerçek `claude` süreci (Popen mock).
- sabah_rutini.ps1 yalnız statik denetlendi (çalıştırılmadı).
- Sembolik bağ testi yetki yoksa atlanır.
