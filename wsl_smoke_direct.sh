#!/usr/bin/env bash
# (1) Pembanding: ./ns3 run target netral. (2) Smoke 4 protokol via binari langsung.
set -u
cd /home/xsar/ns-3.42 || exit 1

echo "=== (1) ./ns3 run bench-scheduler (netral) ==="
timeout 60 ./ns3 run bench-scheduler > /tmp/neutral.out 2>&1
echo "rc=$? baris=$(wc -l < /tmp/neutral.out)"
head -5 /tmp/neutral.out

echo ""
echo "=== (2) Smoke 4 protokol via binari langsung ==="
BIN=build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
OUT=/tmp/smoke_direct
mkdir -p $OUT
pass=0; fail=0
for proto in DBR EEDBR VBF DGSF; do
  rm -f $OUT/$proto.json
  timeout 300 "$BIN" --protocol=$proto --density=SPARSE --voidType=NO_VOID \
      --seed=1 --simTime=30 --outputFile=$OUT/$proto.json > $OUT/$proto.log 2>&1
  rc=$?
  if [ $rc -ne 0 ] || [ ! -s $OUT/$proto.json ]; then
    echo "$proto  GAGAL rc=$rc json=$(ls -la $OUT/$proto.json 2>&1 | tail -1)"
    fail=$((fail+1))
    continue
  fi
  # sanity python
  res=$(python3 - "$OUT/$proto.json" <<'PY'
import json, sys
try:
    m = json.load(open(sys.argv[1]))["metrics"]
except Exception as e:
    print("JSON_ERROR", e); sys.exit(1)
g, d, p = m.get("generated",0), m.get("delivered",0), m.get("pdr",0.0)
errs = []
if g <= 0: errs.append("generated==0")
if d < 0 or d > g: errs.append("delivered out of range")
if not (0.0 <= p <= 1.0): errs.append("pdr out of [0,1]")
if m.get("totalEnergyJ",0) <= 0: errs.append("energy==0")
print("OK gen=%d dlv=%d pdr=%.3f proto=%s" % (g, d, p, m.get("protocol","?")) if not errs else "ERR " + ";".join(errs))
sys.exit(0 if not errs else 1)
PY
)
  if [ $? -eq 0 ]; then
    echo "$proto  $res"
    pass=$((pass+1))
  else
    echo "$proto  GAGAL: $res"
    fail=$((fail+1))
  fi
done
echo "================================"
echo "HASIL: $pass lulus / $fail gagal"
