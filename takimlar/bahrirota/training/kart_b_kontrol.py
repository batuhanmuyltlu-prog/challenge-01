"""Ham kayıttan bütün deneyleri tekrarla ve arşivlenmiş sonuçları doğrula."""
import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from kart_b import VERI, dogrula, kaydet, oku, kalite, csv_oku, modeller, degerlendir
from uyum_deneyi import dene


def kontrol(a,b,ad=''):
    if isinstance(a,dict) and isinstance(b,dict) and a.keys()==b.keys():
        for k in a:
            kontrol(a[k],b[k],ad+'/'+k)
    elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)):
            kontrol(x,y,ad+'/'+str(i))
    elif isinstance(a,float) and isinstance(b,float):
        if not math.isclose(a,b,rel_tol=1e-6,abs_tol=1e-7):
            raise ValueError((ad,a,b))
    elif a!=b:
        raise ValueError((ad,a,b))


def belge(ad):
    return json.loads((VERI/ad).read_text())


def main():
    for p in [VERI.parent/'v4-kilit.sha256',VERI/'aday.sha256',VERI/'ham.sha256']:
        dogrula(p)
    satir,gecikme=oku([VERI/f'ham/blok{i:02}.csv' for i in range(1,11)])
    with TemporaryDirectory() as d:
        p=Path(d)/'olcumler.csv'
        kaydet(p,satir[:1000])
        kontrol(hashlib.sha256(p.read_bytes()).hexdigest(),belge('prova.json')['test_sha256'])
        kaydet(p,satir)
        v=csv_oku(p)
    r=kalite(v,gecikme)
    r['v4']=degerlendir(modeller(),v)['ek_metrikler']
    kontrol(r,belge('v4.json'),'v4')
    kontrol(dene(v),belge('surekli.json'),'surekli')
    kontrol([dene(v[:5000]),dene(v[5000:])],belge('iki-yari.json'),'iki-yari')
    kontrol([dene(v[i:i+1000]) for i in range(5000,10000,1000)],belge('baslangic.json'),'baslangic')
    print('V4, iki yarı ve beş ayrı başlangıç doğrulandı.')


if __name__=='__main__':
    main()
