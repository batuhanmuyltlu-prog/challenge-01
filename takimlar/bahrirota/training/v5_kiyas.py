"""Ayrı geçmişli oturumlarda 30 saniye hatası, uyarılar ve bant kapsamı."""
import argparse
import json
from pathlib import Path
from kart_b import KOK, VERI, oku, dogrula
from v5 import Aday, ozet, csv_oku


def oturumlar():
    for p in (KOK/'docs/v4-kilit.sha256',VERI/'ham.sha256',KOK/'docs/v5/kilit.sha256'):
        dogrula(p)
    yield 'A600',csv_oku(KOK/'test-seti/olcumler.csv')
    yield 'A300',csv_oku(KOK/'docs/canli300/olcumler.csv')
    b,_=oku([VERI/f'ham/blok{i:02}.csv' for i in range(6,11)])
    yield 'B5000',[(float(t),float(h)) for t,h,*_ in b]


def kiyas():
    for ad,v in oturumlar():
        model=Aday()
        rows=[model.ekle(y) for y in v]
        yield ad,rows,ozet(rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path)
    a=p.parse_args()
    rapor,veri={},{}
    for k,rows,r in kiyas():
        rapor[k]=r
        veri[k]=dict(sonuc=r,seri=[[x['t'],x['v4'],x['v5'],x['bant']] for x in rows])
    if a.panel:
        sablon=(KOK/'src/v5.html').read_text()
        with a.panel.open('x') as f:
            f.write(sablon.replace('/*DENEY*/{}',json.dumps(veri,separators=(',',':'),allow_nan=False)))
    print(json.dumps(rapor,indent=2,allow_nan=False,ensure_ascii=False))
