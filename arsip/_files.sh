#!/usr/bin/env bash
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng
echo "===== file routing di model/ sekarang ====="
ls -1 "$S/model" | grep -E 'routing-(dbr|eedbr|idbr|sdbr|pdbr|qdbr|dbr-sa|dasf|vbf|vbva|hhvbf)' | sort
echo
echo "===== CMakeLists: baris routing ====="
grep -nE 'routing-(dbr|eedbr|idbr|sdbr|pdbr|qdbr|dbr-sa|dasf|vbf|vbva|hhvbf)' "$S/CMakeLists.txt"
echo
echo "===== karantina: kandidat restore ====="
ls -1 /home/xsar/_karantina_proto_20261117/model 2>/dev/null | grep -E 'vbf|vbva' | sort
