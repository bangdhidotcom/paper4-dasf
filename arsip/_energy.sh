#!/usr/bin/env bash
set -u
H=/home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc
E=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-energy-model.cc

echo "===== harness: energy ====="
grep -nE 'Energy|energy|SetEnergy|BasicEnergy|EnergySource' "$H" | head -20
echo
echo "===== harness: install energy model? ====="
grep -nE 'energyHelper|EnergySourceHelper|energySource|SetAttribute\(\"InitialEnergy' "$H" | head -10
echo
echo "===== default energi di model ====="
grep -nE 'AddAttribute' -A2 "$E" | grep -E 'AddAttribute|DoubleValue' | head -12
echo
echo "===== apakah DASF baca energi untuk keputusan ====="
grep -nE 'GetEnergy|GetInitialEnergy|m_minResidualEnergy' /home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc | head -12
echo
echo "===== metrik yang ditulis JSON ====="
sed -n '/jsonFile << .*metrics/,/^  }/p' "$H" | grep -oE '\"[a-zA-Z]+\"' | head -40
