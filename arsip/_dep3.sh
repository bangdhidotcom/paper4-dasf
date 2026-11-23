#!/usr/bin/env bash
# Apa protokol routing yang dipakai tiap example (sebelum memangkas).
set -u
E=/home/xsar/ns-3.42/src/aqua-sim-ng/examples
for f in "$E"/*.cc; do
  b=$(basename "$f")
  p=$(grep -oE 'ns3::(AquaSim[A-Za-z]+)' "$f" | sort -u | tr '\n' ' ')
  echo "$b :: $p"
done
