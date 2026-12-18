#!/usr/bin/env bash
# Buktikan field "protocol" di JSON output = DGSF.
set -u
cd /home/xsar/ns-3.42 || exit 1
BIN=build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
OUT=/tmp/proto_check.json
rm -f "$OUT"
"$BIN" --protocol=DGSF --density=SPARSE --voidType=NO_VOID --seed=1 \
       --simTime=5 --outputFile="$OUT" > /tmp/proto_check.log 2>&1
echo "rc=$?"
grep -o '"protocol"[: ]*"[^"]*"' "$OUT" 2>/dev/null || grep -io 'protocol.\{0,20\}' "$OUT" 2>/dev/null || echo "JSON tidak ada / field tak ditemukan"
