#!/usr/bin/env bash
# Apa itu VBVA (menurut kode upstream) + apa yang dibutuhkan VBF/VBVA agar jalan.
set -u
Q=/home/xsar/_karantina_proto_20261117
U="$Q/upstream_ref"
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model

echo "###### VBVA: komentar desain di kepala file ######"
sed -n '18,60p' "$U/aqua-sim-routing-vbva.cc" 2>/dev/null

echo
echo "###### VBVA: atribut & mode ######"
grep -nE 'AddAttribute|SetMode|MODE_|enum ' "$U/aqua-sim-routing-vbva.cc" 2>/dev/null | head -30

echo
echo "###### VBVA: include (butuh buffer?) ######"
sed -n '1,40p' "$Q/model/aqua-sim-routing-vbva.h" 2>/dev/null | grep -nE '#include|class '

echo
echo "###### VBVA: paper rujukan (cari di header/komentar) ######"
grep -inE 'vbva|void|reference|http|ieee|doi' "$Q/model/aqua-sim-routing-vbva.h" 2>/dev/null | head -12

echo
echo "###### VBF: atribut wajib ######"
grep -nE 'AddAttribute' -A 2 "$M/aqua-sim-routing-vbf.h" 2>/dev/null | head -20
grep -nE 'AddAttribute' -A 2 "$Q/model/aqua-sim-routing-vbf.h" 2>/dev/null | head -20

echo
echo "###### VBF: apakah butuh PT_UWVB / MAC khusus? ######"
grep -nE 'PT_UWVB|AquaSimGoal|NumForwards|SetNumForwards' "$Q/model/aqua-sim-routing-vbf.cc" 2>/dev/null | head -12

echo
echo "###### VBVA: butuh MAC khusus? ######"
grep -nE 'PT_UWVB|AquaSimGoal|NumForwards|GetMac\(\)' "$Q/model/aqua-sim-routing-vbva.cc" 2>/dev/null | head -12
