#!/usr/bin/env bash
# push-wsl.sh — push commit repo aqua-sim-ng dari WSL ke GitHub.
# Tidak auto-commit: kalau ada perubahan belum di-commit, ia berhenti dan
# mengingatkan. Dipanggil dari Windows:
#   wsl -d Ubuntu -u xsar -- bash /mnt/e/paper-4/research/code/push-wsl.sh
set -euo pipefail
REPO=/home/xsar/ns-3.42/src/aqua-sim-ng
cd "$REPO"
export GIT_TERMINAL_PROMPT=0

if [ -n "$(git status --porcelain)" ]; then
  echo "PERHATIAN: ada perubahan belum di-commit di WSL:"
  git status --porcelain
  echo "Commit dulu di WSL, lalu jalankan skrip ini lagi."
  exit 1
fi

echo "push $(git log --oneline -1) -> origin (GitHub)..."
git push origin master
echo "PUSH_OK"
echo "Sekarang perbarui mirror Windows: powershell -File E:\\paper-4\\research\\code\\sync.ps1"
