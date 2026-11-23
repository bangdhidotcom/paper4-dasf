#!/usr/bin/env bash
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-vbva.cc
echo "== timers / schedules =="
grep -n -E 'Simulator::Schedule|Timer|StartBeacons|HELLO|Measure|Shift|SendPkt|Backpressure|EXPENSION' "$F" | head -120
