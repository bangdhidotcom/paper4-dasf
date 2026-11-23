#!/usr/bin/env bash
# Perbandingan BERPASANGAN DBR vs DASF, 10 seed. Desain yang dipakai = kanonik
# (sektor 22.5/22.5/30/30, gate 3, T_hold 0.2).
set -u
BIN=/home/xsar/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug
mkdir -p /tmp/pair
printf '%-12s %8s %8s %9s %7s\n' VOID DBR_MEAN DASF_MEAN DIFF_PP WINS
for V in NO_VOID SMALL_VOID LARGE_VOID; do
  rm -f /tmp/pair/${V}_*.json
  for S in $(seq 1 10); do
    for P in DBR DASF; do
      "$BIN" --protocol=$P --density=SPARSE --voidType=$V --seed=$S \
             --simTime=100 --outputFile=/tmp/pair/${V}_${P}_${S}.json >/dev/null 2>&1
    done
  done
  python3 - "$V" <<'PY'
import json,sys,glob,statistics,os
v=sys.argv[1]
dbr,dasf={},{}
for f in glob.glob(f"/tmp/pair/{v}_DBR_*.json"):
    s=int(os.path.basename(f).split('_')[-1].split('.')[0])
    dbr[s]=json.load(open(f))['metrics']['pdr']*100
for f in glob.glob(f"/tmp/pair/{v}_DASF_*.json"):
    s=int(os.path.basename(f).split('_')[-1].split('.')[0])
    dasf[s]=json.load(open(f))['metrics']['pdr']*100
keys=sorted(set(dbr)&set(dasf))
if not keys: print(v,"FAIL"); raise SystemExit
a=[dbr[k] for k in keys]; b=[dasf[k] for k in keys]
diffs=[y-x for x,y in zip(a,b)]
wins=sum(1 for d in diffs if d>0)
print("%-12s %8.1f %8.1f %+9.1f %4d/%d" % (
  v, statistics.mean(a), statistics.mean(b), statistics.mean(diffs), wins, len(keys)))
print("   per-seed diff:", " ".join(f"{d:+.1f}" for d in diffs))
PY
done
