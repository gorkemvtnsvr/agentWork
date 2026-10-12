import json
import unittest
from unittest import mock

import yardimci
import ortak
import posta_hazirla as ph

T = "2026-10-12"


def mail(id_, kova, govde="gövde", **ek):
    m = {"hesap": "a@gmail.com", "id": id_, "kimden": "x@y.com", "konu": f"konu-{id_}", "tarih": "2026-10-12",
         "kova": kova, "govde": govde, "link": ""}
    m.update(ek)
    return m


class PostaHazirlaTest(yardimci.GeciciVeriTest):
    def setUp(self):
        super().setUp()
        for hedef in (ph, ortak):
            yama = mock.patch.object(hedef, "VERI", self.veri)
            yama.start()
            self.addCleanup(yama.stop)
        (self.veri / "posta").mkdir()
        (self.veri / "ajan" / "posta").mkdir(parents=True)
        (self.veri / "etkinlik").mkdir()

    def posta_yaz(self, mailler):
        (self.veri / "posta" / f"{T}.json").write_text(json.dumps({"mailler": mailler}), encoding="utf-8")

    def eleme_yaz(self, icerik):
        yol = self.veri / "ajan" / "posta" / f"{T}-eleme.json"
        yol.write_text(icerik if isinstance(icerik, str) else json.dumps(icerik), encoding="utf-8")

    def analiz(self):
        ph.analiz_girdisi(T)
        return json.loads((self.veri / "posta" / f"{T}-analiz-girdi.json").read_text(encoding="utf-8"))

    def idler(self, g):
        return {m["id"] for m in g["mailler"]}

    def karma(self):
        self.posta_yaz([mail("p", "persona"), mail("o", "onemli"), mail("b1", "belirsiz"), mail("b2", "belirsiz"),
                        mail("b3", "belirsiz"), mail("s", "supheli", "GİZLİ-GÖVDE"), mail("g", "gereksiz")])

    # --- eleme girdisi
    def test_eleme_yalnizca_belirsiz_ve_600_karakter(self):
        self.posta_yaz([mail("p", "persona"), mail("b1", "belirsiz", "a" * 1000), mail("s", "supheli"),
                        mail("b2", "belirsiz", "kısa")])
        self.assertEqual(ph.eleme_girdisi(T), 2)
        girdi = json.loads((self.veri / "posta" / f"{T}-eleme-girdi.json").read_text(encoding="utf-8"))
        self.assertEqual([g["id"] for g in girdi], ["b1", "b2"])
        self.assertEqual(len(girdi[0]["ozet"]), 600)
        self.assertEqual(set(girdi[0]), {"id", "kimden", "konu", "ozet"})

    def test_eleme_posta_yoksa_bos(self):
        self.assertEqual(ph.eleme_girdisi(T), 0)

    # --- analiz girdisi
    def test_eleme_dosyasi_yoksa_belirsizler_bekliyor(self):
        self.karma()
        self.assertEqual(ph.analiz_girdisi(T), (2, 3))  # 2 kesin, 3 elemeyi bekliyor
        g = self.analiz()
        self.assertEqual(self.idler(g), {"p", "o", "b1", "b2", "b3"})
        eleme = {m["id"]: m["eleme"] for m in g["mailler"]}
        self.assertEqual(eleme["b1"], "bekliyor")
        self.assertIsNone(eleme["p"])

    def test_eleme_varsa_yalniz_onemli_etkinlik(self):
        self.karma()
        self.eleme_yaz([{"id": "b1", "etiket": "onemli"}, {"id": "b2", "etiket": "etkinlik"},
                        {"id": "b3", "etiket": "onemsiz"}])
        self.assertEqual(self.idler(self.analiz()), {"p", "o", "b1", "b2"})

    def test_bilinmeyen_id_ve_gecersiz_etiket_yok_sayilir(self):
        self.karma()
        self.eleme_yaz([{"id": "hayali", "etiket": "onemli"}, {"id": "b1", "etiket": "cok-onemli"},
                        {"id": "b2", "etiket": "onemli"}, "bozuk-oge", {"etiket": "onemli"}])
        self.assertEqual(self.idler(self.analiz()), {"p", "o", "b2"})

    def test_eleme_etiketi_supheli_ve_gereksizi_sokmaz(self):
        self.karma()
        self.eleme_yaz([{"id": "s", "etiket": "onemli"}, {"id": "g", "etiket": "etkinlik"}])
        self.assertEqual(self.idler(self.analiz()), {"p", "o"})

    def test_bozuk_json_cokertmez(self):
        self.karma()
        self.eleme_yaz("{bozuk json,,")  # dosya var ama okunamıyor: belirsizler girmez, persona/önemli girer
        self.assertEqual(self.idler(self.analiz()), {"p", "o"})

    def test_supheli_ve_gereksiz_girmez_supheli_yalniz_sayi(self):
        self.posta_yaz([mail("p", "persona"), mail("s1", "supheli", "GİZLİ-GÖVDE"), mail("s2", "supheli"),
                        mail("g", "gereksiz")])
        g = self.analiz()
        self.assertEqual(self.idler(g), {"p"})
        self.assertEqual(g["supheli_sayisi"], 2)
        ham = (self.veri / "posta" / f"{T}-analiz-girdi.json").read_text(encoding="utf-8")
        self.assertNotIn("GİZLİ-GÖVDE", ham)
        self.assertNotIn("s1", ham)

    def test_aday_etkinlikler_yalniz_secilenlere(self):
        self.karma()
        self.eleme_yaz([{"id": "b1", "etiket": "etkinlik"}, {"id": "b2", "etiket": "onemsiz"}])
        adaylar = [{"mail_id": i, "baslik": i} for i in ("p", "b1", "b2", "s", "g", "hayali")] + [{"baslik": "idsiz"}]
        (self.veri / "etkinlik" / f"{T}-aday.json").write_text(json.dumps(adaylar), encoding="utf-8")
        self.assertEqual({a["mail_id"] for a in self.analiz()["aday_etkinlikler"]}, {"p", "b1"})

    def test_aday_dosyasi_yoksa_bos_liste(self):
        self.karma()
        self.assertEqual(self.analiz()["aday_etkinlikler"], [])

    def test_posta_yoksa_sifir(self):
        self.assertEqual(ph.analiz_girdisi(T), (0, 0))

    def test_analiz_girdisine_talimat_sinifi_eklenir(self):
        self.posta_yaz([mail("p", "persona", talimat={"sinif": "talep", "kalip": ["deadline"]}),
                        mail("o", "onemli", talimat={"sinif": "zararli", "kalip": []}),
                        mail("q", "persona")])  # eski veri: alan yok
        girdi = {m["id"]: m for m in self.analiz()["mailler"]}
        self.assertEqual(girdi["p"]["talimat"], "talep")
        self.assertEqual(girdi["o"]["talimat"], "zararli")
        self.assertEqual(girdi["q"]["talimat"], "yok")
        self.assertNotIn("deadline", json.dumps(girdi, ensure_ascii=False).replace("konu-", ""))  # kalıp metni taşınmaz

    def test_talimat_alani_bos_veya_bozuksa_yok(self):
        self.posta_yaz([mail("p", "persona", talimat=None), mail("o", "onemli", talimat={})])
        girdi = {m["id"]: m for m in self.analiz()["mailler"]}
        self.assertEqual({girdi["p"]["talimat"], girdi["o"]["talimat"]}, {"yok"})

if __name__ == "__main__":
    unittest.main()
