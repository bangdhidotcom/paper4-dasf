#!/usr/bin/env bash
set -u
D=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dbr.cc
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc

echo "===== DBR: perhitungan delta & syarat lolos ====="
grep -nE 'delta' "$D" | sed -n '1,40p'

echo
echo "===== DBR: purge / dedup ====="
grep -nE 'purge|AccessPacket|m_pc' "$D" | head -12

echo
echo "===== baris file (klaim dokumen) ====="
wc -l "$F" /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h

echo
echo "===== EEDBR / SDBR / IDBR formula (verifikasi kutipan) ====="
sed -n '325,336p' /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-eedbr.cc
echo "--- sdbr ---"
sed -n '303,313p' /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-sdbr.cc
echo "--- idbr ---"
sed -n '307,323p' /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-idbr.cc
