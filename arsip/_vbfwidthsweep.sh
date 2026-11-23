#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for W in 100 200 300 500; do
  timeout 200 "$BIN" --protocol=VBF --density=SPARSE --voidType=NO_VOID --seed=1 \
    --simTime=100 --vbfWidth=$W --outputFile=/tmp/gate5/VBF_w${W}.json >/dev/null 2>&1
  echo -n "VBF W=$W exit=$? "
  python3 -c "
import json,sys
try:
 m=json.load(open('/tmp/gate5/VBF_w${W}.json'))['metrics']
 print('PDR=%.1f%% delay=%.0f dtx=%.1f'%(m['pdr']*100,m['avgDelayMs'],m['txPerDelivered']))
except Exception as e: print('FAIL')
"
done
echo "VBVA W=300 T=10"
timeout 200 "$BIN" --protocol=VBVA --density=SPARSE --voidType=NO_VOID --seed=1 \
  --simTime=10 --vbfWidth=300 --outputFile=/tmp/gate5/VBVA_w300_t10.json >/dev/null 2>&1
echo "exit=$?"
