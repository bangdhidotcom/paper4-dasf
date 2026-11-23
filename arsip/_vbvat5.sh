#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
/usr/bin/time -f 'wall=%e' timeout 300 "$BIN" --protocol=VBVA --density=SPARSE \
  --voidType=NO_VOID --seed=1 --simTime=5 --outputFile=/tmp/gate5/VBVA_t5.json >/dev/null 2>/tmp/gate5/t5.txt
echo "exit=$? $(cat /tmp/gate5/t5.txt | tail -1)"
