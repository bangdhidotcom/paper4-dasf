#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for P in DBR DASF; do
  "$BIN" --protocol=$P --density=SPARSE --voidType=NO_VOID --seed=1 \
         --simTime=100 --outputFile=/tmp/audit_${P}.json > /tmp/audit_${P}.log 2>&1
done
