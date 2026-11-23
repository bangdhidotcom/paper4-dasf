#!/usr/bin/env bash
# Lanjutkan perbandingan berpasangan, lewati file yang sudah ada.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/pair
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  for S in $(seq 1 10); do
    for P in DBR DASF; do
      F="/tmp/pair/${V}_${P}_${S}.json"
      if [ -s "$F" ]; then continue; fi
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile="$F" >/dev/null 2>&1
    done
  done
  echo "$V done: $(ls /tmp/pair/${V}_*.json 2>/dev/null | wc -l)/20"
done
