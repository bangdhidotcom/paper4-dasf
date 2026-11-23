#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
NS_LOG="AquaSimDASF=info" "$BIN" --protocol=DASF --density=SPARSE \
    --voidType=LARGE_VOID --seed=1 --simTime=100 \
    --outputFile=/tmp/l24.json > /tmp/l24.log 2>&1
printf 'bytes=%s L24=%s\n' "$(wc -c < /tmp/l24.log)" \
    "$(grep -ac 'DASF L24' /tmp/l24.log || true)"
