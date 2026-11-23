#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for T in 10 20 40; do
  /usr/bin/time -f 'wall=%e' timeout 300 "$BIN" --protocol=VBVA --density=SPARSE \
    --voidType=NO_VOID --seed=1 --simTime=$T --outputFile=/tmp/gate5/VBVA_t${T}.json \
    >/dev/null 2>/tmp/gate5/t${T}.txt
  echo "T=$T exit=$? $(cat /tmp/gate5/t${T}.txt | tail -1)"
done
