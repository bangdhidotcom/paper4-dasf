#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/gatevbf
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  F=/tmp/gatevbf/VBF_${V}.json
  timeout 300 "$BIN" --protocol=VBF --density=SPARSE --voidType=$V --seed=1 \
    --simTime=100 --outputFile="$F" >/dev/null 2>&1
  echo -n "VBF $V exit=$? "
  python3 - "$V" "$F" <<'PY'
import json,sys
v,f=sys.argv[1:3]
m=json.load(open(f))['metrics']
print("PDR=%.1f%% delay=%.0fms hop=%.2f dtx=%.1f gen=%d del=%d" % (
  m['pdr']*100,m['avgDelayMs'],m['avgHops'],m['txPerDelivered'],m['generated'],m['delivered']))
PY
done
