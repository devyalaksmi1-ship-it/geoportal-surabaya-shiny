"""
hitung_sus.py
Menghitung skor System Usability Scale (SUS) dari uji_pengguna_sus.csv.

Pemakaian:
  python hitung_sus.py uji_pengguna_sus.csv

Aturan hitung:
  butir ganjil (1,3,5,7,9)  -> skor dikurangi 1
  butir genap  (2,4,6,8,10) -> 5 dikurangi skor
  jumlah seluruh butir dikali 2,5 -> skor 0 sampai 100 (bukan persen)
Rata-rata umum sekitar 68; skor 80 ke atas termasuk sangat baik.
Baris yang diawali tanda # diabaikan.
"""
import csv
import statistics
import sys


def hitung_satu(butir):
    jumlah = 0
    for nomor, nilai in enumerate(butir, start=1):
        if nomor % 2 == 1:
            jumlah += nilai - 1
        else:
            jumlah += 5 - nilai
    return jumlah * 2.5


def kategori(skor):
    if skor >= 80:
        return "sangat baik"
    if skor >= 68:
        return "di atas rata-rata"
    return "di bawah rata-rata"


def main():
    if len(sys.argv) < 2:
        print("Pemakaian: python hitung_sus.py uji_pengguna_sus.csv")
        return
    berkas = sys.argv[1]
    with open(berkas, encoding="utf-8") as f:
        baris = [b for b in f.read().splitlines() if b.strip() and not b.lstrip().startswith("#")]

    pembaca = list(csv.DictReader(baris))
    if not pembaca:
        print("Belum ada data penguji pada", berkas)
        return

    semua_skor = []
    hasil_tugas = []
    waktu_tugas = []
    print(f"{'Penguji':<20}{'Skor SUS':>10}  Kategori")
    for b in pembaca:
        try:
            butir = [int(b[f"s{i}"]) for i in range(1, 11)]
        except (KeyError, ValueError):
            print(f"{b.get('penguji', '?'):<20}  data butir SUS tidak lengkap, dilewati")
            continue
        if any(n < 1 or n > 5 for n in butir):
            print(f"{b.get('penguji', '?'):<20}  ada nilai di luar 1 sampai 5, dilewati")
            continue
        skor = hitung_satu(butir)
        semua_skor.append(skor)
        print(f"{b['penguji']:<20}{skor:>10.1f}  {kategori(skor)}")
        for t in range(1, 6):
            h = (b.get(f"t{t}_hasil") or "").strip()
            d = (b.get(f"t{t}_detik") or "").strip()
            if h in ("0", "1"):
                hasil_tugas.append(int(h))
            if d:
                try:
                    waktu_tugas.append(float(d))
                except ValueError:
                    pass

    if not semua_skor:
        print("Tidak ada baris yang dapat dihitung.")
        return

    rata = statistics.mean(semua_skor)
    print("-" * 42)
    print(f"Jumlah penguji      : {len(semua_skor)}")
    print(f"Skor SUS rata-rata  : {rata:.1f}  ({kategori(rata)})")
    if hasil_tugas:
        print(f"Keberhasilan tugas  : {sum(hasil_tugas)} dari {len(hasil_tugas)} ({100 * sum(hasil_tugas) / len(hasil_tugas):.0f}%)")
    if waktu_tugas:
        print(f"Waktu tugas (median): {statistics.median(waktu_tugas):.1f} detik")


if __name__ == "__main__":
    main()
