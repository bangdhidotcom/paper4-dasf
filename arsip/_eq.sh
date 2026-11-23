#!/usr/bin/env bash
# DASF normal mode harus setara DBR saat p=1.0 & tanpa penalti sektor (fallback off).
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/eq
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  F="/tmp/eq/dbr_${V}.json"; rm -f "$F"
  "$BIN" --protocol=DBR --density=SPARSE --voidType="$V" --seed=1 \
         --simTime=100 --outputFile="$F" >/dev/null 2>&1
  printf 'DBR        %-12s ' "$V"; python3 /mnt/e/paper-4/research/_row.py DBR "$V" "$F"
  for P in 1.0 0.9 0.7; do
    F="/tmp/eq/p${P}_${V}.json"; rm -f "$F"
    "$BIN" --protocol=DASF --density=SPARSE --voidType="$V" --seed=1 \
           --simTime=100 --outputFile="$F" --noFallback --pNormal="$P" >/dev/null 2>&1
    printf 'DASF-off p=%s %-12s ' "$P" "$V"
    python3 /mnt/e/paper-4/research/_row.py DASF "$V" "$F"
  done
done
