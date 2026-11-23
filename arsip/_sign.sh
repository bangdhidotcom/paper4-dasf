#!/usr/bin/env bash
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
echo "===== EEDBR: di mana m_senderDepth di-set ====="
grep -nE 'SetSenderDepth|m_senderDepth *=' "$M/aqua-sim-routing-eedbr.cc"
echo
echo "===== EEDBR: blok set ====="
grep -nE 'SetSenderDepth' -B6 -A2 "$M/aqua-sim-routing-eedbr.cc" | head -40
echo
echo "===== SDBR / IDBR / DBR-SA: m_senderDepth di-set ====="
for p in sdbr idbr dbr-sa; do
  echo "--- $p ---"
  grep -nE 'SetSenderDepth' -B4 -A1 "$M/aqua-sim-routing-$p.cc" | head -20
done
