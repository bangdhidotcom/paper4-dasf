#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  NS_LOG="AquaSimDASF=info|debug" "$BIN" --protocol=DASF --density=SPARSE \
      --voidType="$V" --seed=1 --simTime=100 \
      --outputFile="/tmp/vis2_${V}.json" > "/tmp/vis2_${V}.log" 2>&1
done
