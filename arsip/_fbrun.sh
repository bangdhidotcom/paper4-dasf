#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  NS_LOG="AquaSimDASF=info" "$BIN" --protocol=DASF --density=SPARSE \
      --voidType="$V" --seed=1 --simTime=100 \
      --outputFile="/tmp/trigpos/fb_${V}.json" > "/tmp/trigpos/fb_${V}.log" 2>&1
  n=$(grep -ac 'DASF FALLBACK: Processing' "/tmp/trigpos/fb_${V}.log" || true)
  printf '%-12s receivers=%s\n' "$V" "$n"
done
