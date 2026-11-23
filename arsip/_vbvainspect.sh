#!/usr/bin/env bash
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-vbva.cc
echo "== attributes =="
sed -n '460,490p' "$F"
echo "== PT_UWVBVA contexts =="
grep -n -B6 -A10 'PT_UWVBVA' "$F" | head -80
echo "== Recv start =="
grep -n 'AquaSimVBVA::Recv\|AquaSimVBVA::SendPkt' "$F" | head -20
