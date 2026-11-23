#!/usr/bin/env bash
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-vbf.cc
echo "== VBF new packet =="
grep -n -B5 -A30 'GetNumForwards()==0\|NumForwards()==0\|new packet' "$F" | head -90
F2=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-vbva.cc
echo "== VBVA new packet =="
grep -n -B5 -A25 'GetNumForwards()==0' "$F2" | head -60
