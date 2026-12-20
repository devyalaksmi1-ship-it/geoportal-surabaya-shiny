# ==============================================================================
# GeoMedis Surabaya - Publikasi Otomatis Workspace, Store, Style & Layer GeoServer
# Memakai variabel .env proyek (PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE).
# ==============================================================================

import argparse
import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

# ==============================================================================
# 1. KONFIGURASI & PEMBACAAN .env
# ==============================================================================
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STYLES_DIR = HERE / "styles"
CONFIG_FILE = HERE / "geoserver_config.json"


def _load_env() -> None:
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


_load_env()


def _rest(base: str, path: str, auth: str, method: str = "GET", body: bytes | None = None,
          ctype: str = "application/json") -> tuple[int, str]:
    req = urllib.request.Request(f"{base.rstrip('/')}/rest{path}", data=body, method=method)
    req.add_header("Authorization", auth)
    if body is not None:
        req.add_header("Content-Type", ctype)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def _j(obj) -> bytes:
    return json.dumps(obj).encode("utf-8")


# ==============================================================================
# 2. PUBLIKASI WORKSPACE, STORE POSTGIS, STYLE SLD & LAYER
# ==============================================================================
def publish_all(base: str, user: str, password: str) -> None:
    cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    ws, ds = cfg["workspace"], cfg["datastore"]
    auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()

    code, _ = _rest(base, "/about/version.json", auth)
    if code != 200:
        raise SystemExit(f"GeoServer tidak merespons di {base} (HTTP {code}). Jalankan GeoServer dulu.")

    print("Workspace", ws, _rest(base, "/workspaces", auth, "POST", _j({"workspace": {"name": ws}}))[0])

    entries = [
        ("host", os.getenv("PGHOST", "localhost")), ("port", os.getenv("PGPORT", "5432")),
        ("database", os.getenv("PGDATABASE", "geomedis_surabaya")), ("schema", "public"),
        ("user", os.getenv("PGUSER", "postgres")), ("passwd", os.getenv("PGPASSWORD", "")),
        ("dbtype", "postgis"),
    ]
    store = {"dataStore": {"name": ds, "connectionParameters": {"entry": [{"@key": k, "$": v} for k, v in entries]}}}
    print("DataStore", ds, _rest(base, f"/workspaces/{ws}/datastores", auth, "POST", _j(store))[0])

    for lyr in cfg["layers"]:
        name, sname = lyr["name"], f"{ws}_{lyr['name']}"
        _rest(base, f"/workspaces/{ws}/styles", auth, "POST", _j({"style": {"name": sname, "filename": lyr["style"]}}))
        scode, _ = _rest(base, f"/workspaces/{ws}/styles/{sname}?raw=true", auth, "PUT",
                         (STYLES_DIR / lyr["style"]).read_bytes(), "application/vnd.ogc.sld+xml")
        ft = {"featureType": {
            "name": name, "nativeName": name, "title": lyr["title"], "srs": cfg["declared_srs"],
            "nativeBoundingBox": cfg["native_bbox"], "latLonBoundingBox": cfg["latlon_bbox"], "enabled": True}}
        fcode, fmsg = _rest(base, f"/workspaces/{ws}/datastores/{ds}/featuretypes", auth, "POST", _j(ft))
        _rest(base, f"/layers/{ws}:{name}", auth, "PUT", _j({"layer": {"defaultStyle": {"name": f"{ws}:{sname}"}}}))
        print(f"  Layer {ws}:{name}  style={scode}  layer={fcode}")
        if fcode >= 400 and "already exists" in fmsg.lower():
            print("    -> Layer sudah ada. Hapus store lama yang memakai nama sama (lihat panduan Minggu 14-15).")


def main() -> None:
    p = argparse.ArgumentParser(description="Publikasi layer GeoMedis ke GeoServer via REST API")
    p.add_argument("--url", default=os.getenv("GEOSERVER_ADMIN_URL", "http://localhost:8080/geoserver"))
    p.add_argument("--user", default="admin")
    p.add_argument("--password", default="geoserver")
    a = p.parse_args()
    publish_all(a.url, a.user, a.password)


if __name__ == "__main__":
    main()
