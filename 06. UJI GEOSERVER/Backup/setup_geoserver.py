"""
setup_geoserver.py
Menyiapkan GeoServer lewat REST API: workspace Geomedis, store geomedis_postgis,
lima layer PostGIS, dan style SLD pada folder styles/.

Prasyarat:
  - GeoServer berjalan (bawaan: http://localhost:8080/geoserver)
  - basis data geomedis_surabaya sudah terisi

Contoh pemakaian:
  python setup_geoserver.py --admin-pass <kata sandi admin GeoServer> --db-pass <kata sandi PostgreSQL>

Kata sandi diberikan lewat argumen atau variabel lingkungan GEOSERVER_PASS dan PGPASSWORD,
tidak ditulis di dalam berkas ini.
"""
import argparse
import base64
import json
import os
import urllib.error
import urllib.request

LAYER = {
    "wilayah_kecamatan": "Batas Kecamatan Kota Surabaya",
    "rumah_sakit": "Sebaran Rumah Sakit Kota Surabaya",
    "titik_bottleneck": "Titik Bottleneck Perlintasan Rel KA",
    "jaringan_jalan": "Jaringan Jalan Utama Kota Surabaya",
    "rel_ka": "Jalur Rel Kereta Api Kota Surabaya",
}
WORKSPACE = "Geomedis"
STORE = "geomedis_postgis"
FOLDER = os.path.dirname(os.path.abspath(__file__))


def kirim(metode, url, auth, isi=None, tipe="application/json"):
    data = None
    if isi is not None:
        data = isi if isinstance(isi, bytes) else json.dumps(isi).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=metode)
    req.add_header("Authorization", "Basic " + auth)
    req.add_header("Content-Type", tipe)
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def cek(langkah, kode):
    # 200 dan 201 berhasil; 401 salah sandi; 409 atau 500 biasanya sudah ada
    ket = "OK" if kode in (200, 201) else f"kode {kode} (mungkin sudah ada atau gagal)"
    print(f"{langkah}: {ket}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8080/geoserver")
    p.add_argument("--admin-user", default="admin")
    p.add_argument("--admin-pass", default=os.getenv("GEOSERVER_PASS", ""))
    p.add_argument("--db-host", default=os.getenv("PGHOST", "localhost"))
    p.add_argument("--db-port", default=os.getenv("PGPORT", "5432"))
    p.add_argument("--db-user", default=os.getenv("PGUSER", "postgres"))
    p.add_argument("--db-pass", default=os.getenv("PGPASSWORD", ""))
    p.add_argument("--db-name", default=os.getenv("PGDATABASE", "geomedis_surabaya"))
    a = p.parse_args()
    if not a.admin_pass or not a.db_pass:
        raise SystemExit("Isi --admin-pass dan --db-pass (atau variabel GEOSERVER_PASS dan PGPASSWORD).")

    auth = base64.b64encode(f"{a.admin_user}:{a.admin_pass}".encode()).decode()
    rest = a.url.rstrip("/") + "/rest"

    cek("Workspace " + WORKSPACE, kirim("POST", rest + "/workspaces", auth, {"workspace": {"name": WORKSPACE}}))

    entri = [
        ("host", a.db_host), ("port", a.db_port), ("database", a.db_name),
        ("user", a.db_user), ("passwd", a.db_pass), ("dbtype", "postgis"),
        ("schema", "public"), ("Expose primary keys", "true"),
    ]
    toko = {"dataStore": {"name": STORE, "connectionParameters": {"entry": [{"@key": k, "$": v} for k, v in entri]}}}
    cek("Store " + STORE, kirim("POST", f"{rest}/workspaces/{WORKSPACE}/datastores", auth, toko))

    for nama, judul in LAYER.items():
        ft = {"featureType": {"name": nama, "nativeName": nama, "title": judul, "srs": "EPSG:32749", "enabled": True}}
        cek("Layer " + nama, kirim("POST", f"{rest}/workspaces/{WORKSPACE}/datastores/{STORE}/featuretypes", auth, ft))
        # hitung ulang kotak batas agar layer tampil benar
        kirim("PUT", f"{rest}/workspaces/{WORKSPACE}/datastores/{STORE}/featuretypes/{nama}?recalculate=nativebbox,latlonbbox",
              auth, {"featureType": {"name": nama}})

        berkas = os.path.join(FOLDER, "styles", nama + "_style.sld")
        with open(berkas, "rb") as f:
            sld = f.read()
        gaya = nama + "_style"
        cek("Style " + gaya, kirim("POST", f"{rest}/workspaces/{WORKSPACE}/styles?name={gaya}", auth, sld, "application/vnd.ogc.sld+xml"))
        kirim("PUT", f"{rest}/workspaces/{WORKSPACE}/styles/{gaya}", auth, sld, "application/vnd.ogc.sld+xml")
        cek("Style default " + nama, kirim("PUT", f"{rest}/layers/{WORKSPACE}:{nama}", auth,
                                           {"layer": {"defaultStyle": {"name": gaya, "workspace": WORKSPACE}}}))

    print("\nSelesai. Cek di:", a.url.rstrip("/") + f"/{WORKSPACE}/wms?service=WMS&request=GetCapabilities")


if __name__ == "__main__":
    main()
