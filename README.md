<div align="center">

<img src="01.%20DATA/Logo.png" alt="Logo GeoMedis" width="130">

# GeoMedis Surabaya

**WebGIS Aksesibilitas Rumah Sakit, Titik *Bottleneck* Perlintasan Rel KA, dan Zonasi Risiko Kota Surabaya**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Shiny](https://img.shields.io/badge/Shiny_for_Python-1.0%2B-4F9DA6)
![PostGIS](https://img.shields.io/badge/PostgreSQL-PostGIS-336791?logo=postgresql&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?logo=leaflet&logoColor=white)
![GeoServer](https://img.shields.io/badge/GeoServer-WMS%2FWFS-4C9ED9)
![License](https://img.shields.io/badge/License-MIT-yellow)

[🌐 **Buka Aplikasi**](https://azelsva-geomedicsurabaya.share.connect.posit.cloud/) &nbsp;·&nbsp;
[🗺️ Portal WMS/WFS](https://azelsva-geomedicsurabaya.share.connect.posit.cloud/wms-wfs) &nbsp;·&nbsp;
[📘 Panduan Layanan](PANDUAN_LAYANAN.md)

<img src="docs/images/peta-utama.png" alt="Tampilan halaman peta GeoMedis Surabaya" width="900">

</div>

---

## 📑 Daftar Isi

1. [Deskripsi](#-deskripsi)
2. [Fitur Utama](#-fitur-utama)
3. [Tampilan Aplikasi](#️-tampilan-aplikasi)
4. [Arsitektur dan Alur Penelitian](#-arsitektur-dan-alur-penelitian)
5. [Teknologi](#-teknologi)
6. [Data](#-data)
7. [Basis Data PostGIS](#️-basis-data-postgis)
8. [Metode Analisis](#-metode-analisis)
9. [Struktur Direktori](#-struktur-direktori)
10. [Cara Menjalankan](#-cara-menjalankan)
11. [Layanan WMS/WFS dan API](#-layanan-wmswfs-dan-api)
12. [Publikasi (Deployment)](#-publikasi-deployment)
13. [Ringkasan Hasil](#-ringkasan-hasil)
14. [Tim Penyusun](#-tim-penyusun)
15. [Lisensi dan Sumber Data](#-lisensi-dan-sumber-data)

---

## 📌 Deskripsi

**GeoMedis Surabaya** adalah aplikasi WebGIS yang memetakan **aksesibilitas rumah sakit rujukan** di Kota Surabaya. Aplikasi ini menggabungkan tiga hal dalam satu geoportal:

1. **Rute layanan kesehatan.** Pengguna menandai lokasi kejadian pada peta, lalu aplikasi mencari rumah sakit terdekat berdasarkan rute jalan nyata, jam sibuk, cuaca, dan tundaan di perlintasan sebidang rel kereta api.
2. **Zonasi ketimpangan layanan.** Setiap kecamatan dari 31 kecamatan diberi status *Aman*, *Risiko Sedang*, atau *Risiko Tinggi* berdasarkan jumlah rumah sakit di wilayahnya.
3. **Layanan data terbuka.** Seluruh layer tersedia sebagai **WMS/WFS** yang dapat dimuat ke QGIS, serta dapat diunduh sebagai CSV, GeoJSON, dan peta kartografi A3 (PDF).

Proyek ini adalah **Tugas Besar Infrastruktur Informasi Geospasial (IIG)**, Departemen Teknik Geomatika, FTSPK, Institut Teknologi Sepuluh Nopember (ITS).

---

## ✨ Fitur Utama

| Halaman | Fungsi |
| --- | --- |
|`/peta` | Peta interaktif 5 layer, rute ke rumah sakit, tombol *Gunakan Lokasi Saya*, pilihan *Detour Flyover*, analisis PostGIS, dan unduh peta A3 (PDF) |
|`/dashboard` | Statistik ketimpangan akses rumah sakit per kecamatan, ekspor CSV dan PDF |
|`/katalog` | Daftar 68 rumah sakit beserta saringan kelas, ekspor CSV |
|`/wms-wfs` | Alamat layanan WMS/WFS dengan tombol salin dan contoh GeoJSON |
|`/tentang` | Profil tugas, metadata dataset (unduh GeoJSON per layer), dan ringkasan 3 fungsi PostGIS |

Fitur teknis lain:

- Estimasi waktu tempuh memakai **OSRM**, faktor **jam sibuk** (×1,35), faktor **hujan** dari Open-Meteo (×1,15), dan **tundaan 10 menit** pada perlintasan rel.
- Lima kelas prioritas rumah sakit berdasarkan waktu tempuh.
- Empat pilihan basemap: Esri Street Map, Esri World Imagery, OpenStreetMap, dan OpenTopoMap.
- Aplikasi tetap berjalan tanpa PostgreSQL dan GeoServer, karena memakai data cadangan di `01. DATA/` dan endpoint WMS/WFS bawaan.

---

## Tampilan Aplikasi

<table>
  <tr>
    <td width="50%"><img src="<img width="634" height="329" alt="image" src="https://github.com/user-attachments/assets/a9562081-fd59-47f7-b79e-2121e5700663" />
" alt="Rute ke rumah sakit"><br><sub><b>Rute dan tabel prioritas rumah sakit</b></sub></td>
    <td width="50%"><img src="<img width="631" height="329" alt="image" src="https://github.com/user-attachments/assets/0c062746-997b-410d-8719-375b1ac0a261" />
" alt="Dashboard"><br><sub><b>Dashboard ketimpangan akses per kecamatan</b></sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="<img width="632" height="332" alt="image" src="https://github.com/user-attachments/assets/c1a90737-37fc-460e-85e6-d96043a55080" />
" alt="Katalog rumah sakit"><br><sub><b>Katalog 68 rumah sakit</b></sub></td>
    <td width="50%"><img src="<img width="640" height="329" alt="image" src="https://github.com/user-attachments/assets/682d4843-3500-4737-825d-2ca0cb19a2c2" />
" alt="Portal WMS/WFS"><br><sub><b>Portal layanan WMS/WFS</b></sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="<img width="591" height="371" alt="Screenshot 2026-12-03 224245" src="https://github.com/user-attachments/assets/f2877674-c004-4552-b675-54f943cb9710" />
" alt="Layer di QGIS"><br><sub><b>Layer WMS/WFS dimuat di QGIS</b></sub></td>
    <td width="50%"><img src="<img width="423" height="298" alt="image" src="https://github.com/user-attachments/assets/fd0effc1-5e65-4c6c-a7a2-c66d490c3e07" />
" alt="Peta kartografi A3"><br><sub><b>Peta kartografi A3 (hasil ekspor PDF)</b></sub></td>
  </tr>
</table>

---

## Arsitektur dan Alur Penelitian

Basis data **PostgreSQL/PostGIS** menjadi sumber data tunggal. WebGIS membacanya langsung, sedangkan GeoServer membacanya untuk layanan OGC yang dipakai QGIS.

<div align="center">
  <img src="docs/images/arsitektur-sistem.png" alt="Arsitektur sistem" width="820">
</div>

Alur pengerjaan dari pengumpulan data sampai publikasi:

<div align="center">
  <img src="docs/images/alur-penelitian.png" alt="Diagram alir penelitian" width="420">
</div>

---

## Teknologi

| Lapisan | Teknologi |
| --- | --- |
| Bahasa dan kerangka | Python 3.11+, Shiny for Python, Starlette, Uvicorn |
| Peta web | Leaflet.js 1.9.4 |
| Basis data spasial | PostgreSQL 15, PostGIS, `psycopg2-binary` |
| Layanan OGC | GeoServer 3.0.x (WMS/WFS) dan endpoint WMS/WFS bawaan aplikasi |
| Routing dan cuaca | OSRM (`router.project-osrm.org`), Open-Meteo |
| Peta cetak | ReportLab, Pillow, pyproj |
| Pengujian layanan | QGIS Desktop |

---

## Data

Semua dataset disimpan di folder `01. DATA/` (EPSG:4326) dan diimpor ke PostGIS dalam EPSG:32749 (UTM Zona 49S).

| Dataset | Berkas | Geometri | Jumlah | Sumber |
| --- | --- | --- | --- | --- |
| Rumah sakit | `rumah_sakit.geojson` | Titik | 68 | Kemenkes RI (2026) |
| Titik *bottleneck* perlintasan rel | `bottleneck_rel_ka.json` | Titik | 160 | OpenStreetMap (2026) |
| Batas kecamatan | `wilayah_kecamatan.geojson` | Poligon | 31 | BIG 1:25.000, Ina-Geoportal (2026) |
| Jaringan jalan | `jaringan_jalan_bernama.geojson` | Garis | 8.626 segmen | RBI BIG 1:25.000 dan OSM (2026) |
| Jalur rel kereta api | `rel_ka.geojson` | Garis | 120 | RBI 25K BIG, RELKA_LN_25K (2022) |

Metadata dan sumber lengkap ada di `metadata.csv` dan `sumber_data.csv`.

---

## Basis Data PostGIS

Basis data `geomedis_surabaya` memiliki **6 tabel** dengan indeks spasial GiST pada kolom `geom`.

<div align="center">
  <img src="<img width="607" height="641" alt="image" src="https://github.com/user-attachments/assets/ce1ac0b8-150c-47e8-a42e-4783d3c43972" />
" alt="ERD basis data" width="800">
</div>

| Tabel | Geometri | Keterangan |
| --- | --- | --- |
| `wilayah_kecamatan` | MultiPolygon | Tabel induk, 31 kecamatan |
| `rumah_sakit` | Point | Relasi ke `wilayah_kecamatan` melalui `kecamatan_id` |
| `jaringan_jalan` | MultiLineString | Segmen jalan, kelas jalan, dan panjang |
| `titik_bottleneck` | Point | Relasi ke `wilayah_kecamatan` dan `rel_ka` |
| `rel_ka` | MultiLineString | Jalur rel kereta api |
| `dataset_metadata` | - | Katalog metadata dataset |

Tiga fungsi analisis spasial dibuat di `02. SQL/04_views_functions.sql`:

| Fungsi | Kegunaan | Fungsi PostGIS |
| --- | --- | --- |
| `fn_disparity_kecamatan()` | Ketimpangan akses rumah sakit per kecamatan | `ST_Area`, `ST_Intersects` |
| `fn_rs_dalam_radius(lon, lat, radius)` | Rumah sakit dalam radius (5 km) dari titik kejadian | `ST_DWithin`, `ST_Distance`, `ST_Transform` |
| `fn_bottleneck_sekitar_titik(lon, lat, radius)` | Perlintasan rel dalam radius (3 km) | `ST_DWithin`, `ST_Distance`, `ST_Transform` |

---

## Metode Analisis

**Status zona kecamatan**

| Jumlah RS dalam kecamatan | Status zona |
| --- | --- |
| 2 atau lebih | 🟢 Aman |
| 1 | 🟡 Risiko Sedang |
| 0 | 🔴 Risiko Tinggi |

**Waktu tempuh**

```text
waktu tempuh (menit) = (durasi OSRM × faktor jam sibuk × faktor hujan) + tundaan perlintasan rel
```

Jam sibuk ditetapkan pukul 06.30–09.00 dan 16.00–19.30 WIB. Jika OSRM tidak dapat dijangkau, aplikasi memakai garis lurus dan kecepatan 35 km/jam.

**Kelas prioritas rumah sakit**

| Waktu tempuh | Kelas |
| --- | --- |
| ≤ 12 menit | Prioritas 1 (Terdekat) |
| > 12 sampai 25 menit | Prioritas 2 (Dekat) |
| > 25 sampai 40 menit | Prioritas 3 (Sedang) |
| > 40 sampai 55 menit | Prioritas 4 (Jauh) |
| > 55 menit | Prioritas 5 (Kritis) |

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
│   └── backup.dump              # pg_dump (PostgreSQL 15 + PostGIS)
├── 03. SCRIPT/
│   ├── 01_Program.py            # Backend: analisis, routing, API, ekspor, WMS/WFS
│   └── 02_UI.py                 # Antarmuka: CSS, JS, Leaflet
├── docs/
│   └── images/                  # Gambar untuk README
├── app.py                       # Entrypoint untuk `shiny run`
├── main.py                      # Entrypoint ASGI (uvicorn / hosting)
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

- Python 3.11 atau lebih baru
- PostgreSQL + PostGIS *(opsional; tanpa ini aplikasi memakai data cadangan)*
- GeoServer 3.0.x + Java JDK dan QGIS Desktop *(opsional, untuk layanan WMS/WFS)*

### 1. Salin repository dan pasang pustaka

```bash
git clone https://github.com/devyalaksmi1-ship-it/geoportal-surabaya-shiny.git
cd geoportal-surabaya-shiny
pip install -r requirements.txt
```

### 2. Menjalankan aplikasi (cara tercepat, tanpa basis data)

```bash
python -m shiny run app.py
```

Buka **http://127.0.0.1:8000**. Tanpa PostgreSQL, aplikasi otomatis membaca data dari `01. DATA/`.

### 3. Menyiapkan basis data PostGIS (opsional)

1. Buat basis data `geomedis_surabaya` melalui pgAdmin atau `psql`.
2. Jalankan skrip di folder `02. SQL/` secara berurutan: `01_aktivasi_postgis.sql`, `02_tabel_dan_indeks.sql`, lalu `04_views_functions.sql`.
3. Isi data dari `01. DATA/`:

```powershell
$env:PGPASSWORD = "PASSWORD_POSTGRES_KAMU"
python "03. SCRIPT\01_Program.py" --import-postgis
```

Variabel lain yang bisa diatur: `PGHOST` (bawaan `localhost`), `PGPORT` (`5432`), `PGUSER` (`postgres`), dan `PGDATABASE` (`geomedis_surabaya`). Variabel dapat disimpan di berkas `.env` pada folder proyek.

**Alternatif: pulihkan dari `backup.dump`**

```powershell
$env:PGPASSWORD = "PASSWORD_POSTGRES_KAMU"
createdb -U postgres geomedis_surabaya
psql -U postgres -d geomedis_surabaya -c "CREATE EXTENSION postgis;"
pg_restore -U postgres -d geomedis_surabaya --no-owner "02. SQL\backup.dump"
```

### 4. Menjalankan dengan PostGIS aktif

```powershell
$env:PGPASSWORD = "PASSWORD_POSTGRES_KAMU"
python "03. SCRIPT\01_Program.py"
```

> **Keamanan:** berkas `.env` berisi kata sandi basis data dan sudah dikecualikan lewat `.gitignore`. Jangan pernah meng-*commit* berkas ini.

---

## Layanan WMS/WFS dan API

Layer dipublikasikan melalui GeoServer (workspace `Geomedis`) dan juga tersedia lewat endpoint bawaan aplikasi, sehingga tetap dapat dipakai di QGIS ketika GeoServer tidak berjalan.

| Layanan | Alamat |
| --- | --- |
| WFS | `/geoserver/Geomedis/wfs` |
| WMS | `/geoserver/Geomedis/wms` |
| OWS | `/geoserver/Geomedis/ows` |

Contoh untuk QGIS (aplikasi daring):

```text
https://azelsva-geomedicsurabaya.share.connect.posit.cloud/geoserver/Geomedis/wfs
https://azelsva-geomedicsurabaya.share.connect.posit.cloud/geoserver/Geomedis/wms
```

Layer: `rumah_sakit`, `wilayah_kecamatan`, `jaringan_jalan`, dan `titik_bottleneck`. Langkah penambahan ke QGIS dan konfigurasi GeoServer ada di [PANDUAN_LAYANAN.md](PANDUAN_LAYANAN.md).

**Endpoint API**

| Endpoint | Keterangan |
| --- | --- |
| `GET /api/health` | Status koneksi PostGIS |
| `GET /api/route` | Rute ke rumah sakit terdekat atau pilihan |
| `GET /api/analisis/disparity` | Hasil `fn_disparity_kecamatan()` |
| `GET /api/analisis/radius-rs` | Hasil `fn_rs_dalam_radius()` |
| `GET /api/analisis/bottleneck-sekitar` | Hasil `fn_bottleneck_sekitar_titik()` |
| `GET /api/export/csv` | Unduh CSV disparitas kecamatan |
| `GET /api/export/rs-csv` | Unduh CSV katalog rumah sakit |
| `GET /api/export/dataset/{layer}` | Unduh GeoJSON per layer |
| `GET /api/export/pdf` | Unduh peta kartografi A3 (PDF) |

---

## Publikasi (Deployment)

Aplikasi dipublikasikan di **Posit Connect Cloud** dengan menghubungkan repository ini. Dependensi dibaca dari `requirements.txt` dan `pyproject.toml`, dengan `main.py` sebagai entrypoint (`main:app`). Karena lingkungan publikasi tidak memiliki PostgreSQL maupun GeoServer, aplikasi berjalan dengan data cadangan dan endpoint WMS/WFS bawaan.

🔗 **https://azelsva-geomedicsurabaya.share.connect.posit.cloud/**

---

## Ringkasan Hasil

Dari analisis disparitas pada 31 kecamatan dan 68 rumah sakit:

| Status zona | Jumlah kecamatan |
| --- | --- |
| 🟢 Aman | 17 |
| 🟡 Risiko Sedang | 7 |
| 🔴 Risiko Tinggi | 7 |

- Kecamatan **Risiko Tinggi** (tanpa rumah sakit): Asem Rowo, Bulak, Gunung Anyar, Karang Pilang, Kenjeran, Krembangan, dan Sukomanunggal.
- Jumlah rumah sakit terbanyak ada di Kecamatan **Wonokromo** (8 rumah sakit).
- Ada **160 perlintasan sebidang** yang masing-masing diberi tundaan 10 menit pada perhitungan waktu tempuh.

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
  <img src="01.%20DATA/logo_geomatika.png" alt="Logo Teknik Geomatika" height="70">
</div>

---

## 📜 Lisensi dan Sumber Data

Kode program dirilis dengan lisensi **MIT** (lihat [LICENSE](LICENSE)).

Data bersumber dari **Kementerian Kesehatan RI**, **OpenStreetMap** (© kontributor OpenStreetMap, lisensi ODbL), dan **Badan Informasi Geospasial** melalui Ina-Geoportal. Basemap dari Esri, OpenStreetMap, dan OpenTopoMap. Layanan rute oleh OSRM dan data cuaca oleh Open-Meteo.

<div align="center">

⭐ Jika proyek ini bermanfaat, silakan beri bintang pada repository ini.

</div>
