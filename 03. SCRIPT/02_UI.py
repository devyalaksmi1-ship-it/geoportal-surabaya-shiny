# ==============================================================================
# GeoMedis Surabaya (Shiny for Python + Leaflet.js) - 02_UI.py
# Berisi seluruh antarmuka UI/UX (CSS Medical Warmth Palette & 5 Halaman Shiny UI)
# ==============================================================================

import json
from typing import Any

from shiny import ui

STYLES_CSS = """
:root {
  --color-deep-teal: #195A5F;
  --color-care-teal: #12B8B0;
  --color-alert-coral: #D97F6C;
  --color-amber-buffer: #D99B26;
  --color-warm-white: #F3EDE6;
  --color-surface-white: #FFFFFF;
  --color-surface-low: #F9F3EC;
  --color-sos-crimson: #BA3C28;
  --color-text-dark: #1D1B17;
  --color-text-muted: #5C7678;
  --color-border-subtle: #E2DACF;
  --color-border-strong: #C5BCB0;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  background-color: var(--color-warm-white);
  color: var(--color-text-dark);
  line-height: 1.5;
}

.mono { font-family: 'JetBrains Mono', monospace; }
.app-shell { display: flex; min-height: 100vh; }

.sidebar {
  width: 260px;
  background: var(--color-deep-teal);
  color: #FFFFFF;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 20px 16px;
  position: fixed;
  top: 0; bottom: 0; left: 0;
  z-index: 1000;
  transition: transform 0.25s ease;
}

.brand { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 28px; padding: 0 4px; }
.brand-left { display: flex; align-items: center; gap: 12px; }
.brand img { width: 40px; height: 40px; border-radius: 8px; object-fit: contain; background: #FFFFFF; padding: 2px; }
.brand-title { font-size: 18px; font-weight: 700; line-height: 1.15; }
.brand-sub { font-size: 11px; color: #94CFD5; font-weight: 500; }
.sidebar-close {
  display: none; background: rgba(255,255,255,0.16); color: #FFFFFF; border: none;
  border-radius: 8px; width: 32px; height: 32px; font-size: 16px; font-weight: 700; cursor: pointer;
}
.sidebar-backdrop { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.38); z-index: 950; }
.sidebar-backdrop.open { display: block; }
body.mobile-mode .sidebar-backdrop { position: absolute; }
body.mobile-mode .sidebar-close { display: inline-flex; align-items: center; justify-content: center; }

.nav-list { display: flex; flex-direction: column; gap: 6px; }
.nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 11px 12px; border-radius: 8px;
  color: #D7ECEE; text-decoration: none;
  font-size: 13px; font-weight: 500;
  background: rgba(255,255,255,0.06);
  transition: background 0.15s ease;
  cursor: pointer;
}
.nav-item:hover { background: rgba(255,255,255,0.14); color: #FFFFFF; }
.nav-item.active { background: var(--color-care-teal); color: #FFFFFF; font-weight: 700; }
.nav-code { font-family: 'JetBrains Mono', monospace; font-size: 11px; opacity: 0.85; }

.sidebar-footer {
  background: #124246;
  border: 1px solid #29676C;
  border-radius: 10px;
  padding: 12px;
  font-size: 11px;
  color: #D7ECEE;
}

.main-area { margin-left: 260px; flex: 1; display: flex; flex-direction: column; min-width: 0; }

.topbar {
  min-height: 64px;
  background: var(--color-surface-white);
  border-bottom: 1px solid var(--color-border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 20px;
  gap: 12px;
  flex-wrap: wrap;
  position: sticky; top: 0; z-index: 900;
}

.topbar-left { display: flex; align-items: center; gap: 12px; }
.menu-toggle { display: none; background: var(--color-deep-teal); color: #fff; border: none; border-radius: 8px; padding: 8px 10px; cursor: pointer; }
.page-title { font-size: 17px; font-weight: 700; color: var(--color-deep-teal); }
.topbar-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

.view-switch {
  display: inline-flex; align-items: center; gap: 4px;
  background: var(--color-surface-low); border: 1px solid var(--color-border-strong);
  border-radius: 9999px; padding: 3px;
}
.view-btn {
  border: none; border-radius: 9999px; padding: 5px 12px; font-size: 11px;
  font-weight: 700; cursor: pointer; background: transparent; color: var(--color-deep-teal);
}
.view-btn.active { background: var(--color-care-teal); color: #FFFFFF; }

body.mobile-mode { background: #DCD6CE; padding: 14px 0; }
body.mobile-mode .app-shell {
  max-width: 410px; min-height: calc(100vh - 28px); margin: 0 auto;
  border: 6px solid var(--color-deep-teal); border-radius: 26px;
  overflow: hidden; position: relative; background: var(--color-warm-white);
  box-shadow: 0 20px 44px rgba(25, 90, 95, 0.25);
}
body.mobile-mode .sidebar { position: absolute; transform: translateX(-100%); }
body.mobile-mode .sidebar.open { transform: translateX(0); }
body.mobile-mode .main-area { margin-left: 0; }
body.mobile-mode .menu-toggle { display: inline-block; }
body.mobile-mode .topbar { padding: 8px 12px; }
body.mobile-mode .page-title { font-size: 14px; }
body.mobile-mode .grid-4, body.mobile-mode .grid-3, body.mobile-mode .grid-2 { grid-template-columns: minmax(0, 1fr); }
body.mobile-mode .content { padding: 14px; gap: 14px; }
body.mobile-mode .map-wrapper { height: 520px; min-height: 460px; }
body.mobile-mode .basemap-bar { top: 10px; bottom: auto; right: 10px; left: 52px; height: auto; align-items: center; overflow-x: auto; flex-wrap: nowrap; padding: 4px; scrollbar-width: none; }
body.mobile-mode .bm-btn { padding: 5px 10px; font-size: 11px; white-space: nowrap; flex-shrink: 0; }
body.mobile-mode .map-overlay-left { top: 58px; left: 10px; width: 205px; padding: 10px; font-size: 11px; }
body.mobile-mode .route-banner { bottom: 10px; left: 10px; right: 10px; padding: 10px 12px; flex-direction: column; align-items: flex-start; gap: 6px; }
body.mobile-mode #routeHeadline { font-size: 13px !important; line-height: 1.3; }
body.mobile-mode #routeMeta { font-size: 10.5px !important; }
body.mobile-mode .badge { font-size: 10px; padding: 3px 8px; white-space: nowrap; }
body.mobile-mode table { font-size: 11px; }
body.mobile-mode thead th { font-size: 10px; padding: 8px; white-space: nowrap; }
body.mobile-mode tbody td { padding: 8px; }
body.mobile-mode .btn { font-size: 11px; padding: 6px 10px; white-space: nowrap; }
body.mobile-mode .kpi-value { font-size: 20px; }

.content { padding: 24px; display: flex; flex-direction: column; gap: 20px; }
.card {
  background: var(--color-surface-white);
  border: 1px solid var(--color-border-subtle);
  border-radius: 12px;
  padding: 20px;
  min-width: 0; max-width: 100%;
  box-shadow: 0 2px 6px -1px rgba(25, 90, 95, 0.06);
}

.grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }
.grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
.grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }

.kpi-card { border-top: 4px solid var(--color-deep-teal); }
.kpi-label { font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--color-text-muted); font-weight: 600; }
.kpi-value { font-size: 26px; font-weight: 700; color: var(--color-deep-teal); margin: 6px 0 4px; }

.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 9px 16px; border-radius: 8px; font-size: 13px; font-weight: 600;
  cursor: pointer; text-decoration: none; border: 1px solid transparent;
}
.btn-primary { background: var(--color-care-teal); color: #FFFFFF; }
.btn-primary:hover { background: #0EA39C; color: #FFFFFF; }
.btn-inst { background: var(--color-deep-teal); color: #FFFFFF; }
.btn-inst:hover { background: #14494D; color: #FFFFFF; }
.btn-outline { background: #FFFFFF; border-color: var(--color-deep-teal); color: var(--color-deep-teal); }
.btn-outline:hover { background: rgba(25, 90, 95, 0.06); color: var(--color-deep-teal); }

.badge {
  display: inline-block; padding: 4px 10px; border-radius: 9999px;
  font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700;
  white-space: nowrap;
}
.badge-safe { background: #E3F6F5; color: #006A65; }
.badge-warn { background: #FBF2DF; color: #9E6D14; }
.badge-fatal { background: #FAE8E4; color: #BA3C28; }

.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
thead th {
  background: var(--color-deep-teal); color: #FFFFFF; text-align: left;
  padding: 10px 12px; font-family: 'JetBrains Mono', monospace; font-size: 11px;
}
tbody td { padding: 11px 12px; border-bottom: 1px solid var(--color-border-subtle); }
tbody tr:nth-child(even) { background: var(--color-surface-low); }

.map-wrapper { position: relative; height: 68vh; min-height: 520px; width: 100%; }
#map { width: 100%; height: 100%; z-index: 1; }
.leaflet-interactive:focus, .leaflet-container path:focus, .leaflet-container svg:focus { outline: none !important; }

.leaflet-tooltip.rs-tooltip {
  padding: 0 !important;
  border: 1px solid var(--color-border-subtle) !important;
  border-radius: 18px !important;
  box-shadow: 0 14px 30px -6px rgba(25, 90, 95, 0.24) !important;
  background: #FFFFFF !important;
  color: var(--color-text-dark);
  white-space: normal;
  width: 260px;
  overflow: hidden !important;
}

.basemap-bar {
  position: absolute; top: 16px; right: 16px; z-index: 500;
  background: #FFFFFF; border: 1px solid var(--color-border-strong);
  border-radius: 9999px; padding: 6px; display: flex; gap: 6px;
  box-shadow: 0 10px 24px -4px rgba(25,90,95,0.14);
}
.bm-btn {
  border: none; border-radius: 9999px; padding: 7px 14px; font-size: 12px;
  font-weight: 600; cursor: pointer; background: var(--color-surface-low); color: var(--color-deep-teal);
}
.bm-btn.active { background: var(--color-deep-teal); color: #FFFFFF; }

.map-overlay-left {
  position: absolute; top: 86px; left: 16px; z-index: 500; width: 248px;
  background: #FFFFFF; border: 1px solid var(--color-border-strong);
  border-radius: 12px; padding: 14px;
  box-shadow: 0 10px 24px -4px rgba(25,90,95,0.14);
}

.route-banner {
  position: absolute; bottom: 16px; left: 16px; right: 16px; z-index: 500;
  background: #FFFFFF; border: 1px solid var(--color-border-strong);
  border-radius: 12px; padding: 14px 18px;
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  box-shadow: 0 10px 24px -4px rgba(25,90,95,0.16);
}

@media (max-width: 1023px) {
  .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .grid-3, .grid-2 { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 767px) {
  .sidebar { transform: translateX(-100%); }
  .sidebar.open { transform: translateX(0); }
  .sidebar-close { display: inline-flex; align-items: center; justify-content: center; }
  .main-area { margin-left: 0; }
  .menu-toggle { display: inline-block; }
  .grid-4 { grid-template-columns: minmax(0, 1fr); }
  .badge { font-size: 10px; padding: 3px 8px; white-space: nowrap; }
  table { font-size: 11px; }
  thead th { font-size: 10px; padding: 8px; white-space: nowrap; }
  tbody td { padding: 8px; }
  .btn { font-size: 11px; padding: 6px 10px; white-space: nowrap; }
  .basemap-bar { top: 10px; bottom: auto; right: 10px; left: 52px; height: auto; align-items: center; overflow-x: auto; flex-wrap: nowrap; padding: 4px; scrollbar-width: none; }
  .bm-btn { padding: 5px 10px; font-size: 11px; white-space: nowrap; flex-shrink: 0; }
  .map-overlay-left { top: 58px; left: 10px; width: 205px; padding: 10px; font-size: 11px; }
}

#splashLoader {
  position: fixed; inset: 0; z-index: 9999;
  background: radial-gradient(circle at center, #1E6D73 0%, #14363A 100%);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 16px; color: #FFFFFF; transition: opacity 0.45s ease, visibility 0.45s ease;
}
#splashLoader.hide { opacity: 0; visibility: hidden; pointer-events: none; }
.splash-ring-wrap {
  position: relative; width: 116px; height: 116px;
  display: flex; align-items: center; justify-content: center;
}
.splash-ring {
  position: absolute; inset: 0; border-radius: 50%;
  border: 3px solid rgba(148, 207, 213, 0.22);
  border-top-color: #94CFD5; border-right-color: #FFFFFF;
  animation: splashSpin 1.15s linear infinite;
}
.splash-logo {
  width: 72px; height: 72px; object-fit: contain; border-radius: 14px;
  animation: splashPulse 1.8s ease-in-out infinite;
}
.splash-bar-track {
  width: 220px; height: 6px; border-radius: 999px;
  background: rgba(255,255,255,0.16); overflow: hidden;
}
.splash-bar-fill {
  height: 100%; width: 0%; border-radius: 999px;
  background: linear-gradient(90deg, #94CFD5, #FFFFFF);
  transition: width 0.25s ease;
}
@keyframes splashSpin { to { transform: rotate(360deg); } }
@keyframes splashPulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.06); } }
"""

PAGE_META: dict[str, tuple[str, str]] = {
    "peta": ("/peta", "Rute Layanan Kesehatan"),
    "dashboard": ("/dashboard", "Persebaran Layanan"),
    "katalog": ("/katalog", "Katalog RS Kemenkes"),
    "wms": ("/wms-wfs", "Layanan WMS / WFS"),
    "tentang": ("/tentang", "Tentang"),
}


def page_from_path(path: str) -> str:
    clean = path.rstrip("/") or "/"
    mapping = {
        "/": "peta",
        "/peta": "peta",
        "/dashboard": "dashboard",
        "/katalog": "katalog",
        "/wms-wfs": "wms",
        "/tentang": "tentang",
    }
    return mapping.get(clean, "peta")


def render_priority_table_rows(hospitals: list[dict[str, Any]] | None) -> ui.TagList:
    if not hospitals:
        return ui.TagList(
            ui.tags.tr(
                ui.tags.td(
                    "Klik peta atau aktifkan lokasi untuk melihat peringkat prioritas RS.",
                    colspan="8",
                    style="color:var(--color-text-muted);",
                )
            )
        )
    rows = []
    for idx, h in enumerate(hospitals[:15], start=1):
        kode = str(h.get("kode_rs", "")).replace("'", "\\'")
        rows.append(
            ui.tags.tr(
                ui.tags.td(str(idx), class_="mono"),
                ui.tags.td(ui.tags.strong(h.get("nama_rs", ""))),
                ui.tags.td(h.get("tipe_rs", "")),
                ui.tags.td(f"{h.get('network_km', '')} km", class_="mono"),
                ui.tags.td(ui.tags.b(f"{h.get('network_min', '')} mnt"), class_="mono"),
                ui.tags.td(h.get("bottleneck_terdekat", "")),
                ui.tags.td(
                    ui.tags.span(
                        h.get("zona", ""),
                        class_="badge",
                        style=f"background:{h.get('zone_color', '#16A34A')};color:#fff;",
                    )
                ),
                ui.tags.td(
                    ui.tags.button(
                        "Rute ke RS",
                        type="button",
                        class_="btn btn-primary",
                        style="padding:5px 10px;font-size:11px;",
                        onclick=f"routeToHospital('{kode}')",
                    )
                ),
            )
        )
    return ui.TagList(*rows)


def render_dashboard_body(rows: list[dict[str, Any]], total_rs: int) -> ui.TagList:
    total_kec = len(rows)
    safe_count = sum(1 for r in rows if r["status_zona"] == "Aman")
    warn_count = sum(1 for r in rows if r["status_zona"] == "Risiko Sedang")
    fatal_count = sum(1 for r in rows if r["status_zona"] == "Risiko Tinggi")

    tot_k = total_kec if total_kec > 0 else 1
    p_safe = safe_count * 100.0 / tot_k
    p_warn = warn_count * 100.0 / tot_k
    p_fatal = fatal_count * 100.0 / tot_k

    table_rows = [
        ui.tags.tr(
            ui.tags.td(str(r["kode_kecamatan"]), class_="mono"),
            ui.tags.td(ui.tags.strong(r["nama_kecamatan"])),
            ui.tags.td(str(r["luas_ha"]), class_="mono"),
            ui.tags.td(str(r["jumlah_faskes"]), class_="mono"),
            ui.tags.td(
                ui.tags.span(
                    r["status_zona"],
                    class_="badge",
                    style=f"background:{r['zone_color']};color:#fff;min-width:112px;text-align:center;display:inline-block;",
                )
            ),
        )
        for r in rows
    ]

    return ui.TagList(
        ui.div(
            ui.div(
                ui.div("TOTAL RS KEMENKES", class_="kpi-label"),
                ui.div(str(total_rs), class_="kpi-value mono"),
                class_="card kpi-card",
            ),
            ui.div(
                ui.div(ui.HTML("KECAMATAN AMAN (&ge;2 RS)"), class_="kpi-label"),
                ui.div(str(safe_count), class_="kpi-value mono", style="color:#16A34A;"),
                class_="card kpi-card",
                style="border-top-color:#16A34A;",
            ),
            ui.div(
                ui.div("RISIKO SEDANG (1 RS)", class_="kpi-label"),
                ui.div(str(warn_count), class_="kpi-value mono", style="color:#EAB308;"),
                class_="card kpi-card",
                style="border-top-color:#EAB308;",
            ),
            ui.div(
                ui.div("RISIKO TINGGI (0 RS)", class_="kpi-label"),
                ui.div(str(fatal_count), class_="kpi-value mono", style="color:#DC2626;"),
                class_="card kpi-card",
                style="border-top-color:#DC2626;",
            ),
            class_="grid-4",
        ),
        ui.div(
            ui.tags.h3("Statistik Persentase Zonasi Kecamatan", style="color:var(--color-deep-teal);margin-bottom:14px;"),
            ui.div(
                ui.div(
                    ui.div(
                        ui.div(
                            str(total_kec),
                            class_="mono",
                            style="font-size:22px;font-weight:700;color:var(--color-deep-teal);line-height:1;",
                        ),
                        ui.div("Kecamatan", style="font-size:11px;color:var(--color-text-muted);margin-top:2px;"),
                        style="width:104px;height:104px;border-radius:50%;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;",
                    ),
                    style=(
                        "position:relative;width:168px;height:168px;border-radius:50%;flex-shrink:0;"
                        f"background:conic-gradient(#16A34A 0% {p_safe:.2f}%, #EAB308 {p_safe:.2f}% {p_safe + p_warn:.2f}%, #DC2626 {p_safe + p_warn:.2f}% 100%);"
                        "display:flex;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(25,90,95,0.12);"
                    ),
                ),
                ui.div(
                    ui.div(
                        ui.div(
                            ui.tags.span(
                                ui.tags.span(style="width:10px;height:10px;border-radius:50%;background:#16A34A;display:inline-block;"),
                                ui.HTML(" Aman (&ge;2 RS)"),
                                style="display:inline-flex;align-items:center;gap:7px;font-weight:600;",
                            ),
                            ui.tags.span(f"{safe_count} kec ({p_safe:.1f}%)", class_="mono", style="font-weight:700;color:#16A34A;"),
                            style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;",
                        ),
                        ui.div(
                            ui.div(style=f"height:100%;width:{p_safe:.2f}%;background:#16A34A;border-radius:999px;"),
                            style="height:8px;background:var(--color-surface-low);border-radius:999px;overflow:hidden;",
                        ),
                    ),
                    ui.div(
                        ui.div(
                            ui.tags.span(
                                ui.tags.span(style="width:10px;height:10px;border-radius:50%;background:#EAB308;display:inline-block;"),
                                " Risiko Sedang (1 RS)",
                                style="display:inline-flex;align-items:center;gap:7px;font-weight:600;",
                            ),
                            ui.tags.span(f"{warn_count} kec ({p_warn:.1f}%)", class_="mono", style="font-weight:700;color:#CA8A04;"),
                            style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;",
                        ),
                        ui.div(
                            ui.div(style=f"height:100%;width:{p_warn:.2f}%;background:#EAB308;border-radius:999px;"),
                            style="height:8px;background:var(--color-surface-low);border-radius:999px;overflow:hidden;",
                        ),
                    ),
                    ui.div(
                        ui.div(
                            ui.tags.span(
                                ui.tags.span(style="width:10px;height:10px;border-radius:50%;background:#DC2626;display:inline-block;"),
                                " Risiko Tinggi (0 RS)",
                                style="display:inline-flex;align-items:center;gap:7px;font-weight:600;",
                            ),
                            ui.tags.span(f"{fatal_count} kec ({p_fatal:.1f}%)", class_="mono", style="font-weight:700;color:#DC2626;"),
                            style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;",
                        ),
                        ui.div(
                            ui.div(style=f"height:100%;width:{p_fatal:.2f}%;background:#DC2626;border-radius:999px;"),
                            style="height:8px;background:var(--color-surface-low);border-radius:999px;overflow:hidden;",
                        ),
                    ),
                    style="flex:1;min-width:230px;display:flex;flex-direction:column;gap:12px;",
                ),
                style="display:flex;align-items:center;gap:28px;flex-wrap:wrap;",
            ),
            class_="card",
        ),
        ui.div(
            ui.tags.h3("Sebaran Rumah Sakit per Kecamatan", style="color:var(--color-deep-teal);margin-bottom:12px;"),
            ui.div(
                ui.tags.table(
                    ui.tags.thead(
                        ui.tags.tr(
                            ui.tags.th("KODE KECAMATAN"),
                            ui.tags.th("KECAMATAN"),
                            ui.tags.th("LUAS (HA)"),
                            ui.tags.th("JUMLAH RS"),
                            ui.tags.th("STATUS"),
                        )
                    ),
                    ui.tags.tbody(*table_rows),
                ),
                class_="table-wrap",
            ),
            class_="card",
        ),
    )


def render_katalog_rows(rs_features: list[dict[str, Any]]) -> ui.TagList:
    rows = []
    for f in rs_features:
        props = f.get("properties", {})
        coords = f.get("geometry", {}).get("coordinates", [None, None])
        lat = coords[1] if len(coords) >= 2 else ""
        lon = coords[0] if len(coords) >= 2 else ""
        rows.append(
            ui.tags.tr(
                ui.tags.td(props.get("kode_rs", ""), class_="mono", style="white-space:nowrap;"),
                ui.tags.td(ui.tags.strong(props.get("nama_rs", ""))),
                ui.tags.td(props.get("tipe_rs", "")),
                ui.tags.td(props.get("alamat", "")),
                ui.tags.td(props.get("telepon", ""), class_="mono"),
                ui.tags.td(f"{lat}, {lon}", class_="mono"),
                **{"data-kelas": props.get("tipe_rs", "")},
            )
        )
    return ui.TagList(*rows)


def _sql_code_box(sql_text: str) -> ui.Tag:
    return ui.tags.pre(
        sql_text,
        class_="mono",
        style=(
            "background:#163336;color:#E3F6F5;padding:12px;border-radius:8px;"
            "font-size:11.5px;overflow-x:auto;margin:8px 0 12px;line-height:1.45;"
        ),
    )


def render_postgis_panel(
    *,
    lat: float,
    lon: float,
    rs_radius_m: float,
    bn_radius_m: float,
    rs_rows: list[dict[str, Any]],
    bn_rows: list[dict[str, Any]],
    db_status: str,
    has_active_point: bool,
) -> ui.TagList:
    rs_sql = (
        "SELECT kode_rs, nama_rs, tipe_rs, alamat, telepon, jarak_m\n"
        f"FROM fn_rs_dalam_radius({lon:.6f}, {lat:.6f}, {rs_radius_m:.0f});"
    )
    bn_sql = (
        "SELECT kode_bottleneck, nama_lokasi, kecamatan, delay_menit, jarak_m\n"
        f"FROM fn_bottleneck_sekitar_titik({lon:.6f}, {lat:.6f}, {bn_radius_m:.0f});"
    )

    def _radius_btn(kind: str, meters: int, active_m: float) -> ui.Tag:
        is_act = abs(active_m - meters) < 1.0
        cls = "btn btn-primary" if is_act else "btn btn-outline"
        return ui.tags.button(
            f"{meters // 1000} km",
            type="button",
            class_=cls,
            style="padding:4px 10px;font-size:11px;",
            onclick=f"setPgRadius('{kind}', {meters})",
        )

    rs_table_rows = (
        [
            ui.tags.tr(
                ui.tags.td(str(idx), class_="mono"),
                ui.tags.td(r.get("kode_rs", ""), class_="mono"),
                ui.tags.td(ui.tags.strong(r.get("nama_rs", ""))),
                ui.tags.td(r.get("tipe_rs", "")),
                ui.tags.td(f"{r.get('jarak_m', 0):,.1f} m", class_="mono"),
                ui.tags.td(
                    ui.tags.button(
                        "Rute",
                        type="button",
                        class_="btn btn-primary",
                        style="padding:4px 9px;font-size:11px;",
                        onclick=f"routeToHospital('{str(r.get('kode_rs', '')).replace(chr(39), '')}')",
                    )
                ),
            )
            for idx, r in enumerate(rs_rows, start=1)
        ]
        if rs_rows
        else [
            ui.tags.tr(
                ui.tags.td(
                    "Tidak ada RS dalam radius ini.",
                    colspan="6",
                    style="color:var(--color-text-muted);",
                )
            )
        ]
    )

    bn_table_rows = (
        [
            ui.tags.tr(
                ui.tags.td(str(idx), class_="mono"),
                ui.tags.td(r.get("kode_bottleneck", ""), class_="mono"),
                ui.tags.td(ui.tags.strong(r.get("nama_lokasi", ""))),
                ui.tags.td(r.get("kecamatan", "")),
                ui.tags.td(f"+{r.get('delay_menit', 0)} mnt", class_="mono"),
                ui.tags.td(f"{r.get('jarak_m', 0):,.1f} m", class_="mono"),
            )
            for idx, r in enumerate(bn_rows, start=1)
        ]
        if bn_rows
        else [
            ui.tags.tr(
                ui.tags.td(
                    "Tidak ada titik bottleneck rel KA dalam radius ini.",
                    colspan="6",
                    style="color:var(--color-text-muted);",
                )
            )
        ]
    )

    source_badge_cls = "badge badge-safe" if "PostGIS" in db_status else "badge badge-warn"
    point_note = (
        f"Titik Aktif: {lat:.5f}, {lon:.5f}"
        if has_active_point
        else f"Titik Default Surabaya: {lat:.5f}, {lon:.5f} (klik peta untuk ubah titik)"
    )

    return ui.TagList(
        ui.div(
            ui.div(
                ui.tags.h3("Panel Query & Hasil Analisis Spasial PostGIS", style="color:var(--color-deep-teal);margin:0;"),
                ui.div(point_note, class_="mono", style="font-size:11.5px;color:var(--color-text-muted);margin-top:3px;"),
            ),
            ui.div(
                ui.tags.span(db_status, class_=source_badge_cls),
                ui.tags.button(
                    "Tutup",
                    type="button",
                    class_="btn btn-outline",
                    style="padding:5px 10px;font-size:11px;",
                    onclick="togglePostgisPanel(false)",
                ),
                style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;",
            ),
            style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;margin-bottom:14px;",
        ),
        ui.div(
            ui.div(
                ui.div(
                    ui.div(
                        ui.tags.span("1. RS dalam Radius", style="font-weight:700;color:var(--color-deep-teal);font-size:13px;"),
                        ui.tags.span(f" ({len(rs_rows)} RS)", class_="mono", style="font-size:12px;color:var(--color-text-muted);"),
                    ),
                    ui.div(
                        _radius_btn("rs", 2000, rs_radius_m),
                        _radius_btn("rs", 5000, rs_radius_m),
                        _radius_btn("rs", 10000, rs_radius_m),
                        style="display:flex;gap:5px;flex-wrap:wrap;",
                    ),
                    style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;",
                ),
                _sql_code_box(rs_sql),
                ui.div(
                    ui.tags.table(
                        ui.tags.thead(
                            ui.tags.tr(
                                ui.tags.th("#"),
                                ui.tags.th("KODE"),
                                ui.tags.th("NAMA RS"),
                                ui.tags.th("TIPE"),
                                ui.tags.th("JARAK"),
                                ui.tags.th("AKSI"),
                            )
                        ),
                        ui.tags.tbody(*rs_table_rows),
                    ),
                    class_="table-wrap",
                    style="max-height:280px;overflow:auto;",
                ),
                style="background:var(--color-surface-low);padding:14px;border-radius:10px;min-width:0;",
            ),
            ui.div(
                ui.div(
                    ui.div(
                        ui.tags.span("2. Bottleneck Rel KA Sekitar", style="font-weight:700;color:var(--color-deep-teal);font-size:13px;"),
                        ui.tags.span(f" ({len(bn_rows)} titik)", class_="mono", style="font-size:12px;color:var(--color-text-muted);"),
                    ),
                    ui.div(
                        _radius_btn("bn", 1000, bn_radius_m),
                        _radius_btn("bn", 3000, bn_radius_m),
                        _radius_btn("bn", 5000, bn_radius_m),
                        style="display:flex;gap:5px;flex-wrap:wrap;",
                    ),
                    style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;",
                ),
                _sql_code_box(bn_sql),
                ui.div(
                    ui.tags.table(
                        ui.tags.thead(
                            ui.tags.tr(
                                ui.tags.th("#"),
                                ui.tags.th("KODE"),
                                ui.tags.th("LOKASI"),
                                ui.tags.th("KECAMATAN"),
                                ui.tags.th("DELAY"),
                                ui.tags.th("JARAK"),
                            )
                        ),
                        ui.tags.tbody(*bn_table_rows),
                    ),
                    class_="table-wrap",
                    style="max-height:280px;overflow:auto;",
                ),
                style="background:var(--color-surface-low);padding:14px;border-radius:10px;min-width:0;",
            ),
            class_="grid-2",
        ),
    )


def render_dashboard_sql_panel(db_status: str, total_kec: int) -> ui.TagList:
    source_badge_cls = "badge badge-safe" if "PostGIS" in db_status else "badge badge-warn"
    sql_txt = (
        "SELECT kode_kecamatan, nama_kecamatan, luas_ha, jumlah_faskes, status_zona, zone_color\n"
        "FROM fn_disparity_kecamatan();"
    )
    return ui.TagList(
        ui.div(
            ui.tags.h4("Query PostGIS Dashboard Persebaran Layanan", style="color:var(--color-deep-teal);margin:0;"),
            ui.div(
                ui.tags.span(f"{db_status} • {total_kec} kecamatan", class_=source_badge_cls),
                ui.tags.button(
                    "Tutup",
                    type="button",
                    class_="btn btn-outline",
                    style="padding:4px 10px;font-size:11px;",
                    onclick="toggleDashSqlPanel(false)",
                ),
                style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;",
            ),
            style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;",
        ),
        _sql_code_box(sql_txt),
        ui.tags.p(
            ui.HTML("Fungsi <code>fn_disparity_kecamatan()</code> menggabungkan <code>wilayah_kecamatan</code> dan <code>rumah_sakit</code> memakai <code>ST_Intersects(k.geom, r.geom)</code> serta menghitung luas <code>ST_Area(k.geom) / 10000.0</code>."),
            style="font-size:12.5px;color:var(--color-text-muted);margin:0;",
        ),
    )


def build_app_ui(
    *,
    initial_page: str,
    map_payload: dict[str, Any],
    geoserver_url: str,
    dataset_metadata: list[dict[str, Any]],
) -> ui.Tag:
    if initial_page not in PAGE_META:
        initial_page = "peta"
    _, initial_title = PAGE_META[initial_page]
    basemaps = map_payload["basemaps"]
    payload_json = json.dumps(map_payload, ensure_ascii=False).replace("</", "<\\/")

    def _nav_link(page_key: str, code: str, label: str) -> ui.Tag:
        path, title = PAGE_META[page_key]
        cls = "nav-item active" if page_key == initial_page else "nav-item"
        return ui.tags.a(
            ui.tags.span(code, class_="nav-code"),
            f" {label}",
            href=path,
            id=f"nav-{page_key}",
            class_=cls,
            onclick=f"return navigatePage('{page_key}', '{path}', '{title}', event)",
        )

    def _panel_style(page_key: str) -> str:
        return "display:block;" if page_key == initial_page else "display:none;"

    basemap_buttons = [
        ui.tags.button(
            bm["name"],
            type="button",
            class_="bm-btn active" if idx == 0 else "bm-btn",
            onclick=f"switchBasemap('{bm['id']}', this)",
        )
        for idx, bm in enumerate(basemaps)
    ]

    metadata_rows = [
        ui.tags.tr(
            ui.tags.td(ui.tags.strong(d["layer"]), class_="mono"),
            ui.tags.td(d["tipe"]),
            ui.tags.td(str(d["jumlah"]), class_="mono"),
            ui.tags.td(d["crs"], class_="mono"),
            ui.tags.td(d["sumber"]),
            ui.tags.td(d["fungsi"], style="text-align:justify;"),
            ui.tags.td(
                ui.download_link(
                    f"dl_dataset_{d['layer']}",
                    "Unduh GeoJSON",
                    class_="btn btn-inst",
                    style="padding:5px 10px;font-size:11px;white-space:nowrap;",
                ),
                style="text-align:center;",
            ),
        )
        for d in dataset_metadata
    ]

    page_peta = ui.div(
        ui.div(
            ui.div(id="map"),
            ui.div(*basemap_buttons, class_="basemap-bar"),
            ui.div(
                ui.div(
                    ui.tags.h4("Kontrol Layer", style="color:var(--color-deep-teal);margin:0;"),
                    ui.tags.span(
                        ui.HTML("&#10005;"),
                        id="layerPanelToggle",
                        class_="mono",
                        style="font-size:12px;font-weight:700;color:var(--color-deep-teal);background:var(--color-surface-low);padding:2px 7px;border-radius:6px;line-height:1.2;",
                    ),
                    onclick="toggleLayerPanel()",
                    style="display:flex;justify-content:space-between;align-items:center;cursor:pointer;gap:10px;",
                ),
                ui.div(
                    ui.div(
                        ui.tags.label(
                            ui.tags.input(type="checkbox", checked="checked", id="chkKec", onchange="toggleLayer('kecamatan', this.checked)"),
                            ui.tags.span(style="width:12px;height:10px;border:1.5px solid #195A5F;background:rgba(18,184,176,0.22);border-radius:2px;display:inline-block;flex-shrink:0;"),
                            " Batas Kecamatan",
                            style="display:flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.label(
                            ui.tags.input(type="checkbox", checked="checked", id="chkJalan", onchange="toggleLayer('jalan', this.checked)"),
                            ui.tags.span(style="width:13px;height:3px;background:#334155;border-radius:2px;display:inline-block;flex-shrink:0;"),
                            " Jaringan Jalan",
                            style="display:flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.label(
                            ui.tags.input(type="checkbox", checked="checked", id="chkRelKa", onchange="toggleLayer('rel_ka', this.checked)"),
                            ui.tags.span(style="width:13px;height:0;border-top:2.5px dashed #78350F;display:inline-block;flex-shrink:0;"),
                            " Jalur Rel KA",
                            style="display:flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.label(
                            ui.tags.input(type="checkbox", checked="checked", id="chkRs", onchange="toggleLayer('rs', this.checked)"),
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#195A5F;border:2px solid #fff;box-shadow:0 0 0 1px #195A5F;display:inline-block;flex-shrink:0;"),
                            " Rumah Sakit",
                            style="display:flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.label(
                            ui.tags.input(type="checkbox", checked="checked", id="chkBuffer", onchange="toggleLayer('buffer', this.checked)"),
                            ui.tags.span(style="width:12px;height:12px;border-radius:50%;background:radial-gradient(circle,#16A34A 25%,#EAB308 58%,#DC2626 95%);border:1px solid rgba(0,0,0,0.25);display:inline-block;flex-shrink:0;"),
                            " Buffer Gradasi",
                            style="display:flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.label(
                            ui.tags.input(type="checkbox", checked="checked", id="chkBn", onchange="toggleLayer('bottleneck', this.checked)"),
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#BA3C28;border:2px solid #fff;box-shadow:0 0 0 1px #BA3C28;display:inline-block;flex-shrink:0;"),
                            " Bottleneck Rel KA",
                            style="display:flex;align-items:center;gap:6px;",
                        ),
                        style="display:flex;flex-direction:column;gap:6px;font-size:12px;margin-bottom:10px;",
                    ),
                    ui.div(
                        ui.tags.label(
                            ui.tags.input(type="checkbox", id="detourCheck", onchange="onDetourToggle()"),
                            " Detour Flyover",
                            style="font-size:12px;",
                        ),
                        ui.div("Deteksi jam & cuaca...", id="liveCondText", class_="mono", style="font-size:11px;color:var(--color-text-muted);"),
                        ui.tags.button(
                            "Gunakan Lokasi Saya",
                            type="button",
                            class_="btn btn-primary",
                            style="width:100%;padding:7px 10px;font-size:12px;",
                            onclick="useMyLocation()",
                        ),
                        style="border-top:1px solid var(--color-border-subtle);padding-top:8px;display:flex;flex-direction:column;gap:6px;",
                    ),
                    id="layerPanelBody",
                    style="margin-top:8px;",
                ),
                class_="map-overlay-left",
                id="layerPanel",
            ),
            ui.div(
                ui.div(
                    ui.div(
                        "Klik peta untuk rute ke RS terdekat, atau klik titik RS untuk rute ke RS pilihan.",
                        id="routeHeadline",
                        style="font-size:15px;font-weight:700;color:var(--color-deep-teal);",
                    ),
                    ui.div(
                        f"Basemap: {basemaps[0]['name']}",
                        id="routeMeta",
                        class_="mono",
                        style="font-size:12px;color:var(--color-text-muted);",
                    ),
                ),
                ui.div(
                    ui.tags.span("SIAP", id="routeZoneBadge", class_="badge badge-safe"),
                    ui.download_link(
                        "dl_peta_pdf",
                        "Unduh Peta (PDF)",
                        class_="btn btn-inst",
                        style="padding:7px 12px;font-size:12px;",
                    ),
                    style="display:flex;align-items:center;gap:8px;flex-shrink:0;",
                ),
                class_="route-banner",
            ),
            class_="map-wrapper",
        ),
        ui.div(
            ui.div(
                ui.div(
                    ui.tags.strong("Legenda Prioritas RS:", style="color:var(--color-deep-teal);font-size:13px;"),
                    ui.div(
                        ui.tags.span(
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#16A34A;display:inline-block;"),
                            ui.HTML(" Terdekat (&le;12 mnt)"),
                            style="display:inline-flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.span(
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#84CC16;display:inline-block;"),
                            ui.HTML(" Dekat (12–25 mnt)"),
                            style="display:inline-flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.span(
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#EAB308;display:inline-block;"),
                            ui.HTML(" Sedang (25–40 mnt)"),
                            style="display:inline-flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.span(
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#F97316;display:inline-block;"),
                            ui.HTML(" Jauh (40–55 mnt)"),
                            style="display:inline-flex;align-items:center;gap:6px;",
                        ),
                        ui.tags.span(
                            ui.tags.span(style="width:11px;height:11px;border-radius:50%;background:#DC2626;display:inline-block;"),
                            ui.HTML(" Kritis (&gt;55 mnt)"),
                            style="display:inline-flex;align-items:center;gap:6px;",
                        ),
                        style="display:flex;flex-wrap:wrap;gap:14px;font-size:12px;",
                    ),
                    style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;",
                ),
                class_="card",
                style="padding:14px 20px;",
            ),
            ui.div(
                ui.output_ui("postgis_panel_ui"),
                id="postgisPanelCard",
                class_="card",
                style="display:none;",
            ),
            ui.div(
                ui.div(
                    ui.tags.h3("Hasil Prioritas Rumah Sakit", style="color:var(--color-deep-teal);"),
                    ui.div(
                        ui.tags.button(
                            "Query & Hasil PostGIS",
                            type="button",
                            id="btnTogglePgPanel",
                            class_="btn btn-inst",
                            style="padding:6px 12px;font-size:12px;",
                            onclick="togglePostgisPanel()",
                        ),
                        ui.tags.button(
                            "Reset ke RS Terdekat",
                            type="button",
                            class_="btn btn-outline",
                            style="padding:6px 12px;font-size:12px;",
                            onclick="recomputeCurrent(null)",
                        ),
                        style="display:flex;gap:8px;flex-wrap:wrap;",
                    ),
                    style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;",
                ),
                ui.div(
                    ui.tags.table(
                        ui.tags.thead(
                            ui.tags.tr(
                                ui.tags.th("#"),
                                ui.tags.th("NAMA RUMAH SAKIT"),
                                ui.tags.th("KELAS / JENIS"),
                                ui.tags.th("JARAK JALAN"),
                                ui.tags.th("ESTIMASI WAKTU"),
                                ui.tags.th("HAMBATAN REL"),
                                ui.tags.th("PRIORITAS"),
                                ui.tags.th("AKSI"),
                            )
                        ),
                        ui.output_ui("priority_table_ui", container=ui.tags.tbody),
                    ),
                    class_="table-wrap",
                ),
                class_="card",
            ),
            class_="content",
        ),
        id="page-peta",
        class_="page-panel",
        style=_panel_style("peta"),
    )

    page_dashboard = ui.div(
        ui.div(
            ui.div(
                ui.output_ui("dashboard_badge_ui", inline=True),
                ui.div(
                    ui.tags.button(
                        "Query SQL",
                        type="button",
                        id="btnToggleDashSql",
                        class_="btn btn-outline",
                        onclick="toggleDashSqlPanel()",
                    ),
                    ui.download_link("dl_dashboard_pdf", "Cetak Peta Kartografi A3 (PDF)", class_="btn btn-outline"),
                    ui.download_link("dl_dashboard_csv", "Ekspor CSV", class_="btn btn-inst"),
                    ui.download_link("dl_dashboard_geojson", "Ekspor GeoJSON", class_="btn btn-primary"),
                    style="display:flex;gap:8px;flex-wrap:wrap;",
                ),
                style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;",
            ),
            ui.div(
                ui.output_ui("dashboard_sql_ui"),
                id="dashSqlPanel",
                class_="card",
                style="display:none;",
            ),
            ui.output_ui("dashboard_content_ui", style="display:flex;flex-direction:column;gap:20px;"),
            class_="content",
        ),
        id="page-dashboard",
        class_="page-panel",
        style=_panel_style("dashboard"),
    )

    page_katalog = ui.div(
        ui.div(
            ui.div(
                ui.div(
                    ui.output_ui("katalog_badge_ui", inline=True),
                    ui.tags.select(
                        ui.tags.option("Semua Kelas (All)", value="ALL"),
                        ui.tags.option("Kelas A", value="Kelas A"),
                        ui.tags.option("Kelas B", value="Kelas B"),
                        ui.tags.option("Kelas C", value="Kelas C"),
                        ui.tags.option("Kelas D", value="Kelas D"),
                        ui.tags.option("Non Kelas", value="Kelas Non Kelas"),
                        id="kelasFilter",
                        onchange="Shiny.setInputValue('kelas_filter', this.value)",
                        style="padding:7px 12px;border-radius:8px;border:1px solid var(--color-border-strong);font-size:12px;font-weight:600;color:var(--color-deep-teal);background:#FFFFFF;cursor:pointer;",
                    ),
                    style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;",
                ),
                ui.download_link("dl_rs_csv", "Unduh CSV", class_="btn btn-inst"),
                style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;",
            ),
            ui.div(
                ui.div(
                    ui.tags.table(
                        ui.tags.thead(
                            ui.tags.tr(
                                ui.tags.th("KODE"),
                                ui.tags.th("NAMA RUMAH SAKIT"),
                                ui.tags.th("KELAS / JENIS"),
                                ui.tags.th("ALAMAT"),
                                ui.tags.th("TELEPON"),
                                ui.tags.th("KOORDINAT"),
                            )
                        ),
                        ui.output_ui("katalog_table_ui", container=ui.tags.tbody),
                    ),
                    class_="table-wrap",
                ),
                class_="card",
            ),
            class_="content",
        ),
        id="page-katalog",
        class_="page-panel",
        style=_panel_style("katalog"),
    )

    page_wms = ui.div(
        ui.div(
            ui.div(
                ui.div(
                    ui.tags.h3("GeoServer WMS / WFS Terpublikasi", style="color:var(--color-deep-teal);margin-bottom:12px;"),
                    ui.div(
                        ui.div(
                            ui.div(
                                ui.div("Layanan WMS (Web Map Service)", class_="mono", style="font-size:11px;font-weight:700;color:var(--color-deep-teal);"),
                                ui.div(f"{geoserver_url}/wms", id="wmsUrlText", class_="mono", style="font-size:13px;word-break:break-all;margin-top:4px;color:var(--color-deep-teal);"),
                                style="min-width:0;",
                            ),
                            ui.tags.button(
                                "Copy",
                                type="button",
                                class_="btn btn-inst",
                                style="padding:6px 12px;font-size:11px;flex-shrink:0;",
                                onclick="copyEndpoint('wmsUrlText', this)",
                            ),
                            style="background:var(--color-surface-low);padding:12px;border-radius:8px;display:flex;justify-content:space-between;align-items:center;gap:10px;",
                        ),
                        ui.div(
                            ui.div(
                                ui.div("Layanan WFS (Web Feature Service)", class_="mono", style="font-size:11px;font-weight:700;color:var(--color-deep-teal);"),
                                ui.div(f"{geoserver_url}/wfs", id="wfsUrlText", class_="mono", style="font-size:13px;word-break:break-all;margin-top:4px;color:var(--color-deep-teal);"),
                                style="min-width:0;",
                            ),
                            ui.tags.button(
                                "Copy",
                                type="button",
                                class_="btn btn-inst",
                                style="padding:6px 12px;font-size:11px;flex-shrink:0;",
                                onclick="copyEndpoint('wfsUrlText', this)",
                            ),
                            style="background:var(--color-surface-low);padding:12px;border-radius:8px;display:flex;justify-content:space-between;align-items:center;gap:10px;",
                        ),
                        style="display:flex;flex-direction:column;gap:12px;",
                    ),
                    class_="card",
                    style="align-self:start;",
                ),
                ui.div(
                    ui.tags.h3("Preview Payload GeoJSON (Sampel 2 Fitur RS)", style="color:#94CFD5;margin-bottom:10px;"),
                    ui.tags.pre(
                        ui.output_text("wms_sample_geojson", inline=True),
                        class_="mono",
                        style="font-size:12px;overflow:auto;max-height:420px;",
                    ),
                    class_="card",
                    style="background:#163336;color:#E3F6F5;",
                ),
                class_="grid-2",
                style="align-items:start;",
            ),
            class_="content",
        ),
        id="page-wms",
        class_="page-panel",
        style=_panel_style("wms"),
    )

    page_tentang = ui.div(
        ui.div(
            ui.div(
                ui.div("TUGAS BESAR INFRASTRUKTUR INFORMASI GEOSPASIAL (IIG)", class_="mono", style="font-size:11px;color:#94CFD5;font-weight:700;"),
                ui.tags.h2("GeoMedis Surabaya", style="font-size:24px;margin:6px 0 8px;"),
                ui.tags.p(
                    "GeoMedis Surabaya adalah sistem informasi geografis berbasis web (WebGIS) yang mengintegrasikan PostgreSQL/PostGIS, layanan OGC GeoServer (WMS/WFS), dan analisis rute jaringan jalan untuk memetakan aksesibilitas rumah sakit, titik hambatan perlintasan rel sebidang, serta ketimpangan fasilitas kesehatan di Kota Surabaya.",
                    style="font-size:14px;color:#D7ECEE;text-align:justify;",
                ),
                class_="card",
                style="background:var(--color-deep-teal);color:#FFFFFF;",
            ),
            ui.div(
                ui.div(
                    ui.tags.span("SDG 3", class_="badge badge-safe"),
                    ui.tags.h3(ui.HTML("Good Health &amp; Well-Being"), style="color:var(--color-deep-teal);margin:10px 0 6px;"),
                    ui.tags.p("Mempercepat waktu tanggap darurat medis menuju RS Rujukan.", style="font-size:13px;color:var(--color-text-muted);"),
                    class_="card",
                ),
                ui.div(
                    ui.tags.span("SDG 9", class_="badge badge-warn"),
                    ui.tags.h3(ui.HTML("Industry, Innovation &amp; Infrastructure"), style="color:var(--color-deep-teal);margin:10px 0 6px;"),
                    ui.tags.p("Interoperabilitas OGC WMS/WFS dan rute jaringan jalan riil.", style="font-size:13px;color:var(--color-text-muted);"),
                    class_="card",
                ),
                ui.div(
                    ui.tags.span("SDG 11", class_="badge badge-fatal"),
                    ui.tags.h3(ui.HTML("Sustainable Cities &amp; Communities"), style="color:var(--color-deep-teal);margin:10px 0 6px;"),
                    ui.tags.p("Mengurangi ketimpangan akses fasilitas kesehatan antar-kecamatan.", style="font-size:13px;color:var(--color-text-muted);"),
                    class_="card",
                ),
                class_="grid-3",
            ),
            ui.div(
                ui.tags.h3("Kontributor", style="color:var(--color-deep-teal);margin-bottom:10px;"),
                ui.div(
                    *[
                        ui.div(
                            ui.div(nama, style="font-weight:700;color:var(--color-deep-teal);"),
                            ui.div(f"NRP {nrp}", class_="mono", style="font-size:12px;color:var(--color-text-muted);margin-top:2px;"),
                            style="background:var(--color-surface-low);padding:12px;border-radius:8px;",
                        )
                        for nama, nrp in [
                            ("Yurizka Salsabillah", "5016241034"),
                            ("Aisha Clarissa Suwono", "5016241053"),
                            ("Devya Laksmi Wardhani", "5016241075"),
                            ("Avisa Azalia", "5016241098"),
                        ]
                    ],
                    class_="grid-2",
                ),
                class_="card",
            ),
            ui.div(
                ui.tags.h3("Metadata Dataset Spasial yang Digunakan", style="color:var(--color-deep-teal);margin-bottom:10px;"),
                ui.div(
                    ui.tags.table(
                        ui.tags.thead(
                            ui.tags.tr(
                                ui.tags.th("Nama Layer / Tabel"),
                                ui.tags.th("Tipe Geometri"),
                                ui.tags.th("Jumlah Fitur"),
                                ui.tags.th(ui.HTML("CRS (Simpan &rarr; Peta)")),
                                ui.tags.th("Sumber Instansi"),
                                ui.tags.th("Fungsi dalam Analisis"),
                                ui.tags.th("Unduh Data", style="text-align:center;"),
                            )
                        ),
                        ui.tags.tbody(*metadata_rows),
                    ),
                    style="overflow:auto;",
                ),
                class_="card",
            ),
            ui.div(
                ui.tags.h3("3 Query Analisis Spasial PostGIS di Aplikasi", style="color:var(--color-deep-teal);margin-bottom:10px;"),
                ui.div(
                    ui.div(
                        ui.div("1. fn_disparity_kecamatan()", class_="mono", style="font-size:12px;font-weight:700;color:var(--color-deep-teal);"),
                        ui.tags.p(
                            ui.HTML("Menggunakan <code>ST_Area</code> &amp; <code>ST_Intersects</code> untuk menghitung luas kecamatan (Ha), jumlah RS, dan klasifikasi zona ketimpangan."),
                            style="font-size:13px;color:var(--color-text-muted);margin-top:4px;text-align:justify;",
                        ),
                        ui.tags.details(
                            ui.tags.summary("Lihat Query SQL", class_="mono", style="cursor:pointer;font-size:11.5px;font-weight:700;color:var(--color-deep-teal);margin-top:8px;"),
                            _sql_code_box("SELECT kode_kecamatan, nama_kecamatan,\n       luas_ha, jumlah_faskes,\n       status_zona, zone_color\nFROM fn_disparity_kecamatan();"),
                        ),
                        style="background:var(--color-surface-low);padding:12px;border-radius:8px;",
                    ),
                    ui.div(
                        ui.div("2. fn_rs_dalam_radius()", class_="mono", style="font-size:12px;font-weight:700;color:var(--color-deep-teal);"),
                        ui.tags.p(
                            ui.HTML("Menggunakan <code>ST_DWithin</code>, <code>ST_Distance</code>, &amp; <code>ST_Transform</code> untuk mencari RS dalam radius 5 km dari titik klik insiden."),
                            style="font-size:13px;color:var(--color-text-muted);margin-top:4px;text-align:justify;",
                        ),
                        ui.tags.details(
                            ui.tags.summary("Lihat Query SQL", class_="mono", style="cursor:pointer;font-size:11.5px;font-weight:700;color:var(--color-deep-teal);margin-top:8px;"),
                            _sql_code_box("SELECT kode_rs, nama_rs, tipe_rs,\n       alamat, telepon, jarak_m\nFROM fn_rs_dalam_radius(:lon, :lat, 5000);"),
                        ),
                        style="background:var(--color-surface-low);padding:12px;border-radius:8px;",
                    ),
                    ui.div(
                        ui.div("3. fn_bottleneck_sekitar_titik()", class_="mono", style="font-size:12px;font-weight:700;color:var(--color-deep-teal);"),
                        ui.tags.p(
                            ui.HTML("Menggunakan <code>ST_DWithin</code> &amp; <code>ST_Distance</code> untuk mendeteksi perlintasan rel KA rawan macet dalam radius 3 km."),
                            style="font-size:13px;color:var(--color-text-muted);margin-top:4px;text-align:justify;",
                        ),
                        ui.tags.details(
                            ui.tags.summary("Lihat Query SQL", class_="mono", style="cursor:pointer;font-size:11.5px;font-weight:700;color:var(--color-deep-teal);margin-top:8px;"),
                            _sql_code_box("SELECT kode_bottleneck, nama_lokasi,\n       kecamatan, delay_menit, jarak_m\nFROM fn_bottleneck_sekitar_titik(:lon, :lat, 3000);"),
                        ),
                        style="background:var(--color-surface-low);padding:12px;border-radius:8px;",
                    ),
                    class_="grid-3",
                ),
                class_="card",
            ),
            class_="content",
        ),
        id="page-tentang",
        class_="page-panel",
        style=_panel_style("tentang"),
    )

    client_js = f"""
    const INITIAL_PAGE = {json.dumps(initial_page)};
    let currentPage = INITIAL_PAGE;
    const PAGE_META = {json.dumps({k: {"path": v[0], "title": v[1]} for k, v in PAGE_META.items()})};
    const PAYLOAD = {payload_json};

    (function initSplash() {{
      const el = document.getElementById('splashLoader');
      const bar = document.getElementById('splashBar');
      if (sessionStorage.getItem('geomedis_splash_shown')) {{
        el.style.display = 'none';
        return;
      }}
      let pct = 15;
      bar.style.width = pct + '%';
      const minDone = new Promise(r => setTimeout(r, 2600));
      const pageDone = (document.readyState === 'complete')
        ? Promise.resolve()
        : new Promise(r => window.addEventListener('load', r, {{ once: true }}));
      const maxWait = new Promise(r => setTimeout(r, 6500));
      const timer = setInterval(() => {{
        pct = Math.min(92, pct + 11);
        bar.style.width = pct + '%';
      }}, 320);
      Promise.race([Promise.all([minDone, pageDone]), maxWait]).then(() => {{
        clearInterval(timer);
        bar.style.width = '100%';
        sessionStorage.setItem('geomedis_splash_shown', '1');
        setTimeout(() => el.classList.add('hide'), 280);
      }});
    }})();

    function toggleSidebar(force) {{
      const sb = document.getElementById('sidebar');
      const bd = document.getElementById('sidebarBackdrop');
      const open = (typeof force === 'boolean') ? force : !sb.classList.contains('open');
      sb.classList.toggle('open', open);
      if (bd) bd.classList.toggle('open', open);
    }}

    function setViewMode(mode) {{
      const isMob = (mode === 'mobile');
      document.body.classList.toggle('mobile-mode', isMob);
      document.getElementById('btnDesktop').classList.toggle('active', !isMob);
      document.getElementById('btnMobile').classList.toggle('active', isMob);
      if (typeof toggleLayerPanel === 'function') {{
        toggleLayerPanel(!isMob);
      }}
      if (typeof map !== 'undefined' && map && map.invalidateSize) {{
        setTimeout(() => map.invalidateSize(), 150);
      }}
    }}

    function syncAutoViewMode() {{
      setViewMode(window.innerWidth <= 768 ? 'mobile' : 'desktop');
    }}

    function activatePageDom(pageKey) {{
      currentPage = pageKey;
      const meta = PAGE_META[pageKey] || PAGE_META.peta;
      document.getElementById('pageTitle').innerText = meta.title;
      document.title = meta.title + ' — GeoMedis Surabaya';

      document.querySelectorAll('.nav-item').forEach(a => a.classList.remove('active'));
      const activeNav = document.getElementById('nav-' + pageKey);
      if (activeNav) activeNav.classList.add('active');

      document.querySelectorAll('.page-panel').forEach(p => {{
        p.style.display = 'none';
      }});
      const panel = document.getElementById('page-' + pageKey);
      if (panel) {{
        panel.style.display = 'block';
        if (window.jQuery) {{
          window.jQuery(panel).trigger('shown');
        }}
        window.dispatchEvent(new Event('resize'));
      }}

      if (pageKey === 'peta' && typeof map !== 'undefined' && map) {{
        setTimeout(() => {{
          map.invalidateSize();
          if (!activePoint && !autoGeoRequested) {{
            autoGeoRequested = true;
            useMyLocation();
          }}
        }}, 60);
      }}
    }}

    function navigatePage(pageKey, path, title, ev) {{
      if (ev) ev.preventDefault();
      if (window.location.pathname !== path) {{
        history.pushState({{ page: pageKey }}, '', path);
      }}
      activatePageDom(pageKey);
      toggleSidebar(false);
      if (shinyReady && window.Shiny && typeof Shiny.setInputValue === 'function') {{
        Shiny.setInputValue('nav_page', pageKey, {{ priority: 'event' }});
      }}
      return false;
    }}

    window.addEventListener('popstate', () => {{
      const p = window.location.pathname.replace(/\\/+$/, '') || '/';
      const found = Object.keys(PAGE_META).find(k => PAGE_META[k].path === p) || (p === '/' ? 'peta' : 'peta');
      activatePageDom(found);
      if (shinyReady && window.Shiny && typeof Shiny.setInputValue === 'function') {{
        Shiny.setInputValue('nav_page', found, {{ priority: 'event' }});
      }}
    }});

    // =========================================================================
    // LEAFLET MAP & SHINY REACTIVE ROUTING
    // =========================================================================
    const map = L.map('map').setView(PAYLOAD.center, PAYLOAD.zoom);
    const tileLayers = {{}};
    PAYLOAD.basemaps.forEach((bm, idx) => {{
      tileLayers[bm.id] = L.tileLayer(bm.url, {{ attribution: bm.attribution }});
      if (idx === 0) tileLayers[bm.id].addTo(map);
    }});
    let currentBm = PAYLOAD.basemaps[0].id;
    let currentBmName = PAYLOAD.basemaps[0].name;
    let activePoint = null;
    let activeTargetKode = null;
    let pendingRouteReq = null;
    let shinyReady = false;
    let autoGeoRequested = false;

    function syncMapStateToShiny() {{
      if (!shinyReady || !window.Shiny || typeof Shiny.setInputValue !== 'function') return;
      Shiny.setInputValue('map_view_state', {{
        basemap: currentBm,
        show_kec: map.hasLayer(layers.kecamatan),
        show_jalan: map.hasLayer(layers.jalan),
        show_rel_ka: map.hasLayer(layers.rel_ka),
        show_rs: map.hasLayer(layers.rs),
        show_buffer: map.hasLayer(layers.buffer),
        show_bn: map.hasLayer(layers.bottleneck),
        detour: document.getElementById('detourCheck').checked,
        lat: activePoint ? activePoint.lat : null,
        lon: activePoint ? activePoint.lon : null,
        target_kode: activeTargetKode,
      }});
    }}

    function switchBasemap(id, btn) {{
      if (tileLayers[currentBm]) map.removeLayer(tileLayers[currentBm]);
      tileLayers[id].addTo(map);
      currentBm = id;
      document.querySelectorAll('.bm-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const bm = PAYLOAD.basemaps.find(b => b.id === id);
      if (bm) {{
        currentBmName = bm.name;
        document.getElementById('routeMeta').innerText = `Basemap: ${{bm.name}}`;
      }}
      syncMapStateToShiny();
    }}

    map.createPane('paneKecamatan').style.zIndex = 410;
    map.createPane('paneBuffer').style.zIndex = 420;
    map.createPane('paneJalan').style.zIndex = 430;
    map.createPane('paneRelKa').style.zIndex = 435;
    map.createPane('paneRoute').style.zIndex = 440;
    map.createPane('paneBottleneck').style.zIndex = 450;
    map.createPane('paneRs').style.zIndex = 460;

    const layers = {{
      kecamatan: L.geoJSON(PAYLOAD.kecamatan, {{ pane: 'paneKecamatan', interactive: false, style: {{ color: '#195A5F', weight: 1, fillOpacity: 0.03, fillColor: '#12B8B0' }} }}).addTo(map),
      jalan: L.geoJSON(PAYLOAD.jaringan_jalan, {{
        pane: 'paneJalan',
        interactive: false,
        style: (f) => {{
          const k = f.properties.kelas_jalan || '';
          return (k.includes('Tol') || k.includes('Arteri') || k.includes('Nasional'))
            ? {{ color: '#334155', weight: 2.4, opacity: 0.85 }}
            : {{ color: '#475569', weight: 1.3, opacity: 0.72 }};
        }}
      }}).addTo(map),
      rel_ka: L.geoJSON(PAYLOAD.rel_ka, {{
        pane: 'paneRelKa',
        interactive: false,
        style: {{ color: '#78350F', weight: 2.2, opacity: 0.9, dashArray: '6, 4' }}
      }}).addTo(map),
      buffer: L.layerGroup().addTo(map),
      rs: L.layerGroup().addTo(map),
      bottleneck: L.layerGroup().addTo(map),
      route: L.layerGroup().addTo(map),
    }};

    function formatTelp(t) {{
      if (!t) return 'Tidak tersedia';
      const s = String(t).trim();
      return /^31\\d+$/.test(s) ? '(031) ' + s.slice(2) : s;
    }}

    function buildHospitalTooltipHtml(props, evaluatedInfo = null) {{
      const nama = props.nama_rs || 'Rumah Sakit';
      const tipe = props.tipe_rs || '-';
      const telp = formatTelp(props.telepon);
      const alamat = props.alamat || 'Kota Surabaya';
      const badgeColor = evaluatedInfo ? evaluatedInfo.zone_color : '#195A5F';
      const extra = evaluatedInfo
        ? `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #E2DACF;font-size:11px;font-weight:700;color:${{badgeColor}};">${{evaluatedInfo.zona}} • ${{evaluatedInfo.network_min}} mnt (${{evaluatedInfo.network_km}} km)</div>`
        : '';
      const imgUrl = `https://tse2.mm.bing.net/th?q=${{encodeURIComponent(nama + ' Surabaya')}}&w=320&h=160&c=7&rs=1&p=0`;
      return `
        <div style="font-family:'Plus Jakarta Sans',sans-serif;">
          <div style="height:105px;background:#195A5F;position:relative;overflow:hidden;">
            <img src="${{imgUrl}}" alt="${{nama}}" style="width:100%;height:100%;object-fit:cover;display:block;" onerror="this.style.display='none';" />
            <span style="position:absolute;top:6px;right:8px;background:rgba(255,255,255,0.94);color:#195A5F;font-size:10px;font-weight:700;padding:2px 7px;border-radius:999px;">${{tipe}}</span>
          </div>
          <div style="padding:10px 12px;">
            <div style="font-size:13px;font-weight:700;color:#195A5F;line-height:1.25;margin-bottom:4px;">${{nama}}</div>
            <div style="font-size:11px;color:#5C7678;margin-bottom:3px;">&#128222; <span style="font-family:'JetBrains Mono',monospace;color:#1D1B17;">${{telp}}</span></div>
            <div style="font-size:11px;color:#5C7678;line-height:1.3;">&#128205; ${{alamat}}</div>
            ${{extra}}
          </div>
        </div>`;
    }}

    function routeToHospital(kode) {{
      if (!activePoint) activePoint = {{ lat: -7.2575, lon: 112.7521 }};
      evaluatePoint(activePoint.lat, activePoint.lon, kode);
    }}

    function renderHospitals(evaluated) {{
      layers.rs.clearLayers();
      if (evaluated) {{
        evaluated.forEach(h => {{
          const m = L.circleMarker([h.lat, h.lon], {{
            pane: 'paneRs',
            radius: (activeTargetKode === h.kode_rs) ? 9 : 7, color: '#FFFFFF',
            weight: (activeTargetKode === h.kode_rs) ? 3 : 2, fillColor: h.zone_color, fillOpacity: 0.95
          }}).bindTooltip(buildHospitalTooltipHtml(h, h), {{ className: 'rs-tooltip', direction: 'top', offset: [0, -6], opacity: 1 }});
          m.on('click', (ev) => {{ L.DomEvent.stopPropagation(ev); routeToHospital(h.kode_rs); }});
          m.addTo(layers.rs);
        }});
      }} else {{
        L.geoJSON(PAYLOAD.rumah_sakit, {{
          pointToLayer: (f, latlng) => {{
            const m = L.circleMarker(latlng, {{ pane: 'paneRs', radius: 6.5, color: '#FFFFFF', weight: 2, fillColor: '#195A5F', fillOpacity: 0.92 }})
              .bindTooltip(buildHospitalTooltipHtml(f.properties, null), {{ className: 'rs-tooltip', direction: 'top', offset: [0, -6], opacity: 1 }});
            m.on('click', (ev) => {{ L.DomEvent.stopPropagation(ev); routeToHospital(f.properties.kode_rs); }});
            return m;
          }}
        }}).addTo(layers.rs);
      }}
    }}

    function renderGradientBuffer(lat, lon) {{
      layers.buffer.clearLayers();
      [{{ r: 9000, color: '#DC2626', op: 0.08 }}, {{ r: 6500, color: '#F97316', op: 0.10 }}, {{ r: 4000, color: '#EAB308', op: 0.13 }}, {{ r: 2000, color: '#16A34A', op: 0.18 }}]
        .forEach(rg => L.circle([lat, lon], {{ pane: 'paneBuffer', radius: rg.r, color: rg.color, weight: 1.2, opacity: 0.6, fillColor: rg.color, fillOpacity: rg.op, interactive: false }}).addTo(layers.buffer));
    }}

    renderHospitals(null);
    PAYLOAD.bottlenecks.forEach(bn => {{
      L.circleMarker([bn.lat, bn.lon], {{ pane: 'paneBottleneck', radius: 6, color: '#FFFFFF', weight: 2, fillColor: '#BA3C28', fillOpacity: 0.95 }})
        .bindTooltip(`${{bn.nama}} (+${{bn.delay_menit}}m)`).addTo(layers.bottleneck);
    }});

    function toggleLayer(name, visible) {{
      if (visible) layers[name].addTo(map);
      else map.removeLayer(layers[name]);
      syncMapStateToShiny();
    }}

    function applyEvaluatedRoute(data) {{
      const lat = data.incident.lat;
      const lon = data.incident.lon;
      renderGradientBuffer(lat, lon);
      layers.route.clearLayers();
      L.circleMarker([lat, lon], {{ pane: 'paneRoute', radius: 8, color: '#FFFFFF', weight: 2, fillColor: '#BA3C28', fillOpacity: 1, interactive: false }}).addTo(layers.route);
      if (data.route_latlon && data.route_latlon.length) {{
        L.polyline(data.route_latlon, {{ pane: 'paneRoute', color: '#16A34A', weight: 5, opacity: 0.95, interactive: false }}).addTo(layers.route);
      }}
      renderHospitals(data.hospitals);
      if (data.conditions) {{
        document.getElementById('liveCondText').innerText = `${{data.conditions.waktu_lokal}} • ${{data.conditions.traffic_label}} • ${{data.conditions.weather_label}}`;
      }}
      const best = data.recommended_hospital;
      if (best) {{
        const prefix = data.is_custom_target ? 'Rute Pilihan' : 'RS Terdekat';
        document.getElementById('routeHeadline').innerText = `${{prefix}}: ${{best.nama_rs}} — ${{best.network_min}} mnt (${{best.network_km}} km)`;
        const pgInfo = data.postgis_analysis ? ` | PostGIS 5km: ${{data.postgis_analysis.radius_5km_rs_count}} RS, 3km: ${{data.postgis_analysis.radius_3km_bottleneck_count}} rel` : '';
        document.getElementById('routeMeta').innerText = `Basemap: ${{currentBmName}} | ${{data.routing_source}} | ${{best.bottleneck_terdekat}}${{pgInfo}}`;
        const badge = document.getElementById('routeZoneBadge');
        badge.innerText = best.zona.toUpperCase();
        badge.style.background = best.zone_color;
        badge.style.color = '#FFFFFF';
      }}
    }}

    function evaluatePoint(lat, lon, targetKode = null) {{
      activePoint = {{ lat, lon }};
      activeTargetKode = targetKode;
      const detour = document.getElementById('detourCheck').checked;
      const payload = {{
        lat: lat,
        lon: lon,
        detour: detour,
        target_kode: targetKode || '',
        ts: Date.now(),
      }};
      if (shinyReady && window.Shiny && typeof Shiny.setInputValue === 'function') {{
        Shiny.setInputValue('route_request', payload, {{ priority: 'event' }});
        syncMapStateToShiny();
      }} else {{
        pendingRouteReq = payload;
      }}
    }}

    function onDetourToggle() {{
      syncMapStateToShiny();
      recomputeCurrent();
    }}

    function recomputeCurrent(overrideTarget) {{
      if (!activePoint) return;
      evaluatePoint(activePoint.lat, activePoint.lon, (overrideTarget === null) ? null : activeTargetKode);
    }}

    function useMyLocation() {{
      if (!navigator.geolocation) return;
      navigator.geolocation.getCurrentPosition((pos) => {{
        map.setView([pos.coords.latitude, pos.coords.longitude], 13);
        evaluatePoint(pos.coords.latitude, pos.coords.longitude, null);
      }});
    }}

    function toggleLayerPanel(forceOpen) {{
      const body = document.getElementById('layerPanelBody');
      const panel = document.getElementById('layerPanel');
      const lbl = document.getElementById('layerPanelToggle');
      const willOpen = (forceOpen !== undefined) ? forceOpen : (body.style.display === 'none');
      body.style.display = willOpen ? 'block' : 'none';
      lbl.innerHTML = willOpen ? '&#10005;' : '+';
      panel.style.width = willOpen ? '' : 'auto';
    }}

    function copyEndpoint(elId, btn) {{
      const txt = document.getElementById(elId).innerText.trim();
      navigator.clipboard.writeText(txt).then(() => {{
        const old = btn.innerText;
        btn.innerText = 'Tersalin!';
        setTimeout(() => {{ btn.innerText = old; }}, 1500);
      }});
    }}

    function togglePostgisPanel(forceOpen) {{
      const card = document.getElementById('postgisPanelCard');
      const btn = document.getElementById('btnTogglePgPanel');
      if (!card) return;
      const willOpen = (typeof forceOpen === 'boolean') ? forceOpen : (card.style.display === 'none');
      card.style.display = willOpen ? 'block' : 'none';
      if (btn) btn.innerText = willOpen ? 'Tutup Panel PostGIS' : 'Query & Hasil PostGIS';
      if (willOpen) {{
        if (window.jQuery) window.jQuery(card).trigger('shown');
        window.dispatchEvent(new Event('resize'));
      }}
    }}

    function setPgRadius(kind, meters) {{
      if (!shinyReady || !window.Shiny || typeof Shiny.setInputValue !== 'function') return;
      if (kind === 'rs') {{
        Shiny.setInputValue('pg_rs_radius', meters, {{ priority: 'event' }});
      }} else {{
        Shiny.setInputValue('pg_bn_radius', meters, {{ priority: 'event' }});
      }}
    }}

    function toggleDashSqlPanel(forceOpen) {{
      const card = document.getElementById('dashSqlPanel');
      const btn = document.getElementById('btnToggleDashSql');
      if (!card) return;
      const willOpen = (typeof forceOpen === 'boolean') ? forceOpen : (card.style.display === 'none');
      card.style.display = willOpen ? 'block' : 'none';
      if (btn) btn.innerText = willOpen ? 'Tutup Query SQL' : 'Query SQL';
      if (willOpen) {{
        if (window.jQuery) window.jQuery(card).trigger('shown');
        window.dispatchEvent(new Event('resize'));
      }}
    }}

    syncAutoViewMode();
    window.addEventListener('resize', () => {{
      const wantMobile = window.innerWidth <= 768;
      if (wantMobile !== document.body.classList.contains('mobile-mode')) {{
        setViewMode(wantMobile ? 'mobile' : 'desktop');
      }}
    }});
    if (window.innerWidth <= 768 || document.body.classList.contains('mobile-mode')) {{
      toggleLayerPanel(false);
    }}
    map.on('click', (e) => evaluatePoint(e.latlng.lat, e.latlng.lng, null));

    if (window.Shiny && typeof Shiny.addCustomMessageHandler === 'function') {{
      Shiny.addCustomMessageHandler('route_evaluated', applyEvaluatedRoute);
    }}

    document.addEventListener('DOMContentLoaded', () => {{
      if (window.Shiny && typeof Shiny.addCustomMessageHandler === 'function') {{
        Shiny.addCustomMessageHandler('route_evaluated', applyEvaluatedRoute);
      }}
    }});

    if (window.jQuery) {{
      window.jQuery(document).on('shiny:sessioninitialized', () => {{
        shinyReady = true;
        Shiny.setInputValue('nav_page', currentPage, {{ priority: 'event' }});
        syncMapStateToShiny();
        if (pendingRouteReq) {{
          Shiny.setInputValue('route_request', pendingRouteReq, {{ priority: 'event' }});
          pendingRouteReq = null;
        }} else if (currentPage === 'peta' && !autoGeoRequested) {{
          autoGeoRequested = true;
          useMyLocation();
        }}
      }});
    }}
    """

    head = ui.head_content(
        ui.tags.meta(charset="UTF-8"),
        ui.tags.meta(name="viewport", content="width=device-width, initial-scale=1.0"),
        ui.tags.link(rel="preconnect", href="https://fonts.googleapis.com"),
        ui.tags.link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=""),
        ui.tags.link(
            href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap",
            rel="stylesheet",
        ),
        ui.tags.link(rel="stylesheet", href="/static/styles.css"),
        ui.tags.link(rel="stylesheet", href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"),
        ui.tags.script(ui.HTML("window.__geomedisSavedDefine = window.define; window.define = undefined;")),
        ui.tags.script(src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"),
        ui.tags.script(ui.HTML("if (window.__geomedisSavedDefine) { window.define = window.__geomedisSavedDefine; delete window.__geomedisSavedDefine; }")),
    )

    splash = ui.div(
        ui.div(
            ui.div(class_="splash-ring"),
            ui.tags.img(src="/static/Logo.png", alt="Logo GeoMedis", class_="splash-logo"),
            class_="splash-ring-wrap",
        ),
        ui.div(
            ui.div("GeoMedis Surabaya", style="font-size:20px;font-weight:700;letter-spacing:0.3px;"),
            ui.div(ui.HTML("Memuat data spasial &amp; peta..."), id="splashStatus", class_="mono", style="font-size:11.5px;color:#94CFD5;margin-top:4px;"),
            style="text-align:center;",
        ),
        ui.div(ui.div(id="splashBar", class_="splash-bar-fill"), class_="splash-bar-track"),
        id="splashLoader",
    )

    shell = ui.div(
        ui.div(id="sidebarBackdrop", class_="sidebar-backdrop", onclick="toggleSidebar(false)"),
        ui.tags.aside(
            ui.div(
                ui.div(
                    ui.div(
                        ui.tags.img(src="/static/Logo.png", alt="Logo GeoMedis"),
                        ui.div(
                            ui.div("GeoMedis", class_="brand-title"),
                            ui.div("Surabaya WebGIS", class_="brand-sub"),
                        ),
                        class_="brand-left",
                    ),
                    ui.tags.button(
                        ui.HTML("&#10005;"),
                        type="button",
                        class_="sidebar-close",
                        onclick="toggleSidebar(false)",
                        **{"aria-label": "Tutup Menu"},
                    ),
                    class_="brand",
                ),
                ui.tags.nav(
                    _nav_link("peta", "01", "Rute Layanan Kesehatan"),
                    _nav_link("dashboard", "02", "Persebaran Layanan"),
                    _nav_link("katalog", "03", "Katalog RS Kemenkes"),
                    _nav_link("wms", "04", "Layanan WMS / WFS"),
                    _nav_link("tentang", "05", "Tentang"),
                    class_="nav-list",
                ),
            ),
            class_="sidebar",
            id="sidebar",
        ),
        ui.div(
            ui.tags.header(
                ui.div(
                    ui.tags.button("☰", type="button", class_="menu-toggle", onclick="toggleSidebar()"),
                    ui.div(initial_title, id="pageTitle", class_="page-title"),
                    class_="topbar-left",
                ),
                ui.div(
                    ui.div(
                        ui.tags.button("Desktop", type="button", id="btnDesktop", class_="view-btn active", onclick="setViewMode('desktop')"),
                        ui.tags.button("Mobile", type="button", id="btnMobile", class_="view-btn", onclick="setViewMode('mobile')"),
                        class_="view-switch",
                    ),
                    ui.tags.span(
                        "Infrastruktur Informasi Geospasial",
                        class_="badge",
                        style="background:var(--color-deep-teal);color:#FFFFFF;padding:7px 14px;font-family:'Plus Jakarta Sans',sans-serif;font-size:12px;",
                    ),
                    class_="topbar-right",
                ),
                class_="topbar",
            ),
            page_peta,
            page_dashboard,
            page_katalog,
            page_wms,
            page_tentang,
            class_="main-area",
        ),
        class_="app-shell",
    )

    return ui.page_bootstrap(
        splash,
        shell,
        ui.tags.script(ui.HTML(client_js)),
        title=f"{initial_title} — GeoMedis Surabaya",
        lang="id",
        theme=head,
    )
