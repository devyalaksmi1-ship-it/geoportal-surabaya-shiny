# GeoServer configuration backup

Folder ini berisi script penyiapan workspace/store/layer dan style SLD proyek. Folder ini BUKAN salinan GeoServer Data Directory.

Untuk memenuhi backup konfigurasi server, buka GeoServer Admin > Server Status/About & Status dan temukan lokasi Data Directory aktual. Hentikan GeoServer atau gunakan prosedur backup resmi yang sesuai instalasi, lalu salin seluruh Data Directory aktual ke folder terpisah bernama `geoserver_data_directory_backup/`. Jangan menyalin password ke repository publik. Setelah backup, uji pemulihan pada instance GeoServer terpisah.
