#!/usr/bin/env bash
for f in aqua-sim-routing-vbf.h aqua-sim-routing-vbva.h; do
  echo "== $f =="
  grep -n -E 'SetTargetPos|SetWidth|void Set' "/home/xsar/_karantina_proto_20261117/model/$f" | head -30
done
