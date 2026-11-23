#!/usr/bin/env bash
# Cek apakah mac-goal benar-benar memakai simbol dari routing-vbf.h.
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
echo "=== simbol khas vbf.h yang dipakai mac-goal.cc ==="
for sym in AquaSimPktHashTable AquaSimDataHashTable vbf_neighborhood hash_entry AquaSimVBF SourceTable SinkTable PktTable VBHeader MAX_NEIGHBOR; do
  n=$(grep -c "\b$sym\b" "$M/aqua-sim-mac-goal.cc")
  echo "  $sym = $n"
done
echo
echo "=== file yang include routing-ddos.h ==="
grep -rln --include=*.cc --include=*.h "aqua-sim-routing-ddos.h" "$M" /home/xsar/ns-3.42/src/aqua-sim-ng/examples 2>/dev/null
echo
echo "=== attack-model.cc: apakah butuh ddos routing? ==="
grep -n "include\|DDoS\|Ddos" "$M/aqua-sim-attack-model.cc" | head -20
echo
echo "=== MAX_NEIGHBOR didefinisikan di mana ==="
grep -rn "define MAX_NEIGHBOR" "$M"/*.h
