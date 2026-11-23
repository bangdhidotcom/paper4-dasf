#!/usr/bin/env bash
# Bandingkan protokol pada beberapa skenario void.
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
SIMTIME=${SIMTIME:-100}
PROTOS=${PROTOS:-"DBR DASF"}
VOIDS=${VOIDS:-"NO_VOID SMALL_VOID LARGE_VOID"}
DENS=${DENS:-SPARSE}
printf '%-8s %-12s %6s %6s %6s %9s %6s %5s\n' PROTO VOID GEN DEL PDR FBSHARE DTX HOP
for V in $VOIDS; do
  for P in $PROTOS; do
    OUT=/tmp/cmp_${P}_${V}.json
    rm -f "$OUT"
    "$BIN" --protocol="$P" --density="$DENS" --voidType="$V" --seed=1 \
           --simTime="$SIMTIME" --outputFile="$OUT" >/dev/null 2>&1
    python3 - "$P" "$V" "$OUT" <<'EOF'
import json,sys
p,v,path=sys.argv[1:4]
try: m=json.load(open(path))["metrics"]
except Exception: print(f"{p:<8} {v:<12} FAILED"); raise SystemExit
print(f"{p:<8} {v:<12} {m['generated']:6d} {m['delivered']:6d} {m['pdr']*100:5.1f}% "
      f"{m['fallbackSharePct']:8.1f}% {m['txPerDelivered']:6.2f} {m['avgHops']:5.2f}")
EOF
  done
done
