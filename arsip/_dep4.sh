#!/usr/bin/env bash
# Siapa yang menyebut protokol yang akan dipangkas (di luar file protokol itu sendiri).
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng
echo "=== nama kelas yang disebut di luar model/aqua-sim-routing-<x>.* ==="
for sym in AquaSimVBF AquaSimHHVBF AquaSimVAPR AquaSimVBVA AquaSimDDBR AquaSimRoutingStatic \
           AquaSimRoutingDynamic AquaSimFloodingRouting AquaSimDDOS AquaSimRoutingDummy; do
  echo "-- $sym"
  grep -rn --include=*.cc --include=*.h "$sym" "$S/model" "$S/helper" "$S/test" "$S/examples" 2>/dev/null \
    | grep -v "/aqua-sim-routing-\(vbf\|hhvbf\|vapr\|vbva\|ddbr\|static\|dynamic\|flooding\|ddos\|dummy\)\." \
    | sed 's/^/     /'
done
echo
echo "=== aqua-sim.h: daftar header yang diekspor ==="
grep -n "routing" "$S/model/aqua-sim.h"
