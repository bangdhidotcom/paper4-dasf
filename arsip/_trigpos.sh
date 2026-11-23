#!/usr/bin/env bash
# Kumpulkan log trigger + posisi. Hiris untuk analisis offline.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/trigpos
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  L=/tmp/trigpos/${V}.log
  NS_LOG="AquaSimDASF=info" "$BIN" --protocol=DASF --density=SPARSE --voidType=$V \
      --seed=1 --simTime=100 --outputFile=/tmp/trigpos/${V}.json > "$L" 2>&1
  n=$(grep -ac 'DASF TRIGGER pos=' "$L" || true)
  printf '%-12s triggers=%s\n' "$V" "$n"
done
