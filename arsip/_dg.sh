#!/usr/bin/env bash
# Funnel diagnosa mode normal DASF (unicast).
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
V=${V:-NO_VOID}
SIMTIME=${SIMTIME:-100}
OUT=/tmp/dg.json
LOG=/tmp/dg.log
rm -f "$OUT" "$LOG"
NS_LOG="AquaSimDASF=debug" "$BIN" --protocol=DASF --density=SPARSE --voidType="$V" \
  --seed=1 --simTime="$SIMTIME" --outputFile="$OUT" >/dev/null 2>"$LOG"
echo "=== metrics ($V) ==="
grep -E '"(generated|delivered|pdr|dataTx|fallbackSharePct|avgHops)"' "$OUT" | tr -d ' ' | tr '\n' ' '; echo
echo "=== funnel ==="
for p in "Not shallower" "overheard hop" "Duplicate (pktId" "Low energy" \
         "no forwarder available" "unicast to " "unicast first hop" \
         "Activating FALLBACK" "Packet delivered to sink" "forwarder available"; do
  printf '%-28s %6s\n' "$p" "$(grep -ac -- "$p" "$LOG")"
done
echo "=== sampel overheard (5) ==="
grep -a "overheard hop" "$LOG" | head -5
echo "=== sampel unicast (5) ==="
grep -a "unicast to" "$LOG" | head -5
