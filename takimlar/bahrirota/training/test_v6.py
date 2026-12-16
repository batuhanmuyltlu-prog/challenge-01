import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from kart_b import KOK, dogrula, csv_oku
from v6 import Deney, canli, sonuc, tekrar
from v6_stres import yapay, birlestir
from v5 import Aday


class V6Test(unittest.TestCase):
    def test_kilit(self):
        dogrula(KOK/'docs/v6/kilit.sha256')

    def test_tek_gecis(self):
        x = csv_oku(KOK/'test-seti/olcumler.csv')[:140]
        m, eski = Deney(), Aday()
        rows = [m.ekle(y) for y in x]
        self.assertEqual(m.aday.temel.cnn.sayac, len(x)-9)
        for r,y in zip(rows,x):
            for k,v in eski.ekle(y).items():
                self.assertEqual(r[k],v)
        self.assertTrue(all(r['v6'] is None for r in rows[:9]))
        self.assertEqual(sonuc(rows[:40])['hedef'],1)
        self.assertAlmostEqual(sonuc(rows[:40])['mae']['v6'],abs(rows[9]['v6']-x[39][0]))
        self.assertTrue(rows[89]['v6_uyari'])

    def test_sakin(self):
        m = Deney()
        rows = [m.ekle(y) for y in yapay('Tek basamak',17,350)]
        self.assertEqual(rows[220]['durum'],'sakin')
        self.assertEqual(rows[220]['v6'],rows[220]['medyan'])
        self.assertEqual(sonuc(rows)['uyarilar']['v6_uyari']['fp'],0)

    def test_ritim(self):
        m = Deney()
        f = m.aday.faz
        for i in [15,137,381]:
            f.ekle(i, True)
        self.assertEqual(m.ritim(), ('düzenli',None))
        f.ekle(471,True)
        self.assertEqual(m.ritim(), ('düzensiz',None))
        f.ekle(559,True)
        self.assertEqual(m.ritim(), ('yeni ritim',89))
        f.ekle(681,True)
        self.assertEqual(m.ritim(), ('düzenli',None))

    def test_yeni_tahmin(self):
        m = Deney()
        rows = [m.ekle(y) for y in yapay('Periyot değişiyor',17)]
        aktif = [r for r in rows if r['durum']=='yeni ritim']
        self.assertTrue(any(r['v6_uyari'] for r in aktif))
        for r in aktif:
            i,p = r['s'],r['yeni_p']
            self.assertLess(i+30-p,i)
            self.assertAlmostEqual(r['v6'],rows[i+30-p]['medyan']+
                                   r['medyan']-rows[i-p]['medyan'])

    def test_kayit(self):
        with tempfile.TemporaryDirectory() as klasor:
            p = Path(klasor)/'deney.csv'
            saat = [0]+[i for i in range(45) for _ in range(2)]
            with patch('v6.sensor', return_value=lambda:(28.012345678,41.)), \
                 patch('v6.Sistem.oku',return_value=(None,None,None)), \
                 patch('v6.time.monotonic',side_effect=saat),patch('v6.time.sleep'),patch('builtins.print'):
                d = canli(Deney(),45,p)
                self.assertEqual(d['hedef'],6)
                self.assertEqual(csv_oku(p)[0][0],28.012346)
                self.assertEqual(tekrar(Deney(),p,True)['mae'],d['mae'])
                with self.assertRaises(FileExistsError):
                    canli(Deney(),45,p)
                p.write_text(p.read_text()+'\n')
                with self.assertRaises(ValueError):
                    tekrar(Deney(),p,True)

    def test_kesinti(self):
        with tempfile.TemporaryDirectory() as klasor:
            p = Path(klasor)/'deney.csv'
            with patch('v6.sensor',return_value=lambda:(28.,40.)),patch('builtins.print'), \
                 patch('v6.time.monotonic',side_effect=[0,0,0,1,1.7]),patch('v6.time.sleep'):
                with self.assertRaises(RuntimeError):
                    canli(Deney(),45,p)
                self.assertEqual(len(p.read_text().splitlines()),2)
                self.assertFalse(Path(str(p)+'.json').exists())

    def test_rapor(self):
        d = json.loads((KOK/'docs/v6/sonuclar.json').read_text())
        self.assertEqual(birlestir(list(d['ayrinti']['kart'].values())),d['kart']['Toplam'])
        for ad,ds in d['ayrinti']['yapay'].items():
            self.assertEqual(birlestir(ds),d['yapay'][ad])
            self.assertEqual(len(ds),len(d['tohum']))
            for r in ds:
                for u in r['uyarilar'].values():
                    self.assertEqual(u['tp']+u['fn'],len(r['olay']))
