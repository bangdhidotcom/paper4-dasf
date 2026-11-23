#!/usr/bin/env bash
# Sumbu ukur tiap protokol: mekanisme unik apa yang diuji.
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
for p in eedbr idbr sdbr dbr-sa pdbr qdbr; do
  echo "===================== $p ====================="
  echo "-- atribut --"
  grep -nE 'AddAttribute' -A3 "$M/aqua-sim-routing-$p.cc" | grep -E 'AddAttribute|Value\(' | head -16
  echo "-- konstanta / define --"
  grep -nE '^#define|static constexpr|const double' "$M/aqua-sim-routing-$p.cc" | head -14
  echo "-- sinyal routing: apa yang dipakai memilih forwarder --"
  grep -nE 'Energy|depth|Depth|hopCount|HopCount|distance|Distance|progress|Progress|quality|Quality|linkQuality|sinr|SINR' "$M/aqua-sim-routing-$p.h" | head -16
  echo
done
