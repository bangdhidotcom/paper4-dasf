#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  echo "RUN VBVA $V (stdout to /dev/null)"
  /usr/bin/time -f "wall=%e user=%U sys=%S" timeout 900 "$BIN" \
      --protocol=VBVA --density=SPARSE --voidType=$V --seed=1 \
      --simTime=100 --outputFile=/tmp/gate5/VBVA_${V}.json >/dev/null 2>/tmp/gate5/vbva_time.txt
  echo "exit=$? $(cat /tmp/gate5/vbva_time.txt | tail -1)"
done
