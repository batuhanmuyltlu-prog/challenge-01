"""Test tahminlerini README için SVG olarak çiz."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from iklim import KOK, csv_oku, tahmin, PENCERE

model = json.loads((KOK/'model/iklim.json').read_text())
veri = csv_oku(KOK/'docs/ilk80/olcumler.csv')
tahminler = [tahmin(model, veri[i-PENCERE:i]) for i in range(PENCERE, len(veri))]
gercek = veri[PENCERE:]
s = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="520" viewBox="0 0 960 520">',
     '<title>O1 test kaydındaki son 70 ölçüm ve bir saniye önceden tahminleri</title>',
     '<rect width="960" height="520" fill="#f8fafc" rx="14"/>',
     '<g font-family="Arial, sans-serif" fill="#132f48">']


def yazi(x,y,metin,boy=14,renk="#32536d",kalin=400):
    s.append(f'<text x="{x}" y="{y}" font-size="{boy}" fill="{renk}" font-weight="{kalin}">{metin}</text>')


def cizgi(x,y,a,b,renk,kalin=1):
    s.append(f'<path d="M{x} {y} L{a} {b}" stroke="{renk}" stroke-width="{kalin}"/>')


yazi(32,40,"O1   /   Son 70 ölçüm",23,"#143449",700)
for x,baslik,renk in [(518,"Ölçüm","#067871"),(646,"Tahmin","#6750bd"),(777,"Eşik aşımı","#ca4a17")]:
    cizgi(x,34,x+22,34,renk,4)
    yazi(x+29,39,baslik,15)
for j,ad in enumerate(["Sıcaklık (°C)", "Bağıl nem (%RH)"]):
    ust = 102+206*j
    yazi(32,ust-19,ad,16,"#173349",700)
    degerler = [v[j] for v in gercek+tahminler]
    lo,hi = min(degerler),max(degerler)
    def nokta(i,v):
        return 98+824*i/(len(gercek)-1), ust+134*(hi-v)/max(hi-lo,1e-9)
    for k in range(5):
        v=hi-(hi-lo)*k/4
        x,y=nokta(0,v)
        cizgi(x,y,922,y,"#d7e2eb")
        yazi(30,y+5,f'{v:.3f}'.replace('.',','))
    for seri,renk in [(gercek,"#067871"),(tahminler,"#6750bd")]:
        koordinatlar=' '.join('%.2f,%.2f'%nokta(i,v[j]) for i,v in enumerate(seri))
        s.append(f'<polyline points="{koordinatlar}" fill="none" stroke="{renk}" stroke-width="2.2" stroke-linejoin="round"/>')
    for i,(v,t) in enumerate(zip(gercek,tahminler)):
        if abs(v[j]-t[j])>model['esik'][j]:
            x,y=nokta(i,v[j])
            s.append(f'<circle cx="{x}" cy="{y}" r="4.8" fill="#ca4a17" stroke="white" stroke-width="1.4"/>')
        if i%10==0 or i==len(gercek)-1:
            yazi(nokta(i,v[j])[0]-8,ust+157,str(i+PENCERE))
yazi(98,499,'Test kaydında geçen süre (s)   ·   İlk 10 ölçüm modele geçmiş sağlar.',15)
s.append("</g></svg>")
(KOK/'docs/test.svg').write_text('\n'.join(s),encoding='utf-8')
