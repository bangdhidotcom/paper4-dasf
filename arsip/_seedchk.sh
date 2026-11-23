#!/usr/bin/env bash
# Validasi lintas-seed: apakah keunggulan NO_VOID bertahan, atau cuma keberuntungan seed 1?
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/seed
printf '%-6s %-12s ' PROTO VOID
for S in 2 3 4 5 6; do printf '%6s ' "s$S"; done
printf '%8s %8s\n' MEAN SD
for P in DBR DASF; do
  for V in NO_VOID SMALL_VOID LARGE_VOID; do
    printf '%-6s %-12s ' "$P" "$V"
    for S in 2 3 4 5 6; do
      F="/tmp/seed/${P}_${V}_${S}.json"; rm -f "$F"
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile="$F" >/dev/null 2>&1
      python3 -c "
import json,sys
try: d=json.load(open('$F'))['metrics']; print('%6.1f'%(d['pdr']*100),end=' ')
except Exception: print('  FAIL',end=' ')"
    done
    python3 - "$P" "$V" <<'PY'
import json,sys,glob,statistics
p,v=sys.argv[1],sys.argv[2]
vals=[]
for f in glob.glob(f"/tmp/seed/{p}_{v}_*.json"):
    try: vals.append(json.load(open(f))['metrics']['pdr']*100)
    except Exception: pass
if len(vals)>1:
    print("%8.1f %8.1f"%(statistics.mean(vals),statistics.stdev(vals)))
else:
    print("      --       --")
PY
  done
done
