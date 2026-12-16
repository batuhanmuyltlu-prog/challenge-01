"""İkinci kartın kayıpsız ham bloklarını doğrula, birleştir ve V4'ü ölç."""
import argparse
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
VERI = KOK / 'docs/kart-b'
sys.path.insert(0, str(KOK / 'src'))
from izle import csv_oku, modeller, degerlendir


def dogrula(liste):
    for satir in liste.read_text().splitlines():
        ozet, ad = satir.split('  ', 1)
        if hashlib.sha256((KOK / ad).read_bytes()).hexdigest() != ozet:
            raise ValueError(f'Bütünlük kontrolü başarısız {ad}')


def oku(bloklar):
    sonuc, gecikmeler, gorulen = [], [], set()
    for p in bloklar:
        with p.open(newline='') as f:
            veri = csv.reader(f)
            if next(veri) != ['s','t_raw','rh_raw','soc_mc','cpu_100','lag_ms']:
                raise ValueError(p)
            satirlar = list(veri)
        if len(satirlar) != 1000:
            raise ValueError(f'Eksik blok {p}')
        kimlik = tuple((s[1], s[2]) for s in satirlar)
        if kimlik in gorulen:
            raise ValueError(f'Tekrar {p}')
        gorulen.add(kimlik)
        for i, satir in enumerate(satirlar):
            j, t, h, soc, cpu, lag = map(int, satir)
            if j != i or not (0 <= t <= 65535 and 0 <= h <= 65535 and -1 <= cpu <= 10000 and lag >= 0):
                raise ValueError(f'Geçersiz satır {p} {i}')
            sonuc.append((f'{(t-15887.515151)*2.517700195/1000:.6f}',
                          f'{h*1.525878906/1000:.6f}',
                          f'{soc/1000:.3f}' if soc >= 0 else '',
                          f'{cpu/100:.2f}' if cpu >= 0 else ''))
            gecikmeler.append(lag)
    return sonuc, gecikmeler


def kaydet(dosya, satirlar):
    with dosya.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['s','temp_c','rh_pct','soc_c','cpu_pct'])
        w.writerows((i,*v) for i,v in enumerate(satirlar))


def kalite(v, lag):
    return dict(satir=len(v), min_c=min(t for t,h in v), max_c=max(t for t,h in v),
                min_rh=min(h for t,h in v), max_rh=max(h for t,h in v),
                medyan_ms=statistics.median(lag), p95_ms=sorted(lag)[int(.95*len(lag))-1],
                en_gec_ms=max(lag), yeniden_hizalama=sum(g>500 for g in lag))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('hedef', type=Path)
    p.add_argument('--blok', type=int, default=10, choices=range(1,11))
    p.add_argument('--sadece-veri', action='store_true')
    a = p.parse_args()
    dogrula(KOK / 'docs/v4-kilit.sha256')
    if (VERI / 'ham.sha256').exists():
        dogrula(VERI / 'ham.sha256')
    satirlar, lag = oku([VERI / f'ham/blok{i:02}.csv' for i in range(1,a.blok+1)])
    a.hedef.mkdir(parents=True, exist_ok=True)
    f = a.hedef / 'olcumler.csv'
    kaydet(f, satirlar)
    v = csv_oku(f)
    r = kalite(v,lag)
    if not a.sadece_veri:
        r['v4'] = degerlendir(modeller(),v)['ek_metrikler']
    metin = json.dumps(r,indent=2,allow_nan=False)
    (a.hedef/'ozet.json').write_text(metin+'\n')
    print(metin)


if __name__ == '__main__':
    main()
