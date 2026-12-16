"""Araştırma deneyi. V4'ü değiştirmeden geçmiş çevrimlerden yerel düzeltme üret."""
import argparse
import json
from collections import deque
from pathlib import Path
from statistics import fmean, median

from kart_b import KOK, csv_oku, modeller
from dongu import UFUK, olaylar
from izle import Takip


class Yerel:
    def __init__(self, periyot):
        self.p = periyot
        self.artis = deque(maxlen=8)
        self.sicaklik = deque(maxlen=10*periyot)
        self.oy = deque(maxlen=5)
        self.uyari = -100

    def ekle(self, r):
        i = r['s']
        self.sicaklik.append(r['olcum'][0])
        if r['artis']:
            self.artis.append(i)
        if r['tahmin'] is None:
            return None, False
        baz = r['tahmin'][2]
        # İlk artışa kadar çevrim bilgisi yok. Yedi fazın uzlaşmasını bekle.
        self.oy.append(r['oy'] == 7 and r['fark'] >= .04)
        karar = r['uyari'] if self.artis else sum(self.oy) >= 3 and self.oy[-1]
        uyari = karar and i-self.uyari > UFUK
        if uyari:
            self.uyari = i
        if not self.artis or i-self.artis[-1] > self.p+6:
            return baz, uyari
        # Son artıştan geçen süreyi geçmişte tamamlanmış çevrimlere taşı.
        # Her iki uçtaki üç gözlem yalnızca o anda mevcut sensör geçmişinden.
        dizi = list(self.sicaklik)
        bas = i-len(dizi)+1
        def merkez(j):
            return median(dizi[j-bas-2:j-bas+1])
        farklar = []
        for t in list(self.artis)[:-1]:
            sure = self.artis[-1]-t
            if abs(sure-round(sure/self.p)*self.p) > 10 or sure < UFUK+2:
                continue
            j = i-sure
            if j >= bas+2:
                farklar.append(merkez(j+UFUK)-merkez(j))
        if len(farklar) < 3:
            return baz, uyari
        yerel = merkez(i)+median(farklar)
        return .5*(baz+yerel), uyari


def puan(u, a, n):
    e = olaylar(u,a,n)
    tp = len(e['eslesme'])
    fp = len(e['karsiliksiz'])
    fn = len(e['kacan'])
    return dict(eslesen=tp, karsiliksiz=fp, kacan=fn, bekleyen=len(e['tamamlanmadi']),
                f1=2*tp/(2*tp+fp+fn) if a else None,
                on_sure_sn=fmean(j-i for i,j in e['eslesme']) if tp else None,
                olaylar=e)


def dene(v):
    ag = modeller()
    model = Takip(ag)
    aday = Yerel(ag[2]['periyot'])
    u = {'v4':[], 'yerel':[], 'sabit':[]}
    h = {'v4':[], 'yerel':[], 'son':[]}
    a = []
    for i,y in enumerate(v):
        r = model.ekle(y)
        p, uyari = aday.ekle(r)
        if r['artis']:
            a.append(i)
        if r['uyari']:
            u['v4'].append(i)
        if uyari:
            u['yerel'].append(i)
        # Basit karşılaştırma, son olaydan bir periyot sonrasını 20 sn önce bildir.
        if a and i-a[-1] == aday.p-20:
            u['sabit'].append(i)
        if p is not None and i+UFUK < len(v):
            hedef = v[i+UFUK][0]
            for k,x in [('v4',r['tahmin'][2]), ('yerel',p), ('son',y[0])]:
                h[k].append(abs(hedef-x))
    return dict(satir=len(v), n=len(h['v4']), mae={k:fmean(x) for k,x in h.items()},
                artis=a, uyari={k:puan(x,a,len(v)) for k,x in u.items()})


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',type=Path)
    p.add_argument('--bol', action='store_true',help='10.000 satırı sıfır geçmişli iki deney olarak ölç')
    s = p.parse_args()
    v = csv_oku(s.csv)
    if s.bol and len(v) != 10000:
        p.error('Tam kayıt bekleniyor')
    sonuc = [dene(v[:5000]),dene(v[5000:])] if s.bol else [dene(v)]
    print(json.dumps(sonuc, allow_nan=False, indent=2))
