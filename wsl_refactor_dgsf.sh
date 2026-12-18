#!/usr/bin/env bash
# wsl_refactor_dgsf.sh — refactor DASF -> GDSF di source build WSL.
# Dipanggil: wsl -u xsar -- bash /mnt/e/paper-4/research/wsl_refactor_dgsf.sh
set -u
ROOT=/home/xsar/ns-3.42/src/aqua-sim-ng
cd "$ROOT" || exit 1

mode=${1:-apply}

if [ "$mode" = "sweep" ]; then
  echo "=== SWEEP sisa token lama di $ROOT ==="
  n=0
  for pat in 'DASF' 'Dasf' 'dasf' 'DBR-DAF' 'DBRDAF' 'dbrDaf' 'dbrdaf'; do
    c=$(grep -rIl "$pat" . 2>/dev/null | grep -v '\.preopt' | wc -l)
    echo "  [$pat] file: $c"
    n=$((n+c))
  done
  echo "--- detail file (bukan preopt) ---"
  grep -rIl 'DASF\|Dasf\|dasf\|DBR-DAF\|DBRDAF\|dbrDaf\|dbrdaf' . 2>/dev/null | grep -v '\.preopt'
  echo "SWEEP: $([ "$n" -eq 0 ] && echo BERSIH || echo "MASIH $n file")"
  exit 0
fi

echo "=== APPLY refactor di $ROOT ==="

# 1) sed isi file teks (kecuali .preopt = backup lokal)
files=$(grep -rIl 'DASF\|Dasf\|dasf\|DBR-DAF\|DBRDAF\|dbrDaf\|dbrdaf' . 2>/dev/null | grep -v '\.preopt')
echo "$files" | while read -r f; do
  [ -z "$f" ] && continue
  # urutan: token terpanjang dulu, case-aware
  sed -i \
    -e 's/DBR-DAF/GDSF/g' \
    -e 's/DBRDAF/GDSF/g' \
    -e 's/dbrDaf/dgsf/g' \
    -e 's/dbrDaf/dgsf/g' \
    -e 's/DASF/GDSF/g' \
    -e 's/Dasf/Gdsf/g' \
    -e 's/dasf/dgsf/g' \
    "$f"
  echo "  sed: $f"
done
# varian case-insensitive kecil yang mungkin terlewat (dbrdaf)
files2=$(grep -rIl 'dbrdaf\|DBRDAF\|DBR-DAF' . 2>/dev/null | grep -v '\.preopt')
echo "$files2" | while read -r f; do
  [ -z "$f" ] && continue
  sed -i -e 's/dbrdaf/dgsf/g' -e 's/DBRDAF/GDSF/g' -e 's/DBR-DAF/GDSF/g' "$f"
  echo "  sed2: $f"
done

# 2) rename file (+ file .preopt ikut agar konsisten)
find . -name '*dasf*' -o -name '*DASF*' -o -name '*Dasf*' | grep -v '\.git/' | while read -r p; do
  np=$(echo "$p" | sed -e 's/dasf/dgsf/g' -e 's/DASF/GDSF/g' -e 's/Dasf/Gdsf/g')
  if [ "$p" != "$np" ]; then
    if [ -e "$np" ]; then
      echo "  DEST ADA, lewati: $np"
    else
      mv "$p" "$np" && echo "  rename: $p -> $np"
    fi
  fi
done

echo "=== HASIL SWEEP ==="
for pat in 'DASF' 'Dasf' 'dasf' 'DBR-DAF' 'DBRDAF' 'dbrDaf' 'dbrdaf'; do
  c=$(grep -rIl "$pat" . 2>/dev/null | grep -v '\.preopt' | wc -l)
  echo "  [$pat] file: $c"
done
echo "APPLY SELESAI"
