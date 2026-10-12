import json
import unittest
from datetime import datetime, timedelta
from unittest import mock

import yardimci
import davet_ayikla as da
import guvenlik

ICS = (
    "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:abc@x\r\nSUMMARY:Haftalık\\, toplantı\r\n"
    "DTSTART;TZID=Europe/Istanbul:20261020T140000\r\nDTEND;TZID=Europe/Istanbul:20261020T150000\r\n"
    "LOCATION:https://us02web.zoom.us/j/1\r\nDESCRIPTION:satir1\\nsatir2 uzun\r\n devam\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"
)


class IcsZamanTest(unittest.TestCase):
    def test_tzid(self):
        self.assertEqual(da.ics_zaman("DTSTART;TZID=Europe/Berlin", "20261020T140000"),
                         ("2026-10-20T14:00:00", "Europe/Berlin"))

    def test_utc(self):
        z, d = da.ics_zaman("DTSTART", "20261020T140000Z")
        self.assertEqual(d, "UTC")
        self.assertTrue(z.startswith("2026-10-20T14:00:00"))

    def test_tum_gun(self):
        self.assertEqual(da.ics_zaman("DTSTART;VALUE=DATE", "20261020"), ("2026-10-20", None))

    def test_dilimsiz_varsayilan(self):
        z, d = da.ics_zaman("DTSTART", "20261020T140000")
        self.assertEqual((z, d), ("2026-10-20T14:00:00", "Europe/Istanbul"))

    def test_bozuk_deger(self):
        with self.assertRaises(ValueError):
            da.ics_zaman("DTSTART", "bozuk")


class IcsCozTest(unittest.TestCase):
    def test_temel(self):
        e = da.ics_coz(ICS)[0]
        self.assertEqual(e["SUMMARY"], "Haftalık, toplantı")
        self.assertEqual(e["UID"], "abc@x")
        self.assertEqual(e["DTSTART"], ("2026-10-20T14:00:00", "Europe/Istanbul"))
        self.assertEqual(e["LOCATION"], "https://us02web.zoom.us/j/1")

    def test_satir_devami(self):
        self.assertEqual(da.ics_coz(ICS)[0]["DESCRIPTION"], "satir1\nsatir2 uzundevam")

    def test_cok_etkinlik_ve_bos(self):
        self.assertEqual(len(da.ics_coz(ICS + ICS)), 2)
        self.assertEqual(da.ics_coz(""), [])

    def test_lf_satir_sonu(self):
        self.assertEqual(len(da.ics_coz(ICS.replace("\r\n", "\n"))), 1)

    def test_bozuk_tarihli_ics_tum_calismayi_cokertmemeli(self):
        bozuk = "BEGIN:VEVENT\nSUMMARY:x\nDTSTART:bozuk\nEND:VEVENT\n"
        try:
            da.ics_coz(bozuk)
        except Exception as h:  # noqa: BLE001
            self.fail(f"bozuk tek .ics tüm betiği çökertir: {type(h).__name__}: {h}")


class SarmalanmisGovdeLinkTest(yardimci.GeciciVeriTest):
    def _coz(self, govde):
        import guvenlik
        sarili = guvenlik.sarmala("o1", govde)
        posta = {"mailler": [{"id": "o1", "kova": "onemli", "konu": "Link", "link": "l", "hesap": "a", "ics": "", "govde": sarili}]}
        (self.veri / "posta").mkdir()
        (self.veri / "posta" / "2026-10-12.json").write_text(json.dumps(posta), encoding="utf-8")
        with mock.patch.object(da, "VERI", self.veri), mock.patch("ortak.VERI", self.veri), \
                mock.patch("sys.argv", ["x", "--tarih", "2026-10-12"]), mock.patch("builtins.print"):
            da.main()
        return json.loads((self.veri / "etkinlik" / "2026-10-12-aday.json").read_text(encoding="utf-8"))

    def test_zoom_linki_sarilmis_govdede_bulunur(self):
        a = self._coz("Katılın: https://us02web.zoom.us/j/123456?pwd=abc\nGörüşürüz")
        self.assertEqual(a[0]["konum"], "https://us02web.zoom.us/j/123456?pwd=abc")

    def test_link_govdenin_son_satirinda_etiket_yapismaz(self):
        a = self._coz("Katılın:\nhttps://us02web.zoom.us/j/123456")
        self.assertEqual(a[0]["konum"], "https://us02web.zoom.us/j/123456")
        self.assertNotIn("guvenilmeyen", a[0]["konum"])
        import guvenlik
        e = dict(a[0], baslangic="2999-01-01")
        self.assertNotIn("izinsiz", guvenlik.etkinlik_dogrula(dict(a[0], baslangic=None), {"o1"})[1])


class MainTest(yardimci.GeciciVeriTest):
    def test_adaylar_dogrulamadan_gecer(self):
        gelecek = (datetime.now() + timedelta(days=4)).strftime("%Y%m%dT%H%M%S")
        ics = ICS.replace("20261020T140000", gelecek).replace("20261020T150000", gelecek)
        posta = {"mailler": [
            {"id": "p1", "kova": "persona", "konu": "Dav", "link": "l", "hesap": "a", "ics": ics, "govde": ""},
            {"id": "s1", "kova": "supheli", "konu": "X", "link": "l", "hesap": "a", "ics": ics, "govde": ""},
            {"id": "b1", "kova": "belirsiz", "konu": "X", "link": "l", "hesap": "a", "ics": ics, "govde": ""},
            {"id": "o1", "kova": "onemli", "konu": "Link", "link": "l", "hesap": "a", "ics": "",
             "govde": "Gel https://us02web.zoom.us/j/99 ve https://evil.com/j/1"},
        ]}
        (self.veri / "posta").mkdir()
        (self.veri / "posta" / "2026-10-12.json").write_text(json.dumps(posta), encoding="utf-8")
        with mock.patch.object(da, "VERI", self.veri), \
                mock.patch("ortak.VERI", self.veri), \
                mock.patch("sys.argv", ["x", "--tarih", "2026-10-12"]), \
                mock.patch("builtins.print"):
            self.assertEqual(da.main(), 0)
        adaylar = json.loads((self.veri / "etkinlik" / "2026-10-12-aday.json").read_text(encoding="utf-8"))
        self.assertEqual({a["mail_id"] for a in adaylar}, {"p1", "o1"})
        p = next(a for a in adaylar if a["mail_id"] == "p1")
        self.assertEqual(p["durum"], "kesin")
        ok, neden = guvenlik.etkinlik_dogrula(p, {"p1"})
        self.assertTrue(ok, neden)
        o = next(a for a in adaylar if a["mail_id"] == "o1")
        self.assertEqual(o["durum"], "saat_belirsiz")
        self.assertEqual(o["konum"], "https://us02web.zoom.us/j/99")


if __name__ == "__main__":
    unittest.main()
