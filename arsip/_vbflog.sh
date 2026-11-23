#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
NS_LOG='AquaSimVBF=info' "$BIN" --protocol=VBF --density=SPARSE \
  --voidType=NO_VOID --seed=1 --simTime=20 \
  --outputFile=/tmp/gate5/VBF_log.json > /tmp/gate5/VBF_log.txt 2>&1
echo "bytes=$(wc -c < /tmp/gate5/VBF_log.txt)"
grep -a -m5 -i 'ERROR\|fatal\|warn\|drop' /tmp/gate5/VBF_log.txt || true
