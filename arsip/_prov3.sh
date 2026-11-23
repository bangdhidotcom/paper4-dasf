#!/usr/bin/env bash
# Header copyright lengkap untuk eedbr/idbr/sdbr/dbr-sa/pdbr/qdbr.
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
for p in eedbr idbr sdbr dbr-sa pdbr qdbr ddbr; do
  echo "=============================================="
  echo "== aqua-sim-routing-$p.cc"
  head -22 "$M/aqua-sim-routing-$p.cc"
done
