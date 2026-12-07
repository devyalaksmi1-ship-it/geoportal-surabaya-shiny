<div align="center">

<img src="01.%20DATA/Logo.png" alt="Logo GeoMedis" width="120">

# Geoportal GeoMedis Surabaya

**Geoportal Aksesibilitas Rumah Sakit, Titik Bottleneck Perlintasan Rel Kereta Api, dan Zonasi Risiko Kota Surabaya**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Shiny](https://img.shields.io/badge/Shiny_for_Python-1.0%2B-4F9DA6)
![PostGIS](https://img.shields.io/badge/PostgreSQL-PostGIS-336791?logo=postgresql&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?logo=leaflet&logoColor=white)
![GeoServer](https://img.shields.io/badge/GeoServer-WMS%2FWFS-4C9ED9)
![License](https://img.shields.io/badge/License-MIT-yellow)

[Akses Geoportal](https://azelsva-geomedicsurabaya.share.connect.posit.cloud/) |
[Portal Layanan WMS/WFS](https://azelsva-geomedicsurabaya.share.connect.posit.cloud/wms-wfs) |
[Panduan Layanan](PANDUAN_LAYANAN.md)

</div>

---

## About Project

Repositori ini berisi tugas **Evaluasi Akhir Semester (EAS) Infrastruktur Informasi Geospasial (IIG)**, Departemen Teknik Geomatika, Fakultas Teknik Sipil, Perencanaan, dan Kebumian (FTSPK), Institut Teknologi Sepuluh Nopember (ITS), dengan wilayah studi **Kota Surabaya, Provinsi Jawa Timur**.

Geoportal GeoMedis Surabaya menyajikan informasi spasial mengenai aksesibilitas rumah sakit rujukan yang menggabungkan tiga komponen utama dalam satu sistem terintegrasi:

1. **Rute layanan kesehatan.** Pengguna menandai lokasi kejadian pada peta, kemudian sistem mencari rumah sakit terdekat berdasarkan rute jaringan jalan OSRM, kondisi jam sibuk, cuaca real-time, dan tundaan pada perlintasan sebidang rel kereta api.
2. **Zonasi ketimpangan layanan kesehatan.** Setiap kecamatan dari 31 kecamatan di Kota Surabaya diklasifikasikan ke dalam status Aman, Risiko Sedang, atau Risiko Tinggi berdasarkan jumlah ketersediaan rumah sakit di wilayahnya.
3. **Layanan data spasial terbuka.** Seluruh layer tersedia sebagai layanan standar OGC (WMS dan WFS) yang dapat dimuat langsung pada QGIS Desktop, serta dapat diunduh dalam format CSV, GeoJSON, dan peta kartografi berukuran A3 (PDF).

---

## Daftar Isi

1. [About Project](#about-project)
2. [Workflow](#workflow)
3. [Fitur Geoportal](#fitur-geoportal)
4. [Tampilan Aplikasi](#tampilan-aplikasi)
5. [Wilayah Studi](#wilayah-studi)
6. [Teknologi](#teknologi)
7. [Data](#data)
8. [Basis Data PostGIS](#basis-data-postgis)
9. [Metode Analisis](#metode-analisis)
10. [Struktur Direktori](#struktur-direktori)
11. [Cara Menjalankan](#cara-menjalankan)
12. [Layanan WMS/WFS dan API](#layanan-wmswfs-dan-api)
13. [Publikasi](#publikasi)
14. [Ringkasan Hasil](#ringkasan-hasil)
15. [Catatan dan Keterbatasan](#catatan-dan-keterbatasan)
16. [Tim Penyusun](#tim-penyusun)
17. [Lisensi dan Sumber Data](#lisensi-dan-sumber-data)

---

## Workflow

Basis data PostgreSQL/PostGIS menjadi sumber data tunggal (*single source of truth*). Geoportal membaca basis data tersebut secara langsung (atau beralih otomatis ke cadangan lokal di `01. DATA/` saat luring), sedangkan GeoServer membacanya untuk menyediakan layanan OGC yang digunakan oleh QGIS.

```mermaid
flowchart LR
    A["Dataset Spasial<br/>(Kemenkes, BIG, OSM)"] --> B["Standardisasi CRS<br/>(EPSG:4326 ke 32749)"]
    B --> C[("PostGIS<br/>geomedis_surabaya")]
    C --> D["GeoServer 3.0.x<br/>(WMS / WFS)"]
    C --> E["Backend Shiny<br/>(01_Program.py)"]
    F["API Eksternal<br/>(OSRM & Open-Meteo)"] --> E
    E --> G["Geoportal Web<br/>(Posit Connect Cloud)"]
    D --> H["QGIS Desktop"]
```

| Tahap | Berkas | Keterangan |
| --- | --- | --- |
| 1 | `01. DATA/` | Pengumpulan dan penyeragaman dataset spasial (rumah sakit, batas kecamatan, jalan, rel KA, bottleneck) |
| 2 | `02. SQL/*.sql` | Pembuatan skema basis data PostGIS (6 tabel, indeks GiST, dan 3 fungsi analisis PL/pgSQL) |
| 3 | `03. SCRIPT/01_Program.py` | Backend analisis spasial, kalkulasi rute OSRM, cuaca Open-Meteo, ekspor PDF/CSV, dan endpoint WMS/WFS |
| 4 | `03. SCRIPT/02_UI.py` | Antarmuka web interaktif berbasis Shiny for Python dan Leaflet.js |
| 5 | `main.py` & `app.py` | Entrypoint aplikasi lokal maupun publikasi ke Posit Connect Cloud |

Langkah konfigurasi GeoServer, penambahan layer pada QGIS, dan pemakaian endpoint API dijelaskan lebih rinci pada [PANDUAN_LAYANAN.md](PANDUAN_LAYANAN.md).

---

## Fitur Geoportal

<p align="center">
  <img src="gambar_untuk_readme/2_overview-fitur.png" alt="Antarmuka Utama dan Komponen Fitur Geoportal GeoMedis Surabaya" width="100%">
  <br>
  <em>Gambar 1. Tampilan antarmuka utama halaman Rute Layanan Kesehatan beserta panel kontrol layer, pilihan basemap, dan ringkasan rute terpilih.</em>
</p>

### Komponen Antarmuka Peta (`/peta`)

| No | Komponen | Fungsi |
| --- | --- | --- |
| 1 | **Menu Navigasi Utama** | Berpindah antarhalaman: Rute Layanan Kesehatan (`/peta`), Persebaran Layanan (`/dashboard`), Katalog RS Kemenkes (`/katalog`), Layanan WMS/WFS (`/wms-wfs`), dan Tentang (`/tentang`) |
| 2 | **Kontrol Layer** | Menyalakan atau mematikan layer Batas Kecamatan, Jaringan Jalan, Jalur Rel KA, Rumah Sakit, Buffer Gradasi, dan Titik Bottleneck Rel KA |
| 3 | **Opsi Detour Flyover** | Simulasi penghindaran hambatan perlintasan sebidang rel kereta api pada perhitungan waktu tempuh |
| 4 | **Gunakan Lokasi Saya** | Mendeteksi koordinat GPS pengguna secara otomatis sebagai titik awal pencarian rute rumah sakit terdekat |
| 5 | **Pilihan Basemap** | Mengganti peta dasar antara Esri Street Map, Esri World Imagery, OpenStreetMap, dan OpenTopoMap |
| 6 | **Panel Ringkasan & Ekspor PDF** | Menampilkan rumah sakit rujukan terpilih, estimasi waktu tempuh, kelas prioritas, hasil kueri radius PostGIS, dan tombol unduh peta kartografi A3 (PDF) |

### Halaman dan Kemampuan Sistem

| Halaman | Fungsi |
| --- | --- |
| `/peta` | Peta interaktif dengan enam layer, perutean otomatis menuju rumah sakit terdekat, simulasi Detour Flyover, analisis radius PostGIS, dan ekspor peta cetak A3 (PDF) |
| `/dashboard` | Statistik ketimpangan akses rumah sakit per kecamatan (31 kecamatan), dilengkapi ekspor tabel CSV dan laporan PDF |
| `/katalog` | Daftar lengkap 68 rumah sakit di Kota Surabaya beserta filter kelas rumah sakit dan ekspor CSV |
| `/wms-wfs` | Alamat layanan standar OGC (WMS/WFS/OWS) beserta pratinjau struktur data GeoJSON |
| `/tentang` | Profil tugas EAS IIG, metadata dataset dengan tautan unduh GeoJSON per layer, dan ringkasan fungsi PostGIS |

Fitur teknis tambahan:
- Estimasi waktu tempuh menggunakan **OSRM**, dikalibrasi dengan faktor jam sibuk sebesar **1,35**, faktor hujan sebesar **1,15** (data cuaca real-time Open-Meteo), dan tundaan **10 menit** pada setiap perlintasan sebidang rel kereta api.
- Pengelompokan rumah sakit ke dalam **lima kelas prioritas** berdasarkan waktu tempuh.
- Mekanisme *fallback* otomatis menggunakan data lokal pada folder `01. DATA/` dan endpoint WMS/WFS bawaan apabila PostgreSQL atau GeoServer sedang tidak aktif.

---

## Tampilan Aplikasi

### 1. Halaman Utama Rute Layanan Kesehatan (`/peta`)

<p align="center">
  <img src="gambar_untuk_readme/1_peta-utama.png" alt="Halaman peta Rute Layanan Kesehatan dengan pop-up detail rumah sakit" width="95%">
  <br>
  <em>Gambar 2. Visualisasi rute terpendek menuju rumah sakit rujukan terdekat beserta pop-up informasi fasilitas, foto, alamat, dan kelas prioritas.</em>
</p>

### 2. Persebaran Layanan: Ketimpangan Akses Rumah Sakit (`/dashboard`)

<p align="center">
  <img src="gambar_untuk_readme/3_dashboard.png" alt="Dashboard persebaran layanan dan ketimpangan akses per kecamatan" width="95%">
  <br>
  <em>Gambar 3. Halaman dashboard statistik distribusi jumlah rumah sakit dan status zonasi risiko pada 31 kecamatan di Kota Surabaya.</em>
</p>

### 3. Katalog Rumah Sakit Kemenkes RI (`/katalog`)

<p align="center">
  <img src="gambar_untuk_readme/4_katalog.png" alt="Katalog rumah sakit Kemenkes RI di Kota Surabaya" width="95%">
  <br>
  <em>Gambar 4. Halaman katalog 68 rumah sakit rujukan lengkap dengan fitur pencarian, penyaringan kelas rumah sakit, dan ekspor CSV.</em>
</p>

### 4. Portal Layanan WMS/WFS (`/wms-wfs`)

<p align="center">
  <img src="gambar_untuk_readme/5_wms-wfs.png" alt="Portal layanan OGC WMS dan WFS" width="95%">
  <br>
  <em>Gambar 5. Halaman dokumentasi endpoint layanan WMS/WFS/OWS beserta contoh respons GeoJSON untuk integrasi ke perangkat lunak GIS.</em>
</p>

### 5. Integrasi Layer WMS/WFS pada QGIS Desktop

<p align="center">
  <img src="gambar_untuk_readme/6_qgis.png" alt="Layer GeoMedis Surabaya dimuat pada QGIS Desktop" width="95%">
  <br>
  <em>Gambar 6. Hasil pemanggilan dan tampilan layer spasial GeoMedis Surabaya melalui layanan WFS/WMS pada QGIS Desktop.</em>
</p>

### 6. Peta Kartografi A3 (Hasil Ekspor PDF)

<p align="center">
  <img src="gambar_untuk_readme/7_peta-a3.png" alt="Peta kartografi A3 hasil ekspor Geoportal GeoMedis Surabaya" width="95%">
  <br>
  <em>Gambar 7. Hasil keluaran cetak peta kartografi ukuran A3 (PDF) yang dilengkapi legenda, skala grafis, arah utara, grid koordinat, dan ringkasan rute.</em>
</p>

---

## Wilayah Studi

**Kota Surabaya, Provinsi Jawa Timur** (31 kecamatan, 68 rumah sakit rujukan). Alasan pemilihan wilayah studi:

- **Kepadatan penduduk dan mobilitas tinggi.** Sebagai kota metropolitan terbesar kedua di Indonesia, waktu tempuh menuju fasilitas kesehatan gawat darurat sangat dipengaruhi oleh kemacetan jam sibuk dan kondisi cuaca.
- **Keberadaan perlintasan sebidang rel kereta api.** Terdapat 160 titik perlintasan sebidang jalur kereta api aktif yang membelah jaringan jalan utama kota dan berpotensi menimbulkan tundaan (*bottleneck*) perjalanan.
- **Variasi distribusi fasilitas kesehatan antarkecamatan.** Sebaran rumah sakit terkonsentrasi di wilayah pusat dan timur kota, sementara beberapa kecamatan di wilayah pinggiran utara, barat, dan tenggara belum memiliki rumah sakit.
- **Ketersediaan data spasial resmi.** Didukung oleh data batas administrasi skala 1:25.000 dari Badan Informasi Geospasial (BIG), data fasilitas kesehatan Kementerian Kesehatan RI, serta jaringan jalan dan rel kereta api.

---

## Teknologi

| Lapisan | Teknologi |
| --- | --- |
| Bahasa dan kerangka kerja | Python 3.11 atau lebih baru, Shiny for Python, Starlette, Uvicorn |
| Peta interaktif | Leaflet.js 1.9.4 |
| Basis data spasial | PostgreSQL 15, PostGIS, psycopg2-binary |
| Layanan OGC | GeoServer 3.0.x (WMS dan WFS) serta endpoint WMS/WFS bawaan aplikasi |
| Perutean dan cuaca | OSRM (`router.project-osrm.org`) dan Open-Meteo |
| Peta cetak | ReportLab, Pillow, pyproj |
| Pengujian layanan | QGIS Desktop |

---

## Data

Seluruh dataset disimpan pada folder `01. DATA/` dalam sistem koordinat EPSG:4326, kemudian diimpor ke PostGIS dalam sistem koordinat EPSG:32749 (UTM Zona 49S).

| Dataset | Berkas | Geometri | Jumlah | Sumber |
| --- | --- | --- | --- | --- |
| Rumah sakit | `rumah_sakit.geojson` | Titik | 68 | Kemenkes RI (2026) |
| Titik bottleneck perlintasan rel | `bottleneck_rel_ka.json` | Titik | 160 | OpenStreetMap (2026) |
| Batas kecamatan | `wilayah_kecamatan.geojson` | Poligon | 31 | BIG 1:25.000, Ina-Geoportal (2026) |
| Jaringan jalan | `jaringan_jalan_bernama.geojson` | Garis | 8.626 segmen | RBI BIG 1:25.000 dan OSM (2026) |
| Jalur rel kereta api | `rel_ka.geojson` | Garis | 120 | RBI 25K BIG, RELKA_LN_25K (2022) |

Keterangan metadata dan sumber data lengkap tersedia pada berkas `metadata.csv` dan `sumber_data.csv`.

---

## Basis Data PostGIS

Basis data `geomedis_surabaya` terdiri atas enam tabel dengan indeks spasial GiST pada kolom `geom`.

| Tabel | Geometri | Keterangan |
| --- | --- | --- |
| `wilayah_kecamatan` | MultiPolygon | Tabel induk berisi 31 kecamatan |
| `rumah_sakit` | Point | Berelasi dengan `wilayah_kecamatan` melalui `kecamatan_id` |
| `jaringan_jalan` | MultiLineString | Segmen jalan beserta kelas dan panjangnya |
| `titik_bottleneck` | Point | Berelasi dengan `wilayah_kecamatan` dan `rel_ka` |
| `rel_ka` | MultiLineString | Jalur rel kereta api |
| `dataset_metadata` | Tidak ada | Katalog metadata dataset |

Tiga fungsi analisis spasial dibuat pada berkas `02. SQL/04_views_functions.sql`.

| Fungsi | Kegunaan | Fungsi PostGIS |
| --- | --- | --- |
| `fn_disparity_kecamatan()` | Menghitung ketimpangan akses rumah sakit per kecamatan | `ST_Area`, `ST_Intersects` |
| `fn_rs_dalam_radius(lon, lat, radius)` | Mencari rumah sakit dalam radius 5 km dari titik kejadian | `ST_DWithin`, `ST_Distance`, `ST_Transform` |
| `fn_bottleneck_sekitar_titik(lon, lat, radius)` | Mencari perlintasan rel dalam radius 3 km | `ST_DWithin`, `ST_Distance`, `ST_Transform` |

---

## Metode Analisis

### Status zona kecamatan

| Jumlah rumah sakit dalam kecamatan | Status zona |
| --- | --- |
| 2 atau lebih | Aman |
| 1 | Risiko Sedang |
| 0 | Risiko Tinggi |

### Waktu tempuh

```text
waktu tempuh (menit) = (durasi OSRM x faktor jam sibuk x faktor hujan) + tundaan perlintasan rel
```

Jam sibuk ditetapkan pukul 06.30 sampai 09.00 dan pukul 16.00 sampai 19.30 WIB. Apabila layanan OSRM tidak dapat dijangkau, sistem menggunakan jarak garis lurus dengan kecepatan 35 km/jam.

### Kelas prioritas rumah sakit

| Waktu tempuh | Kelas prioritas |
| --- | --- |
| 12 menit atau kurang | Prioritas 1 (Terdekat) |
| Lebih dari 12 sampai 25 menit | Prioritas 2 (Dekat) |
| Lebih dari 25 sampai 40 menit | Prioritas 3 (Sedang) |
| Lebih dari 40 sampai 55 menit | Prioritas 4 (Jauh) |
| Lebih dari 55 menit | Prioritas 5 (Kritis) |

---

## Struktur Direktori

```text
/
├── 01. DATA/                    # Dataset GeoJSON/JSON, metadata, dan logo
├── 02. SQL/                     # Skrip PostGIS, ERD, dan backup
│   ├── 01_aktivasi_postgis.sql
│   ├── 02_tabel_dan_indeks.sql
│   ├── 03_contoh_query.sql
│   ├── 04_views_functions.sql
│   └── backup.dump              # pg_dump (PostgreSQL 15 dan PostGIS)
├── 03. SCRIPT/
│   ├── 01_Program.py            # Backend: analisis, routing, API, ekspor, WMS/WFS
│   └── 02_UI.py                 # Antarmuka: CSS, JavaScript, Leaflet
├── gambar_untuk_readme/         # Gambar tangkapan layar untuk dokumentasi
├── app.py                       # Entrypoint untuk perintah shiny run
├── main.py                      # Entrypoint ASGI (uvicorn dan layanan hosting)
├── requirements.txt
├── pyproject.toml
├── vercel.json
├── PANDUAN_LAYANAN.md           # Panduan GeoServer, QGIS, dan API
├── LICENSE
└── README.md
```

---

## Cara Menjalankan

### Prasyarat

- Python 3.11 atau lebih baru.
- PostgreSQL dan PostGIS (opsional; tanpa keduanya aplikasi menggunakan data cadangan).
- GeoServer 3.0.x, Java JDK, dan QGIS Desktop (opsional, untuk layanan WMS/WFS).

### 1. Menyalin repository dan memasang pustaka

```bash
git clone https://github.com/devyalaksmi1-ship-it/geoportal-surabaya-shiny.git
cd geoportal-surabaya-shiny
pip install -r requirements.txt
```

### 2. Menjalankan aplikasi tanpa basis data

```bash
python -m shiny run app.py
```

Selanjutnya buka `http://127.0.0.1:8000` pada peramban. Apabila PostgreSQL tidak aktif, aplikasi membaca data dari folder `01. DATA/`.

### 3. Menyiapkan basis data PostGIS (opsional)

1. Buat basis data `geomedis_surabaya` melalui pgAdmin atau `psql`.
2. Jalankan skrip pada folder `02. SQL/` secara berurutan: `01_aktivasi_postgis.sql`, `02_tabel_dan_indeks.sql`, kemudian `04_views_functions.sql`.
3. Impor data dari folder `01. DATA/`.

```powershell
$env:PGPASSWORD = Read-Host "Masukkan kata sandi PostgreSQL"
python "03. SCRIPT\01_Program.py" --import-postgis
```

Variabel lingkungan lain yang dapat diatur adalah `PGHOST` (bawaan `localhost`), `PGPORT` (bawaan `5432`), `PGUSER` (bawaan `postgres`), dan `PGDATABASE` (bawaan `geomedis_surabaya`). Variabel tersebut dapat disimpan pada berkas `.env` di folder proyek, yang diisi oleh masing-masing pengguna pada komputernya sendiri.

**Alternatif: memulihkan basis data dari `backup.dump`**

```powershell
$env:PGPASSWORD = Read-Host "Masukkan kata sandi PostgreSQL"
createdb -U postgres geomedis_surabaya
psql -U postgres -d geomedis_surabaya -c "CREATE EXTENSION postgis;"
pg_restore -U postgres -d geomedis_surabaya --no-owner "02. SQL\backup.dump"
```

### 4. Menjalankan aplikasi dengan PostGIS aktif

```powershell
$env:PGPASSWORD = Read-Host "Masukkan kata sandi PostgreSQL"
python "03. SCRIPT\01_Program.py"
```

> **Catatan keamanan:** kata sandi basis data tidak dicantumkan di repository ini. Perintah di atas meminta kata sandi saat dijalankan, sehingga tidak tersimpan pada berkas apa pun. Berkas `.env` dikecualikan melalui `.gitignore` dan tidak boleh diunggah.

---

## Layanan WMS/WFS dan API

Layer dipublikasikan melalui GeoServer pada workspace `Geomedis`, dan tersedia pula melalui endpoint bawaan aplikasi sehingga layanan tetap dapat dipakai pada QGIS ketika GeoServer tidak berjalan.

| Layanan | Alamat |
| --- | --- |
| WFS | `/geoserver/Geomedis/wfs` |
| WMS | `/geoserver/Geomedis/wms` |
| OWS | `/geoserver/Geomedis/ows` |

Alamat layanan pada aplikasi yang telah dipublikasikan:

```text
https://azelsva-geomedicsurabaya.share.connect.posit.cloud/geoserver/Geomedis/wfs
https://azelsva-geomedicsurabaya.share.connect.posit.cloud/geoserver/Geomedis/wms
```

Layer yang tersedia adalah `rumah_sakit`, `wilayah_kecamatan`, `jaringan_jalan`, dan `titik_bottleneck`. Langkah penambahan layanan pada QGIS serta konfigurasi GeoServer dijelaskan pada [PANDUAN_LAYANAN.md](PANDUAN_LAYANAN.md).

### Endpoint API

| Endpoint | Keterangan |
| --- | --- |
| `GET /api/health` | Status koneksi PostGIS |
| `GET /api/route` | Rute menuju rumah sakit terdekat atau rumah sakit pilihan |
| `GET /api/analisis/disparity` | Hasil fungsi `fn_disparity_kecamatan()` |
| `GET /api/analisis/radius-rs` | Hasil fungsi `fn_rs_dalam_radius()` |
| `GET /api/analisis/bottleneck-sekitar` | Hasil fungsi `fn_bottleneck_sekitar_titik()` |
| `GET /api/export/csv` | Unduh CSV disparitas kecamatan |
| `GET /api/export/rs-csv` | Unduh CSV katalog rumah sakit |
| `GET /api/export/dataset/{layer}` | Unduh GeoJSON per layer |
| `GET /api/export/pdf` | Unduh peta kartografi A3 (PDF) |

---

## Publikasi

Geoportal dipublikasikan melalui Posit Connect Cloud dengan menghubungkan repository ini. Dependensi dibaca dari berkas `requirements.txt` dan `pyproject.toml`, dengan `main.py` sebagai entrypoint (`main:app`). Karena lingkungan publikasi tidak menyediakan PostgreSQL maupun GeoServer, aplikasi berjalan menggunakan data cadangan dan endpoint WMS/WFS bawaan.

Alamat geoportal: https://azelsva-geomedicsurabaya.share.connect.posit.cloud/

---

## Ringkasan Hasil

Analisis disparitas terhadap 31 kecamatan dan 68 rumah sakit menghasilkan pembagian status zona sebagai berikut.

| Status zona | Jumlah kecamatan |
| --- | --- |
| Aman | 17 |
| Risiko Sedang | 7 |
| Risiko Tinggi | 7 |

- Kecamatan berstatus Risiko Tinggi (tidak memiliki rumah sakit) adalah Asem Rowo, Bulak, Gunung Anyar, Karang Pilang, Kenjeran, Krembangan, dan Sukomanunggal.
- Jumlah rumah sakit terbanyak terdapat di Kecamatan Wonokromo, yaitu 8 rumah sakit.
- Terdapat 160 perlintasan sebidang rel kereta api yang masing-masing diberi tundaan 10 menit pada perhitungan waktu tempuh.

---

## Catatan dan Keterbatasan

- **Penalti waktu tempuh bersifat empiris.** Faktor penggali jam sibuk (1,35), faktor hujan (1,15), serta tambahan tundaan 10 menit per titik perlintasan sebidang rel kereta api merupakan asumsi pemodelan dan belum dikalibrasi dengan survei waktu tempuh lapangan secara langsung.
- **Tidak membedakan perlintasan sebidang dan tidak sebidang secara otomatis pada seluruh segmen.** Titik *bottleneck* merepresentasikan perpotongan antara jalur rel kereta api dan jaringan jalan; pada kondisi nyata beberapa ruas memiliki *flyover* atau *underpass* sehingga perlu menggunakan opsi simulasi **Detour Flyover** secara manual.
- **Klasifikasi zonasi risiko hanya berbasis jumlah fasilitas.** Status *Aman*, *Risiko Sedang*, dan *Risiko Tinggi* dihitung berdasarkan jumlah unit rumah sakit per kecamatan tanpa memperhitungkan kapasitas tempat tidur (BOR), tipe/kelas rumah sakit (A, B, C, D), maupun rasio jumlah penduduk per kecamatan.
- **Keterbatasan lingkungan hosting publikasi.** Layanan hosting Posit Connect Cloud pada paket gratis tidak menyediakan server basis data PostgreSQL/PostGIS maupun GeoServer secara langsung, sehingga geoportal daring berjalan menggunakan berkas data cadangan pada `01. DATA/` dan endpoint WMS/WFS bawaan aplikasi.

---

## Tim Penyusun

| No. | Nama | NRP |
| --- | --- | --- |
| 1 | Yurizka Salsabillah | 5016241034 |
| 2 | Aisha Clarissa Suwono | 5016241053 |
| 3 | Devya Laksmi Wardhani | 5016241075 |
| 4 | Avisa Azalia | 5016241098 |

**Dosen Pengampu:** Mohammad Rohmaneo Darminto, S.T., M.Sc.

Departemen Teknik Geomatika, FTSPK, Institut Teknologi Sepuluh Nopember (ITS), Surabaya.

<div align="center">
  <img src="01.%20DATA/logo_its.png" alt="Logo ITS" height="70">
  &nbsp;&nbsp;&nbsp;
  <img src="01.%20DATA/logo_geomatika.png" alt="Logo Departemen Teknik Geomatika" height="70">
</div>

---

## Lisensi dan Sumber Data

Kode program dirilis dengan lisensi MIT (lihat berkas [LICENSE](LICENSE)).

Data bersumber dari Kementerian Kesehatan RI, OpenStreetMap (hak cipta kontributor OpenStreetMap, lisensi ODbL), dan Badan Informasi Geospasial melalui Ina-Geoportal. Peta dasar berasal dari Esri, OpenStreetMap, dan OpenTopoMap. Layanan rute disediakan oleh OSRM dan data cuaca oleh Open-Meteo.
