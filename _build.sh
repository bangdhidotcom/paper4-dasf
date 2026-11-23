#!/usr/bin/env bash
# Build target uwsn-microbench. Cek kesegaran lewat .so (exe hanya stub 1.6 MB).
set -u
NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
cd "$NS3_DIR" || exit 1
B=build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
SO=build/lib/libns3.42-aqua-sim-ng-debug.so
cmake --build cmake-cache -j 3 --target uwsn-microbench > /tmp/build.log 2>&1
echo "cmake_exit=$?"
echo "errors=$(grep -c 'error:' /tmp/build.log)"
grep -E 'error:' /tmp/build.log | head -20
echo "src   : $(date -r src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc '+%F %T')"
echo "so    : $(date -r $SO '+%F %T' 2>/dev/null || echo MISSING)"
echo "exe   : $(date -r $B '+%F %T' 2>/dev/null || echo MISSING)"
