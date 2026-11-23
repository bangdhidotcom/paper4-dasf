#!/usr/bin/env bash
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
echo "===== EEDBR IsEligibleForwarder ====="
sed -n '/bool AquaSimEEDBR::IsEligibleForwarder/,/^}/p' "$M/aqua-sim-routing-eedbr.cc"
echo
echo "===== EEDBR HoldingTimerExpire (siapa kirim) ====="
sed -n '/void AquaSimEEDBR::HoldingTimerExpire/,/^}/p' "$M/aqua-sim-routing-eedbr.cc"
echo
echo "===== EEDBR RecalculateDelay / update ====="
sed -n '/RecalculateDelay\|UpdateHoldingTime/,/^}/p' "$M/aqua-sim-routing-eedbr.cc" | head -50
