"""
hitung_kesiapan_iig.py
Menghitung indeks kesiapan IIG dari evaluasi_kesiapan_iig.csv.

Pemakaian:
  python hitung_kesiapan_iig.py evaluasi_kesiapan_iig.csv

Isi kolom skor_1_5 dahulu (1 = sangat belum siap, 5 = sangat siap) sesuai rubrik
mata kuliah. Bila rubrik di kelas memakai skala lain, ubah nilai SKALA_MAKS.
Indeks = rata-rata skor tiap komponen, lalu dirata-ratakan dan dinyatakan 0 sampai 100.
"""
import csv
import statistics
import sys

SKALA_MAKS = 5


def main():
    berkas = sys.argv[1] if len(sys.argv) > 1 else "evaluasi_kesiapan_iig.csv"
    with open(berkas, encoding="utf-8", newline="") as f:
        baris = list(csv.DictReader(f))

    per_komponen = {}
    kosong = 0
    for b in baris:
        teks = (b.get("skor_1_5") or "").strip()
        if teks == "":
            kosong += 1
            continue
        skor = float(teks)
        if skor < 1 or skor > SKALA_MAKS:
            print(f"Skor di luar 1 sampai {SKALA_MAKS} pada indikator: {b['indikator']}")
            continue
        per_komponen.setdefault(b["komponen"], []).append(skor)

    if not per_komponen:
        print("Kolom skor_1_5 belum diisi.")
        return

    print(f"{'Komponen':<22}{'Rata-rata skor':>16}{'Indeks (0-100)':>16}")
    nilai = {}
    for nama, daftar in per_komponen.items():
        rata = statistics.mean(daftar)
        nilai[nama] = rata
        print(f"{nama:<22}{rata:>16.2f}{100 * rata / SKALA_MAKS:>16.1f}")

    indeks = 100 * statistics.mean(nilai.values()) / SKALA_MAKS
    terendah = min(nilai, key=nilai.get)
    print("-" * 54)
    print(f"Indeks kesiapan IIG : {indeks:.1f} dari 100")
    print(f"Komponen terendah   : {terendah} ({nilai[terendah]:.2f})")
    if kosong:
        print(f"Catatan: {kosong} indikator belum diberi skor dan tidak dihitung.")


if __name__ == "__main__":
    main()
