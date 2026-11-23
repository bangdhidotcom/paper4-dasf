#!/usr/bin/env bash
# Baseline DBR vs DASF: PDR, delay, energi, dtx. 3 skenario void, seed 1.
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
BIN="$NS3_DIR/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"
mkdir -p /tmp/base
printf '%-6s %-12s %8s %8s %10s %10s %9s %7s\n' PROTO VOID PDR DELAY_MS E_J EpD_J DTX FB%
for P in DBR DASF; do
  for V in NO_VOID SMALL_VOID LARGE_VOID; do
    F="/tmp/base/${P}_${V}.json"; rm -f "$F"
    "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=1 \
           --simTime=100 --outputFile="$F" >/dev/null 2>&1
    python3 - "$P" "$V" "$F" <<'PY'
import json,sys
p,v,f=sys.argv[1],sys.argv[2],sys.argv[3]
try:
    d=json.load(open(f))['metrics']
except Exception as e:
    print(p,v,"FAIL",e); raise SystemExit
print("%-6s %-12s %7.1f%% %8.0f %10.1f %10.4f %9.2f %6.1f" % (
 p,v,d['pdr']*100,d['avgDelayMs'],d['totalEnergyJ'],d['energyPerDeliveredJ'],
 d['txPerDelivered'],d['fallbackSharePct']))
PY
  done
done
