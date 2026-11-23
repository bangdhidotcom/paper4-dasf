#!/usr/bin/env bash
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng
echo "===== AquaSimPtTag: ptype yang dikenal ====="
grep -nE 'PT_[A-Z]+' "$S/model/aqua-sim-pt-tag.h" | head -30
echo
echo "===== BroadcastMac: apakah filter ptype? ====="
grep -nE 'PT_|GetPacketType|switch|case ' "$S/model/aqua-sim-mac-broadcast.cc" | head -30
echo
echo "===== Routing::Recv: dispatch ptype -> handler ====="
grep -nE 'PT_|case |switch' "$S/model/aqua-sim-routing.cc" | head -40
