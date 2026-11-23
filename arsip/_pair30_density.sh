#!/usr/bin/env bash
# Ide 3, 30-seed paired DBR vs DASF.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
D=/tmp/pair30
mkdir -p "$D"
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  rm -f "$D"/${V}_*.json
  for S in $(seq 1 30); do
    for P in DBR DASF; do
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile="$D/${V}_${P}_${S}.json" >/dev/null 2>&1
    done
  done
  echo "done $V"
done
