import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta
from unittest import mock

import yardimci
import takvim_ekle as te


def gelecek(gun=3):
    return (datetime.now() + timedelta(days=gun)).replace(microsecond=0, second=0).isoformat()


def aday(mail_id, baslik="Etkinlik", **ek):
    e = {"baslik": baslik, "baslangic": gelecek(), "bitis": None, "saat_dilimi": "Europe/Istanbul",
         "konum": "", "ical_uid": f"uid-{mail_id}", "aciklama": "a", "mail_id": mail_id, "hesap": "a@gmail.com",
         "durum": "kesin", "kaynak_kova": "persona"}
    e.update(ek)
    return e


class AnahtarTest(unittest.TestCase):
    def test_kararli_ve_20_karakter(self):
        e = aday("m1")
        self.assertEqual(te.anahtar_uret(e), te.anahtar_uret(dict(e)))
        self.assertEqual(len(te.anahtar_uret(e)), 20)

    def test_farkli_etkinlik_farkli_anahtar(self):
        self.assertNotEqual(te.anahtar_uret(aday("m1")), te.anahtar_uret(aday("m1", baslik="Başka")))
        self.assertNotEqual(te.anahtar_uret(aday("m1")), te.anahtar_uret(aday("m2")))

    def test_uid_none(self):
        e = aday("m1", ical_uid=None)
        self.assertEqual(len(te.anahtar_uret(e)), 20)


class BitisTest(unittest.TestCase):
    def test_bitis_varsa_aynen(self):
        self.assertEqual(te.bitis_hesapla({"baslangic": "2026-10-20T10:00:00", "bitis": "2026-10-20T12:00:00"}),
                         "2026-10-20T12:00:00")

    def test_saatlik_varsayilan_1_saat(self):
        self.assertEqual(te.bitis_hesapla({"baslangic": "2026-10-20T10:00:00"}), "2026-10-20T11:00:00")

    def test_tum_gun_ertesi_gun(self):
        self.assertEqual(te.bitis_hesapla({"baslangic": "2026-10-31"}), "2026-11-01")

    def test_yil_sonu_gecisi(self):
        self.assertEqual(te.bitis_hesapla({"baslangic": "2026-12-31T23:30:00"}), "2027-01-01T00:30:00")

    def test_tz_li_baslangic(self):
        self.assertEqual(te.bitis_hesapla({"baslangic": "2026-10-20T10:00:00+00:00"}), "2026-10-20T11:00:00+00:00")

    def test_bitis_none(self):
        self.assertEqual(te.bitis_hesapla({"baslangic": "2026-10-20T10:00:00", "bitis": None}), "2026-10-20T11:00:00")

    def test_zaman_alani(self):
        self.assertEqual(te.zaman_alani("2026-10-20", None), {"date": "2026-10-20"})
        self.assertEqual(te.zaman_alani("2026-10-20T10:00:00", "Europe/Istanbul"),
                         {"dateTime": "2026-10-20T10:00:00", "timeZone": "Europe/Istanbul"})
        self.assertEqual(te.zaman_alani("2026-10-20T10:00:00+00:00", "UTC"), {"dateTime": "2026-10-20T10:00:00+00:00"})


class DenemeAkisiTest(yardimci.GeciciVeriTest):
    def _hazirla(self, adaylar, mailler):
        (self.veri / "posta").mkdir()
        (self.veri / "etkinlik").mkdir()
        (self.veri / "posta" / f"{date.today().isoformat()}.json").write_text(
            json.dumps({"mailler": mailler}), encoding="utf-8")
        yol = self.veri / "etkinlik" / "aday.json"
        yol.write_text(json.dumps(adaylar), encoding="utf-8")
        return yol

    def _calistir(self, yol):
        cikti = io.StringIO()
        with mock.patch.object(te, "VERI", self.veri), \
                mock.patch.object(te, "ONAY_DOSYASI", self.veri / "etkinlik" / "onay_bekleyen.json"), \
                mock.patch("ortak.VERI", self.veri), \
                mock.patch.object(te, "servis_al", side_effect=AssertionError("deneme modunda Google çağrılamaz")), \
                mock.patch("sys.argv", ["takvim_ekle.py", str(yol), "--deneme"]), \
                redirect_stdout(cikti):
            kod = te.main()
        return kod, cikti.getvalue()

    def test_deneme_akisi(self):
        mailler = [{"id": "p1", "kova": "persona"}, {"id": "o1", "kova": "onemli"}, {"id": "s1", "kova": "supheli"}]
        adaylar = [
            aday("p1", baslik="Persona etkinliği"),
            aday("o1", baslik="Önemli etkinlik", kaynak_kova="persona"),  # LLM persona diyor ama gerçek kova onemli
            aday("s1", baslik="Şüpheli etkinlik", kaynak_kova="persona"),
            aday("yok", baslik="Hayalet mail"),
            aday("p1", baslik="Kötü alan", komut="rm"),
            aday("p1", baslik="Kötü link", konum="https://evil.com/x"),
            aday("p1", baslik="İki yıl sonra", baslangic=gelecek(730)),
            {**aday("p1", baslik="Saatsiz"), "baslangic": None},
        ]
        yol = self._hazirla(adaylar, mailler)
        kod, cikti = self._calistir(yol)
        self.assertEqual(kod, 0)
        self.assertIn("[deneme] otomatik eklenecek: Persona etkinliği", cikti)
        self.assertNotIn("otomatik eklenecek: Önemli", cikti)      # kova veriden okunur, LLM iddiası ezilir
        self.assertNotIn("otomatik eklenecek: Şüpheli", cikti)
        self.assertIn("Onay bekleyen: 1", cikti)                  # yalnızca 'onemli' etkinlik
        for baslik in ("Şüpheli etkinlik", "Hayalet mail", "Kötü alan", "Kötü link", "İki yıl sonra"):
            self.assertIn(baslik, cikti)                            # reddedilenler raporlanır
        # deneme: hiçbir dosya yazılmaz
        self.assertFalse((self.veri / "etkinlik" / "onay_bekleyen.json").exists())
        self.assertFalse(list((self.veri / "etkinlik").glob("*-sonuc.json")))

    def test_varsayilan_girdi_ve_sonuc_adi(self):
        bugun = date.today().isoformat()
        (self.veri / "ajan" / "posta").mkdir(parents=True)
        (self.veri / "posta").mkdir()
        (self.veri / "etkinlik").mkdir()
        (self.veri / "posta" / f"{bugun}.json").write_text(json.dumps({"mailler": [{"id": "o1", "kova": "onemli"}]}), encoding="utf-8")
        (self.veri / "ajan" / "posta" / f"{bugun}-etkinlik.json").write_text(json.dumps([aday("o1", baslik="Varsayılan yol")]), encoding="utf-8")
        with mock.patch.object(te, "VERI", self.veri), mock.patch("ortak.VERI", self.veri), \
                mock.patch.object(te, "ONAY_DOSYASI", self.veri / "etkinlik" / "onay_bekleyen.json"), \
                mock.patch.object(te, "servis_al", side_effect=AssertionError), \
                mock.patch("sys.argv", ["t"]), redirect_stdout(io.StringIO()) as c:
            te.main()
        self.assertIn("Onay bekleyen: 1", c.getvalue())
        sonuc = json.loads((self.veri / "etkinlik" / f"{bugun}-sonuc.json").read_text(encoding="utf-8"))
        self.assertEqual(sonuc["onay_bekleyen"][0]["baslik"], "Varsayılan yol")

    def test_ozel_dosya_adi_sonuc_adini_degistirmez(self):
        bugun = date.today().isoformat()
        (self.veri / "etkinlik").mkdir()
        (self.veri / "posta").mkdir()
        (self.veri / "posta" / f"{bugun}.json").write_text(json.dumps({"mailler": [{"id": "o1", "kova": "onemli"}]}), encoding="utf-8")
        yol = self.veri / "etkinlik" / f"{bugun}-aday.json"
        yol.write_text(json.dumps([aday("o1")]), encoding="utf-8")
        with mock.patch.object(te, "VERI", self.veri), mock.patch("ortak.VERI", self.veri), \
                mock.patch.object(te, "ONAY_DOSYASI", self.veri / "etkinlik" / "onay_bekleyen.json"), \
                mock.patch("sys.argv", ["t", str(yol)]), redirect_stdout(io.StringIO()):
            te.main()
        self.assertTrue((self.veri / "etkinlik" / f"{bugun}-sonuc.json").exists())
        self.assertFalse((self.veri / "etkinlik" / f"{bugun}-aday-sonuc.json").exists())

    def test_dosya_yoksa_atlanir(self):
        with mock.patch.object(te, "VERI", self.veri), mock.patch("sys.argv", ["x", str(self.veri / "yok.json")]), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(te.main(), 0)

    def test_gercek_modda_bile_silme_kodu_yok(self):
        import re
        kaynak = (yardimci.BETIKLER / "takvim_ekle.py").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"events\(\)\s*\.\s*(delete|update|patch|move|clear)\(", kaynak))
        self.assertIsNone(re.search(r"calendars\(\)|calendarList\(\)|acl\(\)", kaynak))


class EkleAyniSaatTest(unittest.TestCase):
    """ekle(): aynı başlangıç saatinde asistan_anahtar taşıyan etkinlik varsa insert çağrılmaz."""

    def servis(self, ayni_saat_items):
        servis = mock.MagicMock()
        # 1. çağrı: anahtar sorgusu (yok), 2. çağrı: aynı saat sorgusu
        servis.events.return_value.list.return_value.execute.side_effect = [{"items": []}, {"items": ayni_saat_items}]
        servis.events.return_value.insert.return_value.execute.return_value = {"htmlLink": "http://l"}
        return servis

    def calistir(self, servis):
        with redirect_stdout(io.StringIO()):
            return te.ekle(servis, aday("m1", baslangic="2026-11-05T18:00:00"))

    def test_ayni_saatte_asistan_etkinligi_varsa_insert_yok(self):
        servis = self.servis([{"start": {"dateTime": "2026-11-05T18:00:00+03:00"},
                               "extendedProperties": {"private": {"asistan_anahtar": "baska"}}}])
        self.assertIsNone(self.calistir(servis))
        servis.events.return_value.insert.assert_not_called()

    def test_cakisan_ama_baslangici_farkli_asistan_etkinligi_engellemez(self):
        # Tüm gün veya daha erken başlayan uzun asistan etkinliği yeni etkinliği ENGELLEMEMELİ
        servis = self.servis([{"start": {"date": "2026-11-05"}, "extendedProperties": {"private": {"asistan_anahtar": "a"}}},
                              {"start": {"dateTime": "2026-11-05T17:00:00+03:00"},
                               "extendedProperties": {"private": {"asistan_anahtar": "b"}}}])
        self.assertIsNotNone(self.calistir(servis))
        servis.events.return_value.insert.assert_called_once()

    def test_ayni_saatte_asistansiz_etkinlik_varsa_insert_cagrilir(self):
        servis = self.servis([{"summary": "kişisel"}, {"extendedProperties": {"private": {}}}])
        sonuc = self.calistir(servis)
        servis.events.return_value.insert.assert_called_once()
        self.assertEqual(sonuc["baslik"], "Etkinlik")

    def test_ayni_saatte_hic_etkinlik_yoksa_insert_cagrilir(self):
        servis = self.servis([])
        self.assertIsNotNone(self.calistir(servis))
        servis.events.return_value.insert.assert_called_once()


if __name__ == "__main__":
    unittest.main()
