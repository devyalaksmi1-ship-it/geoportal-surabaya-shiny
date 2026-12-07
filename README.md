# GeoMedis Surabaya — WebGIS Aksesibilitas Rumah Sakit & Zonasi Risiko

Aplikasi WebGIS berbasis **Shiny for Python + Leaflet.js + PostgreSQL/PostGIS + GeoServer (WMS/WFS)** untuk memetakan aksesibilitas rumah sakit rujukan, titik *bottleneck* perlintasan rel kereta api sebidang, rute jaringan jalan riil, serta ketimpangan fasilitas kesehatan antar-kecamatan di Kota Surabaya.

**Tugas Besar Infrastruktur Informasi Geospasial (IIG)**  
Departemen Teknik Geomatika — FTSPK — Institut Teknologi Sepuluh Nopember (ITS)

**Kontributor:**
1. Yurizka Salsabillah (`5016241034`)
2. Aisha Clarissa Suwono (`5016241053`)
3. Devya Laksmi Wardhani (`5016241075`)
4. Avisa Azalia (`5016241098`)

**Dosen Pengampu:** Mohammad Rohmaneo Darminto, S.T, M.Sc. (`NIP. 1990201911078`)

---

## Struktur Direktori

```text
/
├── 01. DATA/                    # Dataset GeoJSON/JSON & logo (ITS, Geomatika)
├── 02. SQL/                     # Skrip aktivasi PostGIS, skema tabel, query & fungsi
│   ├── 01_aktivasi_postgis.sql
│   ├── 02_tabel_dan_indeks.sql
│   ├── 03_contoh_query.sql
│   ├── 04_views_functions.sql
│   └── backup.dump              # Backup database (format custom pg_dump, PostgreSQL 15 + PostGIS)
├── 03. SCRIPT/                  # Kode utama aplikasi WebGIS
│   ├── 01_Program.py            # Backend Shiny for Python, koneksi PostGIS, analisis & ekspor PDF
│   └── 02_UI.py                 # Antarmuka Shiny UI/CSS/JS (Leaflet.js)
├── app.py                       # Entrypoint default untuk `shiny run`
├── main.py                      # Entrypoint Shiny ASGI untuk deploy Vercel / uvicorn
├── requirements.txt             # Daftar pustaka Python
├── PANDUAN_LAYANAN.md           # Panduan layanan WMS/WFS GeoServer, QGIS & API WebGIS
└── README.md                    # Panduan instalasi & menjalankan aplikasi
```

---

## Prasyarat

- **Python 3.10+**
- **PostgreSQL + ekstensi PostGIS** (database `geomedis_surabaya`)
- *(Opsional untuk layanan WMS/WFS)* **GeoServer 3.0.x** + **Java JDK** dan **QGIS Desktop**

---

## Langkah Menjalankan Aplikasi

### 1. Instalasi Pustaka Python
Buka PowerShell di folder proyek (`D:\IIG TUBES\RINGKAS`), lalu jalankan:

```powershell
pip install -r requirements.txt
```

### 2. Setup Database PostgreSQL / PostGIS
1. Buat database bernama `geomedis_surabaya` di PostgreSQL (melalui pgAdmin atau `psql`).
2. Jalankan skrip SQL secara berurutan pada database `geomedis_surabaya`:
   - `02. SQL/01_aktivasi_postgis.sql` (aktivasi ekstensi `postgis`)
   - `02. SQL/02_tabel_dan_indeks.sql` (membuat tabel `EPSG:32749` + indeks `GiST`)
   - `02. SQL/04_views_functions.sql` (membuat 3 fungsi analisis spasial)
3. Import data dari `01. DATA/` ke PostGIS (ganti `PASSWORD_POSTGRES_KAMU` dengan password user `postgres`):

```powershell
$env:PGPASSWORD = "PASSWORD_POSTGRES_KAMU"
python "03. SCRIPT\01_Program.py" --import-postgis
```

*(Variabel lingkungan opsional lain: `PGHOST=localhost`, `PGPORT=5432`, `PGUSER=postgres`, `PGDATABASE=geomedis_surabaya`.)*

#### Alternatif: Pulihkan dari `backup.dump`
Jika tidak ingin menjalankan impor ulang, database lengkap (tabel, indeks, data, dan 3 fungsi analisis) dapat dipulihkan langsung dari berkas backup:

```powershell
$env:PGPASSWORD = "PASSWORD_POSTGRES_KAMU"
createdb -U postgres geomedis_surabaya
psql -U postgres -d geomedis_surabaya -c "CREATE EXTENSION postgis;"
pg_restore -U postgres -d geomedis_surabaya --no-owner "02. SQL\backup.dump"
```

*(Berkas dibuat dengan `pg_dump` PostgreSQL 15 sehingga dapat dibaca `pg_restore` versi 15 ke atas. Untuk membuat backup baru: `pg_dump -U postgres -d geomedis_surabaya -Fc --no-owner --no-privileges -f "02. SQL\backup.dump"`.)*

### 3. Menjalankan WebGIS
Pastikan `$env:PGPASSWORD` sudah di-set di terminal PowerShell, lalu jalankan dengan salah satu cara berikut:

```powershell
$env:PGPASSWORD = "PASSWORD_POSTGRES_KAMU"
python "03. SCRIPT\01_Program.py"
```

Atau menggunakan CLI **Shiny for Python**:

```powershell
python -m shiny run app.py
```

Buka browser ke **`http://127.0.0.1:8000`** (atau langsung ke `/peta`, `/dashboard`, `/katalog`, `/wms-wfs`, `/tentang`).

> **Catatan:** Jika PostgreSQL sedang tidak aktif, aplikasi tetap berjalan menggunakan data lokal di `01. DATA/` sebagai *fallback*, namun untuk analisis PostGIS langsung pastikan PostgreSQL aktif.

### 4. Menjalankan GeoServer (Opsional — Layanan WMS / WFS)
Jika ingin mempublikasikan layanan **WMS/WFS** untuk **QGIS**, lihat panduan lengkapnya di [PANDUAN_LAYANAN.md](./PANDUAN_LAYANAN.md).

---

## Fitur Utama & 3 Query Analisis PostGIS

1. **Rute Layanan Kesehatan (`/peta`):**
   - Klik lokasi kejadian (atau *Gunakan Lokasi Saya*) untuk mencari RS terdekat berbasis rute jaringan jalan **OSRM**, penalti perlintasan rel sebidang (*bottleneck*), serta deteksi jam sibuk & cuaca.
   - Kontrol 5 layer dengan urutan z-index terkunci + ekspor **Peta Kartografi A3 (PDF)** sesuai layer aktif, basemap, dan rute yang tampil.
2. **Persebaran Layanan (`/dashboard`):**
   - Statistik zonasi ketimpangan akses RS per kecamatan + ekspor CSV dan PDF.
3. **Katalog RS (`/katalog`):**
   - Daftar 68 RS Kemenkes RI di Surabaya + ekspor CSV.
4. **Layanan WMS / WFS (`/wms-wfs`):**
   - Endpoint GeoServer WMS & WFS dengan tombol *Copy* dan preview sampel GeoJSON.
5. **Tentang & Metadata (`/tentang`):**
   - Profil tugas besar, SDGs, kontributor, metadata dataset (dengan tombol unduh GeoJSON per layer), dan ringkasan **3 fungsi analisis spasial PostGIS**:
     - `fn_disparity_kecamatan()` (`ST_Area`, `ST_Intersects`)
     - `fn_rs_dalam_radius()` (`ST_DWithin`, `ST_Distance`, `ST_Transform`)
     - `fn_bottleneck_sekitar_titik()` (`ST_DWithin`, `ST_Distance`, `ST_Transform`)
