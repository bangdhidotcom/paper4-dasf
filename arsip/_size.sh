#!/usr/bin/env bash
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng/model
echo "===== DASFHeader::GetSerializedSize ====="
sed -n '/uint32_t DASFHeader::GetSerializedSize/,/^}/p' "$S/aqua-sim-routing-dasf.cc"
echo
echo "===== DBRHeader::GetSerializedSize ====="
sed -n '/uint32_t DBRHeader::GetSerializedSize/,/^}/p' "$S/aqua-sim-header-routing.cc"
echo
echo "===== AquaSimHeader::GetSerializedSize ====="
sed -n '/uint32_t AquaSimHeader::GetSerializedSize/,/^}/p' "$S/aqua-sim-header.cc"
echo
echo "===== DBR: bagaimana ukuran paket di-set saat forward ====="
grep -nE 'SetSize|GetSize\(\)|CalcTxTime' "$S/aqua-sim-routing-dbr.cc" | head -20
echo
echo "===== DASF: bagaimana ukuran paket di-set saat forward ====="
grep -nE 'SetSize|CalcTxTime' "$S/aqua-sim-routing-dasf.cc" | head -20
