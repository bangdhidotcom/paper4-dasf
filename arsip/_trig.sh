#!/usr/bin/env bash
# Hitung berapa kali trigger fallback menyala di NO_VOID (harusnya 0).
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/lg
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  L=/tmp/lg/${V}.log
  "$BIN" --protocol=DASF --density=SPARSE --voidType=$V --seed=1 --simTime=100 \
         --outputFile=/tmp/lg/${V}.json --ns3::LogComponentEnable=AquaSimDASF=info \
         > "$L" 2>&1
  trig=$(grep -ac 'void (class=' "$L" || true)
  rec=$(grep -ac 'recovery budget spent' "$L" || true)
  print_hi=$(grep -ac 'outside void-exit sector' "$L" || true)
  printf '%-12s trigger_fallback=%-5s sector_reject=%-5s\n' "$V" "$trig" "$print_hi"
done
