#!/usr/bin/env bash
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
export NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
export MATRIX_DIR=${MATRIX_DIR:-$HOME/matrix4}
BIN="$NS3_DIR/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"
P=$1; D=$2; V=$3; S=$4
OUT="$MATRIX_DIR/$D/$V/${P}_${S}.json"
mkdir -p "$(dirname "$OUT")"
if [ -s "$OUT" ]; then
  python3 - "$OUT" <<'PY' >/dev/null 2>&1
import json,sys
json.load(open(sys.argv[1]))
PY
  if [ $? -eq 0 ]; then exit 0; fi
fi
rm -f "$OUT"
timeout 2400 "$BIN" --protocol=$P --density=$D --voidType=$V --seed=$S \
  --simTime=100 --outputFile="$OUT" >/dev/null 2>&1
rc=$?
ok=0
if [ $rc -eq 0 ] && [ -s "$OUT" ]; then
  python3 - "$OUT" <<'PY' >/dev/null 2>&1
import json,sys
json.load(open(sys.argv[1]))
PY
  [ $? -eq 0 ] && ok=1
fi
echo "$P $D $V $S rc=$rc ok=$ok"
if [ "$ok" -ne 1 ]; then echo "$P $D $V $S rc=$rc" >> "$MATRIX_DIR/failures.txt"; fi
