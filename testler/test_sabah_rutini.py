"""sabah_rutini.ps1 için statik denetim (betik ÇALIŞTIRILMAZ, yalnızca okunur ve sözdizimi ayrıştırılır)."""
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

    def test_hicbir_listede_obsidian_yolu_yok(self):
        for ad, deger in self.l.items():
            self.assertNotRegex(deger, r"(?i)obsidian|vault|Documents|//c/|[A-Za-z]:\\", ad)

    def test_claude_cagrilari_dogru_liste_cifti(self):
        cagrilar = re.findall(r"^.*\bclaude -p.*$", self.metin, re.M)
        self.assertGreaterEqual(len(cagrilar), 3)
        for c in cagrilar:
            posta = "$PostaIzin" in c
            web = "$WebIzin" in c
            self.assertTrue(posta != web, c)
            self.assertIn("--disallowedTools $PostaYasak" if posta else "--disallowedTools $WebYasak", c)
            self.assertNotIn("dangerously", c.lower())
            self.assertNotIn("bypassPermissions", c)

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


if __name__ == "__main__":
    unittest.main()
