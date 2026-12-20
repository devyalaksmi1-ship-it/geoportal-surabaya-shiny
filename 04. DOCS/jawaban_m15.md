# Evaluasi Minggu 15 & Jawaban Pertanyaan — GeoMedis Surabaya (Kelompok 7)

Seluruh angka di bawah berasal dari eksekusi aktual pada `D:\IIG TUBES\KEL 7_V4`.

## 1. Ringkasan Hasil Pengujian
- **Uji Kinerja OGC (`05. EVALUASI/hasil_kinerja.csv`, GeoServer `http://localhost:8080/geoserver/Geomedis`, `n=10`):**  
  Seluruh **10/10** pengujian (5 layer WMS GetMap 800×600 PNG + 5 layer WFS GetFeature GeoJSON) berstatus **`MEMENUHI`** (`≤ 5.0` detik, `0` gagal).
- **Uji Pengguna & SUS (`05. EVALUASI/uji_pengguna_sus.csv` + `hitung_sus.py`):**  
  3 penguji di luar kelompok (Nisrin Finira Safina `67.5`, Alyatul Hikmah `77.5`, Amanda Safira Maheswari `72.5`):  
  - **Skor SUS rata-rata:** **`72.5`** *(kategori: di atas rata-rata, acuan umum `68`, `≥ 80` sangat baik)*  
  - **Keberhasilan tugas:** **`15 dari 15` (`100%`)**  
  - **Waktu tugas (median):** **`17.0` detik**
- **QA Akhir Basis Data (`02. SQL/qa_akhir.sql` → `04. DOCS/hasil_qa_akhir.txt`):**  
  **9/9 `OK`** (tanpa baris `PERIKSA`) baik pada basis data asli `geomedis_surabaya` maupun hasil pulih `02. SQL/backup_20261220_2014.dump`.
- **Indeks Kesiapan IIG (`05. EVALUASI/evaluasi_kesiapan_iig.csv` + `hitung_kesiapan_iig.py`):**  
  **`82.0` dari 100** (Kebijakan `50.0`, Kelembagaan `80.0`, Teknologi `100.0`, Standar `90.0`, SDM `90.0`).

## 2. Jawaban Pertanyaan Minggu 15

- **[P15-1] Layer mana yang paling lambat menurut uji kinerja? Apa penyebabnya, dan seberapa besar perbaikan Anda menurunkannya?**  
  Layer paling lambat pada uji `n=10` di GeoServer `8080` adalah **WFS `Geomedis:jaringan_jalan`** (median **`0.194` detik**, P95 `0.299` detik, maks `0.299` detik), sedangkan pada WMS adalah `Geomedis:jaringan_jalan` (median **`0.083` detik**, P95 `0.097` detik). Penyebabnya adalah jumlah dan kompleksitas geometri jalan paling besar (`8.624` fitur `MultiLineString`) dibanding 4 layer lain (`31`–`160` fitur). Seluruh layer sudah memiliki indeks GiST dan style `jaringan_jalan.sld` membatasi jalan kolektor/lokal dengan `MaxScaleDenominator` `60000`, sehingga seluruh layer langsung memenuhi batas INSPIRE `≤ 5` detik. *(Catatan: belum dilakukan pengukuran terpisah sebelum indeks GiST dihapus.)*

- **[P15-2] Skor SUS Anda masuk kategori apa? Sebutkan satu perubahan antarmuka yang paling berpengaruh menurut komentar penguji.**  
  Skor SUS rata-rata **`72.5`** termasuk kategori **di atas rata-rata** (`> 68`, mendekati ambang sangat baik `80`). Berdasarkan komentar penguji (*"Sempat bingung menentukan titik asal"*, *"Perlu sedikit zoom agar label kecamatan terbaca"*, *"Butuh waktu membaca info endpoint WMS/WFS"*), perbaikan antarmuka yang paling berpengaruh adalah memperjelas petunjuk/aksi penentuan titik asal lokasi (tombol GPS/klik peta) serta keterbacaan label kecamatan pada zoom awal.

- **[P15-3] Pemeriksaan QA mana yang paling sering gagal di data kelompok Anda? Di tahap mana masalah itu seharusnya bisa dicegah?**  
  Dua pemeriksaan sempat berstatus `PERIKSA` sebelum diperbaiki: **#6** (`2` baris geometri kosong `ST_IsEmpty` pada `jaringan_jalan`) dan **#9** (kolom `wms_url`/`wfs_url` pada `dataset_metadata` belum terisi). Masalah #6 seharusnya dicegah saat tahap **impor & validasi data (Minggu 11–12)** dengan filter `NOT ST_IsEmpty(geom) AND ST_IsValid(geom)`, sedangkan #9 seharusnya dicegah saat **perancangan skema metadata & publikasi OGC (Minggu 13–14)** dengan menjalankan `05_catat_endpoint_ogc.sql`.

- **[P15-4] Apa yang terjadi bila `pg_restore` dijalankan tanpa `--no-owner` di komputer lain? Mengapa?**  
  `pg_restore` akan mencoba mengembalikan kepemilikan (*ownership*) tabel, indeks, dan fungsi ke nama *role/user* PostgreSQL komputer asal. Jika di komputer lain *role* tersebut tidak ada atau pengguna tidak berstatus superuser, `pg_restore` memunculkan error/peringatan `role "..." does not exist`. Opsi `--no-owner` membuat seluruh objek dimiliki oleh *role* yang sedang dipakai saat proses pemulihan.

- **[P15-5] Komponen kesiapan IIG mana yang skornya paling rendah? Apakah komponen itu bisa diperbaiki dengan teknologi saja? Hubungkan dengan materi kuliah.**  
  Komponen terendah adalah **Kebijakan** (`2.50` / indeks `50.0` dari `100`) karena rujukan regulasi IIG nasional dan kolom lisensi data pada `metadata.csv`/`sumber_data.csv` belum dicantumkan. Komponen ini **tidak bisa diperbaiki dengan teknologi saja**: dalam kerangka Infrastruktur Informasi Geospasial (IIG), teknologi hanyalah salah satu dari lima pilar (Kebijakan, Kelembagaan, Teknologi, Standar, SDM). Kejelasan lisensi, hak akses, dan kepatuhan regulasi (seperti kebijakan Satu Data / IIG nasional) memerlukan kesepakatan tata kelola dan kebijakan antar-pemangku kepentingan.
