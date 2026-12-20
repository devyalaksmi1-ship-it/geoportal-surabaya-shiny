# ==============================================================================
# GeoMedis Surabaya - Uji Kinerja Layanan OGC (kriteria INSPIRE: respons <= 5 detik)
# Default menguji endpoint WMS/WFS bawaan WebGIS; ganti --url untuk GeoServer 8080.
# ==============================================================================

import argparse
import csv
import math
import statistics
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_CSV = HERE / "hasil_kinerja.csv"
THRESHOLD_SEC = 5.0
BBOX = "112.5901,-7.3515,112.8468,-7.1904"
LAYERS = ["rumah_sakit", "wilayah_kecamatan", "jaringan_jalan", "titik_bottleneck", "rel_ka"]


def _pct(sorted_vals: list[float], p: float) -> float:
    idx = (len(sorted_vals) - 1) * p
    lo, hi = math.floor(idx), math.ceil(idx)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo)


def _time_get(url: str, n: int) -> tuple[list[float], int]:
    times, errors = [], 0
    for _ in range(n):
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                r.read()
                errors += r.status >= 400
        except Exception:
            errors += 1
        times.append(time.perf_counter() - t0)
    return times, errors


def _row(service: str, layer: str, times: list[float], errors: int, n: int) -> dict:
    s = sorted(times)
    p95 = _pct(s, 0.95)
    ok = errors == 0 and p95 <= THRESHOLD_SEC
    return {"layanan": service, "layer": layer, "n_uji": n, "error": errors,
            "median_detik": round(statistics.median(s), 3), "p95_detik": round(p95, 3),
            "maksimum_detik": round(max(s), 3), "status": "MEMENUHI" if ok else "PERLU PERBAIKAN"}


def main() -> None:
    ap = argparse.ArgumentParser(description="Uji kinerja WMS/WFS (INSPIRE <= 5 detik)")
    ap.add_argument("--url", default="http://127.0.0.1:8000/geoserver/Geomedis")
    ap.add_argument("--layers", nargs="*", default=LAYERS)
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    base = a.url.rstrip("/")

    rows = []
    for lyr in a.layers:
        q = urllib.parse.urlencode({"service": "WMS", "version": "1.1.1", "request": "GetMap", "layers": f"Geomedis:{lyr}",
                                    "styles": "", "bbox": BBOX, "width": 800, "height": 600,
                                    "srs": "EPSG:4326", "format": "image/png"})
        t, e = _time_get(f"{base}/wms?{q}", a.n)
        rows.append(_row("WMS 1.1.1 GetMap 800x600 PNG", lyr, t, e, a.n))
    for lyr in a.layers:
        q = urllib.parse.urlencode({"service": "WFS", "version": "2.0.0", "request": "GetFeature",
                                    "typeNames": f"Geomedis:{lyr}", "outputFormat": "application/json"})
        t, e = _time_get(f"{base}/wfs?{q}", a.n)
        rows.append(_row("WFS 2.0 GetFeature GeoJSON", lyr, t, e, a.n))

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"{'LAYANAN':<30}{'LAYER':<20}{'MEDIAN':>8}{'P95':>8}{'MAX':>8}{'ERR':>5}  STATUS")
    for r in rows:
        print(f"{r['layanan']:<30}{r['layer']:<20}{r['median_detik']:>8}{r['p95_detik']:>8}"
              f"{r['maksimum_detik']:>8}{r['error']:>5}  {r['status']}")
    print(f"\nDisimpan: {OUT_CSV}")


if __name__ == "__main__":
    main()
