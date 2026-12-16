import unittest
import json
import tempfile
from unittest.mock import patch
from pathlib import Path
from kart_b import KOK, csv_oku
from v5 import Aday, Faz, ozet, canli, esle
from v5_egit import egit


class V5Test(unittest.TestCase):
    def test_egitim(self):
        w = json.loads((KOK/'model/v5.json').read_text())
        self.assertEqual(w['pencere'],6096)
        a = egit()
        for ad in ('duzeltme','yalniz_donem'):
            for x,y in zip(a[ad],w[ad],strict=True):
                self.assertAlmostEqual(x,y,places=7)

    def test_donem(self):
        f = Faz(122)
        for i in (10,131,373,418):
            f.ekle(i,True)
        self.assertEqual(f.p,121)
        f.ekle(519,False)
        self.assertTrue(f.zamanlayici())
        f.ekle(640,False)
        self.assertTrue(f.zamanlayici())

    def test_akista_bant(self):
        a=Aday()
        v=csv_oku(KOK/'test-seti/olcumler.csv')
        r=[a.ekle(y) for y in v[:135]]
        self.assertTrue(all(x['v5'] is None for x in r[:9]))
        self.assertIsNone(r[38]['gerceklesen'])
        self.assertAlmostEqual(r[39]['gerceklesen'][0],abs(r[9]['v5']-v[39][0]))
        self.assertIsNone(r[97]['bant'])
        self.assertEqual(r[98]['bant'],sorted(x['gerceklesen'][0] for x in r[39:99])[53])
        self.assertEqual(ozet(r)['hedef'],96)
        self.assertEqual(ozet(r)['bant_n'],7)

    def test_sabit(self):
        m=Aday()
        d=ozet([m.ekle((34.,45.)) for i in range(230)])
        self.assertEqual(d['uyarilar']['uyari']['fp'],0)
        self.assertIsNone(d['uyarilar']['uyari']['f1'])

    def test_yarim_pencere(self):
        d=esle([10,50,90],[40],100)
        self.assertEqual([d[k] for k in ('tp','fp','fn','acik')],[1,1,0,1])

    def test_canli_dosya(self):
        with tempfile.TemporaryDirectory() as klasor:
            p=Path(klasor)/'sensor.csv'
            with patch('v5.sensor',return_value=lambda:(32.,42.)),patch('v5.Sistem.oku',return_value=(None,None,None)),patch('v5.time.sleep'),patch('builtins.print'):
                o=canli(Aday(),40,p)
                self.assertEqual(o['hedef'],1)
                self.assertEqual(csv_oku(p),[(32.,42.)]*40)
                with self.assertRaises(FileExistsError):
                    o=canli(Aday(),40,p)
                self.assertEqual(o['hedef'],1)
