"""
uji_kinerja.py
Uji kinerja layanan WMS dan WFS GeoMedis Surabaya.

Acuan: kriteria INSPIRE, respons awal layanan tampilan (view service) paling lama 5 detik.
Skrip mengirim GetMap (WMS 1.1.1, 800x600 PNG) dan GetFeature (WFS 2.0, GeoJSON)
berulang kali, lalu mengukur waktunya.

Contoh pemakaian (aplikasi harus sedang berjalan):
  python uji_kinerja.py --tahap sebelum
  python uji_kinerja.py --tahap sesudah
  python uji_kinerja.py --base http://localhost:8080/geoserver/Geomedis --n 10

Hasil ditambahkan ke hasil_kinerja.csv, sehingga data sebelum dan sesudah
perbaikan tersimpan dalam satu berkas.
"""
import argparse
import csv
import math
import os
import statistics
import time
import urllib.parse
import urllib.request
from datetime import datetime

LAYER_BAWAAN = "Geomedis:wilayah_kecamatan,Geomedis:rumah_sakit,Geomedis:titik_bottleneck,Geomedis:jaringan_jalan,Geomedis:rel_ka"
BBOX_SURABAYA = "112.55,-7.36,112.85,-7.18"   # xmin,ymin,xmax,ymax (lon/lat)
BATAS_DETIK = 5.0


def ukur(url):
    """Mengirim satu permintaan dan mengembalikan (waktu_detik, ukuran_byte, kode_http)."""
    mulai = time.perf_counter()
    with urllib.request.urlopen(url, timeout=60) as respon:
        isi = respon.read()
        kode = respon.status
    selesai = time.perf_counter()
    return selesai - mulai, len(isi), kode


def persentil_95(data):
    """P95 dengan metode peringkat terdekat."""
    urut = sorted(data)
    indeks = math.ceil(0.95 * len(urut)) - 1
    return urut[max(indeks, 0)]


def buat_url_wms(base, layer, bbox):
    param = {
        "service": "WMS", "version": "1.1.1", "request": "GetMap",
        "layers": layer, "styles": "", "srs": "EPSG:4326", "bbox": bbox,
        "width": 800, "height": 600, "format": "image/png", "transparent": "true",
    }
    return base + "/wms?" + urllib.parse.urlencode(param)


def buat_url_wfs(base, layer, bbox):
    param = {
        "service": "WFS", "version": "2.0.0", "request": "GetFeature",
        "typeNames": layer, "outputFormat": "application/json",
        "bbox": bbox + ",EPSG:4326",
    }
    return base + "/wfs?" + urllib.parse.urlencode(param)


def uji_satu_layer(jenis, url, n):
    waktu = []
    gagal = 0
    for _ in range(n):
        try:
            detik, _, _ = ukur(url)
            waktu.append(detik)
        except Exception as galat:
            gagal += 1
            print("   gagal:", galat)
    return waktu, gagal


def main():
    pengurai = argparse.ArgumentParser()
    pengurai.add_argument("--base", default="http://127.0.0.1:8000/geoserver/Geomedis",
                          help="alamat dasar layanan OGC (tanpa /wms atau /wfs)")
    pengurai.add_argument("--wms", default=LAYER_BAWAAN, help="daftar layer WMS, dipisah koma")
    pengurai.add_argument("--wfs", default=LAYER_BAWAAN, help="daftar layer WFS, dipisah koma")
    pengurai.add_argument("--bbox", default=BBOX_SURABAYA, help="xmin,ymin,xmax,ymax dalam lon/lat")
    pengurai.add_argument("--n", type=int, default=10, help="jumlah pengulangan per layer")
    pengurai.add_argument("--tahap", default="sebelum", help="sebelum atau sesudah perbaikan")
    pengurai.add_argument("--keluar", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil_kinerja.csv"))
    arg = pengurai.parse_args()

    base = arg.base.rstrip("/")
    baris = []
    waktu_uji = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    daftar = [("WMS GetMap", l.strip(), buat_url_wms) for l in arg.wms.split(",") if l.strip()]
    daftar += [("WFS GetFeature", l.strip(), buat_url_wfs) for l in arg.wfs.split(",") if l.strip()]

    for jenis, layer, pembuat in daftar:
        print(f"Menguji {jenis} {layer} ({arg.n} kali) ...")
        waktu, gagal = uji_satu_layer(jenis, pembuat(base, layer, arg.bbox), arg.n)
        if waktu:
            median = statistics.median(waktu)
            p95 = persentil_95(waktu)
            maks = max(waktu)
            status = "MEMENUHI" if (maks <= BATAS_DETIK and gagal == 0) else "PERLU PERBAIKAN"
            print(f"   median {median:.3f} s | P95 {p95:.3f} s | maks {maks:.3f} s | {status}")
            baris.append([arg.tahap, jenis, layer, arg.n, gagal, round(median, 3), round(p95, 3), round(maks, 3), BATAS_DETIK, status, waktu_uji, base])
        else:
            print("   semua permintaan gagal")
            baris.append([arg.tahap, jenis, layer, arg.n, gagal, "", "", "", BATAS_DETIK, "PERLU PERBAIKAN", waktu_uji, base])

    kepala = ["tahap", "layanan", "layer", "n", "gagal", "median_detik", "p95_detik", "maks_detik", "batas_detik", "status", "waktu_uji", "alamat_dasar"]
    baru = not os.path.exists(arg.keluar) or os.path.getsize(arg.keluar) == 0
    with open(arg.keluar, "a", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f)
        if baru:
            penulis.writerow(kepala)
        penulis.writerows(baris)

    lambat = [b for b in baris if b[5] != ""]
    if lambat:
        terlambat = max(lambat, key=lambda b: b[5])
        print(f"\nLayer paling lambat (median): {terlambat[1]} {terlambat[2]} = {terlambat[5]} detik")
    print("Hasil disimpan ke", arg.keluar)


if __name__ == "__main__":
    main()
