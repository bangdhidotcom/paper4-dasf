#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/pair
for V in LARGE_VOID; do
  rm -f /tmp/pair/${V}_*.json
  for S in $(seq 1 10); do
    for P in DBR DASF; do
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile=/tmp/pair/${V}_${P}_${S}.json >/dev/null 2>&1
    done
  done
done
