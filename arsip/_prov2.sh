#!/usr/bin/env bash
# Baca header copyright tiap file untuk memastikan provenance.
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
for p in eedbr idbr sdbr dbr-sa pdbr qdbr; do
  echo "=============================================="
  echo "aqua-sim-routing-$p.cc"
  sed -n '1,25p' "$M/aqua-sim-routing-$p.cc" | grep -iE 'copyright|author|university|UWSN|2016|2017|2018|2019|2020|2021|2022|2023|2024|2026' | head -6
done
