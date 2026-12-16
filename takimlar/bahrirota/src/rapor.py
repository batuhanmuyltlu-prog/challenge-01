"""O1 kayıtlarını ve gerçek zamanlı tahmin günlüğünü tek HTML'de sakla."""
import argparse
import json
from pathlib import Path
from izle import KOK, Takip, modeller, csv_oku
from dongu import olaylar


def seri(veri):
    model = modeller()
    t = Takip(model)
    liste,uyari,artis = [],[],[]
    for y in veri:
        r = t.ekle(y)
        if r['uyari']:
            uyari.append(t.i)
        if r['artis']:
            artis.append(t.i)
        eski = t.onceki or [None]*4
        liste.append([*y,*(r['tahmin'] or [None]*6),r['durum'],r['oran'],
                      r['uyum'],r['oy'],r['kalan'],r['artis'],r['uyari'],
                      *eski,r['kanal'],r['skor'],r['kaynak'],r['uyumsuz'],
                      t.dongu.v3[0] if t.dongu.v3 else None])
    return liste,olaylar(uyari,artis,len(veri))


def uret(veri):
    liste, iz = seri(veri)
    def kod(x):
        return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    return (KOK/'src/panel.html').read_text(encoding='utf8').replace(
        '/*VERI*/[]',kod(liste)).replace('/*IZ*/{}',kod(iz))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kayit',type=Path)
    p.add_argument('rapor',type=Path)
    a=p.parse_args()
    text=uret(csv_oku(a.kayit))
    with a.rapor.open('x',encoding='utf8') as f:
        f.write(text)
