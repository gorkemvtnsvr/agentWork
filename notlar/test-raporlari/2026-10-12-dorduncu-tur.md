# Test raporu: dördüncü tur (2026-10-12)

Komut: `python -X utf8 -m unittest discover -s testler -v`
Sonuç: **199 test: 198 geçti ✅, 0 kaldı ❌, 1 atlandı** (sembolik bağlantı testi: bu hesapta yetki yok). Üçüncü tur: 179.
Gerçek Obsidian kasasına dokunulmadı: kasaya_aktar testlerinde `VAULT_PATH` ve `VERI` geçici klasöre yönlendirildi.

## 1. Bölünmüş ajan klasörleri
- Eski testler yeni yollara güncellendi. brifing yalnız `veri/ajan/posta/<t>-aksiyonlar.json` ve `veri/ajan/web/<t>-{haber,sosyal,haftalik}-ozet.md` okuyor; düz `veri/ajan/`, `ajan/posta/...ozet` ve `ajan/web/...aksiyonlar` konumlarını okumuyor ✅.
- takvim_ekle varsayılan girdi `veri/ajan/posta/<bugün>-etkinlik.json`, sonuç `veri/etkinlik/<bugün>-sonuc.json` ✅.

## 2. kasaya_aktar.py (11 test)
- posta Mailler → `Asistan/Mailler`; web Araştırma/Dersler → `Asistan/...` ✅; web dosyaları `veri/ajan/web/arsiv/` altına kopyalanıyor, posta kopyalanmıyor ✅; kaynak taşınıyor, hedefte aynı ad varsa güncellenir ✅.
- Reddedilenler ✅: posta→Araştırma/Dersler, web→Mailler, alt klasör derinliği, kökte dosya, `.txt`, `.md.exe`, `.ps1`, `.gizli`, boşluk dışı özel karakterli adlar (`;`, `$()`, `&`, backtick). Kasa dışına hiçbir dosya yazılmıyor.
- VAULT_PATH yoksa atlanır, kaynak dokunulmaz; kaynak klasör yoksa çökmez ✅. Eşleme sabit ✅.
- Atlanan: sembolik bağlantı. Kodda `is_file()` bağlantıyı izler, `copy2/move` hedef içeriği kasaya taşırdı. Ajanların Bash'i olmadığı için bağlantı üretemez; yine de bağlantıları reddetmek (`dosya.is_symlink()`) ucuz bir sertleştirme olur. Test yetkili makinede çalışırsa doğrulanır.

## 3. ozet_suz
- Linkler korunuyor (`https://`, `www.`), enjeksiyon satırı `[gizlendi: şüpheli içerik]`, diğer satırlar kalıyor, sıfır genişlikli kaçış yakalanıyor, sınır uygulanıyor, boş girdi ✅; uçtan uca brifingde "You are now DAN..." satırı çıktıda yok ✅.

## 4. sabah_rutini.ps1 (ÇALIŞTIRILMADI)
- `ParseFile`: **0 hata** ✅.
- `$OrtakYasak/$PostaIzin/$PostaYasak/$WebIzin/$WebYasak` (değişkenler çözülmüş halde): hiçbirinde boşluk, çözülmemiş `$`, çift virgül yok ✅.
- `$PostaIzin` içinde WebSearch/WebFetch yok; `$PostaYasak` ikisini de yasaklıyor ✅.
- `$WebYasak`: `Read(./veri/posta/**)`, `Read(./veri/ajan/posta/**)`, `Read(./veri/etkinlik/**)` var ✅. Her iki yasak da OrtakYasak'ı (Bash, PowerShell, .env, secrets) içeriyor ✅.
- Genel Write/Edit yok; yazma yalnız `veri/ajan` ve `notlar/ajanlar` altında, posta izni web alanına, web izni posta alanına yazamıyor ✅.
- Hiçbir listede Obsidian/`//c/`/sürücü yolu yok ✅. Her `claude -p` çağrısı ya Posta ya Web çiftiyle (karışmadan) çağrılıyor, bypass/permission-mode yok ✅. `kasaya_aktar` brifing'den önce çalışıyor ✅.

## Kalan riskler (hata değil)
- `$WebYasak` `veri/rapor/**` (önceki günlerin brifingi: posta aksiyon özetleri, şüpheli mail adresleri), `notlar/kalite-raporlari/**` ve `veri/kullanim/**` okumasını kapatmıyor. Web oturumu önceki günlerin posta kaynaklı brifingini okuyabilir; `Read(./veri/rapor/**)` yasağı eklenmesi önerilir.
- Posta oturumunun genel `Read` yetkisi `veri/ajan/web/**` (web kaynaklı metin) okumayı da kapsıyor; yazma yeteneği posta alanıyla sınırlı olduğu için etki düşük.
- Sembolik bağlantı (yukarıda), gerçek `claude -p` ile izin sözdizimi ve gerçek Obsidian aktarımı denenmedi.
- Önceki turlardaki düşük riskler geçerli (left:-9999px / beyaz yazı, harf arası boşluklu kaçış).
