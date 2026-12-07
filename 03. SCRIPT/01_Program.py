# ==============================================================================
# GeoMedis Surabaya (Shiny for Python + PostGIS) - 01_Program.py
# JALANKAN FILE INI DI VS CODE UNTUK MENJALANKAN SELURUH APLIKASI WEBGIS
# ==============================================================================

import asyncio
import csv
import io
import json
import math
import os
import socket
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any

from shiny import App, Inputs, Outputs, Session, reactive, render, ui as shiny_ui
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, RedirectResponse, Response
from starlette.routing import BaseRoute, Route, WebSocketRoute

# ==============================================================================
# 1. KONFIGURASI PATH & PEMUATAN UI (02_UI.py)
# ==============================================================================
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
DATA_DIR = ROOT_DIR / "01. DATA"
LOGO_PATH = DATA_DIR / "Logo.png"

for _env_path in (ROOT_DIR / ".env", SCRIPT_DIR / ".env"):
    if _env_path.is_file():
        for _line in _env_path.read_text(encoding="utf-8-sig").splitlines():
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

GEOSERVER_BASE_URL = os.getenv("GEOSERVER_BASE_URL", "").strip()


def _resolve_geoserver_url(request: Request) -> str:
    if GEOSERVER_BASE_URL:
        return GEOSERVER_BASE_URL.rstrip("/")
    proto = request.headers.get("x-forwarded-proto", request.url.scheme or "http").split(",")[0].strip()
    host = request.headers.get("x-forwarded-host", request.headers.get("host", request.url.netloc)).split(",")[0].strip()
    return f"{proto}://{host}/geoserver/Geomedis"

_ui_spec = spec_from_file_location("ui_module", SCRIPT_DIR / "02_UI.py")
assert _ui_spec is not None and _ui_spec.loader is not None
ui_mod = module_from_spec(_ui_spec)
_ui_spec.loader.exec_module(ui_mod)

BASEMAPS = [
    {"id": "esri_street", "name": "Esri Street Map", "url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}", "attribution": "Tiles &copy; Esri"},
    {"id": "esri", "name": "Esri World Imagery", "url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", "attribution": "Tiles &copy; Esri"},
    {"id": "osm", "name": "OpenStreetMap", "url": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", "attribution": "&copy; OpenStreetMap contributors"},
    {"id": "opentopo", "name": "OpenTopoMap", "url": "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png", "attribution": "Map data: &copy; OpenStreetMap, SRTM"},
]

KODE_POS_KECAMATAN: dict[str, str] = {
    "Asem Rowo": "60182 - 60184", "Benowo": "60191 - 60199", "Bubutan": "60171 - 60174",
    "Bulak": "60122 - 60125", "Dukuh Pakis": "60224 - 60226", "Gayungan": "60234 - 60235",
    "Genteng": "60271 - 60275", "Gubeng": "60281 - 60286", "Gunung Anyar": "60293 - 60294",
    "Jambangan": "60232 - 60233", "Karang Pilang": "60221 - 60222", "Kenjeran": "60123 - 60129",
    "Krembangan": "60175 - 60177", "Lakarsantri": "60211 - 60213", "Mulyorejo": "60112 - 60116",
    "Pabean Cantian": "60161 - 60165", "Pakal": "60195 - 60196", "Rungkut": "60293 - 60298",
    "Sambikerep": "60216 - 60217", "Sawahan": "60251 - 60256", "Semampir": "60151 - 60155",
    "Simokerto": "60141 - 60143", "Sukolilo": "60111 - 60119", "Sukomanunggal": "60181 - 60189",
    "Tambaksari": "60131 - 60136", "Tandes": "60186 - 60187", "Tegalsari": "60261 - 60265",
    "Tenggilis Mejoyo": "60291 - 60299", "Wiyung": "60227 - 60229", "Wonocolo": "60236 - 60239",
    "Wonokromo": "60241 - 60246",
}


# ==============================================================================
# 2. PEMUAT DATA SPASIAL (POSTGIS QUERY BERPARAMETER + FALLBACK 01. DATA)
# ==============================================================================
_PG_UNAVAILABLE_UNTIL: float = 0.0


def get_pg_connection(password_override: str | None = None):
    """Membuka koneksi PostgreSQL/PostGIS menggunakan variabel PG* sesuai panduan IIG."""
    global _PG_UNAVAILABLE_UNTIL
    if password_override is None and time.monotonic() < _PG_UNAVAILABLE_UNTIL:
        return None
    try:
        import psycopg2  # type: ignore

        pwd = password_override if password_override is not None else os.getenv("PGPASSWORD", "postgres")
        return psycopg2.connect(
            host=os.getenv("PGHOST", "localhost"),
            port=os.getenv("PGPORT", "5432"),
            user=os.getenv("PGUSER", "postgres"),
            password=pwd,
            dbname=os.getenv("PGDATABASE", "geomedis_surabaya"),
            connect_timeout=2,
        )
    except Exception as exc:
        if password_override is None:
            _PG_UNAVAILABLE_UNTIL = time.monotonic() + 30.0
            print(f"[PostGIS] Fallback ke data statik ({exc})")
        return None


_PG_TTL_CACHE: dict[str, tuple[float, Any]] = {}


def _ttl_cache(key: str, ttl_s: float, fn):
    now = time.monotonic()
    hit = _PG_TTL_CACHE.get(key)
    if hit is not None and (now - hit[0]) < ttl_s:
        return hit[1]
    val = fn()
    _PG_TTL_CACHE[key] = (now, val)
    return val


def get_db_status_label() -> str:
    def _check() -> str:
        conn = get_pg_connection()
        if conn is not None:
            conn.close()
            return "PostGIS Aktif"
        return "Kemenkes RI & BIG"
    return _ttl_cache("db_status", 60.0, _check)


@lru_cache(maxsize=8)
def load_json_data(filename: str) -> Any:
    path = DATA_DIR / filename
    if not path.exists():
        return {"type": "FeatureCollection", "features": []} if filename.endswith(".geojson") else []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_kecamatan() -> dict[str, Any]:
    def _load() -> dict[str, Any]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT kode_kecamatan, nama_kecamatan, ST_AsGeoJSON(ST_Transform(geom, 4326)) FROM wilayah_kecamatan;")
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    return {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"kode_kecamatan": r[0], "nama_kecamatan": r[1]}, "geometry": json.loads(r[2])} for r in rows]}
            except Exception:
                conn.close()
        return load_json_data("wilayah_kecamatan.geojson")
    return _ttl_cache("kecamatan", 300.0, _load)


def get_rumah_sakit() -> dict[str, Any]:
    def _load() -> dict[str, Any]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT kode_rs, nama_rs, tipe_rs, alamat, telepon, ST_AsGeoJSON(ST_Transform(geom, 4326)) FROM rumah_sakit ORDER BY kode_rs;")
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    return {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"kode_rs": r[0], "nama_rs": r[1], "tipe_rs": r[2], "alamat": r[3], "telepon": r[4]}, "geometry": json.loads(r[5])} for r in rows]}
            except Exception:
                conn.close()
        return load_json_data("rumah_sakit.geojson")
    return _ttl_cache("rumah_sakit", 300.0, _load)


def get_jalan() -> dict[str, Any]:
    def _load() -> dict[str, Any]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT nama_jalan, kelas_jalan, panjang_m, ST_AsGeoJSON(ST_Transform(geom, 4326)) FROM jaringan_jalan;")
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    return {
                        "type": "FeatureCollection",
                        "features": [
                            {
                                "type": "Feature",
                                "properties": {"nama_jalan": r[0] or "", "kelas_jalan": r[1] or "Jalan Lokal", "panjang_m": float(r[2] or 0.0)},
                                "geometry": json.loads(r[3]),
                            }
                            for r in rows
                        ],
                    }
            except Exception:
                conn.close()
        return load_json_data("jaringan_jalan_bernama.geojson")
    return _ttl_cache("jalan", 300.0, _load)


def get_rel_ka() -> dict[str, Any]:
    def _load() -> dict[str, Any]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT nama_objek, fcode, remark, panjang_m, ST_AsGeoJSON(ST_Transform(geom, 4326)) FROM rel_ka;")
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    return {
                        "type": "FeatureCollection",
                        "features": [
                            {
                                "type": "Feature",
                                "properties": {"NAMOBJ": r[0] or "", "FCODE": r[1] or "", "REMARK": r[2] or "Jalur Kereta Api", "panjang_m": float(r[3] or 0.0)},
                                "geometry": json.loads(r[4]),
                            }
                            for r in rows
                        ],
                    }
            except Exception:
                conn.close()
        return load_json_data("rel_ka.geojson")
    return _ttl_cache("rel_ka", 300.0, _load)


def get_bottlenecks() -> list[dict[str, Any]]:
    def _load() -> list[dict[str, Any]]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT kode_bottleneck, nama_lokasi, kecamatan, delay_menit, ST_Y(ST_Transform(geom, 4326)), ST_X(ST_Transform(geom, 4326)) FROM titik_bottleneck ORDER BY kode_bottleneck;")
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    return [{"kode": r[0], "nama": r[1], "kecamatan": r[2], "delay_menit": r[3], "lat": r[4], "lon": r[5]} for r in rows]
            except Exception:
                conn.close()
        return load_json_data("bottleneck_rel_ka.json")
    return _ttl_cache("bottlenecks", 300.0, _load)


def import_ke_postgis() -> None:
    """Membuat database & mengimpor seluruh data 01. DATA ke PostgreSQL/PostGIS (EPSG:32749)."""
    global _PG_UNAVAILABLE_UNTIL
    import psycopg2  # type: ignore
    from psycopg2.extras import execute_values  # type: ignore

    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    user = os.getenv("PGUSER", "postgres")
    pwd = os.getenv("PGPASSWORD", "postgres")
    dbname = os.getenv("PGDATABASE", "geomedis_surabaya")

    try:
        c_admin = psycopg2.connect(host=host, port=port, user=user, password=pwd, dbname="postgres", connect_timeout=3)
        c_admin.autocommit = True
        with c_admin.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (dbname,))
            if not cur.fetchone():
                cur.execute(f'CREATE DATABASE "{dbname}";')
                print(f"[OK] Database '{dbname}' dibuat.")
        c_admin.close()
    except Exception as exc:
        raise SystemExit(f"[ERROR] Gagal terhubung ke PostgreSQL ({host}:{port}, user={user}): {exc}")

    _PG_UNAVAILABLE_UNTIL = 0.0
    conn = get_pg_connection()
    if conn is None:
        raise SystemExit(f"[ERROR] Database '{dbname}' tidak dapat dibuka.")

    sql_dir = ROOT_DIR / "02. SQL"
    with conn:
        with conn.cursor() as cur:
            for sql_file in ("01_aktivasi_postgis.sql", "02_tabel_dan_indeks.sql"):
                cur.execute((sql_dir / sql_file).read_text(encoding="utf-8"))
            cur.execute("""
                DO $$
                BEGIN
                    IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'wilayah_kecamatan' AND column_name = 'kode_pos')
                       AND NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'wilayah_kecamatan' AND column_name = 'kode_kecamatan') THEN
                        ALTER TABLE wilayah_kecamatan RENAME COLUMN kode_pos TO kode_kecamatan;
                    END IF;
                END $$;
            """)
            cur.execute("DROP FUNCTION IF EXISTS fn_disparity_kecamatan() CASCADE;")
            cur.execute((sql_dir / "04_views_functions.sql").read_text(encoding="utf-8"))

            print("[1/4] Mengimpor wilayah_kecamatan...")
            kec_rows = [
                (
                    feat.get("properties", {}).get("kode_kecamatan", ""),
                    feat.get("properties", {}).get("nama_kecamatan", ""),
                    json.dumps(feat["geometry"]),
                )
                for feat in load_json_data("wilayah_kecamatan.geojson").get("features", [])
            ]
            execute_values(
                cur,
                "INSERT INTO wilayah_kecamatan (kode_kecamatan, nama_kecamatan, geom) VALUES %s ON CONFLICT (nama_kecamatan) DO UPDATE SET kode_kecamatan = EXCLUDED.kode_kecamatan, geom = EXCLUDED.geom;",
                kec_rows,
                template="(%s, %s, ST_Multi(ST_CollectionExtract(ST_MakeValid(ST_Transform(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326), 32749)), 3)))",
                page_size=100,
            )

            print("[2/4] Mengimpor rumah_sakit...")
            rs_rows = [
                (
                    feat["properties"].get("kode_rs"),
                    feat["properties"].get("nama_rs"),
                    feat["properties"].get("tipe_rs"),
                    feat["properties"].get("alamat"),
                    feat["properties"].get("telepon"),
                    json.dumps(feat["geometry"]),
                )
                for feat in load_json_data("rumah_sakit.geojson").get("features", [])
            ]
            execute_values(
                cur,
                "INSERT INTO rumah_sakit (kode_rs, nama_rs, tipe_rs, alamat, telepon, geom) VALUES %s ON CONFLICT (kode_rs) DO UPDATE SET nama_rs = EXCLUDED.nama_rs, tipe_rs = EXCLUDED.tipe_rs, alamat = EXCLUDED.alamat, telepon = EXCLUDED.telepon, geom = EXCLUDED.geom;",
                rs_rows,
                template="(%s, %s, %s, %s, %s, ST_Transform(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326), 32749))",
                page_size=100,
            )
            cur.execute("""
                UPDATE rumah_sakit r
                SET kecamatan_id = k.id
                FROM wilayah_kecamatan k
                WHERE ST_Intersects(k.geom, r.geom);
            """)

            print("[3/4] Mengimpor titik_bottleneck...")
            bn_rows = [
                (b["kode"], b["nama"], b.get("kecamatan", ""), b["delay_menit"], b["lon"], b["lat"])
                for b in load_json_data("bottleneck_rel_ka.json")
            ]
            execute_values(
                cur,
                "INSERT INTO titik_bottleneck (kode_bottleneck, nama_lokasi, kecamatan, delay_menit, geom) VALUES %s ON CONFLICT (kode_bottleneck) DO UPDATE SET nama_lokasi = EXCLUDED.nama_lokasi, kecamatan = EXCLUDED.kecamatan, delay_menit = EXCLUDED.delay_menit, geom = EXCLUDED.geom;",
                bn_rows,
                template="(%s, %s, %s, %s, ST_Transform(ST_SetSRID(ST_MakePoint(%s, %s), 4326), 32749))",
                page_size=200,
            )

            print("[4/5] Memperbarui jaringan_jalan (batch)...")
            cur.execute("TRUNCATE TABLE jaringan_jalan RESTART IDENTITY;")
            jalan_rows = [
                (
                    feat.get("properties", {}).get("nama_jalan") or "",
                    feat.get("properties", {}).get("kelas_jalan") or "Jalan Lokal",
                    float(feat.get("properties", {}).get("panjang_m") or 0.0),
                    json.dumps(feat["geometry"]),
                )
                for feat in load_json_data("jaringan_jalan_bernama.geojson").get("features", [])
            ]
            execute_values(
                cur,
                "INSERT INTO jaringan_jalan (nama_jalan, kelas_jalan, panjang_m, geom) VALUES %s;",
                jalan_rows,
                template="(%s, %s, %s, ST_Multi(ST_CollectionExtract(ST_MakeValid(ST_Transform(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326), 32749)), 2)))",
                page_size=500,
            )
            cur.execute("UPDATE jaringan_jalan SET panjang_m = ST_Length(geom) WHERE panjang_m = 0;")

            print("[5/5] Memperbarui rel_ka (RBI 25K BIG)...")
            cur.execute("TRUNCATE TABLE rel_ka RESTART IDENTITY;")
            rel_rows = [
                (
                    feat.get("properties", {}).get("NAMOBJ") or "",
                    feat.get("properties", {}).get("FCODE") or "CD02060080",
                    feat.get("properties", {}).get("REMARK") or "Jalur Kereta Api",
                    json.dumps(feat["geometry"]),
                )
                for feat in load_json_data("rel_ka.geojson").get("features", [])
            ]
            execute_values(
                cur,
                "INSERT INTO rel_ka (nama_objek, fcode, remark, geom) VALUES %s;",
                rel_rows,
                template="(%s, %s, %s, ST_Multi(ST_CollectionExtract(ST_MakeValid(ST_Transform(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326), 32749)), 2)))",
                page_size=200,
            )
            cur.execute("UPDATE rel_ka SET panjang_m = ST_Length(geom);")

            print("[Metadata] Memperbarui tabel dataset_metadata...")
            meta_seed = [
                ("DS01", "rumah_sakit", "Titik (Point)", "Kemenkes RI", "Lokasi tujuan RS rujukan, analisis jarak radius 5 km, dan join jumlah faskes per kecamatan."),
                ("DS02", "titik_bottleneck", "Titik (Point)", "OpenStreetMap (OSM)", "Titik hambatan perlintasan kereta api sebidang (penalti waktu tempuh & deteksi radius 3 km)."),
                ("DS03", "wilayah_kecamatan", "Poligon (MultiPolygon)", "BIG 1:25.000 (INA-Geoportal)", "Perhitungan luas wilayah (Ha) dan zonasi ketimpangan akses RS (Aman / Buffer / Risiko Tinggi)."),
                ("DS04", "jaringan_jalan", "Garis (MultiLineString)", "OSRM & INA-Geoportal (BIG 1:25.000)", "Visualisasi koridor jalan utama Surabaya dengan nama jalan lengkap & dasar rute jaringan jalan riil (OSRM)."),
                ("DS05", "rel_ka", "Garis (MultiLineString)", "INA-Geoportal (BIG 1:25.000)", "Jaringan jalur rel kereta api resmi Kota Surabaya sebagai referensi koridor perkeretaapian & perlintasan."),
            ]
            for kode, table_name, tipe_geom, sumber, fungsi in meta_seed:
                cur.execute(f"SELECT COUNT(*) FROM {table_name};")
                row_cnt = cur.fetchone()
                cnt = int(row_cnt[0]) if row_cnt else 0
                cur.execute(
                    """
                    INSERT INTO dataset_metadata (kode_dataset, nama_dataset, tipe_geometri, sumber_instansi, crs_penyimpanan, crs_tampilan, jumlah_fitur, fungsi, terakhir_diperbarui)
                    VALUES (%s, %s, %s, %s, 'EPSG:32749', 'EPSG:4326', %s, %s, NOW())
                    ON CONFLICT (kode_dataset) DO UPDATE SET
                        nama_dataset = EXCLUDED.nama_dataset,
                        tipe_geometri = EXCLUDED.tipe_geometri,
                        sumber_instansi = EXCLUDED.sumber_instansi,
                        jumlah_fitur = EXCLUDED.jumlah_fitur,
                        fungsi = EXCLUDED.fungsi,
                        terakhir_diperbarui = NOW();
                    """,
                    (kode, table_name, tipe_geom, sumber, cnt, fungsi),
                )

            cur.execute("ANALYZE;")
            cur.execute("""
                SELECT
                    (SELECT COUNT(*) FROM wilayah_kecamatan WHERE NOT ST_IsValid(geom)),
                    (SELECT COUNT(*) FROM jaringan_jalan WHERE NOT ST_IsValid(geom)),
                    (SELECT COUNT(*) FROM rumah_sakit WHERE ST_SRID(geom) <> 32749),
                    (SELECT COUNT(*) FROM rumah_sakit WHERE kecamatan_id IS NULL);
            """)
            val_row = cur.fetchone()
            if val_row:
                inv_kec, inv_jalan, bad_srid, orphan_rs = val_row
                print(f"[Validasi] invalid_kec={inv_kec}, invalid_jalan={inv_jalan}, bad_srid_rs={bad_srid}, rs_tanpa_kec={orphan_rs}")
    conn.close()
    print("[OK] Impor data ke PostgreSQL/PostGIS (EPSG:32749) selesai.")


# ==============================================================================
# 3. ANALISIS SPASIAL, LUAS POLIGON, & KODE POS
# ==============================================================================
def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat / 2.0) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * (math.sin(dlon / 2.0) ** 2)
    return 6371.0 * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def _ring_area_m2(ring: list[list[float]]) -> float:
    if len(ring) < 3:
        return 0.0
    cos_lat0 = math.cos(math.radians(sum(pt[1] for pt in ring) / len(ring)))
    pts = [(math.radians(pt[0]) * 6371000.0 * cos_lat0, math.radians(pt[1]) * 6371000.0) for pt in ring]
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2.0


def compute_geometry_area_ha(geom: dict[str, Any]) -> float:
    if not geom:
        return 0.0
    gtype, coords, total_m2 = geom.get("type"), geom.get("coordinates", []), 0.0
    if gtype == "Polygon" and coords:
        total_m2 += _ring_area_m2(coords[0]) - sum(_ring_area_m2(h) for h in coords[1:])
    elif gtype == "MultiPolygon":
        for poly in coords:
            if poly:
                total_m2 += _ring_area_m2(poly[0]) - sum(_ring_area_m2(h) for h in poly[1:])
    return round(max(total_m2, 0.0) / 10000.0, 2)


def point_in_geometry(lon: float, lat: float, geom: dict[str, Any]) -> bool:
    def in_ring(ring):
        inside, j = False, len(ring) - 1
        for i in range(len(ring)):
            xi, yi, xj, yj = ring[i][0], ring[i][1], ring[j][0], ring[j][1]
            if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi):
                inside = not inside
            j = i
        return inside
    if not geom:
        return False
    if geom.get("type") == "Polygon" and geom.get("coordinates"):
        return in_ring(geom["coordinates"][0])
    if geom.get("type") == "MultiPolygon":
        return any(poly and in_ring(poly[0]) for poly in geom.get("coordinates", []))
    return False


def compute_spatial_disparity() -> list[dict[str, Any]]:
    def _compute() -> list[dict[str, Any]]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT kode_kecamatan, nama_kecamatan, luas_ha, jumlah_faskes, status_zona, zone_color FROM fn_disparity_kecamatan();")
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    return [{"kode_kecamatan": r[0] or "-", "nama_kecamatan": r[1], "luas_ha": float(r[2]), "jumlah_faskes": int(r[3]), "status_zona": r[4], "zone_color": r[5]} for r in rows]
            except Exception:
                conn.close()

        rs_features = get_rumah_sakit().get("features", [])
        results = []
        for kf in get_kecamatan().get("features", []):
            kprops, kgeom = kf.get("properties", {}), kf.get("geometry")
            nama = kprops.get("nama_kecamatan", "Unknown")
            count = sum(1 for rf in rs_features if len(rf.get("geometry", {}).get("coordinates", [])) >= 2 and point_in_geometry(rf["geometry"]["coordinates"][0], rf["geometry"]["coordinates"][1], kgeom))
            status, zcol = ("Aman", "#16A34A") if count >= 2 else (("Risiko Sedang", "#EAB308") if count == 1 else ("Risiko Tinggi", "#DC2626"))
            results.append({"kode_kecamatan": kprops.get("kode_kecamatan", "-"), "nama_kecamatan": nama, "luas_ha": compute_geometry_area_ha(kgeom), "jumlah_faskes": count, "status_zona": status, "zone_color": zcol})
        results.sort(key=lambda x: (x["jumlah_faskes"], x["nama_kecamatan"]))
        return results
    return _ttl_cache("disparity", 300.0, _compute)


def query_rs_dalam_radius(lat: float, lon: float, radius_m: float = 5000.0) -> list[dict[str, Any]]:
    """Query analisis PostGIS #2: mencari RS dalam radius meter tertentu (ST_DWithin + ST_Distance)."""
    conn = get_pg_connection()
    if conn is not None:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT kode_rs, nama_rs, tipe_rs, alamat, telepon, jarak_m FROM fn_rs_dalam_radius(%s, %s, %s);",
                    (lon, lat, radius_m),
                )
                rows = cur.fetchall()
            conn.close()
            return [
                {"kode_rs": r[0], "nama_rs": r[1], "tipe_rs": r[2], "alamat": r[3], "telepon": r[4], "jarak_m": float(r[5])}
                for r in rows
            ]
        except Exception:
            conn.close()

    res = []
    for feat in get_rumah_sakit().get("features", []):
        coords = feat.get("geometry", {}).get("coordinates", [])
        if len(coords) < 2:
            continue
        jarak_m = round(haversine_km(lat, lon, coords[1], coords[0]) * 1000.0, 1)
        if jarak_m <= radius_m:
            props = feat.get("properties", {})
            res.append({
                "kode_rs": props.get("kode_rs", ""), "nama_rs": props.get("nama_rs", ""),
                "tipe_rs": props.get("tipe_rs", ""), "alamat": props.get("alamat", ""),
                "telepon": props.get("telepon", ""), "jarak_m": jarak_m,
            })
    res.sort(key=lambda x: x["jarak_m"])
    return res


def query_bottleneck_sekitar_titik(lat: float, lon: float, radius_m: float = 3000.0) -> list[dict[str, Any]]:
    """Query analisis PostGIS #3: mencari titik bottleneck rel KA sekitar lokasi (ST_DWithin + ST_Distance)."""
    conn = get_pg_connection()
    if conn is not None:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT kode_bottleneck, nama_lokasi, kecamatan, delay_menit, jarak_m FROM fn_bottleneck_sekitar_titik(%s, %s, %s);",
                    (lon, lat, radius_m),
                )
                rows = cur.fetchall()
            conn.close()
            return [
                {"kode_bottleneck": r[0], "nama_lokasi": r[1], "kecamatan": r[2], "delay_menit": float(r[3]), "jarak_m": float(r[4])}
                for r in rows
            ]
        except Exception:
            conn.close()

    res = []
    for bn in get_bottlenecks():
        jarak_m = round(haversine_km(lat, lon, bn["lat"], bn["lon"]) * 1000.0, 1)
        if jarak_m <= radius_m:
            res.append({
                "kode_bottleneck": bn["kode"], "nama_lokasi": bn["nama"],
                "kecamatan": bn["kecamatan"], "delay_menit": bn["delay_menit"], "jarak_m": jarak_m,
            })
    res.sort(key=lambda x: x["jarak_m"])
    return res


def classify_priority(travel_minutes: float) -> tuple[str, str]:
    if travel_minutes <= 12.0:
        return ("Prioritas 1 (Terdekat)", "#16A34A")
    if travel_minutes <= 25.0:
        return ("Prioritas 2 (Dekat)", "#84CC16")
    if travel_minutes <= 40.0:
        return ("Prioritas 3 (Sedang)", "#EAB308")
    if travel_minutes <= 55.0:
        return ("Prioritas 4 (Jauh)", "#F97316")
    return ("Prioritas 5 (Kritis)", "#DC2626")


# ==============================================================================
# 4. ROUTING JARINGAN JALAN RIIL (OSRM) & LIVE WEATHER/RUSH HOUR
# ==============================================================================
def detect_live_conditions(lat: float, lon: float) -> dict[str, Any]:
    now = datetime.now(timezone(timedelta(hours=7)))
    hhmm = now.hour * 60 + now.minute
    is_rush = (390 <= hhmm <= 540) or (960 <= hhmm <= 1170)
    is_rain, weather_label = False, "Cerah / Berawan"
    def _fetch_weather() -> tuple[bool, str]:
        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat:.2f}&longitude={lon:.2f}&current=precipitation,rain"
            with urllib.request.urlopen(url, timeout=2.5) as resp:
                cur = json.loads(resp.read()).get("current", {})
            rain_mm = float(cur.get("rain", 0.0) or cur.get("precipitation", 0.0) or 0.0)
            if rain_mm > 0.1:
                return True, f"Hujan ({rain_mm:.1f} mm)"
        except Exception:
            pass
        return False, "Cerah / Berawan"
    is_rain, weather_label = _ttl_cache(f"wx_{lat:.2f}_{lon:.2f}", 300.0, _fetch_weather)
    return {"waktu_lokal": now.strftime("%H:%M"), "is_rush_hour": is_rush, "traffic_label": "Rush Hour" if is_rush else "Lancar / Normal", "is_rain": is_rain, "weather_label": weather_label}


def _fetch_osrm_table(lat: float, lon: float, candidates: list[dict[str, Any]]) -> list[tuple[float, float]] | None:
    if not candidates:
        return None
    coords = [f"{lon},{lat}"] + [f"{c['lon']},{c['lat']}" for c in candidates]
    dests = ";".join(str(i) for i in range(1, len(coords)))
    url = f"https://router.project-osrm.org/table/v1/driving/{';'.join(coords)}?sources=0&destinations={dests}&annotations=duration,distance"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            d = json.loads(resp.read())
        if d.get("code") == "Ok":
            return list(zip(d["durations"][0], d["distances"][0]))
    except Exception:
        pass
    return None


def _fetch_osrm_route(lat1: float, lon1: float, lat2: float, lon2: float) -> tuple[float, float, list[list[float]]] | None:
    url = f"https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
    try:
        with urllib.request.urlopen(url, timeout=6) as resp:
            d = json.loads(resp.read())
        if d.get("code") == "Ok" and d.get("routes"):
            rt = d["routes"][0]
            return float(rt["distance"]), float(rt["duration"]), [[pt[1], pt[0]] for pt in rt["geometry"]["coordinates"]]
    except Exception:
        pass
    return None


def _query_radius_pair(lat: float, lon: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    conn = get_pg_connection()
    if conn is not None:
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT kode_rs, nama_rs, tipe_rs, alamat, telepon, jarak_m FROM fn_rs_dalam_radius(%s, %s, %s);", (lon, lat, 5000.0))
                rs_rows = cur.fetchall()
                cur.execute("SELECT kode_bottleneck, nama_lokasi, kecamatan, delay_menit, jarak_m FROM fn_bottleneck_sekitar_titik(%s, %s, %s);", (lon, lat, 3000.0))
                bn_rows = cur.fetchall()
            conn.close()
            return (
                [{"kode_rs": r[0], "nama_rs": r[1], "tipe_rs": r[2], "alamat": r[3], "telepon": r[4], "jarak_m": float(r[5])} for r in rs_rows],
                [{"kode_bottleneck": r[0], "nama_lokasi": r[1], "kecamatan": r[2], "delay_menit": float(r[3]), "jarak_m": float(r[4])} for r in bn_rows],
            )
        except Exception:
            conn.close()
    return query_rs_dalam_radius(lat, lon, 5000.0), query_bottleneck_sekitar_titik(lat, lon, 3000.0)


def evaluate_routing(lat: float, lon: float, detour_flyover: bool = False, target_kode: str | None = None) -> dict[str, Any]:
    bottlenecks = get_bottlenecks()
    hospitals = []

    for feat in get_rumah_sakit().get("features", []):
        coords = feat.get("geometry", {}).get("coordinates", [])
        if len(coords) < 2:
            continue
        rs_lon, rs_lat = coords[0], coords[1]
        props = feat.get("properties", {})
        euc_km = haversine_km(lat, lon, rs_lat, rs_lon)
        net_km = euc_km * 1.32
        mid_lat, mid_lon = (lat + rs_lat) / 2.0, (lon + rs_lon) / 2.0
        delay, nearest_bn = 0.0, None
        for bn in bottlenecks:
            if haversine_km(mid_lat, mid_lon, bn["lat"], bn["lon"]) <= 2.2:
                if not detour_flyover:
                    delay = max(delay, bn["delay_menit"])
                nearest_bn = bn["nama"]
        hospitals.append({
            "kode_rs": props.get("kode_rs", ""), "nama_rs": props.get("nama_rs", "Rumah Sakit"),
            "tipe_rs": props.get("tipe_rs", ""), "alamat": props.get("alamat", ""), "telepon": props.get("telepon", ""),
            "lat": rs_lat, "lon": rs_lon, "euclidean_km": round(euc_km, 2), "network_km": round(net_km, 2),
            "network_min": 0.0, "bottleneck_delay_min": delay,
            "bottleneck_terdekat": nearest_bn or "Bebas Hambatan Rel", "zona": "", "zone_color": "#16A34A",
        })

    hospitals.sort(key=lambda h: h["euclidean_km"])
    top15 = hospitals[:15]

    with ThreadPoolExecutor(max_workers=3) as pool:
        f_cond = pool.submit(detect_live_conditions, lat, lon)
        f_tbl = pool.submit(_fetch_osrm_table, lat, lon, top15)
        f_pg = pool.submit(_query_radius_pair, lat, lon)
        cond = f_cond.result()
        tbl = f_tbl.result()
        rs_5km, bn_3km = f_pg.result()

    factor = (1.35 if cond["is_rush_hour"] else 1.0) * (1.15 if cond["is_rain"] else 1.0)
    for h in hospitals:
        h["network_min"] = round((h["network_km"] / 35.0) * 60.0 * factor + h["bottleneck_delay_min"], 1)
        h["zona"], h["zone_color"] = classify_priority(h["network_min"])

    if tbl:
        for cand, (dur_s, dist_m) in zip(top15, tbl):
            if dur_s is not None and dist_m is not None:
                cand["network_km"] = round(dist_m / 1000.0, 2)
                cand["network_min"] = round((dur_s / 60.0) * factor + cand["bottleneck_delay_min"], 1)
                cand["zona"], cand["zone_color"] = classify_priority(cand["network_min"])

    hospitals.sort(key=lambda h: h["network_min"])
    selected = next((h for h in hospitals if target_kode and h["kode_rs"] == target_kode), hospitals[0] if hospitals else None)

    route_coords, routing_source = [], "Fallback"
    if selected:
        osrm_rt = _fetch_osrm_route(lat, lon, selected["lat"], selected["lon"])
        if osrm_rt:
            dist_m, dur_s, route_coords = osrm_rt
            selected["network_km"] = round(dist_m / 1000.0, 2)
            selected["network_min"] = round((dur_s / 60.0) * factor + selected["bottleneck_delay_min"], 1)
            selected["zona"], selected["zone_color"] = classify_priority(selected["network_min"])
            routing_source = "OSRM Real Road"
        else:
            route_coords = [[lat, lon], [selected["lat"], selected["lon"]]]

    return {
        "incident": {"lat": round(lat, 6), "lon": round(lon, 6)},
        "conditions": cond,
        "routing_source": routing_source,
        "recommended_hospital": selected,
        "is_custom_target": bool(target_kode),
        "route_latlon": route_coords,
        "postgis_analysis": {
            "radius_5km_rs_count": len(rs_5km),
            "radius_3km_bottleneck_count": len(bn_3km),
            "rs_dalam_5km": rs_5km[:5],
            "bottleneck_dalam_3km": bn_3km[:5],
        },
        "hospitals": hospitals,
    }


# ==============================================================================
# 5. EKSPOR PETA KARTOGRAFI A3 LANDSCAPE (PDF)
# ==============================================================================
def _lonlat_to_tile_xy(lon: float, lat: float, zoom: int) -> tuple[float, float]:
    n = 2.0 ** zoom
    return (lon + 180.0) / 360.0 * n, (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n


def export_formal_map_pdf(
    basemap: str = "esri_street",
    show_kec: bool = True,
    show_jalan: bool = True,
    show_rel_ka: bool = True,
    show_rs: bool = True,
    show_buffer: bool = True,
    show_bn: bool = True,
    lat: float | None = None,
    lon: float | None = None,
    detour: bool = False,
    target_kode: str | None = None,
) -> bytes:
    from PIL import Image
    from pyproj import Transformer
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A3, landscape
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    w, h = landscape(A3)
    c = canvas.Canvas(buf, pagesize=landscape(A3))
    margin, sidebar_w, gap = 24, 276, 12

    # Bingkai luar utama
    c.setStrokeColor(colors.black)
    c.setLineWidth(1.5)
    c.rect(margin, margin, w - 2 * margin, h - 2 * margin)

    bm_cfg = next((b for b in BASEMAPS if b["id"] == basemap), BASEMAPS[0])
    route_res = evaluate_routing(lat, lon, detour_flyover=detour, target_kode=target_kode) if (lat is not None and lon is not None) else None

    # Area Peta Utama (kiri) — zoom ke rute aktif jika ada, atau seluruh Surabaya
    avail_x0, avail_y0 = margin + 24, margin + 22
    avail_w = (w - margin - sidebar_w - gap - 16) - avail_x0
    avail_h = (h - margin - 22) - avail_y0

    if route_res and lat is not None and lon is not None:
        pts_lon = [lon] + [pt[1] for pt in route_res.get("route_latlon", [])]
        pts_lat = [lat] + [pt[0] for pt in route_res.get("route_latlon", [])]
        rec_h = route_res.get("recommended_hospital")
        if rec_h:
            pts_lon.append(rec_h["lon"])
            pts_lat.append(rec_h["lat"])
        r_min_lon, r_max_lon = min(pts_lon), max(pts_lon)
        r_min_lat, r_max_lat = min(pts_lat), max(pts_lat)
        mid_lon = (r_min_lon + r_max_lon) / 2.0
        mid_lat = (r_min_lat + r_max_lat) / 2.0
        span_lat = max(0.032, (r_max_lat - r_min_lat) * 1.45)
        span_lon = max(0.040, (r_max_lon - r_min_lon) * 1.45, span_lat * (avail_w / avail_h))
        min_lon, max_lon = mid_lon - span_lon / 2.0, mid_lon + span_lon / 2.0
    else:
        min_lon, max_lon = 112.575, 112.860
        mid_lat = -7.268

    span_lon_actual = max_lon - min_lon
    tile_zoom = 14 if span_lon_actual <= 0.08 else (13 if span_lon_actual <= 0.16 else 12)
    grid_step = 1000 if span_lon_actual <= 0.07 else (2000 if span_lon_actual <= 0.15 else 5000)

    tx0, _ = _lonlat_to_tile_xy(min_lon, mid_lat, tile_zoom)
    tx1, _ = _lonlat_to_tile_xy(max_lon, mid_lat, tile_zoom)
    merc_dx = tx1 - tx0
    merc_dy = merc_dx * (avail_h / avail_w)
    _, ty_mid = _lonlat_to_tile_xy((min_lon + max_lon) / 2.0, mid_lat, tile_zoom)
    ty_top = ty_mid - merc_dy / 2.0
    ty_bot = ty_mid + merc_dy / 2.0

    def _tile_y_to_lat(ty: float, zoom: int) -> float:
        n = math.pi - 2.0 * math.pi * ty / (2.0 ** zoom)
        return math.degrees(math.atan(0.5 * (math.exp(n) - math.exp(-n))))

    max_lat = _tile_y_to_lat(ty_top, tile_zoom)
    min_lat = _tile_y_to_lat(ty_bot, tile_zoom)
    map_w, map_h = avail_w, avail_h
    map_x0, map_y0 = avail_x0, avail_y0

    def proj(lon_p: float, lat_p: float) -> tuple[float, float]:
        tx, ty = _lonlat_to_tile_xy(lon_p, lat_p, tile_zoom)
        return map_x0 + ((tx - tx0) / merc_dx) * map_w, map_y0 + ((ty_bot - ty) / merc_dy) * map_h

    # Basemap terpilih
    c.setFillColor(colors.HexColor("#F2EFE9"))
    c.rect(map_x0, map_y0, map_w, map_h, fill=1, stroke=0)
    try:
        tx_min, tx_max = int(math.floor(tx0)), int(math.floor(tx1))
        ty_min, ty_max = int(math.floor(ty_top)), int(math.floor(ty_bot))
        mosaic = Image.new("RGB", ((tx_max - tx_min + 1) * 256, (ty_max - ty_min + 1) * 256), (242, 239, 233))
        for tx in range(tx_min, tx_max + 1):
            for ty in range(ty_min, ty_max + 1):
                url = bm_cfg["url"].replace("{s}", "a").replace("{z}", str(tile_zoom)).replace("{x}", str(tx)).replace("{y}", str(ty))
                try:
                    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GeoMedis-WebGIS/1.0"}), timeout=5) as r:
                        mosaic.paste(Image.open(io.BytesIO(r.read())).convert("RGB"), ((tx - tx_min) * 256, (ty - ty_min) * 256))
                except Exception:
                    pass
        cropped = mosaic.crop((int((tx0 - tx_min) * 256), int((ty_top - ty_min) * 256), int((tx1 - tx_min) * 256), int((ty_bot - ty_min) * 256)))
        c.drawImage(ImageReader(cropped), map_x0, map_y0, width=map_w, height=map_h, preserveAspectRatio=False)
    except Exception:
        pass

    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32749", always_xy=True)
    to_wgs = Transformer.from_crs("EPSG:32749", "EPSG:4326", always_xy=True)

    # Klip gambar vektor agar tidak keluar bingkai peta
    c.saveState()
    clip_path = c.beginPath()
    clip_path.rect(map_x0, map_y0, map_w, map_h)
    c.clipPath(clip_path, stroke=0, fill=0)

    # Layer Poligon Kecamatan + Label Nama Kecamatan
    kec_labels: list[tuple[float, float, str]] = []
    if show_kec:
        disp_map = {r["nama_kecamatan"]: r["zone_color"] for r in compute_spatial_disparity()}
        for feat in get_kecamatan().get("features", []):
            nama_kec = feat.get("properties", {}).get("nama_kecamatan", "")
            zcol = disp_map.get(nama_kec, "#94A3B8")
            geom = feat.get("geometry", {})
            best_ring = None
            for poly in ([geom["coordinates"]] if geom.get("type") == "Polygon" else geom.get("coordinates", [])):
                if not poly or len(poly[0]) < 3:
                    continue
                if best_ring is None or len(poly[0]) > len(best_ring):
                    best_ring = poly[0]
                p = c.beginPath()
                p.moveTo(*proj(*poly[0][0]))
                for pt in poly[0][1:]:
                    p.lineTo(*proj(*pt))
                p.close()
                c.setFillColor(colors.HexColor(zcol))
                c.setFillAlpha(0.34)
                c.setStrokeColor(colors.HexColor("#1E293B"))
                c.setStrokeAlpha(0.75)
                c.setLineWidth(0.7)
                c.drawPath(p, fill=1, stroke=1)
            if best_ring:
                cx = sum(pt[0] for pt in best_ring) / len(best_ring)
                cy = sum(pt[1] for pt in best_ring) / len(best_ring)
                px, py = proj(cx, cy)
                kec_labels.append((px, py, nama_kec))
        c.setFillAlpha(1.0)
        c.setStrokeAlpha(1.0)

    # Layer Jaringan Jalan Utama abu-abu gelap
    if show_jalan:
        c.setStrokeColor(colors.HexColor("#334155"))
        c.setStrokeAlpha(0.50)
        c.setLineWidth(0.45)
        for feat in get_jalan().get("features", [])[:2500]:
            geom = feat.get("geometry", {})
            lines = [geom["coordinates"]] if geom.get("type") == "LineString" else geom.get("coordinates", [])
            for line in lines:
                if len(line) < 2:
                    continue
                p = c.beginPath()
                p.moveTo(*proj(*line[0]))
                for pt in line[1:]:
                    p.lineTo(*proj(*pt))
                c.drawPath(p, fill=0, stroke=1)
        c.setStrokeAlpha(1.0)

    # Layer Buffer Gradasi di sekitar titik lokasi aktif
    if route_res and show_buffer and lat is not None and lon is not None:
        cx_u, cy_u = to_utm.transform(lon, lat)
        for rad_m, bcol, alpha in [(9000.0, "#DC2626", 0.08), (6500.0, "#F97316", 0.10), (4000.0, "#EAB308", 0.13), (2000.0, "#16A34A", 0.17)]:
            p = c.beginPath()
            for step in range(49):
                ang = (2.0 * math.pi * step) / 48.0
                blon, blat = to_wgs.transform(cx_u + rad_m * math.cos(ang), cy_u + rad_m * math.sin(ang))
                bx, by = proj(blon, blat)
                if step == 0:
                    p.moveTo(bx, by)
                else:
                    p.lineTo(bx, by)
            p.close()
            c.setFillColor(colors.HexColor(bcol))
            c.setFillAlpha(alpha)
            c.setStrokeColor(colors.HexColor(bcol))
            c.setStrokeAlpha(0.55)
            c.setLineWidth(0.8)
            c.drawPath(p, fill=1, stroke=1)
        c.setFillAlpha(1.0)
        c.setStrokeAlpha(1.0)

    # Layer Jalur Rel Kereta Api (RBI 25K BIG)
    if show_rel_ka:
        c.setStrokeColor(colors.HexColor("#78350F"))
        c.setStrokeAlpha(0.85)
        c.setLineWidth(0.9)
        c.setDash(4, 2.5)
        for feat in get_rel_ka().get("features", []):
            geom = feat.get("geometry", {})
            lines = [geom["coordinates"]] if geom.get("type") == "LineString" else geom.get("coordinates", [])
            for line in lines:
                if len(line) < 2:
                    continue
                p = c.beginPath()
                p.moveTo(*proj(*line[0]))
                for pt in line[1:]:
                    p.lineTo(*proj(*pt))
                c.drawPath(p, fill=0, stroke=1)
        c.setDash()
        c.setStrokeAlpha(1.0)

    # Layer Titik Bottleneck Rel KA
    if show_bn:
        for bn in get_bottlenecks():
            bx, by = proj(bn["lon"], bn["lat"])
            c.setFillColor(colors.HexColor("#EA580C"))
            c.setStrokeColor(colors.white)
            c.setLineWidth(0.4)
            c.circle(bx, by, 1.9, fill=1, stroke=1)

    # Layer Titik Rumah Sakit
    if show_rs:
        if route_res and route_res.get("hospitals"):
            for h_item in route_res["hospitals"]:
                is_sel = route_res.get("recommended_hospital") and route_res["recommended_hospital"]["kode_rs"] == h_item["kode_rs"]
                c.setFillColor(colors.HexColor(h_item["zone_color"]))
                c.setStrokeColor(colors.white)
                c.setLineWidth(1.2 if is_sel else 0.7)
                c.circle(*proj(h_item["lon"], h_item["lat"]), 4.6 if is_sel else 3.3, fill=1, stroke=1)
        else:
            for feat in get_rumah_sakit().get("features", []):
                coords = feat.get("geometry", {}).get("coordinates", [])
                if len(coords) >= 2:
                    c.setFillColor(colors.HexColor("#0F766E"))
                    c.setStrokeColor(colors.white)
                    c.setLineWidth(0.7)
                    c.circle(*proj(coords[0], coords[1]), 3.3, fill=1, stroke=1)

    # Layer Rute & Titik Lokasi Kejadian Aktif
    if route_res and lat is not None and lon is not None:
        rt_pts = route_res.get("route_latlon", [])
        if len(rt_pts) >= 2:
            p = c.beginPath()
            p.moveTo(*proj(rt_pts[0][1], rt_pts[0][0]))
            for pt in rt_pts[1:]:
                p.lineTo(*proj(pt[1], pt[0]))
            c.setStrokeColor(colors.HexColor("#16A34A"))
            c.setLineWidth(2.6)
            c.drawPath(p, fill=0, stroke=1)
        ix, iy = proj(lon, lat)
        c.setFillColor(colors.HexColor("#BA3C28"))
        c.setStrokeColor(colors.white)
        c.setLineWidth(1.2)
        c.circle(ix, iy, 4.5, fill=1, stroke=1)

    # Label Nama Kecamatan
    if show_kec and kec_labels:
        c.setFont("Helvetica-Bold", 5.5)
        c.setFillColor(colors.HexColor("#0F172A"))
        for lx, ly, lname in kec_labels:
            if map_x0 + 10 <= lx <= map_x0 + map_w - 10 and map_y0 + 8 <= ly <= map_y0 + map_h - 8:
                c.drawCentredString(lx, ly, lname)

    # Grid Koordinat UTM Zona 49S (interval 5.000 m)
    ux0, uy0 = to_utm.transform(min_lon, min_lat)
    ux1, uy1 = to_utm.transform(max_lon, max_lat)
    c.setStrokeColor(colors.HexColor("#64748B"))
    c.setStrokeAlpha(0.35)
    c.setLineWidth(0.4)
    grid_x = range(int(math.ceil(ux0 / grid_step) * grid_step), int(math.floor(ux1 / grid_step) * grid_step) + 1, grid_step)
    grid_y = range(int(math.ceil(uy0 / grid_step) * grid_step), int(math.floor(uy1 / grid_step) * grid_step) + 1, grid_step)
    x_ticks: list[tuple[float, int]] = []
    y_ticks: list[tuple[float, int]] = []
    for gx in grid_x:
        lon_g, _ = to_wgs.transform(gx, (uy0 + uy1) / 2.0)
        px, _ = proj(lon_g, (min_lat + max_lat) / 2.0)
        if map_x0 + 15 < px < map_x0 + map_w - 15:
            c.line(px, map_y0, px, map_y0 + map_h)
            x_ticks.append((px, gx))
    for gy in grid_y:
        _, lat_g = to_wgs.transform((ux0 + ux1) / 2.0, gy)
        _, py = proj((min_lon + max_lon) / 2.0, lat_g)
        if map_y0 + 12 < py < map_y0 + map_h - 12:
            c.line(map_x0, py, map_x0 + map_w, py)
            y_ticks.append((py, gy))
    c.restoreState()

    # Bingkai peta & label angka grid UTM di luar bingkai peta
    c.setStrokeColor(colors.black)
    c.setLineWidth(1.0)
    c.rect(map_x0, map_y0, map_w, map_h, fill=0, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 5.5)
    for px, gx in x_ticks:
        c.line(px, map_y0, px, map_y0 - 3)
        c.line(px, map_y0 + map_h, px, map_y0 + map_h + 3)
        c.drawCentredString(px, map_y0 - 9, str(gx))
        c.drawCentredString(px, map_y0 + map_h + 5, str(gx))
    for py, gy in y_ticks:
        c.line(map_x0, py, map_x0 - 3, py)
        c.line(map_x0 + map_w, py, map_x0 + map_w + 3, py)
        c.saveState()
        c.translate(map_x0 - 5, py)
        c.rotate(90)
        c.drawCentredString(0, 0, str(gy))
        c.restoreState()
        c.saveState()
        c.translate(map_x0 + map_w + 9, py)
        c.rotate(90)
        c.drawCentredString(0, 0, str(gy))
        c.restoreState()

    # ==========================================================================
    # SIDEBAR KARTOGRAFI KANAN (TERSTRUKTUR SEPERTI LAYOUT RESMI)
    # ==========================================================================
    sx0 = w - margin - sidebar_w
    sy_top = h - margin
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.black)
    c.setLineWidth(1.0)
    c.rect(sx0, margin, sidebar_w, h - 2 * margin, fill=1, stroke=1)

    def draw_divider(y_pos: float):
        c.setStrokeColor(colors.black)
        c.setLineWidth(0.8)
        c.line(sx0, y_pos, sx0 + sidebar_w, y_pos)

    # 1. Kotak Logo ITS & Geomatika + Nama Institusi
    y = sy_top - 92
    logo_its = DATA_DIR / "logo_its.png"
    logo_geo = DATA_DIR / "logo_geomatika.png"
    if logo_its.exists() and logo_geo.exists():
        c.drawImage(str(logo_its), sx0 + sidebar_w / 2 - 48, sy_top - 48, width=38, height=38, preserveAspectRatio=True, mask="auto")
        c.drawImage(str(logo_geo), sx0 + sidebar_w / 2 + 10, sy_top - 48, width=38, height=38, preserveAspectRatio=True, mask="auto")
    elif LOGO_PATH.exists():
        c.drawImage(str(LOGO_PATH), sx0 + (sidebar_w - 40) / 2, sy_top - 48, width=40, height=40, preserveAspectRatio=True, mask="auto")
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(sx0 + sidebar_w / 2, sy_top - 60, "INSTITUT TEKNOLOGI SEPULUH NOPEMBER")
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(sx0 + sidebar_w / 2, sy_top - 70, "FAKULTAS TEKNIK SIPIL, PERENCANAAN, DAN KEBUMIAN")
    c.setFont("Helvetica", 6.5)
    c.drawCentredString(sx0 + sidebar_w / 2, sy_top - 80, "DEPARTEMEN TEKNIK GEOMATIKA • SURABAYA 2026")
    draw_divider(y)

    # 2. Kotak Judul Peta
    y_title_bot = y - 64
    c.setFont("Helvetica-Bold", 9.5)
    c.drawCentredString(sx0 + sidebar_w / 2, y - 18, "PETA AKSESIBILITAS RUMAH SAKIT")
    c.drawCentredString(sx0 + sidebar_w / 2, y - 30, "& ZONASI RISIKO KOTA SURABAYA")
    c.setFont("Helvetica", 7.0)
    c.drawCentredString(sx0 + sidebar_w / 2, y - 44, "Provinsi Jawa Timur")
    c.setFont("Helvetica-Oblique", 6.8)
    c.drawCentredString(sx0 + sidebar_w / 2, y - 55, "Tugas Besar Infrastruktur Informasi Geospasial")
    y = y_title_bot
    draw_divider(y)

    # 3. Kotak Arah Utara & Skala Grafis
    y_scale_bot = y - 72
    nx, ny = sx0 + 46, y - 40
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(nx, ny + 18, "U")
    p_n = c.beginPath()
    p_n.moveTo(nx, ny + 14)
    p_n.lineTo(nx - 8, ny - 10)
    p_n.lineTo(nx, ny - 4)
    p_n.lineTo(nx + 8, ny - 10)
    p_n.close()
    c.setFillColor(colors.black)
    c.drawPath(p_n, fill=1, stroke=1)
    meters_span = max(1.0, ux1 - ux0)
    paper_m = (map_w / 72.0) * 0.0254
    scale_denom = int(round((meters_span / paper_m) / 5000.0) * 5000)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(sx0 + 168, y - 20, f"Skala  1 : {scale_denom:,}".replace(",", "."))
    bar_w = (5000.0 / meters_span) * map_w
    bar_w = max(70.0, min(115.0, bar_w))
    bx0, by0 = sx0 + 112, y - 42
    seg_w = bar_w / 4.0
    for idx in range(4):
        c.setFillColor(colors.black if idx % 2 == 0 else colors.white)
        c.rect(bx0 + idx * seg_w, by0, seg_w, 5, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 6)
    c.drawCentredString(bx0, by0 - 8, "0")
    c.drawCentredString(bx0 + bar_w / 2, by0 - 8, "2.5")
    c.drawCentredString(bx0 + bar_w, by0 - 8, "5 km")
    c.drawCentredString(sx0 + 168, y_scale_bot + 7, "Kertas A3 | Satuan koordinat: meter")
    y = y_scale_bot
    draw_divider(y)

    # 4. Kotak Informasi Peta
    y_info_bot = y - 108
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(sx0 + 10, y - 14, "INFORMASI PETA")
    c.line(sx0, y - 19, sx0 + sidebar_w, y - 19)
    info_rows = [
        ("Sistem Koordinat", "UTM Zona 49S"),
        ("Proyeksi", "Transverse Mercator"),
        ("Datum", "WGS 1984 (EPSG:32749)"),
        ("Satuan", "Meter"),
        ("Grid", f"Interval {grid_step:,} m".replace(",", ".")),
        ("Sumber Data", "Kemenkes RI (68 RS), BIG (31 Kec.)"),
        ("Analisis", "ST_Area, ST_Intersects, ST_DWithin"),
        ("Basemap", bm_cfg["name"]),
    ]
    c.setFont("Helvetica", 6.5)
    iy = y - 30
    for k, v in info_rows:
        c.drawString(sx0 + 10, iy, k)
        c.drawString(sx0 + 82, iy, f":  {v}")
        iy -= 10
    y = y_info_bot
    draw_divider(y)

    # 5. Kotak Legenda
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(sx0 + 10, y - 14, "LEGENDA")
    c.line(sx0, y - 19, sx0 + sidebar_w, y - 19)
    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(sx0 + 10, y - 31, "Zonasi Risiko Kecamatan")
    leg_zones = [
        ("#16A34A", "Aman (>= 2 RS)"),
        ("#EAB308", "Risiko Sedang (1 RS)"),
        ("#DC2626", "Risiko Tinggi (0 RS)"),
    ]
    ly = y - 44
    c.setFont("Helvetica", 6.5)
    for zcol, zlbl in leg_zones:
        c.setFillColor(colors.HexColor(zcol))
        c.setFillAlpha(0.55)
        c.setStrokeColor(colors.black)
        c.rect(sx0 + 12, ly - 1, 14, 8, fill=1, stroke=1)
        c.setFillAlpha(1.0)
        c.setFillColor(colors.black)
        c.drawString(sx0 + 32, ly + 1, zlbl)
        ly -= 13

    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(sx0 + 10, ly - 3, "Simbol Fitur Spasial")
    ly -= 16
    c.setFillColor(colors.HexColor("#0F766E"))
    c.setStrokeColor(colors.white)
    c.circle(sx0 + 19, ly + 2, 3.5, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 6.5)
    c.drawString(sx0 + 32, ly, "Rumah Sakit Rujukan (68 titik)")
    ly -= 13
    c.setFillColor(colors.HexColor("#EA580C"))
    c.circle(sx0 + 19, ly + 2, 2.5, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.drawString(sx0 + 32, ly, "Titik Bottleneck Rel KA (160 titik)")
    ly -= 13
    c.setStrokeColor(colors.HexColor("#475569"))
    c.setLineWidth(1.0)
    c.line(sx0 + 12, ly + 2, sx0 + 26, ly + 2)
    c.drawString(sx0 + 32, ly, "Jaringan Jalan Utama Surabaya")
    ly -= 13
    c.setStrokeColor(colors.black)
    c.setLineWidth(0.8)
    c.line(sx0 + 12, ly + 2, sx0 + 26, ly + 2)
    c.drawString(sx0 + 32, ly, "Batas Administrasi Kecamatan")
    y = ly - 10
    draw_divider(y)

    # 6. Kotak Inset Peta
    y_inset_bot = y - 160
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(sx0 + 10, y - 13, "INSET PETA")
    c.line(sx0, y - 18, sx0 + sidebar_w, y - 18)
    in_x, in_y, in_w, in_h = sx0 + 18, y_inset_bot + 16, sidebar_w - 36, 110
    c.setFillColor(colors.HexColor("#E2E8F0"))
    c.rect(in_x, in_y, in_w, in_h, fill=1, stroke=1)
    im_lon0, im_lon1, im_lat0, im_lat1 = 111.0, 114.5, -8.35, -6.55
    itx0, ity_top = _lonlat_to_tile_xy(im_lon0, im_lat1, 7)
    itx1, ity_bot = _lonlat_to_tile_xy(im_lon1, im_lat0, 7)
    try:
        it_min_x, it_max_x = int(math.floor(itx0)), int(math.floor(itx1))
        it_min_y, it_max_y = int(math.floor(ity_top)), int(math.floor(ity_bot))
        im_mos = Image.new("RGB", ((it_max_x - it_min_x + 1) * 256, (it_max_y - it_min_y + 1) * 256), (226, 232, 240))
        for tx in range(it_min_x, it_max_x + 1):
            for ty in range(it_min_y, it_max_y + 1):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/7/{ty}/{tx}"
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GeoMedis/1.0"}), timeout=4) as r:
                    im_mos.paste(Image.open(io.BytesIO(r.read())).convert("RGB"), ((tx - it_min_x) * 256, (ty - it_min_y) * 256))
        im_crop = im_mos.crop((int((itx0 - it_min_x) * 256), int((ity_top - it_min_y) * 256), int((itx1 - it_min_x) * 256), int((ity_bot - it_min_y) * 256)))
        c.drawImage(ImageReader(im_crop), in_x, in_y, width=in_w, height=in_h, preserveAspectRatio=False)
    except Exception:
        pass

    def _inset_proj(lon_i: float, lat_i: float) -> tuple[float, float]:
        tx_i, ty_i = _lonlat_to_tile_xy(lon_i, lat_i, 7)
        return in_x + ((tx_i - itx0) / (itx1 - itx0)) * in_w, in_y + ((ity_bot - ty_i) / (ity_bot - ity_top)) * in_h

    def _fmt_dms(deg: float, pos: str, neg: str) -> str:
        hemi = pos if deg >= 0 else neg
        a = abs(deg)
        d = int(a)
        m = int(round((a - d) * 60))
        if m == 60:
            d += 1
            m = 0
        return f"{d}°{m:02d}'{hemi}"

    c.saveState()
    in_clip = c.beginPath()
    in_clip.rect(in_x, in_y, in_w, in_h)
    c.clipPath(in_clip, stroke=0, fill=0)
    c.setStrokeColor(colors.HexColor("#334155"))
    c.setStrokeAlpha(0.45)
    c.setLineWidth(0.4)
    inset_lons = [111.5, 112.0, 112.5, 113.0, 113.5, 114.0]
    inset_lats = [-7.0, -7.5, -8.0]
    for glon in inset_lons:
        gx, _ = _inset_proj(glon, -7.5)
        c.line(gx, in_y, gx, in_y + in_h)
    for glat in inset_lats:
        _, gy = _inset_proj(112.5, glat)
        c.line(in_x, gy, in_x + in_w, gy)
    c.setStrokeAlpha(1.0)
    rx0, ry0 = _inset_proj(min_lon, min_lat)
    rx1, ry1 = _inset_proj(max_lon, max_lat)
    c.setFillColor(colors.red)
    c.setFillAlpha(0.55)
    c.setStrokeColor(colors.black)
    c.setLineWidth(1.0)
    c.rect(rx0 - 2, ry0 - 2, max(8.0, rx1 - rx0 + 4), max(6.0, ry1 - ry0 + 4), fill=1, stroke=1)
    c.setFillAlpha(1.0)
    c.restoreState()

    c.setStrokeColor(colors.black)
    c.setLineWidth(0.8)
    c.rect(in_x, in_y, in_w, in_h, fill=0, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 4.6)
    for glon in inset_lons:
        gx, _ = _inset_proj(glon, -7.5)
        lbl = _fmt_dms(glon, "E", "W")
        c.drawCentredString(gx, in_y - 7, lbl)
        c.drawCentredString(gx, in_y + in_h + 3, lbl)
    for glat in inset_lats:
        _, gy = _inset_proj(112.5, glat)
        lbl = _fmt_dms(glat, "N", "S")
        c.saveState()
        c.translate(in_x - 4, gy)
        c.rotate(90)
        c.drawCentredString(0, 0, lbl)
        c.restoreState()
        c.saveState()
        c.translate(in_x + in_w + 7, gy)
        c.rotate(90)
        c.drawCentredString(0, 0, lbl)
        c.restoreState()

    c.setFillColor(colors.white)
    c.setStrokeColor(colors.black)
    c.setLineWidth(0.5)
    c.rect(in_x + 4, in_y + 4, 96, 24, fill=1, stroke=1)
    c.setFillColor(colors.red)
    c.rect(in_x + 8, in_y + 18, 12, 6, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 4.8)
    c.drawString(in_x + 24, in_y + 19, "KOTA SURABAYA")
    c.setFillColor(colors.white)
    c.rect(in_x + 8, in_y + 8, 12, 6, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.drawString(in_x + 24, in_y + 9, "LOKASI PETA UTAMA")

    y = y_inset_bot
    draw_divider(y)

    # 7. Kotak Dibuat Pada + Dibuat Oleh + Dosen Pengampu
    bulan_id = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
    now = datetime.now(timezone(timedelta(hours=7)))
    tgl_str = f"{now.day} {bulan_id[now.month]} {now.year}"
    y_date_bot = y - 18
    c.setFont("Helvetica-Bold", 6.8)
    c.drawCentredString(sx0 + sidebar_w / 2, y - 12, f"Dibuat Pada : {tgl_str}")
    draw_divider(y_date_bot)

    y_author_bot = y_date_bot - 58
    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(sx0 + 10, y_date_bot - 12, "Dibuat Oleh :")
    c.setFont("Helvetica", 6.4)
    authors = [
        "1. Yurizka Salsabillah (5016241034)",
        "2. Aisha Clarissa Suwono (5016241053)",
        "3. Devya Laksmi Wardhani (5016241075)",
        "4. Avisa Azalia (5016241098)",
    ]
    ay = y_date_bot - 23
    for a in authors:
        c.drawString(sx0 + 22, ay, a)
        ay -= 9.5
    draw_divider(y_author_bot)

    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(sx0 + 10, y_author_bot - 13, "Dosen Pengampu :")
    c.setFont("Helvetica", 6.8)
    c.drawCentredString(sx0 + sidebar_w / 2, y_author_bot - 27, "Mohammad Rohmaneo Darminto, S.T, M.Sc.")
    c.drawCentredString(sx0 + sidebar_w / 2, y_author_bot - 38, "NIP. 1990201911078")

    c.showPage()
    c.save()
    return buf.getvalue()


# ==============================================================================
# 6. HELPER EKSPOR & APLIKASI WEB SHINY FOR PYTHON
# ==============================================================================
def _build_dataset_metadata() -> list[dict[str, Any]]:
    def _load() -> list[dict[str, Any]]:
        conn = get_pg_connection()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT nama_dataset, tipe_geometri, jumlah_fitur, crs_penyimpanan, crs_tampilan, sumber_instansi, fungsi
                        FROM dataset_metadata
                        ORDER BY kode_dataset;
                        """
                    )
                    rows = cur.fetchall()
                conn.close()
                if rows:
                    defaults = {
                        "rumah_sakit": ("Titik (Point)", "Lokasi tujuan RS rujukan, analisis jarak radius 5 km, dan join jumlah faskes per kecamatan."),
                        "titik_bottleneck": ("Titik (Point)", "Titik hambatan perlintasan kereta api sebidang (penalti waktu tempuh & deteksi radius 3 km)."),
                        "wilayah_kecamatan": ("Poligon (MultiPolygon)", "Perhitungan luas wilayah (Ha) dan zonasi ketimpangan akses RS (Aman / Buffer / Risiko Tinggi)."),
                        "jaringan_jalan": ("Garis (MultiLineString)", "Visualisasi koridor jalan utama Surabaya dengan nama jalan lengkap & dasar rute jaringan jalan riil (OSRM)."),
                    }
                    result = []
                    for nama, tipe, jumlah, crs_simpan, crs_tampil, sumber, fungsi in rows:
                        def_tipe, def_fungsi = defaults.get(nama, ("-", "-"))
                        crs_label = f"{crs_simpan or 'EPSG:32749'} -> {(crs_tampil or 'EPSG:4326').replace('EPSG:', '')}"
                        result.append(
                            {
                                "layer": nama,
                                "tipe": tipe or def_tipe,
                                "jumlah": int(jumlah or 0),
                                "crs": crs_label,
                                "sumber": sumber or "-",
                                "fungsi": fungsi or def_fungsi,
                                "download_url": f"/api/export/dataset/{nama}",
                            }
                        )
                    return result
            except Exception:
                conn.close()

        return [
            {
                "layer": "rumah_sakit",
                "tipe": "Titik (Point)",
                "jumlah": len(get_rumah_sakit().get("features", [])),
                "crs": "EPSG:32749 -> 4326",
                "sumber": "Kemenkes RI",
                "fungsi": "Lokasi tujuan RS rujukan, analisis jarak radius 5 km, dan join jumlah faskes per kecamatan.",
                "download_url": "/api/export/dataset/rumah_sakit",
            },
            {
                "layer": "titik_bottleneck",
                "tipe": "Titik (Point)",
                "jumlah": len(get_bottlenecks()),
                "crs": "EPSG:32749 -> 4326",
                "sumber": "OpenStreetMap (OSM)",
                "fungsi": "Titik hambatan perlintasan kereta api sebidang (penalti waktu tempuh & deteksi radius 3 km).",
                "download_url": "/api/export/dataset/titik_bottleneck",
            },
            {
                "layer": "wilayah_kecamatan",
                "tipe": "Poligon (MultiPolygon)",
                "jumlah": len(get_kecamatan().get("features", [])),
                "crs": "EPSG:32749 -> 4326",
                "sumber": "BIG 1:25.000 (INA-Geoportal)",
                "fungsi": "Perhitungan luas wilayah (Ha) dan zonasi ketimpangan akses RS (Aman / Buffer / Risiko Tinggi).",
                "download_url": "/api/export/dataset/wilayah_kecamatan",
            },
            {
                "layer": "jaringan_jalan",
                "tipe": "Garis (MultiLineString)",
                "jumlah": len(get_jalan().get("features", [])),
                "crs": "EPSG:32749 -> 4326",
                "sumber": "OSRM & INA-Geoportal (BIG 1:25.000)",
                "fungsi": "Visualisasi koridor jalan utama Surabaya dengan nama jalan lengkap & dasar rute jaringan jalan riil (OSRM).",
                "download_url": "/api/export/dataset/jaringan_jalan",
            },
            {
                "layer": "rel_ka",
                "tipe": "Garis (MultiLineString)",
                "jumlah": len(get_rel_ka().get("features", [])),
                "crs": "EPSG:32749 -> 4326",
                "sumber": "INA-Geoportal (BIG 1:25.000)",
                "fungsi": "Jaringan jalur rel kereta api resmi Kota Surabaya sebagai referensi koridor perkeretaapian & perlintasan.",
                "download_url": "/api/export/dataset/rel_ka",
            },
        ]

    return _ttl_cache("dataset_metadata", 300.0, _load)


def _build_disparity_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(
        buf,
        fieldnames=["kode_kecamatan", "nama_kecamatan", "luas_ha", "jumlah_faskes", "status_zona"],
        extrasaction="ignore",
    )
    w.writeheader()
    for r in compute_spatial_disparity():
        w.writerow(r)
    return buf.getvalue()


def _build_rs_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["kode_rs", "nama_rs", "tipe_rs", "alamat", "telepon", "lat", "lon"])
    w.writeheader()
    for feat in get_rumah_sakit().get("features", []):
        props = feat.get("properties", {})
        coords = feat.get("geometry", {}).get("coordinates", [None, None])
        w.writerow(
            {
                "kode_rs": props.get("kode_rs", ""),
                "nama_rs": props.get("nama_rs", ""),
                "tipe_rs": props.get("tipe_rs", ""),
                "alamat": props.get("alamat", ""),
                "telepon": props.get("telepon", ""),
                "lat": coords[1] if len(coords) >= 2 else "",
                "lon": coords[0] if len(coords) >= 2 else "",
            }
        )
    return buf.getvalue()


def _build_dataset_geojson(layer: str) -> dict[str, Any] | None:
    if layer == "rumah_sakit":
        return get_rumah_sakit()
    if layer == "wilayah_kecamatan":
        return get_kecamatan()
    if layer == "jaringan_jalan":
        return get_jalan()
    if layer == "rel_ka":
        return get_rel_ka()
    if layer == "titik_bottleneck":
        return {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {
                        "kode_bottleneck": b["kode"],
                        "nama_lokasi": b["nama"],
                        "kecamatan": b["kecamatan"],
                        "delay_menit": b["delay_menit"],
                    },
                    "geometry": {"type": "Point", "coordinates": [b["lon"], b["lat"]]},
                }
                for b in get_bottlenecks()
            ],
        }
    return None


def app_ui(request: Request):
    initial_page = ui_mod.page_from_path(request.url.path)
    map_payload = {
        "center": [-7.2575, 112.7521],
        "zoom": 12,
        "basemaps": BASEMAPS,
        "kecamatan": get_kecamatan(),
        "rumah_sakit": get_rumah_sakit(),
        "jaringan_jalan": get_jalan(),
        "rel_ka": get_rel_ka(),
        "bottlenecks": get_bottlenecks(),
    }
    return ui_mod.build_app_ui(
        initial_page=initial_page,
        map_payload=map_payload,
        geoserver_url=_resolve_geoserver_url(request),
        dataset_metadata=_build_dataset_metadata(),
    )


def server(input: Inputs, output: Outputs, session: Session):
    route_state: reactive.Value[dict[str, Any] | None] = reactive.value(None)

    @reactive.effect
    @reactive.event(input.route_request)
    async def _handle_route_request():
        req = input.route_request()
        if not isinstance(req, dict):
            return
        lat = float(req.get("lat", -7.2575))
        lon = float(req.get("lon", 112.7521))
        detour = bool(req.get("detour", False))
        target_kode = req.get("target_kode") or None
        data = await asyncio.to_thread(
            evaluate_routing,
            lat,
            lon,
            detour_flyover=detour,
            target_kode=target_kode,
        )
        route_state.set(data)
        await session.send_custom_message("route_evaluated", data)

    @output(suspend_when_hidden=False)
    @render.ui
    def priority_table_ui():
        data = route_state()
        hospitals = data.get("hospitals") if data else None
        return ui_mod.render_priority_table_rows(hospitals)

    @output(suspend_when_hidden=False)
    @render.ui
    async def postgis_panel_ui():
        data = route_state()
        has_active_point = data is not None
        lat = float(data["incident"]["lat"]) if data else -7.2575
        lon = float(data["incident"]["lon"]) if data else 112.7521
        rs_rad = float(input.pg_rs_radius()) if "pg_rs_radius" in input and input.pg_rs_radius() else 5000.0
        bn_rad = float(input.pg_bn_radius()) if "pg_bn_radius" in input and input.pg_bn_radius() else 3000.0
        rs_rows, bn_rows, db_status = await asyncio.to_thread(
            lambda: (
                query_rs_dalam_radius(lat, lon, rs_rad),
                query_bottleneck_sekitar_titik(lat, lon, bn_rad),
                get_db_status_label(),
            )
        )
        return ui_mod.render_postgis_panel(
            lat=lat,
            lon=lon,
            rs_radius_m=rs_rad,
            bn_radius_m=bn_rad,
            rs_rows=rs_rows,
            bn_rows=bn_rows,
            db_status=db_status,
            has_active_point=has_active_point,
        )

    @output(suspend_when_hidden=False)
    @render.download_link(filename="Layout_Peta_GeoMedis_A3.pdf", media_type="application/pdf")
    def dl_peta_pdf():
        state = input.map_view_state() if "map_view_state" in input else {}
        if not isinstance(state, dict):
            state = {}
        lat_val = state.get("lat")
        lon_val = state.get("lon")
        yield export_formal_map_pdf(
            basemap=str(state.get("basemap") or "esri_street"),
            show_kec=bool(state.get("show_kec", True)),
            show_jalan=bool(state.get("show_jalan", True)),
            show_rel_ka=bool(state.get("show_rel_ka", True)),
            show_rs=bool(state.get("show_rs", True)),
            show_buffer=bool(state.get("show_buffer", True)),
            show_bn=bool(state.get("show_bn", True)),
            lat=float(lat_val) if lat_val is not None else None,
            lon=float(lon_val) if lon_val is not None else None,
            detour=bool(state.get("detour", False)),
            target_kode=state.get("target_kode") or None,
        )

    @reactive.calc
    def disparity_rows():
        return compute_spatial_disparity()

    @output(suspend_when_hidden=False)
    @render.ui
    def dashboard_badge_ui():
        rows = disparity_rows()
        total_rs = len(get_rumah_sakit().get("features", []))
        return shiny_ui.tags.span(
            shiny_ui.HTML(f"{len(rows)} Kecamatan &bull; {total_rs} Rumah Sakit Kemenkes"),
            class_="badge badge-safe",
        )

    @output(suspend_when_hidden=False)
    @render.ui
    def dashboard_content_ui():
        rows = disparity_rows()
        total_rs = len(get_rumah_sakit().get("features", []))
        return ui_mod.render_dashboard_body(rows, total_rs)

    @output(suspend_when_hidden=False)
    @render.ui
    def dashboard_sql_ui():
        rows = disparity_rows()
        return ui_mod.render_dashboard_sql_panel(get_db_status_label(), len(rows))

    @output(suspend_when_hidden=False)
    @render.download_link(filename="Layout_Peta_GeoMedis_A3.pdf", media_type="application/pdf")
    def dl_dashboard_pdf():
        yield export_formal_map_pdf()

    @output(suspend_when_hidden=False)
    @render.download_link(filename="spatial_disparity_surabaya.csv", media_type="text/csv")
    def dl_dashboard_csv():
        yield _build_disparity_csv()

    @output(suspend_when_hidden=False)
    @render.download_link(filename="rumah_sakit_surabaya.geojson", media_type="application/geo+json")
    def dl_dashboard_geojson():
        yield json.dumps(get_rumah_sakit(), ensure_ascii=False, indent=2)

    @reactive.calc
    def filtered_rs_features():
        features = get_rumah_sakit().get("features", [])
        val = input.kelas_filter() if "kelas_filter" in input else "ALL"
        if not val or val == "ALL":
            return features
        return [
            f
            for f in features
            if str(f.get("properties", {}).get("tipe_rs", "")).startswith(str(val))
        ]

    @output(suspend_when_hidden=False)
    @render.ui
    def katalog_badge_ui():
        feats = filtered_rs_features()
        return shiny_ui.tags.span(
            f"{len(feats)} Rumah Sakit (Data Kemenkes RI)",
            id="katalogCountBadge",
            class_="badge badge-safe",
        )

    @output(suspend_when_hidden=False)
    @render.ui
    def katalog_table_ui():
        return ui_mod.render_katalog_rows(filtered_rs_features())

    @output(suspend_when_hidden=False)
    @render.download_link(filename="katalog_rumah_sakit_surabaya.csv", media_type="text/csv")
    def dl_rs_csv():
        yield _build_rs_csv()

    @output(suspend_when_hidden=False)
    @render.text
    def wms_sample_geojson():
        sample = {"type": "FeatureCollection", "features": get_rumah_sakit().get("features", [])[:2]}
        return json.dumps(sample, indent=2, ensure_ascii=False)

    @output(suspend_when_hidden=False)
    @render.download_link(filename="rumah_sakit_surabaya.geojson", media_type="application/geo+json")
    def dl_dataset_rumah_sakit():
        yield json.dumps(_build_dataset_geojson("rumah_sakit"), ensure_ascii=False, indent=2)

    @output(suspend_when_hidden=False)
    @render.download_link(filename="titik_bottleneck_surabaya.geojson", media_type="application/geo+json")
    def dl_dataset_titik_bottleneck():
        yield json.dumps(_build_dataset_geojson("titik_bottleneck"), ensure_ascii=False, indent=2)

    @output(suspend_when_hidden=False)
    @render.download_link(filename="wilayah_kecamatan_surabaya.geojson", media_type="application/geo+json")
    def dl_dataset_wilayah_kecamatan():
        yield json.dumps(_build_dataset_geojson("wilayah_kecamatan"), ensure_ascii=False, indent=2)

    @output(suspend_when_hidden=False)
    @render.download_link(filename="jaringan_jalan_surabaya.geojson", media_type="application/geo+json")
    def dl_dataset_jaringan_jalan():
        yield json.dumps(_build_dataset_geojson("jaringan_jalan"), ensure_ascii=False, indent=2)


def _q_bool(request: Request, name: str, default: bool) -> bool:
    raw = request.query_params.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _q_float(request: Request, name: str, default: float | None = None) -> float | None:
    raw = request.query_params.get(name)
    if raw is None or raw == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


async def _ep_css(_request: Request) -> Response:
    return Response(content=ui_mod.STYLES_CSS, media_type="text/css")


async def _ep_logo(_request: Request) -> Response:
    return FileResponse(LOGO_PATH)


async def _ep_api_health(_request: Request) -> JSONResponse:
    return JSONResponse(
        {
            "status": "ok",
            "framework": "Shiny for Python",
            "db": get_db_status_label(),
            "rs_count": len(get_rumah_sakit().get("features", [])),
            "kecamatan_count": len(get_kecamatan().get("features", [])),
        }
    )


async def _ep_api_route(request: Request) -> JSONResponse:
    lat = _q_float(request, "lat", -7.2575)
    lon = _q_float(request, "lon", 112.7521)
    detour = _q_bool(request, "detour", False)
    target_kode = request.query_params.get("target_kode") or None
    assert lat is not None and lon is not None
    data = await asyncio.to_thread(evaluate_routing, lat, lon, detour_flyover=detour, target_kode=target_kode)
    return JSONResponse(data)


async def _ep_api_disparity(_request: Request) -> JSONResponse:
    return JSONResponse({"query": "fn_disparity_kecamatan", "rows": compute_spatial_disparity()})


async def _ep_api_radius_rs(request: Request) -> JSONResponse:
    lat = _q_float(request, "lat", -7.2575)
    lon = _q_float(request, "lon", 112.7521)
    radius_m = _q_float(request, "radius_m", 5000.0)
    assert lat is not None and lon is not None and radius_m is not None
    return JSONResponse({"query": "fn_rs_dalam_radius", "radius_m": radius_m, "rows": query_rs_dalam_radius(lat, lon, radius_m)})


async def _ep_api_bottleneck(request: Request) -> JSONResponse:
    lat = _q_float(request, "lat", -7.2575)
    lon = _q_float(request, "lon", 112.7521)
    radius_m = _q_float(request, "radius_m", 3000.0)
    assert lat is not None and lon is not None and radius_m is not None
    return JSONResponse({"query": "fn_bottleneck_sekitar_titik", "radius_m": radius_m, "rows": query_bottleneck_sekitar_titik(lat, lon, radius_m)})


async def _ep_api_export_csv(_request: Request) -> Response:
    return Response(
        content=_build_disparity_csv(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=spatial_disparity_surabaya.csv"},
    )


async def _ep_api_export_rs_csv(_request: Request) -> Response:
    return Response(
        content=_build_rs_csv(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=katalog_rumah_sakit_surabaya.csv"},
    )


async def _ep_api_export_dataset(request: Request) -> Response:
    layer = request.path_params.get("layer", "")
    payload = _build_dataset_geojson(layer)
    if payload is None:
        return JSONResponse({"error": "Dataset tidak ditemukan"}, status_code=404)
    return Response(
        content=json.dumps(payload, ensure_ascii=False, indent=2),
        media_type="application/geo+json",
        headers={"Content-Disposition": f"attachment; filename={layer}_surabaya.geojson"},
    )


async def _ep_api_export_geojson(_request: Request) -> Response:
    return Response(
        content=json.dumps(get_rumah_sakit(), ensure_ascii=False, indent=2),
        media_type="application/geo+json",
        headers={"Content-Disposition": "attachment; filename=rumah_sakit_surabaya.geojson"},
    )


async def _ep_api_export_pdf(request: Request) -> Response:
    pdf_bytes = await asyncio.to_thread(
        export_formal_map_pdf,
        basemap=request.query_params.get("basemap", "esri_street"),
        show_kec=_q_bool(request, "show_kec", True),
        show_jalan=_q_bool(request, "show_jalan", True),
        show_rel_ka=_q_bool(request, "show_rel_ka", True),
        show_rs=_q_bool(request, "show_rs", True),
        show_buffer=_q_bool(request, "show_buffer", True),
        show_bn=_q_bool(request, "show_bn", True),
        lat=_q_float(request, "lat", None),
        lon=_q_float(request, "lon", None),
        detour=_q_bool(request, "detour", False),
        target_kode=request.query_params.get("target_kode") or None,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=Layout_Peta_GeoMedis_A3.pdf"},
    )


_OGC_LAYERS: dict[str, tuple[str, str]] = {
    "rumah_sakit": ("Sebaran Rumah Sakit Surabaya", "PointPropertyType"),
    "titik_bottleneck": ("Titik Bottleneck Perlintasan Rel KA", "PointPropertyType"),
    "wilayah_kecamatan": ("Batas Administrasi Kecamatan Surabaya", "MultiPolygonPropertyType"),
    "jaringan_jalan": ("Jaringan Jalan Utama Surabaya", "MultiLineStringPropertyType"),
    "rel_ka": ("Jalur Rel Kereta Api Surabaya (RBI 25K)", "MultiLineStringPropertyType"),
}


def _ogc_param(request: Request, name: str, default: str = "") -> str:
    for k, v in request.query_params.items():
        if k.lower() == name.lower():
            return v
    return default


def _gml_geom(geom: dict[str, Any]) -> str:
    gtype = geom.get("type", "")
    coords = geom.get("coordinates", [])

    def _pts(seq) -> str:
        return " ".join(f"{pt[0]} {pt[1]}" for pt in seq)

    if gtype == "Point":
        return f'<gml:Point srsName="EPSG:4326"><gml:pos>{coords[0]} {coords[1]}</gml:pos></gml:Point>'
    if gtype == "LineString":
        return f'<gml:LineString srsName="EPSG:4326"><gml:posList>{_pts(coords)}</gml:posList></gml:LineString>'
    if gtype == "MultiLineString":
        members = "".join(f"<gml:lineStringMember><gml:LineString><gml:posList>{_pts(ln)}</gml:posList></gml:LineString></gml:lineStringMember>" for ln in coords)
        return f'<gml:MultiLineString srsName="EPSG:4326">{members}</gml:MultiLineString>'
    if gtype == "Polygon":
        ext = f"<gml:exterior><gml:LinearRing><gml:posList>{_pts(coords[0])}</gml:posList></gml:LinearRing></gml:exterior>"
        return f'<gml:Polygon srsName="EPSG:4326">{ext}</gml:Polygon>'
    if gtype == "MultiPolygon":
        members = "".join(
            f"<gml:polygonMember><gml:Polygon><gml:exterior><gml:LinearRing><gml:posList>{_pts(poly[0])}</gml:posList></gml:LinearRing></gml:exterior></gml:Polygon></gml:polygonMember>"
            for poly in coords if poly
        )
        return f'<gml:MultiPolygon srsName="EPSG:4326">{members}</gml:MultiPolygon>'
    return ""


async def _ep_ogc_wfs(request: Request) -> Response:
    if _ogc_param(request, "service").upper() == "WMS":
        return await _ep_ogc_wms(request)
    from xml.sax.saxutils import escape

    req = _ogc_param(request, "request", "GetCapabilities").lower()
    base = _resolve_geoserver_url(request)
    wfs_url = f"{base}/wfs"

    if req == "getcapabilities":
        ft_xml = "".join(
            f"""<FeatureType><Name>Geomedis:{name}</Name><Title>{escape(title)}</Title><DefaultSRS>EPSG:4326</DefaultSRS><OutputFormats><Format>application/json</Format><Format>text/xml; subtype=gml/3.1.1</Format></OutputFormats><ows:WGS84BoundingBox><ows:LowerCorner>112.50 -7.38</ows:LowerCorner><ows:UpperCorner>112.88 -7.12</ows:UpperCorner></ows:WGS84BoundingBox></FeatureType>"""
            for name, (title, _) in _OGC_LAYERS.items()
        )
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<wfs:WFS_Capabilities version="1.1.0" xmlns:wfs="http://www.opengis.net/wfs" xmlns:ows="http://www.opengis.net/ows" xmlns:gml="http://www.opengis.net/gml" xmlns:ogc="http://www.opengis.net/ogc" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:Geomedis="http://geomedis.surabaya">
  <ows:ServiceIdentification><ows:Title>GeoMedis Surabaya WFS</ows:Title><ows:ServiceType>WFS</ows:ServiceType><ows:ServiceTypeVersion>1.1.0</ows:ServiceTypeVersion></ows:ServiceIdentification>
  <ows:OperationsMetadata>
    <ows:Operation name="GetCapabilities"><ows:DCP><ows:HTTP><ows:Get xlink:href="{escape(wfs_url)}"/></ows:HTTP></ows:DCP></ows:Operation>
    <ows:Operation name="DescribeFeatureType"><ows:DCP><ows:HTTP><ows:Get xlink:href="{escape(wfs_url)}"/></ows:HTTP></ows:DCP></ows:Operation>
    <ows:Operation name="GetFeature"><ows:DCP><ows:HTTP><ows:Get xlink:href="{escape(wfs_url)}"/></ows:HTTP></ows:DCP><ows:Parameter name="outputFormat"><ows:Value>application/json</ows:Value><ows:Value>text/xml; subtype=gml/3.1.1</ows:Value></ows:Parameter></ows:Operation>
  </ows:OperationsMetadata>
  <FeatureTypeList>{ft_xml}</FeatureTypeList>
</wfs:WFS_Capabilities>"""
        return Response(content=xml, media_type="text/xml; charset=utf-8")

    raw_type = (_ogc_param(request, "typeName") or _ogc_param(request, "typeNames") or "rumah_sakit").split(",")[0]
    layer = raw_type.split(":")[-1]
    if layer not in _OGC_LAYERS:
        return Response(content=f"Unknown layer: {layer}", status_code=400)

    if req == "describefeaturetype":
        _, gml_prop = _OGC_LAYERS[layer]
        xsd = f"""<?xml version="1.0" encoding="UTF-8"?>
<xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:gml="http://www.opengis.net/gml" xmlns:Geomedis="http://geomedis.surabaya" targetNamespace="http://geomedis.surabaya" elementFormDefault="qualified">
  <xsd:import namespace="http://www.opengis.net/gml" schemaLocation="http://schemas.opengis.net/gml/3.1.1/base/gml.xsd"/>
  <xsd:element name="{layer}" type="Geomedis:{layer}Type" substitutionGroup="gml:_Feature"/>
  <xsd:complexType name="{layer}Type"><xsd:complexContent><xsd:extension base="gml:AbstractFeatureType"><xsd:sequence>
    <xsd:element name="geom" type="gml:{gml_prop}" minOccurs="0"/>
  </xsd:sequence></xsd:extension></xsd:complexContent></xsd:complexType>
</xsd:schema>"""
        return Response(content=xsd, media_type="text/xml; charset=utf-8")

    fc = _build_dataset_geojson(layer) or {"type": "FeatureCollection", "features": []}
    fmt = _ogc_param(request, "outputFormat", "").lower()
    if "json" in fmt:
        return JSONResponse(fc)

    max_f = int(_ogc_param(request, "maxFeatures") or _ogc_param(request, "count") or "0")
    feats = fc.get("features", [])[:max_f] if max_f > 0 else fc.get("features", [])
    members = []
    for idx, feat in enumerate(feats, start=1):
        props_xml = "".join(f"<Geomedis:{k}>{escape(str(v))}</Geomedis:{k}>" for k, v in (feat.get("properties") or {}).items() if v is not None)
        g_xml = _gml_geom(feat.get("geometry") or {})
        members.append(f'<gml:featureMember><Geomedis:{layer} gml:id="{layer}.{idx}">{props_xml}<Geomedis:geom>{g_xml}</Geomedis:geom></Geomedis:{layer}></gml:featureMember>')
    gml = f'<?xml version="1.0" encoding="UTF-8"?><wfs:FeatureCollection xmlns:wfs="http://www.opengis.net/wfs" xmlns:gml="http://www.opengis.net/gml" xmlns:Geomedis="http://geomedis.surabaya">{"".join(members)}</wfs:FeatureCollection>'
    return Response(content=gml, media_type="text/xml; charset=utf-8")


async def _ep_ogc_wms(request: Request) -> Response:
    if _ogc_param(request, "service").upper() == "WFS":
        return await _ep_ogc_wfs(request)
    from xml.sax.saxutils import escape

    req = _ogc_param(request, "request", "GetCapabilities").lower()
    base = _resolve_geoserver_url(request)
    wms_url = f"{base}/wms"

    if req == "getcapabilities":
        layers_xml = "".join(
            f"""<Layer queryable="1"><Name>Geomedis:{name}</Name><Title>{escape(title)}</Title><CRS>CRS:84</CRS><CRS>EPSG:4326</CRS><CRS>EPSG:3857</CRS><EX_GeographicBoundingBox><westBoundLongitude>112.50</westBoundLongitude><eastBoundLongitude>112.88</eastBoundLongitude><southBoundLatitude>-7.38</southBoundLatitude><northBoundLatitude>-7.12</northBoundLatitude></EX_GeographicBoundingBox></Layer>"""
            for name, (title, _) in _OGC_LAYERS.items()
        )
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<WMS_Capabilities version="1.3.0" xmlns="http://www.opengis.net/wms" xmlns:xlink="http://www.w3.org/1999/xlink">
  <Service><Name>WMS</Name><Title>GeoMedis Surabaya WMS</Title></Service>
  <Capability>
    <Request>
      <GetCapabilities><Format>text/xml</Format><DCPType><HTTP><Get><OnlineResource xlink:type="simple" xlink:href="{escape(wms_url)}"/></Get></HTTP></DCPType></GetCapabilities>
      <GetMap><Format>image/png</Format><DCPType><HTTP><Get><OnlineResource xlink:type="simple" xlink:href="{escape(wms_url)}"/></Get></HTTP></DCPType></GetMap>
    </Request>
    <Layer><Title>GeoMedis Surabaya</Title><CRS>CRS:84</CRS><CRS>EPSG:4326</CRS><CRS>EPSG:3857</CRS>{layers_xml}</Layer>
  </Capability>
</WMS_Capabilities>"""
        return Response(content=xml, media_type="text/xml; charset=utf-8")

    if req == "getmap":
        from PIL import Image, ImageDraw
        from pyproj import Transformer

        w = max(64, min(2048, int(_ogc_param(request, "width", "512"))))
        h = max(64, min(2048, int(_ogc_param(request, "height", "512"))))
        crs = (_ogc_param(request, "crs") or _ogc_param(request, "srs") or "EPSG:4326").upper()
        bbox = [float(x) for x in (_ogc_param(request, "bbox", "112.55,-7.36,112.85,-7.18")).split(",")]
        # WMS 1.3.0 EPSG:4326 uses lat,lon axis order (ymin,xmin,ymax,xmax)
        if crs == "EPSG:4326" and _ogc_param(request, "version", "1.3.0").startswith("1.3"):
            ymin, xmin, ymax, xmax = bbox
        else:
            xmin, ymin, xmax, ymax = bbox
        if crs == "EPSG:3857":
            tr = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)
            xmin, ymin = tr.transform(xmin, ymin)
            xmax, ymax = tr.transform(xmax, ymax)

        dx = (xmax - xmin) or 1e-6
        dy = (ymax - ymin) or 1e-6

        def _px(lon: float, lat: float) -> tuple[float, float]:
            return ((lon - xmin) / dx * w, (ymax - lat) / dy * h)

        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img, "RGBA")
        req_layers = [s.split(":")[-1] for s in _ogc_param(request, "layers", "rumah_sakit").split(",") if s.strip()]
        styles = {
            "wilayah_kecamatan": ((18, 184, 176, 45), (25, 90, 95, 210), 2),
            "jaringan_jalan": (None, (51, 65, 85, 190), 2),
            "rel_ka": (None, (120, 53, 15, 230), 2),
            "titik_bottleneck": ((186, 60, 40, 230), (255, 255, 255, 240), 4),
            "rumah_sakit": ((25, 90, 95, 240), (255, 255, 255, 255), 5),
        }
        for lyr in req_layers:
            if lyr not in styles:
                continue
            fill_c, stroke_c, sz = styles[lyr]
            for feat in (_build_dataset_geojson(lyr) or {}).get("features", []):
                g = feat.get("geometry") or {}
                gt, gc = g.get("type"), g.get("coordinates") or []
                if gt == "Point" and len(gc) >= 2:
                    x, y = _px(gc[0], gc[1])
                    draw.ellipse([x - sz, y - sz, x + sz, y + sz], fill=fill_c, outline=stroke_c, width=1)
                elif gt in ("LineString", "MultiLineString"):
                    for ln in ([gc] if gt == "LineString" else gc):
                        if len(ln) >= 2:
                            draw.line([_px(p[0], p[1]) for p in ln], fill=stroke_c, width=sz)
                elif gt in ("Polygon", "MultiPolygon"):
                    for poly in ([gc] if gt == "Polygon" else gc):
                        if poly and len(poly[0]) >= 3:
                            pts = [_px(p[0], p[1]) for p in poly[0]]
                            draw.polygon(pts, fill=fill_c, outline=stroke_c)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return Response(content=buf.getvalue(), media_type="image/png")

    return Response(content="Unsupported WMS request", status_code=400)


async def _ep_ogc_ows(request: Request) -> Response:
    svc = _ogc_param(request, "service", "WFS").upper()
    return await (_ep_ogc_wms(request) if svc == "WMS" else _ep_ogc_wfs(request))


async def _ep_strip_slash(request: Request) -> RedirectResponse:
    return RedirectResponse(url=request.url.path.rstrip("/"), status_code=302)


class GeoMedisShinyApp(App):
    """Subclass Shiny App yang menyertakan rute halaman multi-URL & endpoint API REST."""

    def init_starlette_app(self):
        starlette_app = super().init_starlette_app()
        page_paths = ("/peta", "/dashboard", "/katalog", "/wms-wfs", "/tentang")
        extra_routes: list[BaseRoute] = [
            Route("/static/styles.css", _ep_css, methods=["GET"]),
            Route("/static/Logo.png", _ep_logo, methods=["GET"]),
            Route("/api/health", _ep_api_health, methods=["GET"]),
            Route("/api/route", _ep_api_route, methods=["GET"]),
            Route("/api/analisis/disparity", _ep_api_disparity, methods=["GET"]),
            Route("/api/analisis/radius-rs", _ep_api_radius_rs, methods=["GET"]),
            Route("/api/analisis/bottleneck-sekitar", _ep_api_bottleneck, methods=["GET"]),
            Route("/api/export/csv", _ep_api_export_csv, methods=["GET"]),
            Route("/api/export/rs-csv", _ep_api_export_rs_csv, methods=["GET"]),
            Route("/api/export/dataset/{layer}", _ep_api_export_dataset, methods=["GET"]),
            Route("/api/export/geojson", _ep_api_export_geojson, methods=["GET"]),
            Route("/api/export/pdf", _ep_api_export_pdf, methods=["GET"]),
            Route("/geoserver/Geomedis/wfs", _ep_ogc_wfs, methods=["GET", "POST"]),
            Route("/geoserver/Geomedis/wms", _ep_ogc_wms, methods=["GET", "POST"]),
            Route("/geoserver/Geomedis/ows", _ep_ogc_ows, methods=["GET", "POST"]),
        ]
        for p in page_paths:
            extra_routes.append(WebSocketRoute(f"{p}/websocket/", self._on_connect_cb))
            extra_routes.append(Route(p, self._on_root_request_cb, methods=["GET"]))
            extra_routes.append(Route(f"{p}/", _ep_strip_slash, methods=["GET"]))

        starlette_app.router.routes[:0] = extra_routes
        return starlette_app


app = GeoMedisShinyApp(app_ui, server, static_assets={"/static": DATA_DIR})


if __name__ == "__main__":
    if "--import-postgis" in sys.argv:
        import_ke_postgis()
        raise SystemExit(0)

    port = 8000
    while port < 8020:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                break
        port += 1

    print(f"\n>>> GeoMedis Surabaya (Shiny for Python) berjalan di: http://127.0.0.1:{port} <<<\n")
    app.run(host="127.0.0.1", port=port)