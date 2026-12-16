"""Ana testin hedefe hizalanmış V4 tahminlerini SVG olarak çiz."""
from math import ceil, floor, fsum
from xml.sax.saxutils import escape

from kart_b import KOK, csv_oku
from dongu import UFUK, olaylar
from izle import Takip, modeller


def grafik():
    model = Takip(modeller())
    veri = csv_oku(KOK / 'test-seti/olcumler.csv')
    gercek, tahmin, uyarilar, artislar = [], [], [], []
    for i, y in enumerate(veri):
        r = model.ekle(y)
        gercek.append((i, y[0]))
        if r['tahmin'] and i+UFUK < len(veri):
            tahmin.append((i+UFUK, r['tahmin'][2]))
        if r['uyari']:
            uyarilar.append(i)
        if r['artis']:
            artislar.append(i)
    o = olaylar(uyarilar, artislar, len(veri))
    hata = fsum(abs(t-gercek[i][1]) for i,t in tahmin)/len(tahmin)
    alt = floor(10*min(t for _,t in gercek+tahmin))
    ust = ceil(10*max(t for _,t in gercek+tahmin))
    x = lambda i: 87+1055*i/len(veri)
    y = lambda t: 351-216*(10*t-alt)/(ust-alt)
    koyu, yesil, turuncu = '#153843', '#007967', '#a7470c'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="462" viewBox="0 0 1200 462" role="img" aria-labelledby="baslik aciklama">',
           '<title id="baslik">Bahrirota V4 · Ana testte sıcaklık tahmini</title>',
           '<desc id="aciklama">Her tahmin, üretildiği andan 30 saniye sonraki ölçümle aynı anda çizilmiştir. Renkli alanlar uyarı ile artış arasındaki süreyi gösterir.</desc>',
           '<rect width="1200" height="462" rx="18" fill="#f6f9f8"/>',
           '<g font-family="Arial, sans-serif">']

    def yaz(a, b, metin, boy=17, renk=koyu, agirlik=400, hiza='start'):
        svg.append(f'<text x="{a:.1f}" y="{b:.1f}" font-size="{boy}" fill="{renk}" font-weight="{agirlik}" text-anchor="{hiza}">{escape(metin)}</text>')

    def cizgi(a, b, c, d, renk, kalin=1):
        svg.append(f'<path d="M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}" stroke="{renk}" stroke-width="{kalin}"/>')

    yaz(34, 42, 'Sıcaklık ölçümü ve 30 saniye önce yapılan tahmin', 26, koyu, 700)
    yaz(34, 77, 'O1  /  HDC2010     •     1 Hz     •     Ana test', 18)
    for a,ad,renk in [(712,'Ölçüm',koyu),(840,'V4 tahmini',yesil),(990,'Ön süre',turuncu)]:
        cizgi(a, 40, a+30, 40, renk, 4)
        yaz(a+38, 46, ad, 17, renk, 600)
    yaz(1142, 77, f'{len(tahmin)} hedef     •     MAE {hata:.5f} °C'.replace('.',','), 18, yesil, 700, 'end')
    for j in range(alt, ust+1):
        h = y(j/10)
        cizgi(87, h, 1142, h, '#d6e2e1')
        yaz(73, h+6, f'{j/10:.1f}'.replace('.',','), 16, hiza='end')
    yaz(73, 113, '°C', 16, hiza='end')
    for a,b in o['eslesme']+[(a,len(veri)) for a in o['tamamlanmadi']]:
        svg.append(f'<rect x="{x(a):.1f}" y="130" width="{x(b)-x(a):.1f}" height="221" fill="#ffdbab" opacity=".58"/>')
        cizgi(x(a),130,x(b),130,turuncu,3)
        etiket = f'{b-a} sn' if b<len(veri) else 'Açık'
        yaz((x(a)+x(b))/2,119,etiket,17,turuncu,700,'middle')
    for seri,renk in [(gercek,koyu),(tahmin,yesil)]:
        koordinat = ' '.join(f'{x(i):.1f},{y(t):.1f}' for i,t in seri)
        svg.append(f'<polyline points="{koordinat}" fill="none" stroke="{renk}" stroke-width="2.25" stroke-linejoin="round"/>')
    for i in range(0,len(veri)+1,60):
        yaz(x(i),380,f'{i//60:02d}:00',16,hiza='middle')
    cizgi(34, 399, 1166, 399, '#d6e2e1')
    yaz(34,434,'Turuncu alan, uyarı ile ölçülen artış arasındaki süreyi gösterir. Son uyarının 30 saniyelik izleme süresi dolmadı.',18)
    return '\n'.join(svg+['</g></svg>', ''])


if __name__ == '__main__':
    print(grafik(), end='')
