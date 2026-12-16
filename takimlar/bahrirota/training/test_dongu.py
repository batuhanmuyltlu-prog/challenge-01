"""Çevrim, ileri tahmin ve olayların bağımsız sınamaları."""
import unittest
from statistics import fmean,median
from dongu_egit import egit
from dongu import olaylar
from izle import Takip, modeller, csv_oku, degerlendir, KOK
from rapor import seri


class DonguTestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = modeller()
        cls.k = csv_oku(KOK/'training/kalibrasyon420.csv')
        cls.d = csv_oku(KOK/'training/dogrulama.csv')

    def test_tekrarla(self):
        self.assertEqual(self.m[2],egit(self.k))

    def test_zaman_siniri(self):
        r=olaylar([1,40,85],[31,71],100)
        self.assertEqual(r,dict(eslesme=[[1,31]],kacan=[71],karsiliksiz=[40],tamamlanmadi=[85]))
        self.assertEqual(olaylar([32],[32],100)['eslesme'],[])

    def test_tek_eslesme(self):
        r=olaylar([10,15],[35],100)
        self.assertEqual(r['eslesme'],[[10,35]])
        self.assertEqual(r['karsiliksiz'],[15])

    def test_gecmis_degisemez(self):
        # Alternatif bir gelecek ilk 90 tahmini etkileyemez.
        a = seri(self.d)[0]
        b = seri(self.d[:90]+self.k[:30])[0]
        self.assertEqual(a[:90],b[:90])

    def test_isinma_olayi(self):
        t=Takip(self.m)
        artis=[i for i,y in enumerate(self.d) if t.ekle(y)['artis']]
        beklenen=[]
        for i in range(14,len(self.d)):
            x=median(v[0] for v in self.d[i-4:i+1])
            z=median(v[0] for v in self.d[i-14:i-9])
            if x-z>=.08 and (not beklenen or i-beklenen[-1]>30):
                beklenen.append(i)
        self.assertEqual(artis,beklenen)

    def test_soguk_baslangic(self):
        t=Takip(self.m)
        for i in range(180):
            r=t.ekle((25.,50.))
            self.assertEqual(r['uyum'],0)
            self.assertFalse(r['uyari'] or r['artis'])
            self.assertLessEqual(len(t.dongu.gecmis),self.m[2]['periyot'])

    def test_ayri_hata_hesabi(self):
        e=degerlendir(self.m,self.d)['ek_metrikler']
        a,iz=seri(self.d)
        for h,k in [(1,2),(30,4),(60,6)]:
            for j,ad in enumerate(('c','rh')):
                hata=fmean(abs(a[i][k+j]-a[i+h][j]) for i in range(9,len(a)-h))
                self.assertAlmostEqual(hata,e[f'mae_{h}_{ad}'])
        self.assertEqual(e['artis'],len(iz['eslesme'])+len(iz['kacan']))
        self.assertEqual(e['on_uyari'],len(iz['eslesme'])+len(iz['karsiliksiz'])+len(iz['tamamlanmadi']))

    def test_ozet_uyumu(self):
        from incele import incele
        for v in (self.k,self.d):
            x=incele(v)
            e=degerlendir(self.m,v)
            n=sum(b['n'] for b in x['bolumler'])
            self.assertEqual(n,e['ornek_sayisi'])
            self.assertAlmostEqual(sum(b['n']*b['v4'] for b in x['bolumler'])/n,e['metrik_degeri'])

    def test_ortam_ofseti(self):
        a=Takip(self.m)
        b=Takip(self.m)
        for y in self.d:
            x=a.ekle(y)
            z=b.ekle((y[0]+1.,y[1]+2.))
            if x['tahmin']:
                for j,(u,v) in enumerate(zip(x['tahmin'],z['tahmin'])):
                    self.assertAlmostEqual(v-u,1+j%2,places=6)


if __name__=='__main__':
    unittest.main()
