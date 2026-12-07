-- =============================================================================
-- 02_tabel_dan_indeks.sql
-- Skema tabel spasial utama GeoMedis Surabaya dalam EPSG:32749 (UTM Zona 49S, meter)
-- Sesuai Panduan Praktikum IIG Minggu 11
-- =============================================================================

-- 1. Tabel Wilayah Kecamatan (31 Kecamatan Kota Surabaya)
CREATE TABLE IF NOT EXISTS wilayah_kecamatan (
    id SERIAL PRIMARY KEY,
    kode_kecamatan VARCHAR(32),
    nama_kecamatan VARCHAR(120) NOT NULL UNIQUE,
    kota VARCHAR(80) DEFAULT 'Kota Surabaya',
    provinsi VARCHAR(80) DEFAULT 'Jawa Timur',
    geom GEOMETRY(MultiPolygon, 32749) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_wilayah_kecamatan_geom ON wilayah_kecamatan USING GIST (geom);

-- 2. Tabel Rumah Sakit Kemenkes RI (68 RS Kota Surabaya)
CREATE TABLE IF NOT EXISTS rumah_sakit (
    id SERIAL PRIMARY KEY,
    kode_rs VARCHAR(32) UNIQUE NOT NULL,
    nama_rs VARCHAR(180) NOT NULL,
    tipe_rs VARCHAR(64),
    alamat TEXT,
    telepon VARCHAR(64),
    kecamatan_id INTEGER REFERENCES wilayah_kecamatan(id),
    geom GEOMETRY(Point, 32749) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rumah_sakit_geom ON rumah_sakit USING GIST (geom);

-- 3. Tabel Jaringan Jalan (Topologi pgRouting)
CREATE TABLE IF NOT EXISTS jaringan_jalan (
    id SERIAL PRIMARY KEY,
    nama_jalan VARCHAR(180),
    kelas_jalan VARCHAR(80),
    panjang_m DOUBLE PRECISION,
    source BIGINT,
    target BIGINT,
    cost_normal_menit DOUBLE PRECISION,
    cost_rush_menit DOUBLE PRECISION,
    geom GEOMETRY(MultiLineString, 32749) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_jaringan_jalan_geom ON jaringan_jalan USING GIST (geom);

-- 4. Tabel Titik Bottleneck (160 Perlintasan Rel KA di Surabaya)
CREATE TABLE IF NOT EXISTS titik_bottleneck (
    id SERIAL PRIMARY KEY,
    kode_bottleneck VARCHAR(32) UNIQUE NOT NULL,
    nama_lokasi VARCHAR(180) NOT NULL,
    kecamatan VARCHAR(120),
    delay_menit DOUBLE PRECISION DEFAULT 10.0,
    geom GEOMETRY(Point, 32749) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_titik_bottleneck_geom ON titik_bottleneck USING GIST (geom);

-- 5. Tabel Jalur Rel Kereta Api (RBI 25K BIG / INA-Geoportal)
CREATE TABLE IF NOT EXISTS rel_ka (
    id SERIAL PRIMARY KEY,
    nama_objek VARCHAR(250),
    fcode VARCHAR(50),
    remark VARCHAR(250),
    panjang_m DOUBLE PRECISION,
    geom GEOMETRY(MultiLineString, 32749) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rel_ka_geom ON rel_ka USING GIST (geom);

-- 6. Tabel Metadata Dataset
CREATE TABLE IF NOT EXISTS dataset_metadata (
    id SERIAL PRIMARY KEY,
    kode_dataset VARCHAR(16) UNIQUE NOT NULL,
    nama_dataset VARCHAR(160) NOT NULL,
    tipe_geometri VARCHAR(64),
    sumber_instansi VARCHAR(160),
    crs_penyimpanan VARCHAR(32) DEFAULT 'EPSG:32749',
    crs_tampilan VARCHAR(32) DEFAULT 'EPSG:4326',
    jumlah_fitur INTEGER DEFAULT 0,
    fungsi TEXT,
    terakhir_diperbarui TIMESTAMP DEFAULT NOW()
);

ALTER TABLE dataset_metadata ADD COLUMN IF NOT EXISTS tipe_geometri VARCHAR(64);
ALTER TABLE dataset_metadata ADD COLUMN IF NOT EXISTS fungsi TEXT;
