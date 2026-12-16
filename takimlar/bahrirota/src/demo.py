"""Bahrirota O1. Yalnız gerçek sensörle çalışan canlı gösterim."""
from pathlib import Path
import sys, time, select, termios
from datetime import datetime, timezone, timedelta
from izle import Takip, modeller, sensor, ciz

W=98
def renk(t,c): return f'\033[{c}m{t}\033[0m'
def bar(c=90): return renk('─'*W,c)
def sure(s): return f'{s//60:02}:{s%60:02}'
def saat(t): return datetime.fromtimestamp(t,timezone(timedelta(hours=3))).strftime('%H:%M:%S')
def goster(t,r,kart,wall,pin):
    y=r['olcum']
    p=r['tahmin']
    lines=[]
    def ekle(s=''): lines.append('    '+s)
    ekle()
    ekle(renk('BAHRİROTA', '1;96')+'   /   SICAKLIK VE NEM TAHMİNİ'.ljust(61)+renk('CANLI   '+saat(wall)+' TSİ','1;92'))
    ekle(bar())
    ekle(renk(kart,'1;97')+'    /    Uzaktan erişim    /    HDC2010    /    1 Hz    /    '+t.cnn.etiket)
    ekle('Geçen süre  '+sure(t.i)+'     Ölçüm  '+str(t.i+1)+'     Kaynak  Linux IIO     Model  V4 / k-NN + çevrim')
    ekle()
    ekle(renk('ÖLÇÜM VE TAHMİN'.ljust(23)+''.join(v.rjust(16) for v in ('Şimdi','+1 sn','+30 sn','+60 sn')),'1;97'))
    for j,(name,c) in enumerate([('Sıcaklık (°C)','1;96'),('Bağıl nem (%)','1;95')]):
        ekle(renk(name.ljust(23)+f'{y[j]:16.3f}'+(''.join(f'{v:16.3f}' for v in p[j::2]) if p else '   İlk 10 ölçüm bekleniyor'),c))
    ekle()
    ss=[v[0] for v in list(t.kayit)[-60:]]
    ekle(renk('Son 60 sn   '+ciz(ss).rjust(60),'96')+f'   {min(ss):.2f} – {max(ss):.2f} °C')
    ekle(bar())
    ekle(renk('30 SANİYELİK CANLI KONTROL','1;93')+'   /   '+('Sabit tahmin ve aynı anın sensör ölçümü' if pin else 'İlk tahmin için sensör verisi birikiyor'))
    if pin:
        dt=t.i-pin[0]
        val=pin[2]
        actual=pin[3]
        ekle('Tahmin zamanı   '+saat(pin[1])+'       Hedef   '+saat(pin[1]+30)+'       '+renk((f'{30-dt} saniye kaldı' if dt<30 else 'Ölçüm tamamlandı'),'1;93' if dt<30 else '1;92'))
        ekle()
        ekle(renk('Tahmin     '+f'{val:6.3f} °C','1;93')+'        '+renk('Ölçüm      '+(f'{actual:6.3f} °C' if actual is not None else 'bekleniyor'),'1;96')+'       '+renk('Mutlak fark   '+(f'{abs(val-actual):.3f} °C' if actual is not None else '—'),'1;97'))
        ekle(renk('━'*min(90,dt*3),'92' if dt>=30 else '93')+renk('─'*max(0,90-dt*3),'90'))
    else:
        for _ in range(4): ekle()
    ekle()
    n,e,_=t.hatalar[30]
    ekle(renk('30 sn sıcaklık tahmini','1;97')+f'    Sonuçlanan  {n:4d}     Ortalama mutlak hata  '+(f'{e/n:.4f} °C' if n else 'bekleniyor'))
    ekle(f'{r["kaynak"]:18}   Artış skoru   {r["skor"]:.2f}       '+renk(t.durum,'1;92' if t.durum=='Olağan' else '1;93'))
    ekle(bar())
    if not pin or dt<12:
        alt=['Elektronik kutularında ısı değişimini önceden görebilir miyiz?', 'O1, kendi sensöründen saniyede bir ölçüm alıyor.']
    elif dt<29:
        alt=['Sarı tahmini sabitledik. Üstteki ölçümler yenilenmeye devam ediyor.', 'Kart son 30 saniyeyi öğrenilmiş sıcaklık örnekleriyle karşılaştırıyor.']
    elif dt<30:
        alt=['Tahmin zamanı dolmak üzere. Bir sonraki ölçümde fark hesaplanacak.', 'Üstteki değerler canlı sensörden geliyor.']
    elif dt<49:
        alt=['Hedef anı geldi. Sabit tahmin, o saniyede ölçülen sıcaklıkla karşılaştırıldı.', 'Ortalama hata, sonucu belli olan tüm 30 saniyelik tahminleri kapsıyor.']
    else:
        alt=['Bir artıştan sonra model, üzerinden geçen süreyi de hesaba katıyor.', 'Uyarı, sıcaklık değişimini izlemek içindir. Arıza teşhisi yapmıyoruz.']
    for a in alt: ekle(renk(a,'1;97'))
    ekle()
    ekle(renk('HDC2010   →   Kart üzerinde çıkarım   →   Canlı doğrulama','96'))
    return '\033[H'+'\033[K\r\n'.join(lines)+'\033[K\033[J'

def main():
    kart=Path('/proc/device-tree/model').read_bytes().rstrip(bytes([0])).decode()
    if 'T3 Gemstone O1' not in kart: raise RuntimeError('O1 kartı doğrulanamadı')
    oku=sensor()
    t=Takip(modeller())
    if not sys.stdin.isatty() or not sys.stdout.isatty(): raise RuntimeError('Terminal gerekli')
    old=termios.tcgetattr(0)
    new=termios.tcgetattr(0)
    new[3]&=~termios.ECHO
    try:
        termios.tcsetattr(0,termios.TCSANOW,new)
        print('\033[2J\033[H\033[?25l',end='')
        pin=None
        start=time.monotonic()
        for i in range(1200):
            time.sleep(max(0,start+i-time.monotonic()))
            wall=time.time()
            y=oku()
            if time.monotonic()-start-i>.5: raise RuntimeError('Ölçüm gecikti, çekimi yenileyin.')
            r=t.ekle(y)
            enter=False
            if select.select([sys.stdin],[],[],0)[0]:
                if sys.stdin.readline().strip().lower()=='q': break
                enter=True
            if r['tahmin'] and (enter or pin is None or i-pin[0]>=90):
                pin=[i,wall,r['tahmin'][2],None]
            if pin and i==pin[0]+30: pin[3]=y[0]
            print(goster(t,r,kart,wall,pin),end='',flush=True)
    finally:
        termios.tcsetattr(0,termios.TCSANOW,old)
        print('\033[?25h\033[0m')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: pass
