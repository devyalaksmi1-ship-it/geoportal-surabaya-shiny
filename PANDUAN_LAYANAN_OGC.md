# Panduan Layanan OGC GeoMedis Surabaya

Layanan peta diterbitkan sebagai WMS (peta berupa gambar) dan WFS (data fitur). Workspace bernama `Geomedis` dan store bernama `geomedis_postgis`.

## Alamat layanan

| Layanan | Endpoint bawaan aplikasi | Endpoint GeoServer lokal |
|---|---|---|
| WMS | `http://127.0.0.1:8000/geoserver/Geomedis/wms` | `http://localhost:8080/geoserver/Geomedis/wms` |
| WFS | `http://127.0.0.1:8000/geoserver/Geomedis/wfs` | `http://localhost:8080/geoserver/Geomedis/wfs` |
| OWS | `http://127.0.0.1:8000/geoserver/Geomedis/ows` | `http://localhost:8080/geoserver/Geomedis/ows` |

Layanan daring pada Posit Connect Cloud: `https://azelsva-geomedicsurabaya.share.connect.posit.cloud/geoserver/Geomedis/wms`, dengan `/wfs` dan `/ows` pada alamat yang sama.

## Layer

| Nama layer | Isi | Geometri |
|---|---|---|
| `Geomedis:wilayah_kecamatan` | 31 kecamatan | Poligon |
| `Geomedis:rumah_sakit` | 68 rumah sakit | Titik |
| `Geomedis:titik_bottleneck` | 160 perlintasan rel sebidang | Titik |
| `Geomedis:jaringan_jalan` | Jaringan jalan utama | Garis |
| `Geomedis:rel_ka` | Jalur rel kereta api | Garis |

## Contoh permintaan

Kemampuan layanan (WMS):

```
http://127.0.0.1:8000/geoserver/Geomedis/wms?service=WMS&request=GetCapabilities
```

Peta rumah sakit (WMS 1.1.1, 800x600 PNG):

```
http://127.0.0.1:8000/geoserver/Geomedis/wms?service=WMS&version=1.1.1&request=GetMap&layers=Geomedis:rumah_sakit&styles=&srs=EPSG:4326&bbox=112.55,-7.36,112.85,-7.18&width=800&height=600&format=image/png&transparent=true
```

Data rumah sakit (WFS 2.0, GeoJSON):

```
http://127.0.0.1:8000/geoserver/Geomedis/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=Geomedis:rumah_sakit&outputFormat=application/json
```

## Membuka di QGIS

1. Menu **Layer > Add Layer > Add WMS/WMTS Layer**, klik **New**, isi nama dan alamat WMS, lalu **Connect** dan tambahkan layer.
2. Untuk WFS, pilih **Layer > Add Layer > Add WFS / OGC API - Features Layer**, buat koneksi baru dengan alamat WFS, lalu tambahkan layer.
3. Layer yang sama dengan yang tampil di aplikasi akan muncul di QGIS.

## Menyiapkan GeoServer sendiri

Lihat `geoserver/setup_geoserver.py`. Skrip membuat workspace, store PostGIS, lima layer, dan style SLD dari folder `geoserver/styles/`.
