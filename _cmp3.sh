#!/usr/bin/env bash
# Bukti bug: T_h = 0 untuk semua forwarder layak -> kirim serentak.
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
BIN="$NS3_DIR/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"
mkdir -p /tmp/cmp
printf '%-8s %-12s %7s %8s %9s %9s %9s\n' PROTO VOID PDR DELAY_MS DTX HOP E_J
for P in DBR EEDBR IDBR SDBR DASF; do
  for V in NO_VOID SMALL_VOID; do
    F="/tmp/cmp/${P}_${V}.json"; rm -f "$F"
    "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=1 \
           --simTime=100 --outputFile="$F" >/dev/null 2>&1
    python3 - "$P" "$V" "$F" <<'PY'
import json,sys
p,v,f=sys.argv[1:4]
try: d=json.load(open(f))['metrics']
except Exception as e: print(p,v,"FAIL"); raise SystemExit
print("%-8s %-12s %6.1f%% %8.0f %9.2f %9.2f %9.1f" % (
 p,v,d['pdr']*100,d['avgDelayMs'],d['txPerDelivered'],d['avgHops'],d['totalEnergyJ']))
PY
  done
done
