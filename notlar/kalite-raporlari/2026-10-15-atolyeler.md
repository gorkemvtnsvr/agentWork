# Kalite raporu: Demir Atölye + çok atölyeli Ajan Ofisi (2026-10-15)

KARAR: RED

## Kritik (commit'i engeller)
1. Bölme ilkesi delik: Demir Atölye mail türevi veriye ulaşabiliyor.
   `demirAtolye/.claude/settings.json:8-9` yalnız `agentWork/**` yolunu yasaklıyor. Mail özetleri agentWork dışında da duruyor:
   - `C:\Users\gorke\Documents\Obsidian Vault\Asistan\Mailler\` (kasaya_aktar yazar; agentWork kendi `.claude/headless.json:4-5`'te bunu zaten yasaklıyor, demir yasaklamıyor),
   - `~/.claude/projects/C--Users-gorke-Desktop-agentWork/*.jsonl` (posta oturumu ve Şef paneli dökümleri: ham mail gövdeleri).
   Demir ajanlarında Read/Grep/Glob + WebFetch var (`.claude/agents/arastirmaci.md:6` vb.); web enjeksiyonu → mail okuma → WebFetch ile dışarı sızdırma zinciri açık.
   Düzeltme: deny'a `Read(//c/Users/gorke/Documents/Obsidian Vault/**)`, `Read(~/.claude/projects/C--Users-gorke-Desktop-agentWork/**)` (tercihen `Read(~/.claude/**)` dışında kendi proje klasörü) ekle; Edit karşılıkları da.
2. Demir kendi kilidini açabilir: `demirAtolye/.claude/settings.json` deny listesinde `Edit(./.claude/**)`, `Edit(./CLAUDE.md)`, `Edit(./SEF.md)`, `Edit(./EKIP.md)`, `Edit(./istemler/**)`, `Edit(./betikler/**)` yok.
   Panel `--permission-mode auto` ile açılıyor (`ofis/sef_paneli.py:300`) ve `proje-izci`/`proje-mimari` Edit taşıyor (`.claude/agents/proje-izci.md:6`); web içeriğinden gelen enjeksiyon settings.json'daki agentWork yasağını silebilir, bir sonraki oturum mail okur. Ayrıca butunluk.py bu klasörü korumuyor.
   Düzeltme: bu Edit yasaklarını ekle (Write da Edit kuralına tabi).

## Önemli (yakında düzelt)
3. CLAUDE.md 138 satır; kural 130 altı (`CLAUDE.md:7-15` yeni Atölyeler bölümü). Bölümü EKIP.md'ye taşıyıp 2 satır bırak.
4. Sır sızıntısı riski: `ofis/ofis.py` → `betikler/ortak.py:17` `load_dotenv` ile .env anahtarları os.environ'a giriyor; `ofis/sef_paneli.py:306` `env={**os.environ,...}` bunları demir claude sürecine ve kancalara geçiriyor. Bash kapalı olduğu için şu an okunamıyor, ama demir için .env anahtarlarını süzülmüş bir env ver.
5. Windows yol eşleşmesi büyük/küçük harf duyarlı olabilir (`//c/Users/gorke/Desktop/agentWork/**`); `C:/USERS/...` ya da 8.3 kısa adla okuma denenmeli. Deny kuralını test-muhendisi canlı bir oturumda (Read/Grep/Glob + alt ajan) doğrulasın.

## Öneri
6. `ofis/arayuz/ofis.js:1002` başlık 60 karakterle kesiliyor, sunucu 40 (`ofis/ofis.py` TAHTA_BASLIK); tutarlı yap.
7. `karar_tahtasi()` okuma kapı kontrolsüz; yalnız okuma, düşük risk, bilinçli ise not düş.

## Uygun bulunanlar
- atolyeye_aktar.py: sabit liste, yalnız veri/ajan/web; tarih/ad deseni, symlink ve boyut kontrolü var; mail/takvim kopyalanmıyor.
- atolyeler.py / ekip_denetle.py: klasör yalnız ayarlar/atolyeler.json'dan; dışarıdan yol yok; ana atölye zorlanıyor.
- karar_tahtasi_yaz: kapı kontrolü, liste/tip kontrolü, görünmez karakter temizliği, uzunluk sınırları, "gorkem" zorlaması doğru.
- Sohbet(atolye): cwd, istem, sohbet klasörü, döküm klasörü atölyeye göre; demir oturumu agentWork CLAUDE.md'sini yüklemez.
- ofis.js: yeni kodda innerHTML yok (textContent/createElement/value); localStorage try/catch içinde.
- Sırlar: iki depoda da diff/yeni dosyalarda anahtar deseni yok; demir .gitignore .env/secrets/token*.json/girdiler/veri kapsıyor.
- ayarlar/atolyeler.json'un bütünlük korumasında olması sorun değil, tersine istenen (klasör yolu otomatik oturumca değiştirilemez); commit sonrası anlık görüntüye girer.
- Türkçe kuralı: uygun. Test raporu: 104 yeni test, ❌ yok.

---
# Tur 2 (yalnız düzeltme farkı)

KARAR: ONAY

- K1 kapandı: `demirAtolye/.claude/settings.json:11-14` Obsidian Vault Read/Edit, `~/.claude/projects/**` Read, `~/.claude/**` Edit yasak.
- K2 kapandı: `demirAtolye/.claude/settings.json:19-23` .claude, CLAUDE.md, EKIP.md, betikler, istemler Edit yasak. kararlar/ ve SEF.md bilinçli açık; SEF.md anayasanın altında, okuma yasakları settings'te kodla duruyor, kabul edilebilir.
- Ö3 kapandı: agentWork CLAUDE.md 130 satır (sınırda; bir sonraki eklemede 130 altına indirilmeli).
- Ö4 kapandı: `ofis/sef_paneli.py:79` suzulmus_ortam, `:344` ana olmayan atölyede kullanılıyor.

## Açık maddeler (commit'i engellemez)
1. Ö5: Deny kurallarının canlı doğrulaması (Read/Grep/Glob + alt ajan; agentWork, Obsidian, ~/.claude/projects; büyük/küçük harf ve 8.3 kısa ad) Görkem'e elle deneme olarak bırakıldı.
2. SEF.md'nin Demir oturumuna yazılabilir bırakılması ve demir CLAUDE.md:27 (md. 8) metni şefin önerisi; Görkem'in açık onayı not edilmeli. md. 8 SEF.md'yi hâlâ "yalnız Görkem'in isteğiyle" diyor; bu kodla değil modelle uygulanıyor.
3. Tur 1'deki öneriler (ofis.js:1002 başlık 60/40 farkı, karar_tahtasi okuma kapısız) açık.
