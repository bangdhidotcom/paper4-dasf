#!/usr/bin/env bash
# Siapa yang meng-include header protokol mana (untuk memangkas protokol tak terpakai).
cd /home/xsar/ns-3.42/src/aqua-sim-ng || exit 1
for f in aqua-sim-routing-vbf aqua-sim-routing-hhvbf aqua-sim-routing-vapr \
         aqua-sim-routing-vbva aqua-sim-routing-ddbr aqua-sim-routing-dummy \
         aqua-sim-routing-dynamic aqua-sim-routing-static aqua-sim-routing-flooding \
         aqua-sim-routing-buffer aqua-sim-routing-ddos aqua-sim-attack-model \
         aqua-sim-routing-pdbr aqua-sim-routing-qdbr; do
  echo "-- $f"
  grep -rln --include=*.cc --include=*.h "$f.h" . | sed 's/^/     /'
done
echo
echo "=== examples referencing protocols ==="
grep -rl --include=*.cc "AquaSimVBF\|AquaSimVAPR\|AquaSimHHVBF" examples/ helper/ test/ 2>/dev/null
echo
echo "=== model dir file list ==="
ls model/*.cc | wc -l
