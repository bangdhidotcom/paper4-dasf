#!/usr/bin/env bash
# Cek artefak yang benar-benar dieksekusi: .so, bukan exe.
S=/home/xsar/ns-3.42
ls -l --time-style=+%F_%T \
  $S/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc \
  $S/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h \
  $S/build/lib/libns3.42-aqua-sim-ng-debug.so \
  $S/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug \
  $S/build/src/aqua-sim-ng/CMakeFiles/uwsn-microbench.dir/examples/uwsn-microbench.cc.o 2>/dev/null
echo "--- determinism (2 run identik) ---"
B=$S/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
for i in 1 2; do
  "$B" --protocol=DASF --density=SPARSE --voidType=NO_VOID --seed=1 --simTime=100 \
       --outputFile=/tmp/det$i.json >/dev/null 2>&1
done
for i in 1 2; do
  printf 'run%s: ' "$i"
  python3 -c "
import json;m=json.load(open('/tmp/det$i.json'))['metrics']
print('del=%d pdr=%.4f dtx=%.2f hops=%.3f'%(m['delivered'],m['pdr'],m['txPerDelivered'],m['avgHops']))"
done
