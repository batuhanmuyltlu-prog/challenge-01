"""Paketteki kayıttan zaman dilimi sonuçlarını ve uyarı eşleşmelerini üret."""
import argparse
import json
import sys
from statistics import fmean
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from rapor import KOK,csv_oku,seri


def incele(veri):
    satir,iz = seri(veri)
    bolum = []
    for bas in range(0,len(veri),90):
        son = min(len(veri),bas+90)
        hedef = range(max(39,bas),son)
        if not hedef:
            continue
        hata = {ad:fmean(abs(satir[i][0]-satir[i-30][j]) for i in hedef)
                for ad,j in [('son',0),('v2',15),('v3',23),('v4',4)]}
        bolum.append(dict(bas=bas,bitis=son-1,n=len(hedef),**hata))
    return dict(olaylar=iz,bolumler=bolum)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('veri',type=Path,nargs='?',default=KOK/'test-seti/olcumler.csv')
    args=p.parse_args()
    print(json.dumps(incele(csv_oku(args.veri)),indent=2,allow_nan=False))
