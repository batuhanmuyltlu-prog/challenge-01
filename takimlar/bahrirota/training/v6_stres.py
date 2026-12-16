"""Yapay dayanıklılık senaryoları. Kart kayıtlarından ayrı raporlanır."""
import json
import math
import random
from kart_b import KOK
from v5_kiyas import oturumlar
from v6 import Deney, sonuc

SENARYO = ('Sakin', 'Yavaş değişim', 'Tek basamak', 'Düzenli',
           'Döngü duruyor', 'Düzensiz', 'Bir çevrim eksik', 'Periyot değişiyor')
TOHUM = (2707, 4099, 5603, 7919, 9871)
ALARM = ('erken', 'son_aralik', 'v4_uyari', 'uyari', 'v6_uyari')


def yapay(ad, tohum, n=900):
    rng = random.Random(tohum)
    atim = []
    an = rng.randint(65, 105)
    sira = 0
    if ad in SENARYO[3:]:
        while an < n:
            sira += 1
            if ad != 'Bir çevrim eksik' or sira != 4:
                atim.append((an, rng.uniform(.14, .22)))
            if ad == 'Döngü duruyor' and len(atim) == 3:
                break
            if ad == 'Düzensiz':
                an += rng.randint(55, 185)
            elif ad == 'Periyot değişiyor' and len(atim) >= 3:
                an += rng.randint(84, 90)
            else:
                an += rng.randint(119, 124)
    for i in range(n):
        y = 0.
        if ad == 'Yavaş değişim':
            y = .0002*i+.04*math.sin(2*math.pi*i/360)
        if ad == 'Tek basamak':
            y = .16*min(1, max(0, (i-an)/8))
        for bas, boy in atim:
            dt = i-bas
            if dt >= 0:
                y += boy*min(1, dt/9)*math.exp(-max(0, dt-9)/38)
        yield round(27+y+rng.gauss(0,.007),6), round(48-1.4*y+rng.gauss(0,.04),6)


def olc(veri):
    model = Deney()
    return sonuc([model.ekle(y) for y in veri])


def birlestir(ds):
    n = sum(d['hedef'] for d in ds)
    s = sum(d['satir'] for d in ds)
    mae = {k:math.fsum(d['mae'][k]*d['hedef'] for d in ds)/n for k in ds[0]['mae']}
    uyari = {}
    for ad in ALARM:
        u = {k:sum(d['uyarilar'][ad][k] for d in ds) for k in ('tp','fp','fn','acik')}
        u['on_sure'] = (sum((d['uyarilar'][ad]['on_sure'] or 0)*d['uyarilar'][ad]['tp']
                            for d in ds)/u['tp'] if u['tp'] else None)
        uyari[ad] = u
    return dict(hedef=n, satir=s, olay=sum(len(d['olay']) for d in ds),
                mae=mae, uyarilar=uyari)


if __name__ == '__main__':
    gercek = {ad:olc(v) for ad,v in oturumlar()}
    yapaylar = {ad:[olc(yapay(ad, t)) for t in TOHUM] for ad in SENARYO}
    rapor = dict(kart={**{k:birlestir([d]) for k,d in gercek.items()},
                       'Toplam':birlestir(list(gercek.values()))},
                 yapay={ad:birlestir(ds) for ad,ds in yapaylar.items()},
                 tohum=TOHUM, ayrinti=dict(kart=gercek, yapay=yapaylar))
    print(json.dumps(rapor, ensure_ascii=False, allow_nan=False, indent=2))
