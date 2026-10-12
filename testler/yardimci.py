"""Test ortak yardımcıları: betikler/ yolunu ekler, geçici veri klasörü sağlar."""
import sys
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
BETIKLER = KOK / "betikler"
if str(BETIKLER) not in sys.path:
    sys.path.insert(0, str(BETIKLER))

KURALLAR = {
    "baslangic_tarihi": "2026-10-05",
    "persona_gondericiler": ["softwarepersonayapayzeka31@googlegroups.com", "bilgi@tncgroup.info"],
    "onemli_gondericiler": ["@marun.edu.tr"],
    "onemli_kelimeler": ["toplantı", "deadline", "davet"],
    "gereksiz_kategoriler": ["CATEGORY_PROMOTIONS"],
    "gereksiz_kelimeler": ["unsubscribe", "indirim"],
    "govde_siniri": 2000,
}
KIMLIK_TAMAM = {"authentication-results": "mx.google.com; dkim=pass header.d=googlegroups.com; spf=pass; dmarc=pass"}
PERSONA = "Software Persona <softwarepersonayapayzeka31@googlegroups.com>"


class GeciciVeriTest(unittest.TestCase):
    """Her test için geçici bir 'veri' klasörü açar."""

    def setUp(self):
        self._gecici = tempfile.TemporaryDirectory()
        self.veri = Path(self._gecici.name)
        self.addCleanup(self._gecici.cleanup)
