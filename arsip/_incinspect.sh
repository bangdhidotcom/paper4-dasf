#!/usr/bin/env bash
for f in aqua-sim-routing-vbf.cc aqua-sim-routing-vbva.cc; do
 echo "== $f =="
 sed -n '18,34p' "/home/xsar/ns-3.42/src/aqua-sim-ng/model/$f"
done
