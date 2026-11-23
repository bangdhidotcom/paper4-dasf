#!/usr/bin/env bash
# Hapus exe lalu relink paksa, laporkan timestamp.
cd /home/xsar/ns-3.42 || exit 1
B=build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
rm -f "$B"
/usr/local/bin/cmake --build cmake-cache -j 3 --target uwsn-microbench > /tmp/buildr.log 2>&1
echo "cmake_exit=$?"
echo "errors=$(grep -c 'error:' /tmp/buildr.log)"
echo "binary : $(date -r $B '+%F %T')"
echo "now    : $(date '+%F %T')"
