# GeoMedis Surabaya
## Mini Geoportal Rute Layanan Kesehatan

GeoMedis Surabaya adalah aplikasi WebGIS untuk menyajikan persebaran rumah sakit rujukan, ketersediaan fasilitas per kecamatan, titik perlintasan rel yang berpotensi menjadi hambatan, serta estimasi rute menuju rumah sakit di Kota Surabaya. Proyek ini dikembangkan oleh Kelompok 7 untuk mata kuliah Infrastruktur Informasi Geospasial (CM234971), Departemen Teknik Geomatika, ITS.

## 1. Struktur proyek

```text
01. DATA/             Dataset GeoJSON/JSON, metadata, sumber data, logo
02. SQL/              SQL PostGIS, QA, backup.dump, ERD
03. SCRIPT/            01_Program.py (server/backend), 02_UI.py (antarmuka)
04. DOCS/              Laporan dan diagram
05. EVALUASI/          Script dan template pengujian EAS
geoserver/             Script konfigurasi GeoServer dan style SLD
.env.example           Contoh konfigurasi lokal
README.md              Panduan proyek
PANDUAN_LAYANAN_OGC.md Panduan layanan OGC
requirements.txt       Dependensi Python
```

## 2. Prasyarat

- Windows 10/11 atau sistem operasi yang mendukung Python dan PostgreSQL.
- Python 3.11 atau lebih baru.
- PostgreSQL 15 (atau versi kompatibel) dan ekstensi PostGIS.
- QGIS Desktop untuk pengujian WMS/WFS.
- GeoServer 3.x jika ingin menerbitkan layanan melalui server GeoServer terpisah.

Periksa versi dengan `python --version`, `psql --version`, dan `pg_restore --version`.

## 3. Instalasi Python

Buka PowerShell pada direktori utama proyek, lalu jalankan:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Jika PowerShell memblokir aktivasi environment, gunakan Command Prompt dan jalankan `.venv\Scripts\activate.bat`.

## 4. Konfigurasi koneksi database

Salin `.env.example` menjadi `.env`, kemudian isi `PGPASSWORD` dengan password PostgreSQL lokal. Periksa juga `PGHOST`, `PGPORT`, `PGUSER`, dan `PGDATABASE`. File `.env` tidak boleh diunggah ke GitHub atau dibagikan. Aplikasi membaca `.env` dari folder utama proyek atau folder `03. SCRIPT`.

Contoh konfigurasi (gunakan nilai milik sendiri, jangan gunakan password contoh):

```dotenv
PGHOST=localhost
PGPORT=5432
PGUSER=postgres
PGPASSWORD=ISI_PASSWORD_LOKAL
PGDATABASE=geomedis_surabaya
GEOSERVER_BASE_URL=
```

## 5. Menyiapkan database dari dataset mentah

**Cara ini untuk instalasi baru.** Jalankan dari direktori utama proyek setelah `.env` terisi. Fungsi `--import-postgis` pada `03. SCRIPT/01_Program.py` menjalankan aktivasi PostGIS, pembuatan tabel dan indeks, pembuatan fungsi/view, serta impor lima dataset yang tersedia pada `01. DATA`. Karena itu, jangan menjalankan impor bersamaan dengan pemulihan `backup.dump`.

```powershell
python "03. SCRIPT\01_Program.py" --import-postgis
```

Setelah impor berhasil, catat endpoint OGC (sesuaikan URL dengan layanan yang benar-benar digunakan):

```powershell
psql -d geomedis_surabaya -f "02. SQL\05_catat_endpoint_ogc.sql"
```

Lalu jalankan QA:

```powershell
psql -d geomedis_surabaya -f "02. SQL\qa_akhir.sql"
```

Periksa seluruh hasil. Status `PERIKSA` harus ditelusuri; jangan mengubah data hanya untuk memaksa semua status menjadi `OK`. File `06_hapus_geometri_kosong.sql` bersifat menghapus data geometri kosong/tidak valid. **Jangan jalankan tanpa backup dan pemeriksaan isi baris yang akan dihapus.**

## 6. Memulihkan database dari backup.dump

Gunakan cara ini jika ingin memulihkan backup, bukan instalasi dari dataset mentah. Buat database tujuan kosong, aktifkan PostGIS bila diperlukan, lalu restore. Lakukan uji pemulihan ke database terpisah terlebih dahulu agar database kerja tidak tertimpa.

```powershell
createdb -T template0 geomedis_surabaya_restore
pg_restore --no-owner --no-privileges -d geomedis_surabaya_restore "02. SQL\backup.dump"
```

Periksa versi `pg_restore` kompatibel dengan versi `pg_dump` pembuat backup. Setelah restore, jalankan `qa_akhir.sql` pada database hasil pemulihan.

## 7. Menjalankan aplikasi

Jalankan dari direktori utama proyek:

```powershell
python "03. SCRIPT\01_Program.py"
```

Buka alamat yang ditampilkan pada terminal (umumnya `http://127.0.0.1:8000`). Hentikan server dengan `Ctrl+C`. Aplikasi memiliki halaman peta, dashboard persebaran, katalog rumah sakit, layanan WMS/WFS, dan tentang.

## 8. GeoServer dan layanan OGC

Folder `geoserver/` pada paket ini berisi `setup_geoserver.py` dan style SLD. Folder ini **bukan backup Data Directory GeoServer**. Untuk membuat konfigurasi GeoServer, pastikan GeoServer berjalan dan database telah terisi. Jalankan dari direktori utama proyek:

```powershell
python geoserver\setup_geoserver.py --admin-pass "PASSWORD_ADMIN_GEOSERVER" --db-pass "PASSWORD_POSTGRESQL"
```

Hindari menyimpan password pada riwayat terminal bersama atau script. Setelah setup, verifikasi workspace `Geomedis`, datastore, lima layer, dan style melalui antarmuka GeoServer. Untuk backup GeoServer, salin Data Directory aktual dari instalasi GeoServer; jangan menganggap folder script `geoserver/` sebagai backup konfigurasi server.

Layanan OGC aplikasi dan GeoServer mandiri adalah dua implementasi berbeda. Uji URL yang benar-benar dikonfigurasi. Minimal verifikasi `GetCapabilities`, WMS `GetMap`, dan WFS `GetFeature`; tambahkan layanan ke QGIS dan simpan screenshot bukti. Panduan rinci ada pada `PANDUAN_LAYANAN_OGC.md`.

## 9. Evaluasi Minggu 15

### Uji kinerja WMS/WFS

Jalankan aplikasi/layanan yang diuji terlebih dahulu. Dari folder `05. EVALUASI`, jalankan: `python uji_kinerja.py --tahap sebelum --n 10 --base URL_LAYANAN`. Pastikan `--base` mengarah ke layanan yang diuji dan format URL sesuai endpoint WMS/WFS yang tersedia. Setelah optimasi nyata dilakukan, ulangi dengan `--tahap sesudah`. Hasil dicatat pada `hasil_kinerja.csv`. Jangan membuat data sebelum/sesudah tanpa pengukuran aktual.

### Uji SUS

Isi satu baris per penguji pada `uji_pengguna_sus.csv`. Minimal tiga orang di luar kelompok harus benar-benar mencoba aplikasi, menyelesaikan lima tugas, mencatat hasil dan waktu, lalu menjawab sepuluh butir SUS (skala 1-5). Setelah data lengkap, jalankan `python hitung_sus.py uji_pengguna_sus.csv`. Jangan mengisi jawaban atau waktu berdasarkan perkiraan.

### Evaluasi kesiapan IIG

Isi kolom `skor_1_5` dan catatan berdasarkan rubrik/indikator yang disepakati dosen serta bukti proyek. Jalankan `python hitung_kesiapan_iig.py evaluasi_kesiapan_iig.csv`. Skor tidak boleh diisi hanya untuk mencapai target tertentu.

## 10. Keamanan dan backup

- Jangan commit `.env`, password, token, atau kredensial database.
- Simpan backup database dan konfigurasi GeoServer secara terpisah.
- Uji restore backup ke database sementara.
- Batasi akses endpoint dan akun admin sesuai kebutuhan.
- Cantumkan sumber dan lisensi dataset pada metadata.

## 11. Pengembang

Kelompok 7: Yurizka Salsabillah, Aisha Clarissa Suwono, Devya Laksmi Wardhani, dan Avisa Azalia.

Departemen Teknik Geomatika, Institut Teknologi Sepuluh Nopember.
