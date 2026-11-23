#!/usr/bin/env bash
# NS_LOG env-var (bukan CLI): hitung trigger fallback per skenario.
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/lg2
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  L=/tmp/lg2/${V}.log
  NS_LOG="AquaSimDASF=info" "$BIN" --protocol=DASF --density=SPARSE --voidType=$V \
      --seed=1 --simTime=100 --outputFile=/tmp/lg2/${V}.json > "$L" 2>&1
  printf '%-12s trigger=%-5s sector_reject=%-5s budget_spent=%-5s\n' "$V" \
    "$(grep -ac 'void (class=' "$L" || true)" \
    "$(grep -ac 'outside void-exit sector' "$L" || true)" \
    "$(grep -ac 'recovery budget spent' "$L" || true)"
done
