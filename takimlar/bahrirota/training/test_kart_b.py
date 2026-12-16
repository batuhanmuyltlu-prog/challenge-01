import json
import tempfile
import unittest
from pathlib import Path

from kart_b import oku, kaydet, csv_oku, VERI, dogrula
from uyum_deneyi import Yerel, puan


class KartBTest(unittest.TestCase):
    def test_ilk_blok(self):
        dogrula(VERI / 'aday.sha256')
        v, gec = oku([VERI/'ham/blok01.csv'])
        self.assertEqual(len(gec),1000)
        self.assertEqual(v[0][3],'')
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'ornek.csv'
            kaydet(p,v)
            self.assertEqual(len(csv_oku(p)),1000)
            import hashlib
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),
                             json.loads((VERI/'prova.json').read_text())['test_sha256'])

    def test_eksik_ve_tekrar(self):
        f = VERI/'ham/blok01.csv'
        with self.assertRaises(ValueError):
            oku([f,f])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'kesik.csv'
            p.write_text(f.read_text().splitlines()[0]+'\n')
            with self.assertRaises(ValueError):
                oku([p])

    def test_baslangic(self):
        m = Yerel(122)
        r = dict(olcum=(37.,15.),tahmin=(0,0,37.08),artis=False,fark=.08,oy=7,uyari=False)
        anlar = [i for i in range(50) if m.ekle(dict(r,s=i))[1]]
        self.assertEqual(anlar,[2,33])
        self.assertFalse(m.ekle(dict(r,s=50,artis=True))[1])

    def test_olaysiz(self):
        s = puan([10,45],[],60)
        self.assertIsNone(s['f1'])
        self.assertEqual((s['karsiliksiz'],s['bekleyen']),(1,1))

    def test_eslesme(self):
        s = puan([5,45,80],[35,78],100)
        self.assertEqual(s['f1'],.5)
        self.assertEqual(s['on_sure_sn'],30)
