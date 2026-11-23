#!/usr/bin/env bash
set -u
F=$(ls -t /tmp/*.json /tmp/iso/*.json 2>/dev/null | head -6)
if [ -z "$F" ]; then echo "tidak ada json di /tmp"; exit 0; fi
echo "$F" | while read -r f; do
  python3 - "$f" <<'PY'
import json,sys,os
d=json.load(open(sys.argv[1]))['metrics']
print("%-22s E=%9.2f J  EpD=%8.4f J  nodesE=%s  gen=%s del=%s" % (
  os.path.basename(sys.argv[1]), d.get('totalEnergyJ',0), d.get('energyPerDeliveredJ',0),
  d.get('nodesWithEnergyModel'), d.get('dataGenerated'), d.get('delivered')))
PY
done
