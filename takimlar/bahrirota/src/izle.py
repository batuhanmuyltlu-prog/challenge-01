"""Bahrirota O1 · Canlı izleme, zaman sıralı test ve kayıt oynatma."""
import argparse
from collections import deque
import csv
import json
import math
from pathlib import Path
import shutil
from statistics import fmean, median
import sys
import time
from iklim import KOK, PENCERE, csv_oku, sensor, tahmin, sapma
from evre import Evre
from dongu import olaylar
from motor import Cnn, MOTORLAR, yerel_gunlugu_ayir
from ufuk import ADIM, uzun, YONTEM


def modeller():
    return [json.loads((KOK/'model'/n).read_text()) for n in ('iklim.json','ufuk.json','dongu.json','evre.json')]


class Sistem:
    """Linux sayaçları salt okunur. Eksik ölçüm yerine None döner."""
    def __init__(self, kok=Path('/')):
        self.proc = kok/'proc'
        self.bolgeler = list((kok/'sys/class/thermal').glob('thermal_zone*/temp'))
        self.once = None

    def oku(self):
        cpu = ram = None
        sicak = []
        for p in self.bolgeler:
            try:
                v = int(p.read_text())/1000
                if -40 <= v <= 150:
                    sicak.append(v)
            except (ValueError, OSError):
                continue
        try:
            a = list(map(int,(self.proc/'stat').read_text().splitlines()[0].split()[1:9]))
            t, bos = sum(a), a[3]+a[4]
            if self.once and t > self.once[0]:
                cpu = max(0,min(100,100*(1-(bos-self.once[1])/(t-self.once[0]))))
            self.once = (t,bos)
        except (OSError, ValueError, IndexError):
            pass
        try:
            d = {l.split(':')[0]:int(l.split()[1]) for l in
                 (self.proc/'meminfo').read_text().splitlines()
                 if l.startswith(('MemTotal:', 'MemAvailable:'))}
            ram = 100*(1-d['MemAvailable']/d['MemTotal'])
        except (OSError, KeyError, ValueError, IndexError, ZeroDivisionError):
            pass
        return (max(sicak) if sicak else None, cpu, ram)


class Takip:
    def __init__(self, aglar, cnn=None):
        self.cnn = cnn if cnn is not None else Cnn()
        self.kisa, self.uzun, profil, ornek = aglar
        self.dongu = Evre(profil, ornek)
        self.onceki = None
        self.past = deque(maxlen=PENCERE)
        self.gelen = {h:deque() for h in (1,*ADIM)}
        self.hatalar = {h:[0,0.,0.] for h in self.gelen}
        self.son = deque(maxlen=5)
        self.i = -1
        self.kayit = deque(maxlen=60)
        self.olay = deque(maxlen=3)
        self.sayi = 0
        self.durum = ''

    def ekle(self, y):
        self.i += 1
        self.kayit.append(y)
        self.past.append(y)
        oran, kanal = 0., ''
        for h, kuyruk in self.gelen.items():
            if len(kuyruk) == h:
                p = kuyruk.popleft()
                self.hatalar[h][0] += 1
                for j in range(2):
                    self.hatalar[h][j+1] += abs(y[j]-p[j])
                if h==1:
                    oran,kanal = sapma(self.kisa,y,p)
                    self.son.append(kanal if oran>1 else '')
        hedef = None
        self.onceki = uzun(self.uzun,list(self.past),cnn=self.cnn) if len(self.past)==PENCERE else None
        gelecek = self.dongu.ekle(y,self.onceki)
        durum = 'Başlangıç'
        if len(self.past)==PENCERE:
            a = list(self.past)
            hedef = tahmin(self.kisa,a)+gelecek
            for k,h in enumerate(self.gelen):
                self.gelen[h].append(hedef[2*k:2*k+2])
            durum = 'Olağan'
            if oran > 1:
                self.sayi += 1
                durum = 'Anlık sapma · '+kanal
            for ad in ('sicaklik','nem'):
                if self.son.count(ad)>=3:
                    durum = 'Sık sapma · '+ad
            if self.dongu.uyumsuz:
                durum = 'Tahmin uyumsuzluğu'
            if self.dongu.artis or 0<=self.i-self.dongu.son_artis<5:
                durum = 'Isınma eğilimi'
            elif self.dongu.kalan:
                durum = 'Ön uyarı · sıcaklık'
            durum = durum.replace('sicaklik','sıcaklık')
            if durum != self.durum and durum!='Olağan':
                self.olay.appendleft((self.i,durum))
        self.durum = durum
        return dict(s=self.i, olcum=y, tahmin=hedef, durum=durum, oran=oran, kanal=kanal,
                    uyum=self.dongu.uyum, uyari=self.dongu.uyari, artis=self.dongu.artis,
                    skor=self.dongu.skor, kaynak=self.dongu.kaynak, uyumsuz=self.dongu.uyumsuz,
                    fark=self.dongu.fark, kalan=self.dongu.kalan, oy=self.dongu.oy)


def degerlendir(aglar, veri, cnn=None):
    if len(veri)<PENCERE+max(ADIM):
        raise ValueError('60 saniyelik tahmin için en az 70 satır gerekiyor.')
    takip = Takip(aglar, cnn)
    ilk_sayac = takip.cnn.sayac
    sure, uyarilar, artislar, v2, v3 = [], [], [], [], []
    uyumsuz = 0
    for i,y in enumerate(veri):
        basla = time.perf_counter_ns()
        r = takip.ekle(y)
        if i>=PENCERE-1:
            sure.append((time.perf_counter_ns()-basla)/1e6)
            v2.append(takip.onceki)
            v3.append(takip.dongu.v3[0])
            uyumsuz += int(r["uyumsuz"])
        if r['uyari']:
            uyarilar.append(i)
        if r['artis']:
            artislar.append(i)
    sonuc = olaylar(uyarilar,artislar,len(veri))
    ek = {'sapma_sayisi':takip.sayi, 'cnn_pencere':takip.cnn.sayac-ilk_sayac,
          'cnn_tidl16':int(takip.cnn.tidl)}
    ek['v3_30_c'] = fmean(abs(p-y[0]) for p,y in zip(v3,veri[PENCERE-1+30:]))
    ek['uyumsuz_sn'] = uyumsuz
    ek.update(artis=len(artislar),on_uyari=len(uyarilar),eslesen=len(sonuc['eslesme']),
              kacan=len(sonuc['kacan']),karsiliksiz=len(sonuc['karsiliksiz']),
              bekleyen=len(sonuc['tamamlanmadi']))
    if artislar:
        ek['yakalama'] = len(sonuc['eslesme'])/len(artislar)
    tamam = len(uyarilar)-len(sonuc['tamamlanmadi'])
    if tamam:
        ek['kesinlik'] = len(sonuc['eslesme'])/tamam
    if sonuc['eslesme']:
        ek['ortalama_on_sure_sn']=fmean(t-s for s,t in sonuc['eslesme'])
    for h,g in takip.hatalar.items():
        ek[f'n_{h}'] = g[0]
        for j,k in enumerate(('c','rh')):
            if h in ADIM:
                ilk=PENCERE-1
                sutun=2*ADIM.index(h)+j
                ek[f'v2_{h}_{k}']=fmean(abs(v2[i-ilk][sutun]-veri[i+h][j])
                                        for i in range(ilk,len(veri)-h))
                ek[f'medyan_{h}_{k}']=fmean(abs(median(x[j] for x in veri[max(0,i-119):i+1])-veri[i+h][j])
                                            for i in range(ilk,len(veri)-h))
                periyot=aglar[2]['periyot']
                ek[f'donem_{h}_{k}']=fmean(abs(veri[i+h-periyot if i+h>=periyot else i][j]-veri[i+h][j])
                                            for i in range(ilk,len(veri)-h))
            ek[f'mae_{h}_{k}'] = g[j+1]/g[0]
            ek[f'son_{h}_{k}'] = fmean(abs(veri[i][j]-veri[i+h][j])
                                       for i in range(PENCERE-1,len(veri)-h))
    return dict(metrik_adi='Sicaklik_MAE_30s_C',metrik_degeri=ek['mae_30_c'],
                ornek_sayisi=ek['n_30'],gecikme_ort_ms=fmean(sure),
                gecikme_p95_ms=sorted(sure)[math.ceil(.95*len(sure))-1],ek_metrikler=ek)


def karsilastir(m,veri,cnn=None):
    if cnn is None:
        cnn = Cnn()
    sonuc = {}
    for ad in ('son','medyan',*YONTEM,'secim'):
        hatalar = [[] for _ in range(4)]
        for i in range(PENCERE-1,len(veri)-30):
            a=veri[i-9:i+1]
            if ad=='son':
                pred = tuple(a[-1])*2
            elif ad=='medyan':
                pred = tuple(map(median,zip(*a[-5:])))*2
            else:
                pred = uzun(m,a,None if ad=='secim' else ad,cnn=cnn)
            for j,h in enumerate((30,30,60,60)):
                if i+h < len(veri):
                    hatalar[j].append(abs(veri[i+h][j%2]-pred[j]))
        sonuc[ad] = list(map(fmean,hatalar))
    return sonuc


def ciz(seri):
    a,b = min(seri),max(seri)
    return ''.join('▁▂▃▄▅▆▇█'[round((v-a)*7/max(1e-8,b-a))] for v in seri)


def ekran(t,r,sysdata,canli,renk=True):
    def boya(s,k):
        return f'\033[{k}m{s}\033[0m' if renk else s
    def num(a):
        return '  — ' if a is None else f'{a:4.1f}'
    kaynak = 'CANLI  /  HDC2010' if canli else 'KAYIT  /  tekrar'
    tur = 33 if t.durum not in ('Olağan','Başlangıç') else 32
    w = min(76,shutil.get_terminal_size().columns-2)
    satir = [boya(f' BAHRIROTA V4   /   O1   /   {t.cnn.etiket}   {kaynak}   {t.i//60:02d}:{t.i%60:02d}', '1;36'),
             '─'*w, ' '+boya(t.durum,'1;'+str(tur))+f"     Hata / eşik  {r['oran']:.2f}    Sapma  {t.sayi}",
             '', '                  Şimdi      +1 sn     +30 sn     +60 sn']
    for j,(ad,k) in enumerate([('Sıcaklık °C',36),('Nem %RH',35)]):
        veri = [v[j] for v in t.kayit]
        p = r['tahmin']
        tah = ''.join(f'{u:11.3f}' for u in p[j::2]) if p else f'     Geçmiş {t.i+1}/10'
        satir.extend([f' {ad:14}'+boya(f'{veri[-1]:8.3f}','1;'+str(k))+tah,
                      ' '+boya(ciz(veri[-min(60,max(10,w-3)):]),k)])
    satir.extend([boya(f' {t.dongu.kaynak:17}  Skor {t.dongu.skor:.2f}  Fark {t.dongu.fark:+.3f} °C  İzlem {t.dongu.kalan:2d} sn',36),
                  ' Gerçekleşen tahminler     Adet       MAE °C      MAE nem (puan)'])
    for h,(n,a,b) in t.hatalar.items():
        hata = f'{a/n:13.4f}{b/n:15.4f}' if n else '     bekleniyor'
        satir.append(f' {h:2} sn                    {n:6d}'+hata)
    satir.extend(['─'*w, f' SoC en yüksek  {num(sysdata[0])} °C    CPU  {num(sysdata[1])}%    RAM  {num(sysdata[2])}%',
                  '',boya(' SON OLAYLAR','1;36')])
    satir.extend(f' {i//60:02}:{i%60:02}    {v}' for i,v in t.olay)
    if not t.olay:
        satir.append(' Henüz kayıt yok')
    return '\n'.join(satir)


def izle(aglar,args,cnn,veri=None):
    canli = veri is None
    if canli:
        oku, sistem = sensor(), Sistem()
    t = Takip(aglar,cnn)
    tty = sys.stdout.isatty()
    dosya = args.kayit.open('x',encoding='utf-8',newline='') if args.kayit else None
    try:
        if dosya:
            w = csv.writer(dosya)
            w.writerow(['s','temp_c','rh_pct','soc_c','cpu_pct','ram_pct','uyari','artis','t30','h30','uyum','oy','skor','kaynak','uyumsuz'])
        bas = time.monotonic()
        if tty:
            print('\033[2J\033[?25l',end='')
        for i in range(args.adet if canli else len(veri)):
            hedef=bas+i/(1 if canli else args.hiz)
            time.sleep(max(0,hedef-time.monotonic()))
            y = oku() if canli else veri[i]
            if canli and time.monotonic()-hedef>.5:
                raise RuntimeError('Örnekleme gecikti. Yeni kayıt başlatın.')
            d = sistem.oku() if canli else (None,)*3
            r = t.ekle(y)
            if dosya:
                w.writerow([i,*[f'{v:.6f}' for v in y],*d,int(r['uyari']),int(r['artis']),
                            *(r['tahmin'][2:4] if r['tahmin'] else ('','')),r['uyum'],r['oy'],r['skor'],r['kaynak'],int(r['uyumsuz'])])
                dosya.flush()
            if tty:
                print('\033[H'+ekran(t,r,d,canli).replace('\n','\033[K\n')+'\033[J',end='',flush=True)
            else:
                print(json.dumps(dict(**r,sistem=d,canli=canli,motor=cnn.motor),ensure_ascii=False),flush=True)
    finally:
        if tty:
            print('\033[0m\033[?25h')
        if dosya:
            dosya.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--motor',choices=MOTORLAR,default='onnx',help='CNN motoru (varsayılan ONNX CPU)')
    p.add_argument('--mod',choices=['canli','tekrar','test','kiyas'],default='canli')
    p.add_argument('--adet',type=int,default=80)
    p.add_argument('--hiz',type=int,choices=[1,2,5,10,20],default=5)
    p.add_argument('--test-seti',type=Path,default=KOK/'test-seti')
    p.add_argument('--kayit',type=Path)
    p.add_argument('--sonuc',type=Path)
    a=p.parse_args()
    if a.kayit and a.mod!='canli':
        p.error('Sadece canlı ölçüm kaydedilir.')
    if a.adet<11:
        p.error('En az 11 örnek seçin.')
    if a.motor=='tidl16':
        yerel_gunlugu_ayir()
    cnn=Cnn(a.motor)
    print('CNN motoru',cnn.etiket,file=sys.stderr)
    m=modeller()
    if a.mod=='canli':
        return izle(m,a,cnn)
    v=csv_oku(a.test_seti/'olcumler.csv')
    if a.mod=='tekrar':
        return izle(m,a,cnn,v)
    if len(v)<70:
        p.error('En az 70 test örneği bekleniyor.')
    sonuc = karsilastir(m[1],v,cnn) if a.mod=='kiyas' else degerlendir(m,v,cnn)
    if a.mod=='kiyas':
        ek=degerlendir(m,v,cnn)['ek_metrikler']
        for ad in ('medyan','donem','mae'):
            sonuc[{'medyan':'medyan120','donem':'onceki_donem','mae':'v4'}[ad]]=[ek[f'{ad}_{h}_{k}'] for h in ADIM for k in ('c','rh')]
    s=json.dumps(sonuc,allow_nan=False,indent=2)
    if a.sonuc:
        a.sonuc.parent.mkdir(exist_ok=True,parents=True)
        a.sonuc.write_text(s+'\n')
    print(s)


if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, RuntimeError, KeyError) as e:
        sys.exit(f'İşlem durdu. {e}')
