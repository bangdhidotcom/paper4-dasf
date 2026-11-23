#!/usr/bin/env bash
# Bukti redundansi: bandingkan logika pemilihan forwarder EEDBR / IDBR / SDBR / PDBR / QDBR.
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
for p in eedbr idbr sdbr pdbr qdbr dbr-sa; do
  echo "================== $p: fungsi prioritas / holding time =================="
  grep -nE 'double delay|delay =|delay=|priority|Priority|CalDelay|holdingTime|Holding' "$M/aqua-sim-routing-$p.cc" | head -14
  echo "--- blok perhitungan ---"
  awk '/delay *=|priority *=/ {print NR": "$0}' "$M/aqua-sim-routing-$p.cc" | head -8
  echo
done
