#!/usr/bin/env bash
# Bisa tidak VBF/VBVA dijalankan di harness kita? Cek API yang dibutuhkan.
set -u
Q=/home/xsar/_karantina_proto_20261117/model
H=/home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc

echo "###### atribut wajib VBF ######"
grep -nE 'AddAttribute' -A2 "$Q/aqua-sim-routing-vbf.cc" | grep -E 'AddAttribute|Value\(' | head -12

echo
echo "###### atribut wajib VBVA ######"
grep -nE 'AddAttribute' -A2 "$Q/aqua-sim-routing-vbva.cc" | grep -E 'AddAttribute|Value\(' | head -12

echo
echo "###### harness: apakah masih ada jejak VBF / TargetPos ######"
grep -nE 'VBF|vbf|VBVA|vbva|TargetPos' "$H" | head -20

echo
echo "###### harness SetRouting sekarang ######"
sed -n '/SetRouting/,/^}/p' "$H" | head -45
