#!/usr/bin/env bash
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng/model
echo "===== DBR: konteks SetSize (baris 1255-1275) ====="
sed -n '1250,1275p' "$S/aqua-sim-routing-dbr.cc"
echo
echo "===== DBR: RemHeader/AddHeader di jalur yang sama ====="
sed -n '1235,1252p' "$S/aqua-sim-routing-dbr.cc"
echo
echo "===== DASFHeader::GetSerializedSize LENGKAP ====="
awk '/uint32_t DASFHeader::GetSerializedSize/,/^}/' "$S/aqua-sim-routing-dasf.cc" | grep -vE '^\s*//' 
echo
echo "===== AquaSimHeader::GetSize ====="
sed -n '148,156p' "$S/aqua-sim-header.cc"
