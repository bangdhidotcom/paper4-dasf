#!/usr/bin/env bash
# Koreksi akronim di source WSL: GDSF -> DGSF, Gdsf -> Dgsf, ekspansi lama.
# Dipanggil: wsl -u xsar -- bash /mnt/e/paper-4/research/wsl_koreksi_dgsf.sh
set -u
ROOT=/home/xsar/ns-3.42/src/aqua-sim-ng
cd "$ROOT" || exit 1

mode=${1:-apply}

if [ "$mode" = "sweep" ]; then
  echo "=== SWEEP sisa GDSF/Gdsf di $ROOT ==="
  n=0
  for pat in 'GDSF' 'Gdsf' 'Depth-Aware Sector-based'; do
    c=$(grep -rIl "$pat" . 2>/dev/null | grep -v '\.preopt' | wc -l)
    echo "  [$pat] file: $c"
    n=$((n+c))
  done
  echo "--- detail ---"
  grep -rIl 'GDSF\|Gdsf\|Depth-Aware Sector-based' . 2>/dev/null | grep -v '\.preopt'
  # root ns-3.42 (skrip tes)
  echo "--- root /home/xsar/ns-3.42 ---"
  for pat in 'GDSF' 'Gdsf'; do
    c=$(grep -l "$pat" /home/xsar/ns-3.42/*.sh 2>/dev/null | wc -l)
    echo "  [$pat] file: $c"
    n=$((n+c))
  done
  echo "SWEEP: $([ "$n" -eq 0 ] && echo BERSIH || echo "MASIH $n file")"
  exit 0
fi

echo "=== APPLY koreksi di $ROOT ==="
files=$(grep -rIl 'GDSF\|Gdsf\|Depth-Aware Sector-based' . 2>/dev/null | grep -v '\.preopt')
echo "$files" | while read -r f; do
  [ -z "$f" ] && continue
  sed -i \
    -e 's/Depth-Aware Sector-based Forwarding/Depth-Guided Sector Forwarding/g' \
    -e 's/GDSF/DGSF/g' \
    -e 's/Gdsf/Dgsf/g' \
    "$f"
  echo "  sed: $f"
done

# preopt ikut
for p in model/*.preopt; do
  [ -f "$p" ] || continue
  if grep -q 'GDSF\|Gdsf\|Depth-Aware Sector-based' "$p" 2>/dev/null; then
    sed -i -e 's/Depth-Aware Sector-based Forwarding/Depth-Guided Sector Forwarding/g' \
           -e 's/GDSF/DGSF/g' -e 's/Gdsf/Dgsf/g' "$p"
    echo "  sed: $p"
  fi
done

# root ns-3.42 (skrip tes lama)
for p in /home/xsar/ns-3.42/*.sh; do
  [ -f "$p" ] || continue
  if grep -q 'GDSF\|Gdsf' "$p" 2>/dev/null; then
    sed -i -e 's/GDSF/DGSF/g' -e 's/Gdsf/Dgsf/g' "$p"
    echo "  sed: $p"
  fi
done

echo "=== HASIL SWEEP ==="
n=0
for pat in 'GDSF' 'Gdsf' 'Depth-Aware Sector-based'; do
  c=$(grep -rIl "$pat" . 2>/dev/null | grep -v '\.preopt' | wc -l)
  echo "  [$pat] file: $c"
  n=$((n+c))
done
echo "APPLY SELESAI (sisa=$n)"
