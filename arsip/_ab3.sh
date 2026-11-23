#!/usr/bin/env bash
# DASF fallback ON vs OFF, 3 skenario void.
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/ab3
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  for M in on off; do
    F="/tmp/ab3/${M}_${V}.json"
    rm -f "$F"
    if [ "$M" = "off" ]; then EXTRA="--noFallback"; else EXTRA=""; fi
    "$BIN" --protocol=DASF --density=SPARSE --voidType="$V" --seed=1 \
           --simTime=100 --outputFile="$F" $EXTRA >/dev/null 2>&1
    printf '%-4s %-12s ' "$M" "$V"
    python3 /mnt/e/paper-4/research/_row.py DASF "$V" "$F"
  done
done
