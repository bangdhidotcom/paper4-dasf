#!/usr/bin/env bash
set -u
D=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc
echo "===== SEMUA ATRIBUT DASF (nama + default) ====="
grep -nE '\.AddAttribute' -A3 "$D" | grep -E 'AddAttribute|DoubleValue|IntegerValue|BooleanValue|Vector3DValue|UintegerValue' | sed 's/^ *//' 
echo
echo "===== GetVoidParams ====="
sed -n '/VoidParams AquaSimDASF::GetVoidParams/,/^}/p' "$D"
echo
echo "===== DASFHeader field ====="
grep -nE 'm_[a-zA-Z]+;' /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h | sed -n '1,60p'
