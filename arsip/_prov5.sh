#!/usr/bin/env bash
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
for p in eedbr idbr sdbr dbr-sa pdbr qdbr; do
  echo "===== aqua-sim-routing-$p.h (14 baris) ====="
  sed -n '1,14p' "$M/aqua-sim-routing-$p.h"
  echo
done
echo "===== cari string referensi di semua header ====="
grep -hinE 'doi|ieee|journal|conference|http' "$M"/aqua-sim-routing-{eedbr,idbr,sdbr,dbr-sa,pdbr,qdbr}.h | head -20
