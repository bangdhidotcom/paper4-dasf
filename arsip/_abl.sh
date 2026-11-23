#!/usr/bin/env bash
# Ablation: fallback ON vs OFF, 3 void, seed 1.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/abl
printf '%-12s %-10s %7s %8s %8s %9s %7s\n' VOID FALLBACK PDR DELAY_MS HOP DTX E_J
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  for MODE in on off; do
    F="/tmp/abl/${V}_${MODE}.json"; rm -f "$F"
    EXTRA=""
    [ "$MODE" = "off" ] && EXTRA="--noFallback"
    "$BIN" --protocol=DASF --density=SPARSE --voidType=$V --seed=1 \
           --simTime=100 --outputFile="$F" $EXTRA >/dev/null 2>&1
    python3 - "$V" "$MODE" "$F" <<'PY'
import json,sys
v,m,f=sys.argv[1:4]
try: d=json.load(open(f))['metrics']
except Exception: print(v,m,"FAIL"); raise SystemExit
print("%-12s %-10s %6.1f%% %8.0f %8.2f %9.2f %7.1f" % (
 v,m,d['pdr']*100,d['avgDelayMs'],d['avgHops'],d['txPerDelivered'],d['totalEnergyJ']))
PY
  done
done
