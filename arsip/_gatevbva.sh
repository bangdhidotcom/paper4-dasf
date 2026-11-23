#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  echo "RUN VBVA $V"
  timeout 300 "$BIN" --protocol=VBVA --density=SPARSE --voidType=$V --seed=1 \
      --simTime=100 --outputFile=/tmp/gate5/VBVA_${V}.json > /tmp/gate5/VBVA_${V}.log 2>&1
  echo "exit=$? log=$(wc -c < /tmp/gate5/VBVA_${V}.log)"
  tail -5 /tmp/gate5/VBVA_${V}.log
done
