#!/usr/bin/env bash
# Commit + push koreksi akronim GDSF -> DGSF di fork aqua-sim-ng.
set -euo pipefail
REPO=/home/xsar/ns-3.42/src/aqua-sim-ng
cd "$REPO"
export GIT_TERMINAL_PROMPT=0

echo "=== status ==="
git status --porcelain | head -20

git add -A
git -c user.name="Bambang Adhi Nurbiyanto" -c user.email="bangdhidotcom@users.noreply.github.com" commit -m "fix: koreksi akronim GDSF -> DGSF (Depth-Guided Sector Forwarding)

Rename sebelumnya salah di bagian kapital (DASF->GDSF). Koreksi:
- AquaSimGDSF -> AquaSimDGSF, GDSFHeader -> DGSFHeader, --protocol=DGSF
- ekspansi Depth-Aware Sector-based Forwarding -> Depth-Guided Sector Forwarding
- JSON 'protocol' output = DGSF; smoke 4/4 LULUS" || true

if [ -n "$(git status --porcelain)" ]; then
  echo "MASIH ADA PERUBAHAN:"; git status --porcelain; exit 1
fi

git push origin master
echo "PUSH_OK commit=$(git log --oneline -1)"
