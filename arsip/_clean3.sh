#!/usr/bin/env bash
# FASE 2 — sisakan hanya 8 protokol yang benar-benar diuji.
# Komparator: DBR, EEDBR, IDBR, SDBR, DBR-SA, PDBR, QDBR + DASF.
# Sisanya (VBF/HH-VBF/VAPR/VBVA/DDBR/dynamic/static/flooding/ddos/dummy)
# dipindah ke karantina WSL agar bisa dipulihkan.
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng
Q=/home/xsar/_karantina_proto_20261117
mkdir -p "$Q/model" "$Q/examples"

echo "===== A. protokol routing dibuang ====="
for p in vbf hhvbf vapr vbva ddbr dynamic static flooding ddos dummy; do
  for ext in h cc; do
    f="$S/model/aqua-sim-routing-$p.$ext"
    if [ -e "$f" ]; then mv "$f" "$Q/model/"; echo "  moved aqua-sim-routing-$p.$ext"; fi
  done
done

echo
echo "===== B. example yang hanya memakai protokol di atas ====="
for e in VBF.cc GOAL_string.cc vapr_vbf_style.cc ddos.cc floodMac.cc floodtest.cc \
         aloha_grid_test.cc bMAC.cc broadcastMAC_example.cc jmac_test.cc \
         libra_grid_test.cc sfama_grid_test.cc trumac_test.cc; do
  [ -e "$S/examples/$e" ] && { mv "$S/examples/$e" "$Q/examples/"; echo "  moved $e"; }
done

echo
echo "===== C. sisa model routing ====="
ls "$S/model"/aqua-sim-routing-*.h | sed 's|.*/||'
echo
echo "===== D. sisa example ====="
ls "$S/examples"
echo
echo "===== E. karantina ====="
find "$Q" -type f | wc -l
