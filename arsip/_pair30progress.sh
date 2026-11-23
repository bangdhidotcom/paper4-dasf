#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
D=/tmp/pair30p
mkdir -p "$D"
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  rm -f "$D"/${V}_*.json
  for S in $(seq 1 30); do
    for P in DBR DASF; do
      echo "$BIN --protocol=$P --density=SPARSE --voidType=$V --seed=$S --simTime=100 --outputFile=$D/${V}_${P}_${S}.json"
    done
  done | xargs -P4 -I CMD bash -c CMD >/dev/null 2>&1
  echo "done $V"
done
