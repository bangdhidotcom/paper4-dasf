#!/usr/bin/env bash
# Isolasi: apakah normal-mode DASF bisa menyamai DBR kalau p=1.0 (tanpa backup offset)?
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/iso
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  for P in 1.0 0.7; do
    F="/tmp/iso/p${P}_${V}.json"; rm -f "$F"
    "$BIN" --protocol=DASF --density=SPARSE --voidType="$V" --seed=1 \
           --simTime=100 --outputFile="$F" --pNormal="$P" >/dev/null 2>&1
    printf 'p=%s %-12s ' "$P" "$V"; python3 /mnt/e/paper-4/research/_row.py DASF "$V" "$F"
  done
done
