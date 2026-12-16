"""Tek bir yeni oturumda SoC ve CPU'nun ilave katkısı. Ana modele bağlı değildir."""
import argparse
import csv
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from iklim import csv_oku,KOK


def karsilastir(path):
    veri=np.array(csv_oku(path))
    with path.open(encoding='utf-8-sig') as f:
        r=list(csv.DictReader(f))
    if len(r)<240:
        raise ValueError('En az 240 saniyelik ayrı oturum gerekli')
    soc=np.array([float(x['soc_c']) for x in r])
    cpu=np.array([float(x['cpu_pct']) for x in r[1:]])
    if not (np.all((-40<=soc)&(soc<=150)) and np.all((0<=cpu)&(cpu<=100))):
        raise ValueError('Eksik ya da geçersiz telemetri')
    cpu=np.r_[np.nan,cpu]
    def pencere(z,i):
        return [np.median(z[i-4:i+1]),np.median(z[i-14:i-9]),np.median(z[i-29:i-24])]
    def ozellik(i):
        a,b,c=pencere(veri[:,0],i)
        d,e,f=pencere(veri[:,1],i)
        g,h,j=pencere(soc,i)
        k,l,m=pencere(cpu,i)
        return [b-a,c-a,e-d,f-d,g-a,h-g,j-g,k,l,m]
    n=len(veri)//2
    def parca(lo,hi):
        ids=range(lo+30,hi-30)
        x=np.array([ozellik(i) for i in ids])
        y=np.array([veri[i+30,0]-np.median(veri[i-4:i+1,0]) for i in ids])
        return x,y
    x,y=parca(0,n)
    z,q=parca(n,len(r))
    sonuc=dict(egitim=len(y),test=len(q),ayrim=n)
    for ad,k in [('hdc',4),('hdc_soc',7),('hdc_soc_cpu',10)]:
        u=x[:,:k].mean(axis=0)
        s=x[:,:k].std(axis=0)
        s[s<1e-8]=1
        a=(x[:,:k]-u)/s
        w=np.linalg.solve(a.T@a+30*np.eye(k),a.T@(y-y.mean()))
        pred=(z[:,:k]-u)/s@w+y.mean()
        sonuc[ad]=float(np.mean(np.abs(q-pred)))
    return sonuc


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dosya',type=Path,nargs='?',default=KOK/'test-seti/olcumler.csv')
    print(json.dumps(karsilastir(p.parse_args().dosya),allow_nan=False,indent=2))
