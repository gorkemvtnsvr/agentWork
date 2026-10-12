import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import yardimci
import token_kullanim as tk


def kayit(mid, zaman, model="claude-opus", giris=100, cikis=50, yaz=10, oku=40, arac=None):
    icerik = [{"type": "tool_use", "name": arac}] if arac else [{"type": "text", "text": "x"}]
    return {"type": "assistant", "timestamp": zaman,
            "message": {"id": mid, "model": model, "content": icerik,
                        "usage": {"input_tokens": giris, "output_tokens": cikis,
                                  "cache_creation_input_tokens": yaz, "cache_read_input_tokens": oku}}}


class TokenKullanimTest(yardimci.GeciciVeriTest):
    def _calistir(self, dosyalar, tarih="2026-10-12"):
        klasor = self.veri / "kayitlar"
        for ad, satirlar in dosyalar.items():
            yol = klasor / ad
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text("\n".join(s if isinstance(s, str) else json.dumps(s) for s in satirlar), encoding="utf-8")
        with mock.patch.object(tk, "proje_klasoru", return_value=klasor), mock.patch("ortak.VERI", self.veri), \
                mock.patch("sys.argv", ["t", "--tarih", tarih]), redirect_stdout(io.StringIO()) as c:
            kod = tk.main()
        return kod, c.getvalue()

    def _ozet(self, tarih="2026-10-12"):
        return json.loads((self.veri / "kullanim" / f"{tarih}.json").read_text(encoding="utf-8"))

    def test_toplam_tekrar_ve_bozuk_satir(self):
        d = {"abcd1234.jsonl": [
            kayit("m1", "2026-10-12T08:00:00Z"),
            kayit("m1", "2026-10-12T08:00:01Z", cikis=60),   # akış tekrarı: son kayıt geçerli
            kayit("m2", "2026-10-12T09:00:00Z", model="claude-haiku", arac="Bash"),
            kayit("m3", "2026-10-11T09:00:00Z"),               # başka gün
            "bozuk{json", "", {"type": "user", "timestamp": "2026-10-12T08:00:00Z"},
        ]}
        kod, _ = self._calistir(d)
        self.assertEqual(kod, 0)
        o = self._ozet()
        self.assertEqual(o["mesaj_sayisi"], 2)
        self.assertEqual(o["toplam"]["output_tokens"], 60 + 50)
        self.assertEqual(o["toplam"]["input_tokens"], 200)
        self.assertEqual(set(o["model_bazli"]), {"claude-opus", "claude-haiku"})
        self.assertEqual(o["arac_cagrilari"], {"oturum:abcd1234 → Bash": 1})
        self.assertAlmostEqual(o["onbellek_isabet_orani"], 80 / (200 + 20 + 80), places=3)

    def test_alt_ajan_ayrimi(self):
        d = {"s1/subagents/agent-x.jsonl": [kayit("a1", "2026-10-12T08:00:00Z")]}
        self._calistir(d)
        self.assertIn("alt-ajan:agent-x", self._ozet()["kaynak_bazli"])

    def test_kayit_yoksa_dosya_yazmaz(self):
        kod, cikti = self._calistir({"x.jsonl": [kayit("m1", "2026-10-10T00:00:00Z")]})
        self.assertEqual(kod, 0)
        self.assertIn("için kayıt yok", cikti)
        self.assertFalse((self.veri / "kullanim").exists())

    def test_usage_eksik_alanlar_none(self):
        k = kayit("m1", "2026-10-12T08:00:00Z")
        k["message"]["usage"]["cache_read_input_tokens"] = None
        self._calistir({"x.jsonl": [k]})
        self.assertEqual(self._ozet()["toplam"]["cache_read_input_tokens"], 0)

    def test_proje_klasoru_yok(self):
        with mock.patch.object(tk, "proje_klasoru", return_value=self.veri / "yok"), \
                mock.patch("sys.argv", ["t"]), redirect_stdout(io.StringIO()):
            self.assertEqual(tk.main(), 0)

    def test_proje_klasoru_ad_bicimi(self):
        self.assertIn(".claude", str(tk.proje_klasoru()))
        self.assertNotIn(":", tk.proje_klasoru().name)


if __name__ == "__main__":
    unittest.main()
