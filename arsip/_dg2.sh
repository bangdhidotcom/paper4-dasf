#!/usr/bin/env bash
# Diagnosa unicast: NS_LOG level INFO (bukan debug, debug < info di ns-3).
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
V=${V:-NO_VOID}
OUT=/tmp/di.json
LOG=/tmp/di.log
rm -f "$OUT" "$LOG"
NS_LOG="AquaSimDASF=info" "$BIN" --protocol=DASF --density=SPARSE --voidType="$V" \
  --seed=1 --simTime=100 --outputFile="$OUT" >/dev/null 2>"$LOG"
echo "=== metrics ($V) ==="
grep -E '"(generated|delivered|pdr|dataTx|avgHops)"' "$OUT" | tr -d ' ' | tr '\n' ' '; echo
echo "=== funnel (INFO) ==="
for p in "Forwarding (depth" "unicast to " "unicast first hop" "delivered to sink" \
         "entering fallback" "no forwarder available" "Activating FALLBACK" "recovery budget"; do
  printf '%-26s %6s\n' "$p" "$(grep -ac -- "$p" "$LOG")"
done
echo "=== apakah sink pernah jadi tujuan unicast? (nextHop = addr sink) ==="
grep -a "unicast to " "$LOG" | sed -E 's/.*unicast to ([0-9]+) .*/\1/' | sort -n | uniq -c | sort -rn | head -5
echo "=== jumlah node yang beacon ==="
grep -ac "Sending beacon" "$LOG"
