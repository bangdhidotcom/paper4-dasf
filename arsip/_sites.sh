#!/usr/bin/env bash
set -u
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc
for L in 575 740 848 1040 1452; do
  echo "=========== sekitar baris $L ==========="
  sed -n "${L},$((L+14))p" "$F"
  echo
done
echo "=========== CalcTxTime ==========="
grep -n 'CalcTxTime' -A6 /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-phy.cc | head -20
