"""O1 HDC2010 ilk oturumundaki ham sayımları dönüştür ve zaman sırasıyla ayır."""
import argparse
import csv
import hashlib
from pathlib import Path


def oku(yol):
    with yol.open(encoding="utf-8-sig", newline="") as f:
        return [(int(s["t_raw"]), int(s["h_raw"])) for s in csv.DictReader(f)]


def kaydet(yol, satirlar):
    yol.parent.mkdir(parents=True, exist_ok=True)
    with yol.open("x", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["s", "temp_c", "rh_pct"])
        for s, (t, h) in enumerate(satirlar):
            tc = (t - 15887.515151) * 2.517700195 / 1000
            rh = h * 1.525878906 / 1000
            w.writerow([s, f"{tc:.6f}", f"{rh:.6f}"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ham", type=Path)
    p.add_argument("hedef", type=Path)
    args = p.parse_args()
    kayit = oku(args.ham)
    print("Ham sayı çiftleri SHA-256", hashlib.sha256(
        "".join(f"{t},{h}\n" for t, h in kayit).encode()).hexdigest())
    if len(kayit) != 240:
        p.error("İlk oturum 240 kayıt içermeli.")
    kaydet(args.hedef / "training/egitim.csv", kayit[:160])
    kaydet(args.hedef / "docs/ilk80/olcumler.csv", kayit[160:])
