#!/usr/bin/env bash
echo "== current model =="
ls /home/xsar/ns-3.42/src/aqua-sim-ng/model/ | grep -i -E 'idbr|sdbr|pdbr|dbr-sa|qdbr|hhvbf|vbf|vbva' || true
echo "== CMakeLists source lines =="
grep -n -E 'routing-(vbf|vbva|idbr|sdbr|pdbr|dbr-sa|qdbr|hhvbf)' /home/xsar/ns-3.42/src/aqua-sim-ng/CMakeLists.txt || true
echo "== protocolMap =="
grep -n -E 'protocolMap|VBF|VBVA|IDBR|SDBR|PDBR|DBR-SA|QDBR|HHVBF' /home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc | head -60
