#!/usr/bin/env bash
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng
echo "===== DASF: source packet size (HandleSourcePacket) ====="
sed -n '560,600p' "$S/model/aqua-sim-routing-dasf.cc"
echo
echo "===== AquaSimNetDevice::SendDown: apa yang dilakukan ke ash size ====="
grep -nE 'SendDown' -A40 "$S/model/aqua-sim-net-device.cc" | sed -n '1,80p'
