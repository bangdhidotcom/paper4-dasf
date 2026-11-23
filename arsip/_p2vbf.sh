#!/usr/bin/env bash
for f in aqua-sim-routing-vbf.h aqua-sim-routing-vbva.h; do
  echo "== $f =="
  grep -n -E 'class|GetTypeId|AddAttribute|PT_UWVB|TargetPos|Width|NS_LOG_COMPONENT_DEFINE' "/home/xsar/_karantina_proto_20261117/model/$f" | head -60
done
