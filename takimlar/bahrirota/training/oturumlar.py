"""Yeni kart kayıtlarını birleştirmeden, tekrarları reddederek topluca ölç."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from izle import KOK, csv_oku, modeller, degerlendir


def kimlik(v):
    return hashlib.sha256(''.join(f'{a:.6f},{b:.6f}\n' for a,b in v).encode()).hexdigest()


def rapor(dosyalar):
    eski=[*KOK.glob('training/*.csv'),*KOK.glob('docs/*/olcumler.csv'),
          KOK/'test-seti/olcumler.csv']
    gorulen={kimlik(csv_oku(f)) for f in eski if f.exists()}
    liste=[]
    m=modeller()
    for f in dosyalar:
        v=csv_oku(f)
        ozet=kimlik(v)
        if ozet in gorulen:
            raise ValueError(f'Tekrarlanan veya önceki kayıt: {f.name}')
        gorulen.add(ozet)
        e=degerlendir(m,v)['ek_metrikler']
        liste.append(dict(sha256=ozet,satir=len(v),**{k:e[k] for k in (
            'n_30','mae_30_c','son_30_c','v3_30_c','donem_30_c','medyan_30_c',
            'artis','eslesen','kacan','karsiliksiz','bekleyen','uyumsuz_sn')}))
    def topla(k):
        return sum(r[k] for r in liste)
    if not liste:
        raise ValueError('Kayıt gerekli')
    toplam={k:topla(k) for k in ('satir','n_30','artis','eslesen','kacan','karsiliksiz','bekleyen')}
    for k in ('mae_30_c','son_30_c','v3_30_c','donem_30_c','medyan_30_c'):
        toplam[k]=sum(r[k]*r['n_30'] for r in liste)/toplam['n_30']
    return dict(oturumlar=liste,toplam=toplam)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',nargs='+',type=Path)
    print(json.dumps(rapor(p.parse_args().csv),allow_nan=False,indent=2))
