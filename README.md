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

![Halaman peta Geoportal GeoMedis Surabaya](gambar_untuk_readme/1_peta-utama.png)



---

## Daftar Isi

1. [Deskripsi](#deskripsi)
2. [Fitur dan Halaman](#fitur-dan-halaman)
3. [Tampilan Aplikasi](#tampilan-aplikasi)
4. [Arsitektur dan Alur Penelitian](#arsitektur-dan-alur-penelitian)
5. [Teknologi](#teknologi)
6. [Data](#data)
7. [Basis Data PostGIS](#basis-data-postgis)
8. [Metode Analisis](#metode-analisis)
9. [Struktur Direktori](#struktur-direktori)
10. [Cara Menjalankan](#cara-menjalankan)
11. [Layanan WMS/WFS dan API](#layanan-wmswfs-dan-api)
12. [Publikasi](#publikasi)
13. [Ringkasan Hasil](#ringkasan-hasil)
14. [Tim Penyusun](#tim-penyusun)
15. [Lisensi dan Sumber Data](#lisensi-dan-sumber-data)

---

## Deskripsi

Geoportal GeoMedis Surabaya merupakan geoportal yang menyajikan informasi spasial mengenai aksesibilitas rumah sakit rujukan di Kota Surabaya. Geoportal ini menggabungkan tiga komponen dalam satu sistem.

1. **Rute layanan kesehatan.** Pengguna menandai lokasi kejadian pada peta, kemudian sistem mencari rumah sakit terdekat berdasarkan rute jaringan jalan, kondisi jam sibuk, cuaca, dan tundaan pada perlintasan sebidang rel kereta api.
2. **Zonasi ketimpangan layanan kesehatan.** Setiap kecamatan dari 31 kecamatan diberi status Aman, Risiko Sedang, atau Risiko Tinggi berdasarkan jumlah rumah sakit di wilayahnya.
3. **Layanan data spasial terbuka.** Seluruh layer tersedia sebagai layanan WMS dan WFS yang dapat dimuat pada QGIS, serta dapat diunduh dalam format CSV, GeoJSON, dan peta kartografi berukuran A3 (PDF).

Proyek ini disusun sebagai Tugas Besar mata kuliah Infrastruktur Informasi Geospasial (IIG), Departemen Teknik Geomatika, Fakultas Teknik Sipil, Perencanaan, dan Kebumian (FTSPK), Institut Teknologi Sepuluh Nopember (ITS).

---

## Fitur dan Halaman

| Halaman | Fungsi |
| --- | --- |
| `/peta` | Peta interaktif dengan lima layer, rute menuju rumah sakit, fitur Gunakan Lokasi Saya, opsi Detour Flyover, analisis PostGIS, dan unduh peta A3 (PDF) |
| `/dashboard` | Statistik ketimpangan akses rumah sakit per kecamatan, dengan ekspor CSV dan PDF |
| `/katalog` | Daftar 68 rumah sakit beserta saringan kelas dan ekspor CSV |
| `/wms-wfs` | Alamat layanan WMS/WFS beserta contoh data GeoJSON |
| `/tentang` | Profil tugas, metadata dataset (unduh GeoJSON per layer), dan ringkasan tiga fungsi PostGIS |

Fitur teknis lainnya:

- Estimasi waktu tempuh menggunakan OSRM, dengan faktor jam sibuk sebesar 1,35, faktor hujan sebesar 1,15 (data Open-Meteo), dan tundaan 10 menit pada setiap perlintasan rel.
- Lima kelas prioritas rumah sakit berdasarkan waktu tempuh.
- Empat pilihan peta dasar: Esri Street Map, Esri World Imagery, OpenStreetMap, dan OpenTopoMap.
- Geoportal tetap berjalan tanpa PostgreSQL dan GeoServer karena menggunakan data cadangan pada folder `01. DATA/` dan endpoint WMS/WFS bawaan aplikasi.

---

## Tampilan Aplikasi

### Persebaran layanan: ketimpangan akses rumah sakit per kecamatan

![Dashboard persebaran layanan](gambar_untuk_readme/3_dashboard.png)

### Katalog rumah sakit Kemenkes RI

![Katalog rumah sakit](gambar_untuk_readme/4_katalog.png)

### Portal layanan WMS/WFS

![Portal layanan WMS/WFS](gambar_untuk_readme/5_wms-wfs.png)

### Layer dimuat pada QGIS

![Layer pada QGIS](gambar_untuk_readme/6_qgis.png)

### Peta kartografi A3 (hasil ekspor PDF)

![Peta kartografi A3](gambar_untuk_readme/7_peta-a3.png)

---

## Arsitektur dan Alur Penelitian

Basis data PostgreSQL/PostGIS menjadi sumber data tunggal (*single source of truth*). Geoportal membaca basis data tersebut secara langsung (atau beralih otomatis ke cadangan lokal di `01. DATA/` saat luring), sedangkan GeoServer membacanya untuk menyediakan layanan OGC yang digunakan oleh QGIS.

### Arsitektur Sistem

```mermaid
flowchart TB
    subgraph DataLayer["1. Lapisan Data & Penyimpanan"]
        RAW["Dataset Spasial<br/>(GeoJSON / JSON / CSV)<br/>Folder 01. DATA/"]
        DB[("PostgreSQL 15 + PostGIS<br/>(geomedis_surabaya)<br/>EPSG:32749")]
        RAW -- "Impor ETL" --> DB
    end

    subgraph ExternalAPI["Layanan Eksternal"]
        OSRM["OSRM Routing API<br/>(Jaringan Jalan)"]
        METEO["Open-Meteo API<br/>(Data Cuaca Real-Time)"]
    end

    subgraph AppLayer["2. Lapisan Aplikasi & Server OGC"]
        SHINY["Backend Geoportal<br/>(Shiny for Python / Starlette)<br/>03. SCRIPT/01_Program.py"]
        GS["GeoServer 3.0.x<br/>(Workspace: Geomedis)"]
    end

    subgraph ClientLayer["3. Lapisan Klien & Publikasi"]
        WEB["Antarmuka Web Interaktif<br/>(Leaflet.js / Dashboard / Katalog / PDF A3)"]
        QGIS["QGIS Desktop & Klien GIS<br/>(Layanan WMS / WFS / OWS)"]
    end

    DB -- "Query Spasial (psycopg2)" --> SHINY
    RAW -. "Fallback Otomatis" .-> SHINY
    DB -- "Koneksi Store PostGIS" --> GS
    OSRM <--> SHINY
    METEO <--> SHINY

    SHINY --> WEB
    SHINY -. "Endpoint WMS/WFS Bawaan" .-> QGIS
    GS -- "OGC WMS / WFS" --> QGIS
```

### Diagram Alir Penelitian

```mermaid
flowchart TD
    A(["Mulai"]) --> B["<b>1. Pengumpulan Data Spasial</b><br/>• Rumah Sakit (Kemenkes RI)<br/>• Batas Kecamatan & Rel KA (BIG)<br/>• Jaringan Jalan & Bottleneck Rel (OSM)"]
    B --> C["<b>2. Pra-pemrosesan & Standardisasi</b><br/>• Pembersihan atribut & topologi<br/>• Penyeragaman CRS (EPSG:4326 ke EPSG:32749)"]
    C --> D["<b>3. Perancangan Basis Data PostGIS</b><br/>• Pembuatan 6 tabel & indeks spasial GiST<br/>• Penyusunan 3 fungsi analisis spasial PL/pgSQL"]
    D --> E["<b>4. Analisis Spasial & Pemodelan Rute</b><br/>• Zonasi ketimpangan 31 kecamatan<br/>• Kalkulasi rute OSRM + jam sibuk + cuaca + tundaan rel"]
    E --> F["<b>5. Pengembangan Geoportal & Layanan OGC</b><br/>• Antarmuka web Shiny for Python & Leaflet<br/>• Publikasi layer WMS/WFS via GeoServer & API internal"]
    F --> G["<b>6. Pengujian & Publikasi</b><br/>• Validasi layer pada QGIS Desktop<br/>• Deployment ke Posit Connect Cloud"]
    G --> H(["Selesai"])
```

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
├── gambar_untuk_readme/         # Gambar untuk dokumentasi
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
