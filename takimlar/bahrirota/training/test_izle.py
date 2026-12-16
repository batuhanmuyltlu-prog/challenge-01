"""Canlı akış ile değerlendirme aynı zaman mantığını izlemeli."""
from pathlib import Path
import sys
import tempfile
import unittest
from statistics import fmean
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from izle import Takip, Sistem, degerlendir, karsilastir, modeller, KOK, csv_oku
from ufuk import uzun, YONTEM
from rapor import uret


class IzlemeTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ag = modeller()
        cls.v = csv_oku(KOK/'training/dogrulama.csv')

    def test_hizalama(self):
        t = Takip(self.ag)
        for i,y in enumerate(self.v):
            t.ekle(y)
            for h in (1,30,60):
                self.assertEqual(t.hatalar[h][0],max(0,i-8-h))

    def test_bagimsiz_hata(self):
        e = degerlendir(self.ag,self.v)['ek_metrikler']
        for h,k in [(30,0),(60,2)]:
            a = [uzun(self.ag[1],self.v[i-9:i+1]) for i in range(9,len(self.v)-h)]
            for j,ad in enumerate(['c','rh']):
                hata=fmean(abs(p[k+j]-y[j]) for p,y in zip(a,self.v[9+h:]))
                self.assertAlmostEqual(hata,e[f'v2_{h}_{ad}'])

    def test_secim(self):
        sonuclar=karsilastir(self.ag[1],self.v)
        for j,ad in enumerate(self.ag[1]['secim']):
            self.assertAlmostEqual(sonuclar['secim'][j],sonuclar[ad][j])
            self.assertEqual(ad,min(YONTEM,key=lambda a:sonuclar[a][j]))

    def test_az_veri(self):
        with self.assertRaises(ValueError):
            degerlendir(self.ag,self.v[:69])
        self.assertEqual(degerlendir(self.ag,self.v[:70])['ek_metrikler']['n_60'],1)

    def test_telemetri(self):
        with tempfile.TemporaryDirectory() as d:
            kok=Path(d)
            self.assertEqual(Sistem(kok).oku(),(None,None,None))
            p=kok/'proc'
            p.mkdir()
            z=kok/'sys/class/thermal/thermal_zone0'
            z.mkdir(parents=True)
            (z/'temp').write_text('38250')
            (p/'meminfo').write_text('MemTotal: 200 kB\nMemAvailable: 160 kB\n')
            (p/'stat').write_text('cpu 20 0 0 80 0 0 0 0')
            a=Sistem(kok)
            self.assertIsNone(a.oku()[1])
            (p/'stat').write_text('cpu 60 0 0 140 0 0 0 0')
            t,cpu,ram=a.oku()
            self.assertEqual(t,38.25)
            self.assertEqual(cpu,40)
            self.assertAlmostEqual(ram,20)

    def test_uyari(self):
        # Sadece kontrol mantığı için yapay birim testi. Başarım ölçümüne katılmaz.
        t=Takip(self.ag)
        for _ in range(30):
            t.ekle((30.,40.))
        for _ in range(5):
            t.ekle((30.3,40.))
        self.assertEqual(t.durum,'Isınma eğilimi')
        self.assertGreater(t.sayi,0)

    def test_rapor(self):
        s=uret(self.v)
        self.assertNotIn('/*VERI*/[]',s)
        self.assertNotIn('/*SECIM*/[]',s)
        self.assertIn('KAYIT TEKRARI',s)
        self.assertNotIn('https://',s)


if __name__=='__main__':
    unittest.main()
