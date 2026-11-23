#!/usr/bin/env bash
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
for p in eedbr idbr sdbr dbr-sa; do
  echo "================ $p ================"
  echo "-- senderDepth assignment --"
  grep -nE 'm_senderDepth *=|SetSenderDepth' "$M/aqua-sim-routing-$p.cc"
  echo "-- eligibility --"
  sed -n "/bool AquaSim.*::IsEligibleForwarder/,/^}/p" "$M/aqua-sim-routing-$p.cc" | grep -nE 'myDepth|senderDepth|return'
  echo "-- holding formula --"
  sed -n "/::CalculateHoldingTime/,/^}/p" "$M/aqua-sim-routing-$p.cc" | grep -nE 'depthDiff|return|energy'
  echo
done
