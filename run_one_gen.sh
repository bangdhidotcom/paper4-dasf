#!/usr/bin/env bash
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
export NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
export GEN_DIR=${GEN_DIR:-/mnt/e/paper-4/research/ws_results/generalization}
BIN="$NS3_DIR/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"
CID=$1; RANGE=$2; RADIUS=$3; DENSITY=$4; P=$5; S=$6
if [ "$RADIUS" = "0" ]; then V=NO_VOID; else V=SMALL_VOID; fi
OUT="$GEN_DIR/${CID}_R${RANGE}_V${RADIUS}_${DENSITY}/${P}_${S}.json"
mkdir -p "$(dirname "$OUT")"
valid=0
if [ -s "$OUT" ]; then
  python3 - "$OUT" "$RANGE" <<'PY' >/dev/null 2>&1
import json,sys
d=json.load(open(sys.argv[1]))
assert abs(d['topology']['transmissionRangeM']-float(sys.argv[2]))<1e-9
PY
  [ $? -eq 0 ] && valid=1
fi
[ "$valid" -eq 1 ] && exit 0
rm -f "$OUT"
timeout 3000 "$BIN" --protocol=$P --density=$DENSITY --voidType=$V --seed=$S \
  --simTime=100 --transRange=$RANGE --voidRadius=$RADIUS --outputFile="$OUT" \
  >/dev/null 2>&1
rc=$?
ok=0
if [ $rc -eq 0 ] && [ -s "$OUT" ]; then
  python3 - "$OUT" "$RANGE" <<'PY' >/dev/null 2>&1
import json,sys
d=json.load(open(sys.argv[1]))
assert abs(d['topology']['transmissionRangeM']-float(sys.argv[2]))<1e-9
PY
  [ $? -eq 0 ] && ok=1
fi
echo "$CID R$RANGE V$RADIUS $DENSITY $P s$S rc=$rc ok=$ok"
if [ "$ok" -ne 1 ]; then echo "$CID R$RANGE V$RADIUS $DENSITY $P s$S rc=$rc" >> "$GEN_DIR/failures.txt"; fi
