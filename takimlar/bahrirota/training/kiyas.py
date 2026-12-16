"""Aynı veride tahmin dallarını kapatıp yenilenen uyarıları ve hataları karşılaştırır."""
import argparse
import json
import sys
from pathlib import Path
from statistics import fmean
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from dongu import Dongu,olaylar
from evre import Evre
from izle import KOK,modeller,csv_oku,Takip


def kiyas(v):
    if len(v)<70:
        raise ValueError('Kısa kayıt')
    ag=modeller()
    t=Takip(ag)
    eski=Dongu(ag[2])
    sade=Evre(ag[2],ag[3])
    dallar={'v3':eski,'v4':t.dongu,'v4_son':sade}
    u={ad:[] for ad in dallar}
    artis=[]
    hata={ad:[] for ad in (*dallar,'son','donem','v2')}
    p=ag[2]['periyot']
    for i,y in enumerate(v):
        r=t.ekle(y)
        a=eski.ekle(y,t.onceki)
        b=sade.ekle(y,tuple(y)*2 if a else None)
        if eski.artis!=r['artis'] or sade.artis!=r['artis']:
            raise ValueError('Olay etiketleri ayrıştı')
        if r['artis']:
            artis.append(i)
        for ad,d in dallar.items():
            if d.uyari:
                u[ad].append(i)
        if a and i+30<len(v):
            hedef=v[i+30][0]
            for ad,c in dict(v3=a[0],v4=r['tahmin'][2],v4_son=b[0],son=y[0],
                             donem=v[i+30-p if i+30>=p else i][0],v2=t.onceki[0]).items():
                hata[ad].append(abs(c-hedef))
    return dict(n=len(hata['v4']),mae={k:fmean(h) for k,h in hata.items()},
                artis=artis,olaylar={k:olaylar(s,artis,len(v)) for k,s in u.items()})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kayit',nargs='*',type=Path,default=[KOK/x/'olcumler.csv'
                    for x in ('docs/gelistirme450','docs/canli180','test-seti')])
    a=p.parse_args()
    for f in a.kayit:
        print(json.dumps(dict(oturum=f.parent.name,**kiyas(csv_oku(f))),allow_nan=False))
