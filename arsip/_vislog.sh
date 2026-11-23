#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  NS_LOG="AquaSimDASF=debug" "$BIN" --protocol=DASF --density=SPARSE \
      --voidType="$V" --seed=1 --simTime=100 \
      --outputFile="/tmp/vis_${V}.json" > "/tmp/vis_${V}.log" 2>&1
  printf '%-12s loopdrop=%-6s fb_proc=%s\n' "$V" \
    "$(grep -ac 'visited-loop drop' /tmp/vis_${V}.log || true)" \
    "$(grep -ac 'DASF FALLBACK: Processing' /tmp/vis_${V}.log || true)"
done
