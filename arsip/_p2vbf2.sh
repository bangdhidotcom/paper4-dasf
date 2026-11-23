#!/usr/bin/env bash
for f in aqua-sim-routing-vbf.cc aqua-sim-routing-vbva.cc; do
  echo "== $f =="
  grep -n -E 'AddAttribute|NS_LOG_COMPONENT_DEFINE|SetTargetPos|SetWidth|PT_UWVB|PT_VBF|PT_' "/home/xsar/_karantina_proto_20261117/model/$f" | head -70
done
