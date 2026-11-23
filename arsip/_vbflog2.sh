#!/usr/bin/env bash
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
NS_LOG='AquaSimVBF=info' "$BIN" --protocol=VBF --density=SPARSE \
  --voidType=NO_VOID --seed=1 --simTime=20 --vbfWidth=500 \
  --outputFile=/tmp/gate5/VBF_w500_log.json > /tmp/gate5/VBF_w500_log.txt 2>&1
python3 - <<'PY'
d=open('/tmp/gate5/VBF_w500_log.txt','rb').read().decode('utf-8','replace')
for pat in ('AS_DATA','DROP','FORWARD','SEND','sink','Sink','Target','target'):
 print(pat, d.count(pat))
PY
grep -a -m8 'DROP' /tmp/gate5/VBF_w500_log.txt || true
