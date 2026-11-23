#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  NS_LOG="AquaSimDASF=info" "$BIN" --protocol=DASF --density=SPARSE \
      --voidType="$V" --seed=1 --simTime=100 \
      --outputFile="/tmp/ide1_${V}.json" > "/tmp/ide1_${V}.log" 2>&1
  printf '%-12s trigger=%-5s refuted=%-5s confirmed=%s\n' "$V" \
    "$(grep -ac 'DASF TRIGGER' /tmp/ide1_${V}.log || true)" \
    "$(grep -ac 'VOID-REFUTED' /tmp/ide1_${V}.log || true)" \
    "$(grep -ac 'VOID-CONFIRMED' /tmp/ide1_${V}.log || true)"
done
