#!/usr/bin/env bash
# VBVA: apa itu, butuh apa, bisa jalan di harness kita?
set -u
Q=/home/xsar/_karantina_proto_20261117
U=$Q/upstream_ref

echo "###### VBVA: komentar desain ######"
grep -nE '^\s*\*|//' "$U/aqua-sim-routing-vbva.cc" | sed -n '1,40p'

echo
echo "###### VBVA: atribut ######"
grep -nE 'AddAttribute' -A3 "$U/aqua-sim-routing-vbva.cc" | head -60

echo
echo "###### VBVA: enum / mode ######"
grep -nE 'enum|MODE|VBVA_' "$Q/model/aqua-sim-routing-vbva.h" | head -30

echo
echo "###### VBVA: dependency khusus ######"
grep -nE 'PT_UWVB|AquaSimGoal|GetMac\(\)|GetTransRange|m_targetPos|PktRecvCount' "$Q/model/aqua-sim-routing-vbva.cc" | head -20

echo
echo "###### VBF: dependency khusus ######"
grep -nE 'PT_UWVB|AquaSimGoal|GetMac\(\)|m_targetPos|SetTargetPos' "$Q/model/aqua-sim-routing-vbf.cc" | head -20
