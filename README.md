# 🏥 GeoMedis Surabaya — Web Geoportal Distribusi & Rute Fasilitas Kesehatan
![Uploading Screenshot 2026-12-02 210114.png…]()


![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Shiny](https://img.shields.io/badge/Shiny_for_Python-WebGIS-007BC2?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-PostGIS-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed_on-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)

Aplikasi **WebGIS interaktif** berbasis **Shiny for Python** dan **PostgreSQL/PostGIS** untuk memetakan persebaran fasilitas kesehatan (rumah sakit dan klinik), mengevaluasi jangkauan radius layanan (*service area*), mengidentifikasi titik hambatan perlintasan rel kereta api (*bottleneck*), serta menghitung rute jaringan jalan terpendek (*shortest path*) di Kota Surabaya.

🌐 **Akses Web Live:** [https://geomedis-surabaya.vercel.app](https://geomedis-surabaya.vercel.app)

---

## 🖼️ Pratinjau Aplikasi
> *(Opsional: Tarik/drag gambar screenshot web-mu ke sini saat mengedit di GitHub agar muncul pratinjau petanya)*

---

## 🎯 Latar Belakang & Tujuan
Pemerataan akses fasilitas kesehatan di kawasan perkotaan seperti Kota Surabaya memerlukan analisis berbasis jaringan jalan (*network analysis*), bukan sekadar jarak garis lurus (*Euclidean*). Aplikasi ini dibangun untuk:
1. Memvisualisasikan distribusi spasial rumah sakit dan fasilitas kesehatan di seluruh kecamatan Kota Surabaya.
2. Menganalisis jangkauan radius layanan kesehatan untuk mendeteksi wilayah yang belum terlayani secara optimal.
3. Memberikan rekomendasi rute terpendek berbasis jaringan jalan raya dengan mempertimbangkan potensi hambatan perlintasan kereta api.

---

## ✨ Fitur Utama
* **🗺️ Peta Interaktif Persebaran Faskes:** Eksplorasi lokasi rumah sakit/klinik lengkap dengan informasi atribut, filter wilayah kecamatan, dan lapisan batas administrasi.
* **⭕ Analisis Radius & Jangkauan Layanan:** Simulasi area cakupan layanan fasilitas kesehatan berdasarkan parameter jarak tertentu.
* **🛣️ Pencarian Rute Terpendek (*Shortest Path*):** Penentuan jalur tempuh tercepat dari titik asal menuju fasilitas kesehatan tujuan menggunakan graf jaringan jalan (`road_graph.json`) serta deteksi titik *bottleneck* rel kereta api (`bottleneck_rel_ka.json`).
* **📊 Dashboard Statistik & Katalog Data:** Ringkasan jumlah fasilitas kesehatan per kecamatan, tabel interaktif, serta dokumentasi sumber data spasial.

---

## 🗂️ Dataset Spasial (`01. DATA`)
Seluruh data geospasial yang digunakan dalam sistem ini tersimpan pada direktori `01. DATA/` dengan rincian sebagai berikut:

| Nama File | Format | Deskripsi Data | Sumber |
| :--- | :---: | :--- | :--- |
| `rumah_sakit.geojson` | GeoJSON | Titik koordinat dan atribut fasilitas kesehatan di Kota Surabaya | Kementerian Kesehatan / OSM |
| `jaringan_jalan_utama.geojson` | GeoJSON | Geometri jaringan jalan utama Kota Surabaya | OpenStreetMap (OSM) |
| `wilayah_kecamatan.geojson` | GeoJSON | Poligon batas administrasi tingkat kecamatan Kota Surabaya | BIG / Pemerintah Kota Surabaya |
| `road_graph.json` | JSON | Struktur graf topologi jaringan jalan untuk kalkulasi rute terpendek | Hasil pemrosesan jaringan jalan |
| `bottleneck_rel_ka.json` | JSON | Titik potensi hambatan lalu lintas pada perlintasan sebidang rel kereta api | OpenStreetMap / Survei Spasial |
| `metadata.csv` & `sumber_data.csv` | CSV | Katalog metadata dan referensi sumber dataset spasial | Kompilasi Tim |

---

## 🗄️ Arsitektur Database Spasial (`02. SQL`)
Sistem ini terintegrasi dengan database **PostgreSQL + PostGIS** (dihosting melalui Supabase) untuk pengelolaan kueri spasial. Skrip SQL pada folder `02. SQL/` disusun secara berurutan:
1. `01_aktivasi_postgis.sql` — Aktivasi ekstensi spasial PostGIS pada database.
2. `02_tabel_dan_indeks.sql` — Pembuatan skema tabel spasial beserta *spatial index* (GIST) untuk mempercepat kueri geometri.
3. `03_contoh_query.sql` — Kumpulan kueri analisis spasial (*buffer*, *intersection*, dan pencarian fasilitas terdekat).
4. `04_views_functions.sql` — Pembuatan *database views* dan fungsi PostgreSQL untuk menyuplai data langsung ke antarmuka Shiny.
5. `backup.dump` — Cadangan penuh struktur dan isi database spasial.

---

## 📁 Struktur Direktori Proyek
```text
geoportal-surabaya-shiny/
├── 01. DATA/                      # Dataset spasial (.geojson, .json, .csv) & aset logo ITS/Geomatika
├── 02. SQL/                       # Skrip SQL PostGIS, views, fungsi, dan file backup database
├── 03. SCRIPT/
│   ├── 01_Program.py              # Logika backend, pemrosesan geospasial, & koneksi database
│   └── 02_UI.py                   # Desain antarmuka pengguna (User Interface) Shiny
├── app.py                         # Entry point utama aplikasi Shiny for Python
├── main.py                        # Entry point server untuk deployment Vercel / FastAPI
├── PANDUAN_LAYANAN.md             # Dokumentasi panduan penggunaan layanan aplikasi
├── pyproject.toml                 # Konfigurasi proyek dan build system Python
├── requirements.txt               # Daftar pustaka/library Python yang dibutuhkan
├── vercel.json                    # Konfigurasi routing & bundling untuk Vercel
└── README.md                      # Dokumentasi utama repositori
