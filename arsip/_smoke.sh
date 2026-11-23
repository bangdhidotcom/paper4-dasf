#!/usr/bin/env bash
# Smoke test cepat: jalankan binary langsung (tanpa ./ns3 wrapper).
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
OUT=/tmp/smoke
mkdir -p "$OUT"
SIMTIME=${SIMTIME:-100}
DENSITY=${DENSITY:-SPARSE}
VOID=${VOID:-NO_VOID}
SEED=${SEED:-1}

for P in DBR EEDBR IDBR SDBR DBR-SA PDBR QDBR DASF; do
  F="$OUT/${P}_${DENSITY}_${VOID}_s${SEED}.json"
  rm -f "$F"
  START=$(date +%s)
  "$BIN" --protocol="$P" --density="$DENSITY" --voidType="$VOID" \
         --seed="$SEED" --simTime="$SIMTIME" --outputFile="$F" \
         > "$OUT/${P}.stdout" 2> "$OUT/${P}.stderr"
  RC=$?
  END=$(date +%s)
  echo "=== $P (rc=$RC, $((END-START))s) ==="
  if [ -f "$F" ]; then
    grep -E '"(generated|delivered|pdr|avgDelayMs|avgHops|txPerDelivered|totalEnergyJ|fallbackSharePct)"' "$F" | tr -d ' ' | tr '\n' ' '
    echo
  else
    echo "NO JSON"
    tail -5 "$OUT/${P}.stderr"
  fi
done
