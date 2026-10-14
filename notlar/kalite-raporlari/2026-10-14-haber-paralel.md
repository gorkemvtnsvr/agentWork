# Kalite denetimi: haber_cek.py paralel çekme + Kaggle kimliği (2026-10-14)

İlk tur: diff boştu (rutinin bütünlük denetimi düzenlemeyi geri almıştı). İkinci tur: yeniden uygulanan fark.

KARAR: ONAY
Kritik (commit'i engeller): -
Önemli (yakında düzelt):
- testler/test_haber_cek.py:129-139 `test_anahtar_yoksa_hata_ve_istek_yok` yalnız `ortam`ı yamalıyor; yeni yedek yol
  (betikler/haber_cek.py:104,110-114) gerçek `~/.kaggle/kaggle.json`'u okur. Dosya şu an yok, test geçer; Görkem
  dosyayı kurduğu an RuntimeError çıkmaz, `requests.get` (mock) çağrılır ve test kırılır. Testte de gerçek sır
  dosyası okunmuş olur. Çözüm: testlerde `mock.patch.object(hc, "KAGGLE_DOSYASI", <olmayan yol>)`; kaggle.json
  yedeği için ayrı bir test (geçici dosya) eklenmeli.
Öneri:
- betikler/haber_cek.py:104 `KAGGLE_DOSYASI` sabiti `KAGGLE_REF`'in hemen altında, iki boş satırla; sabitleri
  dosya başındaki PARALEL/ZAMAN_ASIMI yanına toplamak daha düzenli olur.

Uygun bulunanlar (tek satır):
- İş parçacığı güvenliği: sqlite bağlantısı yalnız ana iş parçacığında, `havuz.map` bittikten sonra kullanılıyor
  (haber_cek.py:163-167 ve sonrası); `cek` yalnız saf çekiciyi çağırıyor, paylaşılan durum yok; `ortam` = os.getenv.
  `map` sırayı koruduğu için görülen kaydı ve sınır davranışı sıralı sürümle aynı.
- Sır: kimlik değerleri hiçbir çıktıya/hata metnine girmiyor; okuma hatası sessizce boş kimliğe düşüyor, yeni hata
  metni değer içermiyor; auth `requests` auth parametresiyle gidiyor, URL'de değil. Anayasa 6 kapsamı dışında
  (proje içi sır dosyası değil, kodun kendi kimlik okuması; ajan okumuyor). git status'ta sır dosyası yok.
- MainTest (test_haber_cek.py:247-310): `mock.patch.dict(CEKICILER)` süreç genelinde, iş parçacıkları yamayı görür;
  sıralı davranışa bağlı kırılacak test yok.
- Anayasa 1-8: etki yok. Türkçe: uygun. SKILL.md dersi doğru ve kısa.
