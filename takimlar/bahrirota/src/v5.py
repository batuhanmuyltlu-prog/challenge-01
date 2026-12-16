"""V5 adayı. V4 çıktısını hareketin evresine göre düzeltir. Girdi yalnız HDC2010."""
import argparse
from collections import deque
import csv
import json
import math
from pathlib import Path
from statistics import median
import sys
import time

from dongu import UFUK, ESIK, olaylar
from izle import KOK, Takip, modeller, csv_oku, sensor, Sistem
from motor import Cnn, MOTORLAR, yerel_gunlugu_ayir


class Faz:
    """Ardışık artışlardan son sekiz aralığı kullan. Atlanan dönemleri hesaba kat."""
    def __init__(self, referans):
        self.baslangic = referans
        self.p = referans
        self.olay = deque(maxlen=9)
        self.yas = -1

    def ekle(self, i, artis):
        if artis:
            self.olay.append(i)
            aralik = []
            for a, b in zip(self.olay, list(self.olay)[1:]):
                oran = (b-a)/self.baslangic
                n = round(oran)
                if 1 <= n <= 3 and abs(oran-n) < .12:
                    aralik.append((b-a)/n)
            self.p = median(aralik) if aralik else self.baslangic
        self.yas = i-self.olay[-1] if self.olay else -1

    def ozellik(self, t, v4, v3):
        x = [1., v4-t, v3-t]
        for k in range(1,7):
            aci = 2*math.pi*k*self.yas/self.p
            if 0 <= self.yas < 2*self.p:
                x.extend([.1*math.cos(aci), .1*math.sin(aci)])
            else:
                x.extend([0., 0.])
        return x

    def zamanlayici(self, on_sure=20):
        return any(self.yas == round(k*self.p)-on_sure for k in (1,2))


def carp(x,w):
    if len(x)!=len(w):
        raise ValueError('Ağırlık sayısı hatalı')
    y = math.fsum(a*b for a,b in zip(x,w))
    if not math.isfinite(y):
        raise ValueError('Geçersiz model çıktısı')
    return y


class Aday:
    def __init__(self, cnn=None):
        ag = modeller()
        self.temel = Takip(ag, cnn)
        self.faz = Faz(ag[2]['periyot'])
        self.agirlik = json.loads((KOK/'model/v5.json').read_text())
        self.oylar = deque(maxlen=3)
        self.son_t = deque(maxlen=30)
        self.son = -100
        self.bekleyen = deque()
        self.hatalar = deque(maxlen=300)

    def ekle(self,y):
        r = self.temel.ekle(y)
        i = r['s']
        f = self.faz
        f.ekle(i,r['artis'])
        t = y[0]
        self.son_t.append(t)
        gecmis = None
        if self.bekleyen and self.bekleyen[0][0] == i:
            _, tahmin, yaricap = self.bekleyen.popleft()
            hata = abs(tahmin-t)
            self.hatalar.append(hata)
            gecmis = (hata, yaricap)
        v4 = v5 = donem = bant = None
        neden = ''
        if r['tahmin']:
            v4 = r['tahmin'][2]
            x = f.ozellik(t,v4,self.temel.dongu.v3[0])
            v5 = v4+carp(x,self.agirlik['duzeltme'])
            donem = t+carp([x[0],*x[3:]],self.agirlik['yalniz_donem'])
            if len(self.hatalar)>=60:
                bant = sorted(self.hatalar)[math.ceil(.9*len(self.hatalar))-1]
            self.bekleyen.append((i+UFUK,v5,bant))
            self.oylar.append(r['oy']==7 and r['uyum']>=.60 and r['fark']>=ESIK/2)
            if i-self.son>UFUK and max(self.son_t)-min(self.son_t)>=.02:
                if f.yas < 0:
                    if ((r['uyari'] and r['skor']>=.55 and r['oy']>=5 and r['fark']>=ESIK/2)
                            or (len(self.oylar)==3 and all(self.oylar))):
                        neden = 'ilk çevrim'
                elif r['uyari'] and f.yas < f.p+10:
                    neden = 'V4 örüntüsü'
                elif len(f.olay)>=3 and f.yas == round(2*f.p)-20:
                    neden = 'ikinci çevrim zamanlayıcısı'
            if neden:
                self.son = i
        return dict(s=i, t=t, rh=y[1], v4=v4, v5=v5, donem=donem, bant=bant,
                    gerceklesen=gecmis, artis=r['artis'], uyari=neden,
                    v4_uyari=r['uyari'], sabit=f.yas==f.baslangic-20,
                    uyarlanan=f.zamanlayici(), erken=f.zamanlayici(23), p=f.p)


def esle(u, olay, n):
    d = olaylar(u,olay,n)
    tp = len(d['eslesme'])
    fp = len(d['karsiliksiz'])
    fn = len(d['kacan'])
    return dict(tp=tp,fp=fp,fn=fn,acik=len(d['tamamlanmadi']),
                f1=2*tp/(2*tp+fp+fn) if olay else None,
                on_sure=sum(b-a for a,b in d['eslesme'])/tp if tp else None,
                detay=d)


def ozet(rows):
    n = len(rows)
    if n < 40:
        raise ValueError('En az 40 satır gerekli')
    q = [r for r in rows[:-UFUK] if r['v5'] is not None]
    mae = {k:math.fsum(abs(r[k]-rows[r['s']+UFUK]['t']) for r in q)/len(q)
           for k in ('t','donem','v4','v5')}
    bant = [r for r in q if r['bant'] is not None]
    a = [r['s'] for r in rows if r['artis']]
    durum = {k:esle([r['s'] for r in rows if r[k]],a,n)
             for k in ('sabit','uyarlanan','erken','v4_uyari','uyari')}
    kaynak = {str(r['s']):r['uyari'] for r in rows if r['uyari']}
    return dict(satir=n,hedef=len(q),mae=mae,olay=a,uyarilar=durum,kaynak=kaynak,
                bant_n=len(bant),kapsama=sum(abs(r['v5']-rows[r['s']+UFUK]['t'])<=r['bant']
                for r in bant)/len(bant) if bant else None,
                ort_yaricap=sum(r['bant'] for r in bant)/len(bant) if bant else None)


def canli(aday,n,dosya):
    oku, sistem = sensor(), Sistem()
    rows, sureler = [], []
    with dosya.open('x',encoding='utf-8',newline='') as f:
        yaz = csv.writer(f)
        yaz.writerow(['s','temp_c','rh_pct','soc_c','cpu_pct','v4','v5','bant','artis','uyari','gecikme_ms'])
        bas = time.monotonic()
        for i in range(n):
            time.sleep(max(0,bas+i-time.monotonic()))
            y = oku()
            if time.monotonic()-bas-i>.5:
                raise RuntimeError('Örnekleme kesildi. Kısmi kayıt saklandı.')
            a,b,_ = sistem.oku()
            start = time.perf_counter()
            r = aday.ekle(y)
            ms = 1000*(time.perf_counter()-start)
            rows.append(r)
            sureler.append(ms)
            yaz.writerow([i,*[f'{x:.6f}' for x in y],a,b,r['v4'],r['v5'],r['bant'],int(r['artis']),r['uyari'],ms])
            f.flush()
            durum = 'Hızlı artış' if r['artis'] else ('Ön uyarı / '+r['uyari'] if r['uyari'] else '')
            tah = 'Geçmiş birikiyor' if r['v5'] is None else f"+30 sn {r['v5']:.3f} °C"
            if r['bant'] is not None:
                tah += f"  Geçmiş hata ±{r['bant']:.3f}"
            print(f"{i:5d}  V5  HDC2010  {y[0]:.3f} °C  {tah}  {ms:.1f} ms  {durum}",flush=True)

    sonuc = ozet(rows)
    sonuc['motor'] = aday.temel.cnn.motor
    sonuc['ortalama_ms'] = math.fsum(sureler[9:]) / len(sureler[9:])
    sonuc['p95_ms'] = sorted(sureler[9:])[math.ceil(.95*len(sureler[9:]))-1]
    return sonuc


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--test',type=Path,metavar='CSV')
    g.add_argument('--canli',type=Path,metavar='YENI_CSV')
    p.add_argument('--adet',type=int,default=1800)
    p.add_argument('--motor',choices=MOTORLAR,default='onnx')
    a=p.parse_args()
    if a.adet<40:
        p.error('En az 40 ölçüm gerekli')
    if a.motor=='tidl16':
        yerel_gunlugu_ayir()
    m=Aday(Cnn(a.motor))
    if a.test:
        print(json.dumps(ozet([m.ekle(y) for y in csv_oku(a.test)]),indent=2,allow_nan=False,ensure_ascii=False))
    else:
        sonuc=canli(m,a.adet,a.canli)
        cikti=a.canli.with_suffix(a.canli.suffix+'.json')
        metin=json.dumps(sonuc,indent=2,allow_nan=False,ensure_ascii=False)
        try:
            with cikti.open('x',encoding='utf-8') as f:
                f.write(metin+'\n')
        except FileExistsError:
            print('Mevcut özet korundu. Yeni sonuç terminalde.',file=sys.stderr)
        print(metin)


if __name__=='__main__':
    main()
