#!/usr/bin/env bash
set -u
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc
H=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h
echo "===== depthMargin dipakai di mana ====="
grep -n 'depthMargin' "$F" "$H"
echo
echo "===== pForward dipakai di mana ====="
grep -n 'pForward' "$F" "$H"
echo
echo "===== depthWindow dipakai di mana ====="
grep -n 'depthWindow\|GetDeltaDepth\|SetDeltaDepth' "$F" | head -20
echo
echo "===== voidClass / VOID_ dibaca untuk keputusan? ====="
grep -n 'GetVoidClass\|VOID_SMALL\|VOID_MEDIUM\|VOID_LARGE\|VOID_CRITICAL' "$F" | head -25
echo
echo "===== konstanta mati (declared, 0 use di .cc) ====="
for k in DASF_SECTOR_PENALTY DASF_BACKUP_OFFSET DASF_DETECT_HALFANGLE DASF_PROGRESS_EPS DASF_T_HOLD_MAX; do
  c=$(grep -c "$k" "$F" || true); printf '%-26s .cc:%s\n' "$k" "$c"
done
