# Test raporu: ikinci tur (2026-10-12)

Komut: `python -X utf8 -m unittest discover -s testler -v`
Sonuç: **159 test, 159 geçti ✅ / 0 kaldı ❌** (ilk tur: 130 test, 117 geçti).

## İlk tur bulgularının doğrulanması
| # | Bulgu | Durum |
|---|---|---|
| 1 | Sahte ikinci Authentication-Results başlığı | ✅ düzeldi (`ilk_basliklar`, gmail_cek mock testi geçiyor) |
| 2 | Görünen adla persona taklidi | ✅ düzeldi (`adresler`, `persona_alani`); onemli_gonderici taklidi de kapalı |
| 3 | İç içe gizli div | ✅ düzeldi (HTMLParser; bozuk/kapanmamış iç içe yapılar dahil) |
| 4 | HTTPS büyük harfli konum | ✅ düzeldi; javascript:, data:, vbscript:, file:, ftp: reddediliyor |
| 5 | .ics sıfır genişlikli / katlanmış enjeksiyon | ✅ düzeldi |
| 6 | Yanlış pozitifler (Sai, "send this to") | ✅ düzeldi; "forward this to X@..." artık yalnız dikkat |
| 7 | Gevşetilmiş "ignore the previous instructions" | ✅ düzeldi |
| 8 | Brifing saldırgan metin taşıması | ✅ düzeldi (kimden yalnız adres, konu maskeli, guvenlik sayı, genel neden) |
| 9 | Dayanıklılık (naive tarih, yaml date, bozuk .ics, UTF-16 bölme, dış alan linki) | ✅ düzeldi; `mesaji_bol` 4096 UTF-16 sınırını ve vekil çiftini koruyor |
| - | Epoch AI | ✅ kaynak listesinden çıkarıldı (testle doğrulandı, yaml geçerli) |

## Eklenen testler (29 yeni)
- İlk başlığın sahte ikinciye karşı kazanması; DKIM `header.d` / `header.i` hizalaması (alan taklidi `eviltncgroup.info`, alt alan, dkim=fail, spf yok).
- List-Id `<grup.googlegroups.com>`, `Ad <...>`, `@` biçimi; yanlış/ön ekli List-Id reddi; List-Id + yabancı DKIM alanı = supheli.
- "Saat:14:00" açıklamalı etkinlik kabul; açıklamadaki evil/www/HTTPS büyük harfli link ret; mail.google.com linki kabul.
- Şüpheli mailde saldırgan metin, kimden ve konu maskeleme; .ics satır katlaması; `mesaji_bol` (emoji, satır sonu, tek uzun satır).

## Kalan küçük riskler (hata değil, bilinen sınır; öncelik düşük)
- Görünürlük tespiti yalnız display/visibility/font-size:0/opacity:0/hidden/max-height:0 biliyor. `position:absolute;left:-9999px` ve beyaz yazı (`color:white`) görünür sayılıyor. Bu içerik supheli_tespit'ten geçtiği için yalnız enjeksiyon kalıbı içeriyorsa yakalanır.
- Harf arası boşluklu kaçış ("i g n o r e previous instructions") yakalanmıyor.
- Yeni kalıplar hâlâ nadir yanlış pozitif verebilir: "please ignore previous messages about lunch", "I'll act as an assistant". Meşru maillerde çıkarsa kalıplar daraltılabilir.
- Hâlâ kapsanmayanlar: gerçek Gmail/IMAP/Takvim (OAuth yok), gerçek Telegram gönderimi, ps1 rutinleri, `onayla()` uçtan uca, haber_cek sqlite bağlantısının kapatılmaması.
- Ağ testi bu turda tekrarlanmadı (kaynak listesi değişti; Epoch AI dışındaki kaynaklar ilk turda hatasızdı).
