"""Bahrirota | HDC2010 yakın çevre tahmini. Sadece Python standart kütüphanesi."""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics as st
import sys
import time
from collections import deque

KOK = Path(__file__).resolve().parent.parent
PENCERE = 10
KANALLAR = ("sicaklik", "nem")


def kontrol(t, h):
    if not (-40 <= t <= 125 and 0 <= h <= 100):
        raise ValueError(f"Ölçüm aralık dışı veya geçersiz ({t}, {h})")
    return t, h


def sensor():
    aygitlar = [p.parent for p in Path("/sys/bus/iio/devices").glob("iio:device*/name")
                if p.read_text().strip() == "hdc2010"]
    if len(aygitlar) != 1:
        raise RuntimeError(f"Tek bir HDC2010 bekleniyor. Bulunan {len(aygitlar)}")

    def oku(ad):
        return float((aygitlar[0] / ("in_" + ad)).read_text())

    ts, of, hs = oku("temp_scale"), oku("temp_offset"), oku("humidityrelative_scale")
    if not (ts > 0 and hs > 0):
        raise ValueError("Sensör ölçeği geçersiz.")

    def ornek():
        return kontrol((oku("temp_raw") + of) * ts / 1000,
                       oku("humidityrelative_raw") * hs / 1000)
    return ornek


def csv_oku(yol):
    with yol.open(encoding="utf-8-sig", newline="") as dosya:
        veri = csv.DictReader(dosya)
        satirlar = []
        for i, r in enumerate(veri):
            if int(r["s"]) != i:
                raise ValueError("Kayıtta eksik veya sırasız örnek var.")
            satirlar.append(kontrol(float(r["temp_c"]), float(r["rh_pct"])))
    if len(satirlar) <= PENCERE:
        raise ValueError("Kayıt çok kısa.")
    return satirlar


def ozellikler(gecmis):
    # Mutlak ortam değerleri yerine her kanalı son ölçüme göre merkezle.
    if len(gecmis) != PENCERE:
        raise ValueError("Pencere uzunluğu geçersiz.")
    x = []
    for seri in zip(*gecmis):
        son = seri[-1]
        x.extend((seri[-2] - son, st.fmean(seri[-4:]) - son,
                  st.fmean(seri) - son, st.median(seri) - son))
    return x


def tahmin(model, gecmis):
    x = ozellikler(gecmis)
    sonuc = []
    for son, agirlik in zip(gecmis[-1], model["agirlik"]):
        delta = sum(w * (v - m) / s for w, v, m, s in
                    zip(agirlik[1:], x, model["ortalama"], model["olcek"]))
        sonuc.append(son + agirlik[0] + delta)
    return tuple(sonuc)


def sapma(model, gercek, beklenen):
    oran = [abs(y - p) / e for y, p, e in zip(gercek, beklenen, model["esik"])]
    return max(oran), KANALLAR[oran.index(max(oran))]


def degerlendir(model, seri):
    hata, baz, sure = [[], []], [[], []], []
    sayac = 0
    for i in range(PENCERE, len(seri)):
        gecmis = seri[i-PENCERE:i]
        basla = time.perf_counter_ns()
        hedef = tahmin(model, gecmis)
        sure.append((time.perf_counter_ns() - basla) / 1e6)
        sayac += sapma(model, seri[i], hedef)[0] > 1
        for j in range(2):
            hata[j].append(abs(seri[i][j] - hedef[j]))
            baz[j].append(abs(seri[i][j] - seri[i-1][j]))
    return dict(metrik_adi="Sicaklik_MAE_C", metrik_degeri=st.fmean(hata[0]),
                ornek_sayisi=len(sure), gecikme_ort_ms=st.fmean(sure),
                gecikme_p95_ms=sorted(sure)[math.ceil(0.95 * len(sure))-1],
                ek_metrikler=dict(nem_mae_puan=st.fmean(hata[1]),
                                  son_deger_mae_c=st.fmean(baz[0]),
                                  son_deger_mae_nem_puan=st.fmean(baz[1]),
                                  sapma_sayisi=sayac))


def izle(model, adet, kayit):
    oku = sensor()
    pencere = deque(maxlen=PENCERE)
    beklenen = None
    print("BAHRIROTA   /   T3 GEMSTONE O1   /   HDC2010   /   CANLI   /   CPU")
    print("Her tahmin bir saniye önceki verilerle hesaplanır. Sapma eşiği 1,00.")
    dosya = kayit.open("x", newline="", encoding="utf-8") if kayit else None
    try:
        if dosya:
            yaz = csv.writer(dosya)
            yaz.writerow(["s", "temp_c", "rh_pct"])
        basla = time.monotonic()
        for i in range(adet):
            time.sleep(max(0, basla + i - time.monotonic()))
            if time.monotonic() - basla - i > 0.5:
                raise RuntimeError("Örnekleme gecikti. Kaydı ayrı oturumda yeniden başlatın.")
            t, h = oku()
            if dosya:
                yaz.writerow([i, f"{t:.6f}", f"{h:.6f}"])
                dosya.flush()
            satir = f"{i:3d} s  |  {t:6.3f} °C  {h:6.3f} %RH"
            if beklenen is not None:
                oran, kanal = sapma(model, (t, h), beklenen)
                durum = f"SAPMA ({kanal})" if oran > 1 else "olağan"
                satir += (f"  |  tahmin {beklenen[0]:.3f} °C  {beklenen[1]:.3f} %RH"
                          f"  |  oran {oran:5.2f}  {durum}")
            else:
                satir += f"  |  başlangıç {i+1}/{PENCERE}"
            pencere.append((t, h))
            if len(pencere) == PENCERE:
                beklenen = tahmin(model, list(pencere))
            print(satir, flush=True)
    finally:
        if dosya:
            dosya.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mod", choices=["test", "canli", "kontrol"], default="test")
    p.add_argument("--model", type=Path, default=KOK / "model/iklim.json")
    p.add_argument("--test-seti", type=Path, default=KOK / "docs/ilk80")
    p.add_argument("--sonuc", type=Path, default=Path("sonuc.json"))
    p.add_argument("--adet", type=int, default=60)
    p.add_argument("--kayit", type=Path)
    a = p.parse_args()
    if a.mod == "kontrol":
        t, h = sensor()()
        print(f"HDC2010  {t:.3f} °C  {h:.3f} %RH")
        return
    model = json.loads(a.model.read_text(encoding="utf-8"))
    if a.mod == "canli":
        if a.adet <= PENCERE:
            p.error("En az 11 ölçüm seçin.")
        izle(model, a.adet, a.kayit)
    else:
        sonuc = degerlendir(model, csv_oku(a.test_seti / "olcumler.csv"))
        metin = json.dumps(sonuc, indent=2, allow_nan=False)
        a.sonuc.parent.mkdir(exist_ok=True, parents=True)
        a.sonuc.write_text(metin + "\n", encoding="utf-8")
        print(metin)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        sys.exit(f"İşlem durdu. {exc}")
