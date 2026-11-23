#!/usr/bin/env bash
# Resume paired run for density-jitter variant: skip existing files.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/pair
for V in SMALL_VOID; do
  for S in $(seq 1 10); do
    for P in DBR DASF; do
      f=/tmp/pair/${V}_${P}_${S}.json
      if [ -s "$f" ]; then continue; fi
      echo "run $V $P $S"
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile=$f >/dev/null 2>&1
    done
  done
done
