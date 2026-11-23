#!/usr/bin/env bash
set -u
F=$(ls -t /tmp/iso/*.json 2>/dev/null | head -1)
echo "file: $F"
python3 - "$F" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for k,v in d.items():
    if isinstance(v,dict):
        print(f"[{k}]")
        for kk,vv in v.items(): print(f"   {kk} = {vv}")
    else:
        print(f"{k} = {v}")
PY
