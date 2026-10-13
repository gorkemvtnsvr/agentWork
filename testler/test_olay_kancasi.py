"""olay_kancasi.py: SubagentStart/Stop kancası. Gerçek veri/olaylar'a yazılmaz (olay_yaz mock ya da geçici VERI)."""
import io
import json
import subprocess
import sys
import unittest
from unittest import mock

import yardimci
import olay_kancasi as ok
import ortak


class KancaTemel(yardimci.GeciciVeriTest):
    def kos(self, stdin):
        """main()'i verilen stdin ile çalıştırır; (çıkış kodu, olay_yaz çağrıları)."""
        with mock.patch("sys.stdin", io.StringIO(stdin)), mock.patch("ortak.olay_yaz") as yaz:
            kod = ok.main()
        return kod, yaz.call_args_list

    def kos_json(self, **veri):
        return self.kos(json.dumps(veri))


class EslemeTest(KancaTemel):
    def test_baslangic_ve_bitis(self):
        kod, c = self.kos_json(hook_event_name="SubagentStart", agent_type="posta-analist")
        self.assertEqual((kod, c), (0, [mock.call("posta-analist", "basladi")]))
        kod, c = self.kos_json(hook_event_name="SubagentStop", agent_type="posta-analist")
        self.assertEqual((kod, c), (0, [mock.call("posta-analist", "bitti")]))

    def test_diger_olaylar_yazilmaz(self):
        for ad in ("PreToolUse", "UserPromptSubmit", "subagentstart", "", None):
            with self.subTest(ad=ad):
                kod, c = self.kos_json(hook_event_name=ad, agent_type="x")
                self.assertEqual((kod, c), (0, []))
        self.assertEqual(self.kos_json(agent_type="x"), (0, []))

    def test_eslesme_tablosu(self):
        self.assertEqual(ok.OLAY, {"SubagentStart": "basladi", "SubagentStop": "bitti"})


class AjanAdiTest(KancaTemel):
    def ad(self, **veri):
        _, c = self.kos_json(hook_event_name="SubagentStart", **veri)
        return c[0].args[0]

    def test_yedek_alanlar_ve_varsayilan(self):
        self.assertEqual(self.ad(subagent_type="arastirma-izci"), "arastirma-izci")
        self.assertEqual(self.ad(agent_type="a", subagent_type="b"), "a")
        self.assertEqual(self.ad(), "sef")
        self.assertEqual(self.ad(agent_type=""), "sef")
        self.assertEqual(self.ad(agent_type=None), "sef")

    def test_buyuk_harf_kucultulur(self):
        self.assertEqual(self.ad(agent_type="Posta-Analist"), "posta-analist")

    def test_yol_ve_ozel_karakterler_suzulur(self):
        self.assertEqual(self.ad(agent_type="../../etc/passwd"), "etcpasswd")
        self.assertEqual(self.ad(agent_type="a b;rm -rf /\n$(x)"), "abrm-rfx")
        self.assertEqual(self.ad(agent_type="posta_analist"), "postaanalist")

    def test_tamamen_gecersiz_ad_sefe_duser(self):
        self.assertEqual(self.ad(agent_type="ÜÇÖ!!"), "sef")
        self.assertEqual(self.ad(agent_type="////"), "sef")

    def test_uzunluk_siniri_40(self):
        self.assertEqual(self.ad(agent_type="a" * 100), "a" * 40)

    def test_sayi_ve_nesne_degerleri(self):
        self.assertEqual(self.ad(agent_type=123), "123")
        ad = self.ad(agent_type={"x": "y"})
        self.assertRegex(ad, r"^[a-z0-9\-]*$")


class DayanikliTest(KancaTemel):
    def test_bozuk_girdide_sifir_cikis_ve_yazma_yok(self):
        for stdin in ("", "   ", "garbage", "{bozuk", "[1, 2]", "null", "5", '"metin"'):
            with self.subTest(stdin=stdin):
                kod, c = self.kos(stdin)
                self.assertEqual(kod, 0)
                self.assertEqual(c, [])

    def test_olay_yaz_hata_verse_de_sifir(self):
        with mock.patch("sys.stdin", io.StringIO(json.dumps({"hook_event_name": "SubagentStart", "agent_type": "x"}))), \
                mock.patch("ortak.olay_yaz", side_effect=RuntimeError("disk")):
            self.assertEqual(ok.main(), 0)

    def test_olay_yaz_ice_aktarilamasa_da_sifir(self):
        with mock.patch("sys.stdin", io.StringIO("{}")), mock.patch.dict(sys.modules, {"ortak": None}):
            self.assertEqual(ok.main(), 0)


class IcerikYazmamaTest(KancaTemel):
    GIZLI = "GIZLI_PROMPT_ICERIGI_987"

    def test_olay_yaza_yalniz_ajan_ve_olay_gider(self):
        _, c = self.kos_json(hook_event_name="SubagentStop", agent_type="posta-analist", prompt=self.GIZLI,
                             tool_input={"command": self.GIZLI}, last_assistant_message=self.GIZLI, transcript_path=self.GIZLI,
                             description=self.GIZLI)
        self.assertEqual(len(c), 1)
        self.assertEqual(c[0].args, ("posta-analist", "bitti"))
        self.assertEqual(c[0].kwargs, {})
        self.assertNotIn(self.GIZLI, repr(c))

    def test_gunluk_dosyasina_icerik_dusmez(self):
        with mock.patch.object(ortak, "VERI", self.veri), \
                mock.patch("sys.stdin", io.StringIO(json.dumps({
                    "hook_event_name": "SubagentStart", "agent_type": "posta-analist", "prompt": self.GIZLI,
                    "last_assistant_message": self.GIZLI}))):
            self.assertEqual(ok.main(), 0)
        dosyalar = list((self.veri / "olaylar").glob("*.jsonl"))
        self.assertEqual(len(dosyalar), 1)
        metin = dosyalar[0].read_text(encoding="utf-8")
        self.assertNotIn(self.GIZLI, metin)
        kayit = json.loads(metin.splitlines()[0])
        self.assertEqual(sorted(kayit), ["ajan", "ayrinti", "olay", "zaman"])
        self.assertEqual((kayit["ajan"], kayit["olay"], kayit["ayrinti"]), ("posta-analist", "basladi", ""))


class SurecTest(unittest.TestCase):
    """Gerçek süreç olarak: yalnızca ZARARSIZ girdiler (günlüğe yazmayanlar)."""

    def calistir(self, stdin):
        return subprocess.run([sys.executable, str(yardimci.BETIKLER / "olay_kancasi.py")], input=stdin,
                              capture_output=True, text=True, encoding="utf-8", timeout=60)

    def test_bozuk_girdi_sifir_cikis_cikti_yok(self):
        for stdin in ("garbage", "", '{"hook_event_name": "Bilinmeyen"}'):
            with self.subTest(stdin=stdin):
                c = self.calistir(stdin)
                self.assertEqual(c.returncode, 0)
                self.assertEqual(c.stdout, "")
                self.assertEqual(c.stderr, "")


if __name__ == "__main__":
    unittest.main()
