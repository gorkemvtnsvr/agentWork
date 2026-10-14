"""sabah_rutini.ps1 için statik denetim (betik ÇALIŞTIRILMAZ, yalnızca okunur ve sözdizimi ayrıştırılır)."""
import json
import re
import subprocess
import unittest

import yardimci

YOL = yardimci.BETIKLER / "sabah_rutini.ps1"


def listeler(metin):
    """$Ad = "a" + "b" biçimli tanımları çözer; "$Baska" gönderimlerini değiştirir."""
    sonuc = {}
    for m in re.finditer(r"^\$(\w+)\s*=\s*((?:\"[^\"]*\"\s*\+?[ \t]*\r?\n?[ \t]*)+)", metin, re.M):
        deger = "".join(re.findall(r"\"([^\"]*)\"", m.group(2)))
        for ad, onceki in sonuc.items():
            deger = deger.replace(f"${ad}", onceki)
        sonuc[m.group(1)] = deger
    return sonuc


class SabahRutiniTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metin = YOL.read_text(encoding="utf-8-sig")
        cls.l = listeler(cls.metin)

    def ogeler(self, ad):
        self.assertIn(ad, self.l, f"${ad} tanımı bulunamadı")
        return self.l[ad].split(",")

    def test_sozdizimi_gecerli(self):
        komut = ("$h=$null;$t=$null;[void][System.Management.Automation.Language.Parser]::ParseFile("
                 f"'{YOL}',[ref]$t,[ref]$h);if($h.Count){{$h|%{{$_.Message}};exit 1}}else{{'HATA YOK'}}")
        c = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", komut],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertIn("HATA YOK", c.stdout)

    def test_dizgelerde_bosluk_yok(self):
        for ad in ("OrtakYasak", "PostaIzin", "PostaYasak", "WebIzin", "WebYasak"):
            with self.subTest(liste=ad):
                self.assertIn(ad, self.l)
                self.assertNotRegex(self.l[ad], r"\s", f"${ad} içinde boşluk var: {self.l[ad]!r}")
                self.assertNotIn("$", self.l[ad], f"${ad} içinde çözülmemiş değişken")
                self.assertNotIn(",,", self.l[ad])
                self.assertFalse(self.l[ad].endswith(","))

    def test_ortak_yasak(self):
        o = self.ogeler("OrtakYasak")
        for g in ("Bash", "PowerShell", "NotebookEdit", "Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)"):
            self.assertIn(g, o)

    def test_yasaklar_ortak_yasagi_icerir(self):
        for ad in ("PostaYasak", "WebYasak"):
            for g in self.ogeler("OrtakYasak"):
                self.assertIn(g, self.ogeler(ad), ad)

    def test_posta_izin_web_araci_yok(self):
        izin = self.l["PostaIzin"]
        for arac in ("WebSearch", "WebFetch"):
            self.assertNotIn(arac, izin)
            self.assertIn(arac, self.ogeler("PostaYasak"))

    def test_web_yasak_posta_verisini_kapatir(self):
        o = self.ogeler("WebYasak")
        for g in ("Read(./veri/posta/**)", "Read(./veri/ajan/posta/**)", "Read(./veri/etkinlik/**)"):
            self.assertIn(g, o)

    def test_genel_yazma_yok_ve_bolme_yazma_alanlari(self):
        for ad in ("PostaIzin", "WebIzin"):
            o = self.ogeler(ad)
            for y in ("Write", "Edit", "Bash", "PowerShell", "NotebookEdit"):
                self.assertNotIn(y, o, ad)
            for e in o:
                if e.startswith(("Write", "Edit")):
                    self.assertRegex(e, r"^(Write|Edit)\(\./(veri/ajan|notlar/ajanlar)/.+\)$", f"{ad}: {e}")
        for e in self.ogeler("PostaIzin"):
            self.assertNotIn("/web", e)
        for e in self.ogeler("WebIzin"):
            self.assertNotIn("ajan/posta", e)

    def test_yol_sinirsiz_write_yok_yazma_yalniz_edit_yoluyla(self):
        # CLI Write(yol) kuralını yok sayar: Write ancak yolsuz haliyle çalışır ve her yere yazar → hiç verilmemeli
        for ad in ("PostaIzin", "WebIzin"):
            o = self.ogeler(ad)
            self.assertFalse([e for e in o if e == "Write" or e.startswith("Write(")], f"{ad}: Write izni var")
            edit = [e for e in o if e.startswith("Edit")]
            self.assertEqual(len(edit), 1, ad)
        self.assertIn("Edit(./veri/ajan/posta/**)", self.ogeler("PostaIzin"))
        self.assertIn("Edit(./veri/ajan/web/**)", self.ogeler("WebIzin"))
        self.assertNotRegex(self.metin.replace("\r", ""), r"(?m)^\$\w*Izin\s*=.*\bWrite\b")

    def test_web_yasak_butunluk_ve_karantinayi_kapatir(self):
        for g in ("Read(./veri/butunluk/**)", "Read(./veri/karantina/**)"):
            self.assertIn(g, self.ogeler("WebYasak"))

    def test_butunluk_adimlari_ve_sirasi(self):
        m = self.metin
        kaydet = m.index("butunluk.py kaydet")
        denetle = m.index("butunluk.py denetle --alarm")
        ilk_orkestra = m.index('Adim "posta-orkestrasi"')
        web = m.index('Adim "web-orkestrasi"')
        # kaydet: tüm otomatik oturumlardan önce; denetle: hepsinden sonra, takvim/brifing/telegram/git'ten önce
        self.assertLess(kaydet, ilk_orkestra)
        self.assertLess(ilk_orkestra, web)
        self.assertLess(web, denetle)
        for sonraki in ('Adim "takvim_ekle"', 'Adim "brifing"', 'Adim "telegram"', 'Adim "git"'):
            self.assertLess(denetle, m.index(sonraki), sonraki)
        self.assertEqual(m.count("butunluk.py kaydet"), 1)

    def test_web_orkestrasi_yalniz_haber_ya_da_sosyal_varsa_veya_pazar(self):
        m = re.sub(r"`\s*\n\s*", " ", self.metin)
        self.assertRegex(m, r"if \(\$Pazar -or \$HaberSayi -gt 0 -or \$SosyalSayi -gt 0\) \{\s*Adim \"web-orkestrasi\"")
        self.assertRegex(m, r"\$Pazar = \$Tam -and \(Get-Date\)\.DayOfWeek -eq \"Sunday\"")   # haftalık yalnız tam turda
        # sosyal-izci (2026-10-14'ten beri aktif) web ekibinde; posta ekibinde asla
        web = re.search(r'Adim "web-orkestrasi".*', m).group(0)
        self.assertIn("sosyal-izci", web)
        posta = re.search(r'Adim "posta-orkestrasi".*', m).group(0)
        self.assertNotIn("sosyal-izci", posta)

    def test_posta_orkestrasi_yalniz_is_varsa(self):
        self.assertRegex(self.metin, r"if \(\$Belirsiz -gt 0 -or \$Kesin -gt 0\) \{\s*Adim \"posta-orkestrasi\"")

    def test_dosyalar_utf8_bom_ile(self):
        # Windows PowerShell 5.1 BOM'suz UTF-8'i ANSI okur; Türkçe karakterli betikler BOM'lu olmalı
        for ad in ("sabah_rutini.ps1", "aksam_rutini.ps1"):
            self.assertEqual((yardimci.BETIKLER / ad).read_bytes()[:3], b"\xef\xbb\xbf", ad)

    def test_telegramdan_once_0815_bekleme_blogu(self):
        m = self.metin
        self.assertRegex(m, r"Get-Date -Hour 8 -Minute 15")
        self.assertRegex(m, r"Start-Sleep -Seconds")
        bekle = m.index("Get-Date -Hour 8 -Minute 15")
        uyku = m.index("Start-Sleep -Seconds")
        telegram = m.index('Adim "telegram"')
        self.assertLess(bekle, uyku)
        self.assertLess(uyku, telegram)
        self.assertLess(m.index('Adim "brifing"'), bekle)
        # saat dışı güvenlik: geçmişse beklemez, üst sınır var
        self.assertRegex(m, r"\$Bekle -gt 0 -and \$Bekle -lt \d+")
        self.assertEqual(m.count("Start-Sleep"), 1)

    def test_hicbir_listede_obsidian_yolu_yok(self):
        for ad, deger in self.l.items():
            self.assertNotRegex(deger, r"(?i)obsidian|vault|Documents|//c/|[A-Za-z]:\\", ad)

    def test_claude_cagrilari_dogru_liste_cifti(self):
        # Tek claude -p çağrısı Orkestra fonksiyonunda; izin listeleri parametreyle gelir
        cagrilar = re.findall(r"^.*\bclaude -p.*(?:\n.*`?)?$", self.metin, re.M)
        self.assertEqual(len(re.findall(r"\bclaude -p\b", self.metin)), 1)
        self.assertIn("--allowedTools $Izin --disallowedTools $Yasak", self.metin)
        self.assertIn("--settings .claude/headless.json", cagrilar[0])
        # Her orkestra çağrısı kendi bölmesinin izin + yasak çiftiyle yapılmalı
        birlesik = re.sub(r"`\s*\n\s*", " ", self.metin)  # PowerShell satır devamlarını birleştir
        orkestralar = re.findall(r"^\s*Adim .*\bOrkestra\b.*$", birlesik, re.M)
        self.assertGreaterEqual(len(orkestralar), 2)
        for c in orkestralar:
            posta = "$PostaIzin" in c
            web = "$WebIzin" in c
            self.assertTrue(posta != web, c)
            self.assertIn("$PostaIzin $PostaYasak" if posta else "$WebIzin $WebYasak", c)
        self.assertNotIn("dangerously", self.metin.lower())
        self.assertNotIn("bypassPermissions", self.metin)

    def test_izin_modu_atlatilmaz(self):
        kod = "\n".join(s for s in self.metin.lower().splitlines() if not s.lstrip().startswith("#"))
        self.assertNotRegex(kod, r"dangerously-skip|bypasspermissions|--permission-mode")

    def test_kasaya_aktar_ve_sira(self):
        self.assertLess(self.metin.index("kasaya_aktar.py"), self.metin.index("brifing_olustur.py"))

    def test_git_sir_kontrolu(self):
        self.assertIn("git diff --cached --name-only", self.metin)
        self.assertRegex(self.metin, r"\\\.env.*secrets/.*token_")
        self.assertIn("git reset", self.metin)
        self.assertNotIn("--force", self.metin)
        self.assertNotIn("git add .", self.metin)
        self.assertNotIn("git add -A", self.metin)

    # --- ayarlar/bolmeler.json <-> sabah_rutini.ps1 eşitliği (dinleyici JSON'u okur, sabah rutini dizgiyi)
    def bolmeler(self):
        return json.loads((yardimci.KOK / "ayarlar" / "bolmeler.json").read_text(encoding="utf-8"))

    def test_bolmeler_json_ps1_dizgileriyle_ayni(self):
        b = self.bolmeler()
        ortak = ",".join(b["ortak_yasak"])
        beklenen = {
            "OrtakYasak": ortak,
            "PostaIzin": ",".join(b["posta"]["izin"]),
            "PostaYasak": ",".join(b["ortak_yasak"] + b["posta"]["ek_yasak"]),
            "WebIzin": ",".join(b["web"]["izin"]),
            "WebYasak": ",".join(b["ortak_yasak"] + b["web"]["ek_yasak"]),
        }
        for ad, deger in beklenen.items():
            with self.subTest(liste=ad):
                self.assertEqual(self.l[ad], deger)

    def test_bolmeler_json_ogeleri_bosluksuz_ve_yazma_guvenli(self):
        b = self.bolmeler()
        tum = b["ortak_yasak"] + b["posta"]["izin"] + b["posta"]["ek_yasak"] + b["web"]["izin"] + b["web"]["ek_yasak"]
        for o in tum:
            self.assertNotRegex(o, r"\s", o)
            self.assertNotIn(",", o)
        for bolme in ("posta", "web"):
            izin = b[bolme]["izin"]
            self.assertNotIn("Write", izin)
            self.assertNotIn("Edit", izin)
            self.assertFalse([o for o in izin if o.startswith("Write(")])
            self.assertFalse([o for o in izin if o.startswith("Bash") or o.startswith("PowerShell")])
        self.assertIn("Edit(./veri/ajan/posta/**)", b["posta"]["izin"])
        self.assertIn("Edit(./veri/ajan/web/**)", b["web"]["izin"])
        for arac in ("WebSearch", "WebFetch"):
            self.assertNotIn(arac, b["posta"]["izin"])
            self.assertIn(arac, b["posta"]["ek_yasak"])

    def test_dinleyici_izinleri_sabah_izinlerinin_icinde(self):
        import telegram_dinleyici as td
        _, web_izin, web_yasak = td.web_izinleri()
        _, posta_izin, posta_yasak = td.posta_izinleri()
        self.assertTrue(set(web_izin.split(",")) <= set(self.ogeler("WebIzin")))
        self.assertTrue(set(posta_izin.split(",")) <= set(self.ogeler("PostaIzin")))
        # dinleyici yasağı, sabah yasağının yerini tutar (hiçbir sabah yasağı eksilmemeli)
        self.assertTrue(set(self.ogeler("WebYasak")) <= set(web_yasak.split(",")))
        self.assertTrue(set(self.ogeler("PostaYasak")) <= set(posta_yasak.split(",")))


class TekAjanTuruTest(unittest.TestCase):
    """-Yalniz posta|arastirma|sosyal (Ajan Ofisi tek ajan turu): parametre, adım kapıları, çıktı dosyası. Betik çalıştırılmaz."""

    @classmethod
    def setUpClass(cls):
        cls.metin = YOL.read_text(encoding="utf-8-sig")
        cls.m = re.sub(r"`\s*\n\s*", " ", cls.metin)

    def _adim_kapisi(self, adim, kapi):
        self.assertRegex(self.m, r"if \(\$%s\) \{ Adim \"%s\" \{" % (re.escape(kapi), re.escape(adim)), f"{adim} -> ${kapi}")

    def test_param_validateset_ve_bos_varsayilan(self):
        # PowerShell ayrıştırıcısıyla: ValidateSet değerleri tam bu üçü + boş; varsayılan ""
        komut = ("$h=$null;$t=$null;$a=[System.Management.Automation.Language.Parser]::ParseFile("
                 f"'{YOL}',[ref]$t,[ref]$h);$p=$a.ParamBlock.Parameters[0];"
                 "$p.Name.VariablePath.UserPath;$p.DefaultValue.Value;"
                 "($p.Attributes|%{$_.TypeName.Name});"
                 "($p.Attributes|?{$_.TypeName.Name -eq 'ValidateSet'}|%{$_.PositionalArguments|%{$_.Value}}) -join '|'")
        c = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", komut],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        satirlar = c.stdout.splitlines()
        self.assertEqual(satirlar[0], "Yalniz")
        self.assertIn("ValidateSet", satirlar)
        self.assertEqual(satirlar[-1], "|posta|arastirma|sosyal")
        self.assertEqual(len(re.findall(r"^param\(", self.metin, re.M)), 1)

    def test_tam_yalniz_bosken(self):
        self.assertIn('$Tam = $Yalniz -eq ""', self.m)
        for ad, anahtar in (("Posta", "posta"), ("Arastirma", "arastirma"), ("Sosyal", "sosyal")):
            self.assertIn(f'${ad} = $Tam -or $Yalniz -eq "{anahtar}"', self.m)

    def test_veri_cekme_adimlari_kendi_kapisinda(self):
        for adim, kapi in (("mail_cek", "Posta"), ("davet_ayikla", "Posta"), ("haber_cek", "Arastirma"),
                           ("sosyal_cek", "Sosyal"), ("takvim_ekle", "Posta")):
            with self.subTest(adim=adim):
                self._adim_kapisi(adim, kapi)

    def test_telegram_topla_yalniz_tam_turda(self):
        self._adim_kapisi("telegram_topla", "Tam")

    def test_posta_hazirlama_yalniz_posta_kapisinda(self):
        self.assertRegex(self.m, r"\$Belirsiz = 0; \$Kesin = 0\s*if \(\$Posta\) \{ try \{")

    def test_haber_ve_sosyal_sayilari_kendi_kapisinda(self):
        self.assertRegex(self.m, r"if \(\$Arastirma -and \(Test-Path \"veri.haber.\$Tarih\.json\"\)\)")
        self.assertRegex(self.m, r"if \(\$Sosyal -and \(Test-Path \"veri.sosyal.\$Tarih\.json\"\)\)")

    def test_sosyal_sayisi_yeni_alanindan_eski_dosyada_hepsi(self):
        self.assertIn("if ($null -ne $SosyalVeri.yeni) { [int]$SosyalVeri.yeni } else { @($SosyalVeri.ogeler).Count }", self.m)

    def test_pazar_haftaligi_yalniz_tam_turda(self):
        self.assertIn('$Pazar = $Tam -and (Get-Date).DayOfWeek -eq "Sunday"', self.m)

    def test_brifing_ve_telegram_tam_ve_tek_ajan_dallari(self):
        tam, tek = self.m.split("if ($Tam) {", 2)[-1].split("} else {", 1)
        self.assertIn("brifing_olustur.py", tam)
        self.assertNotIn("--bolum", tam)
        self.assertRegex(tam, r"--dosya \"veri.rapor.\$Tarih-telegram\.md\"")
        self.assertIn("Start-Sleep", tam)   # 08:15 beklemesi yalnız tam turda
        self.assertIn("brifing_olustur.py --bolum $Yalniz", tek)
        self.assertRegex(tek, r"--dosya \"veri.rapor.\$Tarih-\$Yalniz\.md\"")
        self.assertNotIn("Start-Sleep", tek)   # tek ajan turu 08:15 beklemez

    def test_tek_ajan_turunda_kilit_ve_butunluk_adimlari_korunur(self):
        # kapısız adımlar tek ajan turunda da çalışır: bütünlük kaydı/denetimi, kasa, git, kilit temizliği
        for adim in ('Adim "butunluk_kaydet"', 'Adim "butunluk_denetle"', 'Adim "kasaya_aktar"', 'Adim "git"'):
            with self.subTest(adim=adim):
                self.assertNotRegex(self.m, r"if \(\$\w+\) \{ " + re.escape(adim))
        self.assertIn("Remove-Item $Kilit", self.m)

    def test_ajan_oturumlari_kendi_degerlerinden_baslar(self):
        # posta orkestrası yalnız Belirsiz/Kesin>0 ise; Posta kapalıysa ikisi de 0 kalır
        self.assertIn("if ($Belirsiz -gt 0 -or $Kesin -gt 0) {", self.m)
        self.assertIn("$HaberSayi = 0; $SosyalSayi = 0", self.m)


if __name__ == "__main__":
    unittest.main()
