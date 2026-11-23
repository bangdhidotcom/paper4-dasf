#!/usr/bin/env bash
# Kumpulkan fakta aktual untuk rewrite buku sakti: MAC, propagasi, trafik, densitas, konstanta DASF.
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng
H=$S/examples/uwsn-microbench.cc
D=$S/model/aqua-sim-routing-dasf.h

echo "########## 1. DENSITAS & GEOMETRI ##########"
grep -nE 'SPARSE|MEDIUM|DENSE|numSources|numRelays|areaX|areaY|areaZ' "$H" | head -40

echo
echo "########## 2. VOID GEOMETRI ##########"
grep -nE 'voidType|voidRadius|voidCenter|SMALL_VOID|LARGE_VOID|NO_VOID' "$H" | head -30

echo
echo "########## 3. TRAFIK ##########"
grep -nE 'pktInterval|packetSize|dataRate|OnTime|OffTime|100\.0|Interval' "$H" | head -25

echo
echo "########## 4. MAC & PROPAGASI & PHY ##########"
grep -nE 'SetMac|SetPropagation|Propagation|BroadcastMac|Aloha|SetTransRange|SetTxPower|SetRxPower|BitRate' "$H" | head -30

echo
echo "########## 5. SINK & SUMBER POSISI ##########"
grep -nE 'sink|sinks\[|0\.08|0\.45|depth' "$H" | head -30

echo
echo "########## 6. KONSTANTA DASF ##########"
grep -nE 'static constexpr|DASF_' "$D" | head -40

echo
echo "########## 7. ATRIBUT DASF ##########"
grep -nE 'AddAttribute' -A2 "$S/model/aqua-sim-routing-dasf.cc" | grep -E 'AddAttribute|Value\(' | head -30

echo
echo "########## 8. protocolMap ##########"
sed -n '/protocolMap/,/};/p' "$H" | head -30
