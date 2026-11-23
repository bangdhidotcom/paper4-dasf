#!/usr/bin/env bash
# FASE 1 — bersihkan jejak eksperimen lama. Cetak inventaris DULU, hapus setelahnya.
set -u
R=/mnt/e/paper-4/research
echo "###### INVENTARIS SEBELUM ######"
echo "-- ws_results (E:)"
find "$R/ws_results" -type f | wc -l
du -sh "$R/ws_results"
echo "-- WSL /tmp scratch"
ls -d /tmp/smoke /tmp/*.json /tmp/*.log /tmp/*.txt 2>/dev/null | wc -l
du -sh /tmp 2>/dev/null
echo "-- karantina WSL"
du -sh /home/xsar/_karantina_20261116 2>/dev/null || echo "(none)"
echo "-- build artifacts (tidak dihapus)"
du -sh /home/xsar/ns-3.42/cmake-cache /home/xsar/ns-3.42/build 2>/dev/null
