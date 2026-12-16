"""Sunumdaki tahminlerin, ölçümlerin ve olayların kaynak kayıtlarla uyumu."""
import csv
import hashlib
import io
import json
import unittest
from xml.etree import ElementTree

from ana_grafik import grafik
from kart_b import KOK, VERI, oku
from v6 import Deney, sonuc


class Belgeler(unittest.TestCase):
    def test_ana_grafik(self):
        svg = (KOK/'docs/ana-test.svg').read_text(encoding='utf-8')
        self.assertEqual(svg, grafik())
        cizgiler = ElementTree.fromstring(svg).findall('.//{http://www.w3.org/2000/svg}polyline')
        self.assertEqual([len(c.attrib['points'].split()) for c in cizgiler], [600, 561])

    @staticmethod
    def panel():
        html = (KOK/'docs/v6/oturum.html').read_text(encoding='utf-8')
        veri, _ = json.JSONDecoder().raw_decode(html.split('const sample=', 1)[1])
        return veri['j'], veri['csv']

    def test_panel_kaynagi(self):
        belge, csv_veri = self.panel()
        ham, _ = oku([VERI/'ham/blok06.csv', VERI/'ham/blok07.csv'])
        ornek = list(csv.DictReader(io.StringIO(csv_veri)))
        self.assertEqual(len(ornek), 1800)
        self.assertEqual(hashlib.sha256(csv_veri.encode()).hexdigest(), belge['csv_sha256'])
        self.assertEqual(hashlib.sha256((KOK/'src/v6.py').read_bytes()).hexdigest(),
                         belge['betik_sha256'])
        for i, r in enumerate(ornek):
            self.assertEqual(int(r['s']), i)
            self.assertEqual((float(r['temp_c']), float(r['rh_pct'])),
                             (float(ham[i][0]), float(ham[i][1])))

    def test_panel_kararlari(self):
        belge, csv_veri = self.panel()
        model = Deney()
        rows = []
        for r in csv.DictReader(io.StringIO(csv_veri)):
            c = model.ekle((float(r['temp_c']), float(r['rh_pct'])))
            for k in ('v4', 'v5', 'v6'):
                if c[k] is None:
                    self.assertEqual(r[k], '')
                else:
                    self.assertAlmostEqual(float(r[k]), c[k], delta=1e-6)
            rows.append(c)
        d = sonuc(rows)
        self.assertEqual(d['olay'], belge['olay'])
        self.assertEqual(d['uyarilar'], belge['uyarilar'])
        self.assertEqual(d['hedef'], 1761)
        self.assertEqual(model.aday.temel.cnn.sayac, 1791)
