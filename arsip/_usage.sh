#!/usr/bin/env bash
set -u
F=/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc
for k in DASF_SECTOR_PENALTY DASF_BACKUP_OFFSET DASF_DETECT_HALFANGLE DASF_PROGRESS_EPS \
         m_sectorHalfAngleSmall m_sectorHalfAngleMedium m_sectorHalfAngleLarge m_sectorHalfAngleCritical \
         m_forwardProbSmall m_forwardProbMedium m_forwardProbLarge m_forwardProbNormal \
         m_depthMarginSmall m_depthMarginMedium m_depthMarginLarge \
         m_fallbackDepthWindowSmall m_forwardProbCritical m_depthMarginCritical; do
  n=$(grep -c "$k" "$F" || true)
  printf '%-30s dipakai %s x\n' "$k" "$n"
  grep -n "$k" "$F" | sed 's/^/      /' | head -6
done
echo
echo "===== params.pForward / params.depthMargin / params.depthWindow pemakaian ====="
grep -nE 'params\.|GetVoidParams' "$F"
