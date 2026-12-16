"""Takım klasöründe python3 -B training/test_iklim.py ile çalıştırın."""
import json
import tempfile
import unittest
from pathlib import Path

from egit import egit
from iklim import KOK, csv_oku, degerlendir, kontrol, sapma, tahmin
from unittest.mock import patch
import iklim


class ModelTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = json.loads((KOK/'model/iklim.json').read_text())
        cls.egitim = csv_oku(KOK/'training/egitim.csv')
        cls.test = csv_oku(KOK/'docs/ilk80/olcumler.csv')

    def test_egitim_tekrari(self):
        m = egit(self.egitim)
        self.assertEqual((m['egitim'], m['kalibrasyon']), (120, 40))
        for i in range(10, len(self.test)):
            a, b = [tahmin(v, self.test[i-10:i]) for v in (m, self.model)]
            for x, y in zip(a, b):
                self.assertAlmostEqual(x, y, places=9)

    def test_kalibrasyon_agirliklari_degistirmez(self):
        m = egit(self.egitim[:120] + self.egitim[:40])
        self.assertEqual(m['agirlik'], egit(self.egitim)['agirlik'])

    def test_sadece_gecmis(self):
        with patch.object(iklim, 'tahmin', wraps=tahmin) as fn:
            s = degerlendir(self.model, self.test)
            self.assertEqual(s['ornek_sayisi'], 70)
            self.assertEqual(fn.call_count, 70)
            for i, c in enumerate(fn.call_args_list):
                self.assertEqual(c.args[1], self.test[i:i+10])
        self.assertAlmostEqual(s['metrik_degeri'], 0.011297836, places=8)
        self.assertAlmostEqual(s['ek_metrikler']['nem_mae_puan'], 0.017997331, places=8)

    def test_sapma(self):
        self.assertEqual(sapma(self.model, (25, 40), (25, 40))[0], 0)
        oran, kanal = sapma(self.model, (25, 41), (25, 40))
        self.assertGreater(oran, 1)
        self.assertEqual(kanal, 'nem')

    def test_gecersiz_girdi(self):
        for ornek in [(float("nan"), 30), (30, -1), (22, 101)]:
            with self.assertRaises(ValueError):
                kontrol(*ornek)
        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor)/'kisa.csv'
            for s in [list(range(10)), [0, 2] + list(range(3, 15))]:
                yol.write_text('s,temp_c,rh_pct\n' + ''.join(f'{i},24,30\n' for i in s))
                with self.assertRaises(ValueError):
                    csv_oku(yol)


if __name__ == '__main__':
    unittest.main()
