"""Sabit V4 üstüne dayanıklı Ridge düzeltmesi. Her dosyada sıfır geçmiş."""
import argparse
import json
from pathlib import Path
import numpy as np
from kart_b import KOK, VERI, oku, dogrula
from izle import Takip, csv_oku, modeller
from v5 import Faz, UFUK


def ornekler(v):
    ag = modeller()
    t = Takip(ag)
    faz = Faz(ag[2]['periyot'])
    for i,y in enumerate(v):
        r=t.ekle(y)
        faz.ekle(i,r['artis'])
        if r['tahmin'] and i+UFUK<len(v):
            x=faz.ozellik(y[0],r['tahmin'][2],t.dongu.v3[0])
            yield x+[v[i+UFUK][0]-y[0]]


def egit():
    dogrula(KOK/'docs/v4-kilit.sha256')
    dosyalar = [KOK/'training'/ad for ad in ('egitim.csv','dogrulama.csv','kalibrasyon420.csv')]
    dosyalar += [KOK/'docs'/ad/'olcumler.csv' for ad in ('gelistirme450','canli180')]
    a = [x for p in dosyalar for x in ornekler(csv_oku(p))]
    b,_ = oku([VERI/f'ham/blok{i:02}.csv' for i in range(1,6)])
    a.extend(ornekler([(float(t),float(h)) for t,h,*_ in b]))
    z = np.asarray(a)
    x,y = z[:,:-1],z[:,-1]
    def coz(u,hedef):
        q=np.ones(len(u))
        for _ in range(8):
            w=np.linalg.solve((u.T*q)@u+.1*np.eye(u.shape[1]),(u.T*q)@hedef)
            q=np.minimum(1.,.035/np.maximum(abs(hedef-u@w),1e-6))
        return w.round(11).tolist()
    return dict(pencere=len(y),duzeltme=coz(x,y-x[:,1]),
                yalniz_donem=coz(np.delete(x,[1,2],axis=1),y))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('hedef',type=Path)
    hedef=p.parse_args().hedef
    model=egit()
    with hedef.open('x') as f:
        json.dump(model,f,indent=2,allow_nan=False)
        f.write('\n')
