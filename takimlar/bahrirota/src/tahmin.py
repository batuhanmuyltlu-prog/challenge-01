import argparse, csv, glob, json, os, time
import numpy as np
import onnxruntime as ort

OLCEK = np.array([3.0, 3.0, 12.0, 40.0, 40.0, 35.0, 75.0, 100.0], dtype=np.float32)
SINIFLAR = {0: "Normal Calisma", 1: "Mekanik Titresim Anomalisi", 2: "Termal / Darbe Anomalisi"}

def oturum_ac(model_yolu):
    mevcut = ort.get_available_providers()
    secilen = [p for p in ["TIDLExecutionProvider", "CPUExecutionProvider"] if p in mevcut]
    if not secilen:
        secilen = ["CPUExecutionProvider"]
    sess = ort.InferenceSession(model_yolu, providers=secilen)
    return sess, sess.get_providers()

def kart_sensor_oku():
    # T3 Gemstone O1 ICM-20948 (IIO) ve termal bolgelerden canli okuma
    ax, ay, az, gx, gy, gz, sicaklik, nem = 0.02, -0.01, 9.81, 0.1, -0.1, 0.0, 38.5, 42.0
    for dev in sorted(glob.glob("/sys/bus/iio/devices/iio:device*")):
        try:
            def oku_f(ad, varsayilan):
                p = os.path.join(dev, ad)
                return float(open(p).read().strip()) if os.path.exists(p) else varsayilan
            ax = oku_f("in_accel_x_raw", ax) * oku_f("in_accel_scale", 1.0)
            ay = oku_f("in_accel_y_raw", ay) * oku_f("in_accel_scale", 1.0)
            az = oku_f("in_accel_z_raw", az) * oku_f("in_accel_scale", 1.0)
            gx = oku_f("in_anglvel_x_raw", gx) * oku_f("in_anglvel_scale", 1.0)
            gy = oku_f("in_anglvel_y_raw", gy) * oku_f("in_anglvel_scale", 1.0)
            gz = oku_f("in_anglvel_z_raw", gz) * oku_f("in_anglvel_scale", 1.0)
            if os.path.exists(os.path.join(dev, "in_temp_raw")):
                sicaklik = oku_f("in_temp_raw", sicaklik) * oku_f("in_temp_scale", 1.0)
            if os.path.exists(os.path.join(dev, "in_humidityrelative_raw")):
                nem = oku_f("in_humidityrelative_raw", nem) * oku_f("in_humidityrelative_scale", 1.0)
        except Exception:
            pass
    tz = "/sys/class/thermal/thermal_zone0/temp"
    if os.path.exists(tz):
        try:
            sicaklik = float(open(tz).read().strip()) / 1000.0
        except Exception:
            pass
    return np.array([[ax, ay, az, gx, gy, gz, sicaklik, nem]], dtype=np.float32)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mod", choices=["test", "canli"], default="test")
    ap.add_argument("--test-seti", default="test-seti")
    ap.add_argument("--sonuc", default="sonuc.json")
    ap.add_argument("--model", default="model/imu_anomali.onnx")
    args = ap.parse_args()

    sess, aktif_saglayicilar = oturum_ac(args.model)
    girdi_adi = sess.get_inputs()[0].name

    if args.mod == "canli":
        print(f"Aktif Hizlandirici Saglayicilar: {aktif_saglayicilar}")
        while True:
            t0 = time.perf_counter()
            ham = kart_sensor_oku()
            norm = ham / OLCEK
            cikti = sess.run(None, {girdi_adi: norm})[0][0]
            dt_ms = (time.perf_counter() - t0) * 1000.0
            sinif = int(np.argmax(cikti))
            print(f"[T3-GEM-O1] Ivme=({ham[0][0]:.2f},{ham[0][1]:.2f},{ham[0][2]:.2f}) Sicaklik={ham[0][6]:.1f}C | Durum: {SINIFLAR[sinif]} | Gecikme: {dt_ms:.2f} ms")
            time.sleep(0.5)

    ornekler, etiketler = [], []
    with open(os.path.join(args.test_seti, "imu_test.csv"), "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ornekler.append([float(row[k]) for k in ["ax", "ay", "az", "gx", "gy", "gz", "sicaklik_c", "nem_yuzde"]])
            etiketler.append(int(row["etiket"]))

    X = np.array(ornekler, dtype=np.float32) / OLCEK
    tahminler, gecikmeler = [], []
    for i in range(len(X)):
        t0 = time.perf_counter()
        cikti = sess.run(None, {girdi_adi: X[i:i+1]})[0][0]
        gecikmeler.append((time.perf_counter() - t0) * 1000.0)
        tahminler.append(int(np.argmax(cikti)))

    dogru = sum(1 for t, e in zip(tahminler, etiketler) if t == e)
    dogruluk = dogru / len(etiketler)
    f1_list = []
    for c in [0, 1, 2]:
        tp = sum(1 for t, e in zip(tahminler, etiketler) if t == c and e == c)
        fp = sum(1 for t, e in zip(tahminler, etiketler) if t == c and e != c)
        fn = sum(1 for t, e in zip(tahminler, etiketler) if t != c and e == c)
        f1_list.append((2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0.0)
    macro_f1 = sum(f1_list) / 3.0
    ort_ms = float(np.mean(gecikmeler))
    p95_ms = float(np.percentile(gecikmeler, 95))

    os.makedirs(os.path.dirname(os.path.abspath(args.sonuc)), exist_ok=True)
    sonuc_veri = {
        "metrik_adi": "Macro-F1",
        "metrik_degeri": round(macro_f1, 4),
        "fps": round(1000.0 / max(ort_ms, 0.001), 2),
        "gecikme_ort_ms": round(ort_ms, 4),
        "gecikme_p95_ms": round(p95_ms, 4),
        "ornek_sayisi": len(etiketler),
        "ek_metrikler": {"dogruluk": round(dogruluk, 4)}
    }
    with open(args.sonuc, "w", encoding="utf-8") as f:
        json.dump(sonuc_veri, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
