import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from evre_egit import egit
from kiyas import kiyas
from telemetri import karsilastir
from izle import KOK,modeller,Takip,csv_oku,degerlendir


class EvreTestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=modeller()
        cls.v=csv_oku(KOK/'docs/canli180/olcumler.csv')

    def test_egitim(self):
        self.assertEqual(egit(),self.m[3])
        self.assertEqual(len(self.m[3]['x']),sum(n-59 for n in (160,120,420)))

    def test_bagimsiz_kiyas(self):
        k=kiyas(self.v)
        e=degerlendir(self.m,self.v)['ek_metrikler']
        for ad in ['v2','v3','son']:
            self.assertAlmostEqual(e[ad+'_30_c'],k['mae'][ad])
        self.assertAlmostEqual(e['mae_30_c'],k['mae']['v4'])
        self.assertEqual(e['eslesen'],len(k['olaylar']['v4']['eslesme']))

    def test_durum(self):
        t=Takip(self.m)
        for i,y in enumerate(self.v):
            r=t.ekle(y)
            self.assertTrue(0<=r['skor']<=1)
            if i<29:
                self.assertFalse(r['uyari'])
            self.assertLessEqual(len(t.dongu.beklenen),30)
            self.assertLessEqual(len(t.dongu.sapmalar),5)
            if i>=39:
                self.assertAlmostEqual(t.dongu.hata,abs(y[0]-p[i-30]))
            if i==0:
                p=[]
            p.append(r['tahmin'][2] if i>=9 else None)

    def test_kalici_sapma(self):
        t=Takip(self.m)
        u=[t.ekle((25.,50.)) for _ in range(75)]
        self.assertFalse(any(r['uyumsuz'] for r in u))
        a=[t.ekle((24.,50.)) for _ in range(80)]
        self.assertFalse(a[2]['uyumsuz'])
        self.assertTrue(a[3]['uyumsuz'])
        self.assertFalse(a[-1]['uyumsuz'])

    def test_telemetri_ayrimi(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'kontrol.csv'
            f.write_text('s,temp_c,rh_pct,soc_c,cpu_pct\n'+''.join(
                f'{i},{20 if i<120 else 25},50,40,10\n' for i in range(240)))
            k=karsilastir(f)
            self.assertEqual((k['egitim'],k['test']),(60,60))
            self.assertEqual(k['hdc_soc_cpu'],0.)

    def test_model_girdileri(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'kontrol.csv'
            f.write_text('s,temp_c,rh_pct,soc_c,cpu_pct,t30,uyari\n'+''.join(
                f'{i},{t},{h},NaN,99,100,1\n' for i,(t,h) in enumerate(self.v)))
            self.assertEqual(csv_oku(f),self.v)

    def test_kayip_saniye(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'delik.csv'
            p.write_text('s,temp_c,rh_pct\n0,20,50\n2,20,50\n')
            with self.assertRaisesRegex(ValueError,'sırasız'):
                csv_oku(p)

    def test_oturum_tekrari(self):
        from oturumlar import rapor
        with self.assertRaisesRegex(ValueError,'Tekrarlanan'):
            rapor([KOK/'training/egitim.csv'])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv'
            p.write_text('s,temp_c,rh_pct\n'+''.join(f'{i},21,49\n' for i in range(100)))
            q=Path(d)/'b.csv'
            q.write_text(p.read_text().replace(',21,',',22,'))
            z=rapor([p,q])
            self.assertEqual(z['toplam']['n_30'],122)
            with self.assertRaisesRegex(ValueError,'Tekrarlanan'):
                rapor([p,q,p])

    def test_kart_ciktisi(self):
        from math import isclose
        v=csv_oku(KOK/'test-seti/olcumler.csv')
        kart=json.loads((KOK/'docs/v4-onnx.json').read_text())
        tekrar=degerlendir(self.m,v)
        self.assertEqual(tekrar['ornek_sayisi'],kart['ornek_sayisi'])
        for k,x in kart['ek_metrikler'].items():
            self.assertTrue(isclose(x,tekrar['ek_metrikler'][k],abs_tol=1e-6), k)

    def test_canli_gunluk(self):
        v=csv_oku(KOK/'docs/canli300/olcumler.csv')
        k=kiyas(v)
        self.assertEqual(k['artis'],[121,242])
        self.assertEqual(k['olaylar']['v4'],dict(eslesme=[[219,242]],kacan=[121],
                          karsiliksiz=[70],tamamlanmadi=[]))
