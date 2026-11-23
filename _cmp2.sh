#!/usr/bin/env bash
# DBR vs DASF pada 3 skenario void, SPARSE.
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
BIN="$NS3_DIR/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"
SIMTIME=${SIMTIME:-100}
SEED=${SEED:-1}
DENS=${DENS:-SPARSE}
OUTD=/tmp/cmp2
mkdir -p "$OUTD"
printf '%-7s %-12s %6s %6s %7s %8s %7s %6s\n' PROTO VOID GEN DEL PDR FBSHARE DTX HOP
for V in ${VOIDS:-NO_VOID SMALL_VOID LARGE_VOID}; do
  for P in ${PROTOS:-DBR DASF}; do
    F="$OUTD/${P}_${V}.json"
    rm -f "$F"
    "$BIN" --protocol="$P" --density="$DENS" --voidType="$V" --seed="$SEED" \
           --simTime="$SIMTIME" --outputFile="$F" >/dev/null 2>&1
    python3 "$RESEARCH_DIR/_row.py" "$P" "$V" "$F"
  done
done
