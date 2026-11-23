#!/usr/bin/env bash
# Resume 30-seed paired density run; skip existing non-empty JSON.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
D=/tmp/pair30
mkdir -p "$D"
for V in SMALL_VOID LARGE_VOID; do
  for S in $(seq 1 30); do
    for P in DBR DASF; do
      f="$D/${V}_${P}_${S}.json"
      if [ -s "$f" ]; then continue; fi
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile="$f" >/dev/null 2>&1
    done
  done
  echo "done $V"
done
