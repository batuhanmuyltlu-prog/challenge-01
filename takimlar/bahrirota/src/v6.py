"""V6 araştırma deneyi. Bütün yöntemler aynı 1 Hz HDC2010 akışını kullanır."""
import argparse
import csv
import hashlib
import json
import math
import sys
import time
from collections import Counter, deque
from pathlib import Path
from statistics import median

from iklim import kontrol, sensor, csv_oku
from izle import Sistem
from motor import Cnn, MOTORLAR, yerel_gunlugu_ayir
from v5 import Aday, UFUK, esle, ozet


class Deney:
    def __init__(self, cnn=None):
        self.aday = Aday(cnn)
        self.gecmis = deque(maxlen=240)
        self.son_uyari = -100

    def ritim(self):
        f = self.aday.faz
        olay = list(f.olay)
        if len(olay) < 2:
            return 'bekle', None
        dt = olay[-1]-olay[-2]
        if min(abs(dt-k*f.baslangic) for k in (1, 2)) <= .12*f.baslangic:
            return 'düzenli', None
        # Yeni döneme geçmek için art arda iki benzer, tam aralık gerekir.
        if len(olay) >= 3:
            once = olay[-2]-olay[-3]
            if 60 <= dt <= 180 and abs(dt-once) <= .08*dt:
                return 'yeni ritim', round((dt+once)/2)
        return 'düzensiz', None

    def ekle(self, y):
        r = self.aday.ekle(kontrol(*y))
        self.gecmis.append(r['t'])
        x = list(self.gecmis)
        son = median(x[-5:])
        yas = self.aday.faz.yas
        durum, p = self.ritim()
        tahmin, u = r['v5'], bool(r['uyari'])
        if p and yas <= p+10 and len(x) >= p+5:
            # Önceki çevrimin aynı hedefini son beş ölçümün seviye farkıyla taşı.
            eski = median(x[-p-5:-p])
            hedef = p-UFUK
            tahmin = median(x[-hedef-5:-hedef])+son-eski
            u = yas == p-23
        elif yas > 2*self.aday.faz.p or (p and yas > p+10):
            durum, tahmin, u = 'süresi doldu', son, False
        elif durum == 'düzensiz':
            u = False
        elif durum == 'bekle' and len(x) >= 30:
            blok = [median(x[j-5:j]) for j in range(len(x), max(4,len(x)-60), -5)]
            if max(blok)-min(blok) < .03:
                durum, tahmin, u = 'sakin', son, False
        u = u and r['s']-self.son_uyari > UFUK
        if u:
            self.son_uyari = r['s']
        r.update(durum=durum, medyan=son, v6=tahmin, v6_uyari=u, yeni_p=p)
        return r


def sonuc(rows):
    d = ozet(rows)
    q = [r for r in rows[:-UFUK] if r['v5'] is not None]
    for k in ('medyan', 'v6'):
        d['mae'][k] = math.fsum(abs(r[k]-rows[r['s']+UFUK]['t']) for r in q)/len(q)
    d['uyarilar']['v6_uyari'] = esle([r['s'] for r in rows if r['v6_uyari']],
                                     d['olay'], len(rows))
    # Basit rakip, son gözlenen tek aralığı aynen ileri taşır.
    son_aralik = []
    once = []
    for r in rows:
        if r['artis']:
            once.append(r['s'])
        if len(once) >= 2 and r['s']-once[-1] == once[-1]-once[-2]-23:
            son_aralik.append(r['s'])
    d['uyarilar']['son_aralik'] = esle(son_aralik, d['olay'], len(rows))
    d['durum_sayilari'] = dict(Counter(r['durum'] for r in rows))
    d['elenen'] = {str(r['s']): r['durum'] for r in rows if r['uyari'] and not r['v6_uyari']}
    return d


def imza(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canli(model, n, path):
    if n < 40:
        raise ValueError('En az 40 örnek gerekli')
    rapor = Path(str(path)+'.json')
    if path.exists() or rapor.exists():
        raise FileExistsError('Kayıt adını değiştirin. Eski dosyalar korunuyor.')
    oku, sistem = sensor(), Sistem()
    rows, sure, sapma = [], [], []
    motor = model.aday.temel.cnn
    print(f'{motor.etiket} · {n} örnek · {path.resolve()}', flush=True)
    with path.open('x', encoding='utf-8', newline='') as f:
        yaz = csv.writer(f, lineterminator='\n')
        yaz.writerow(['s','temp_c','rh_pct','soc_c','cpu_pct','ram_pct',
                      'v4','v5','v6','zamanlayici','u4','u5','u6','artis',
                      'durum','yeni_p','sure_ms','sapma_ms'])
        bas = time.monotonic()
        try:
            for i in range(n):
                time.sleep(max(0, bas+i-time.monotonic()))
                y = tuple(round(a, 6) for a in oku())
                gec = 1000*(time.monotonic()-bas-i)
                if abs(gec) > 500:
                    raise RuntimeError('Örnekleme zamanı 500 ms sınırını aştı')
                telemetri = sistem.oku()
                start = time.perf_counter()
                r = model.ekle(y)
                ms = 1000*(time.perf_counter()-start)
                yaz.writerow([i,*y,*telemetri,r['v4'],r['v5'],r['v6'],
                              *[int(bool(r[k])) for k in ('erken','v4_uyari','uyari','v6_uyari','artis')],
                              r['durum'],r['yeni_p'],ms,gec])
                f.flush()
                rows.append(r)
                sapma.append(abs(gec))
                if r['v5'] is not None:
                    sure.append(ms)
                if i%30 == 0 or r['artis'] or r['uyari'] or r['v6_uyari']:
                    durum = ' · artış' if r['artis'] else ''
                    if r['v6_uyari']:
                        durum += ' · V6 ön uyarı'
                    print(f"{i+1}/{n} · {y[0]:.3f} °C · {r['durum']}{durum}", flush=True)
        except (Exception, KeyboardInterrupt):
            print(f'Kısmi kayıt · {len(rows)} satır. Tam deney sayılmayacak.', file=sys.stderr)
            raise
    d = sonuc(rows)
    d.update(csv_sha256=imza(path), motor=motor.motor, cnn_cagri=motor.sayac,
             p95_ms=sorted(sure)[math.ceil(.95*len(sure))-1], en_buyuk_sapma_ms=max(sapma),
             betik_sha256=imza(Path(__file__)))
    with rapor.open('x', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, allow_nan=False, indent=2)
        f.write('\n')
    print(f'Kayıt tamamlandı · {rapor.resolve()}')
    return d


def tekrar(model, path, dogrula=False):
    if dogrula:
        belge = json.loads(Path(str(path)+'.json').read_text(encoding='utf-8'))
        if imza(path) != belge['csv_sha256'] or imza(Path(__file__)) != belge['betik_sha256']:
            raise ValueError('CSV veya V6 betiği değişmiş')
        if belge['motor'] != model.aday.temel.cnn.motor:
            raise ValueError('Kayıtla aynı motoru kullanın')
    d = sonuc([model.ekle(y) for y in csv_oku(path)])
    if dogrula:
        for k, v in d.items():
            if k == 'mae':
                if not all(math.isclose(x, belge[k][a], abs_tol=1e-7) for a,x in v.items()):
                    raise ValueError('Tahmin hataları uyuşmuyor')
            elif k in ('kapsama','ort_yaricap') and v is not None:
                if not math.isclose(v, belge[k], abs_tol=1e-7):
                    raise ValueError('V5 bant özeti uyuşmuyor')
            elif v != belge[k]:
                raise ValueError(f'Kayıt farklı sonuç verdi ({k})')
        print('CSV ve deney özeti doğrulandı.', file=sys.stderr)
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--test', type=Path)
    g.add_argument('--dogrula', type=Path)
    g.add_argument('--canli', type=Path)
    p.add_argument('--adet', type=int, default=1800)
    p.add_argument('--motor', choices=MOTORLAR, default='onnx')
    a = p.parse_args()
    if a.motor == 'tidl16':
        yerel_gunlugu_ayir()
    m = Deney(Cnn(a.motor))
    if a.canli:
        d = canli(m, a.adet, a.canli)
        for ad, k, u in [('V4','v4','v4_uyari'), ('V5','v5','uyari'), ('V6','v6','v6_uyari')]:
            q = d['uyarilar'][u]
            print(f"{ad} · +30 sn MAE {d['mae'][k]:.5f} °C · {q['tp']}/{len(d['olay'])} yakalandı"
                  f" · {q['fp']} yanlış · {q['acik']} açık")
    else:
        d = tekrar(m, a.test or a.dogrula, bool(a.dogrula))
        print(json.dumps(d, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
