#!/usr/bin/env bash
# DBR vs DASF, 3 void, dengan fallback share + ukuran paket.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/v2
printf '%-6s %-12s %7s %8s %8s %9s %7s %7s\n' PROTO VOID PDR DELAY_MS HOP DTX E_J FB%
for P in DBR DASF; do
  for V in NO_VOID SMALL_VOID LARGE_VOID; do
    F="/tmp/v2/${P}_${V}.json"; rm -f "$F"
    "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=1 \
           --simTime=100 --outputFile="$F" >/dev/null 2>&1
    python3 - "$P" "$V" "$F" <<'PY'
import json,sys
p,v,f=sys.argv[1:4]
try: d=json.load(open(f))['metrics']
except Exception: print(p,v,"FAIL"); raise SystemExit
print("%-6s %-12s %6.1f%% %8.0f %8.2f %9.2f %7.1f %6.1f" % (
 p,v,d['pdr']*100,d['avgDelayMs'],d['avgHops'],d['txPerDelivered'],
 d['totalEnergyJ'],d['fallbackSharePct']))
PY
  done
done
