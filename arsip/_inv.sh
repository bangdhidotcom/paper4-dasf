#!/usr/bin/env bash
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model

echo "===== PDBR: routingFactor ====="
sed -n '320,345p' "$M/aqua-sim-routing-pdbr.cc"
echo
echo "===== PDBR: depthNorm definition ====="
grep -nE 'depthNorm|depthFactor|s_depth_N' "$M/aqua-sim-routing-pdbr.cc" | head -12
echo
echo "===== QDBR: q learning delay ====="
sed -n '330,348p' "$M/aqua-sim-routing-qdbr.cc"
echo
echo "===== DBR-SA ====="
sed -n '348,365p' "$M/aqua-sim-routing-dbr-sa.cc"
