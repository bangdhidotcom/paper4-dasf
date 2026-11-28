#!/usr/bin/env bash
# Campaign runner for P1+P2 debug validation. Writes ONLY to MATRIX_DIR.
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
export RESEARCH_DIR
export NS3_DIR=${NS3_DIR:-$HOME/ns-3.42}
export MATRIX_DIR=${MATRIX_DIR:-$HOME/matrix4}
SEEDS=${SEEDS:-3}

mkdir -p "$MATRIX_DIR"
: > "$MATRIX_DIR/failures.txt"
MANIFEST="$MATRIX_DIR/manifest_seed${SEEDS}.txt"
: > "$MANIFEST"
for d in SPARSE MEDIUM DENSE; do
  for v in NO_VOID SMALL_VOID LARGE_VOID; do
    for p in DBR EEDBR VBF DASF; do
      for s in $(seq 1 "$SEEDS"); do
        echo "$p $d $v $s" >> "$MANIFEST"
      done
    done
  done
done
N=$(wc -l < "$MANIFEST")
echo "Manifest $N runs -> $MATRIX_DIR"
xargs -P4 -n4 bash "$RESEARCH_DIR/run_one_debug.sh" < "$MANIFEST" > "$MATRIX_DIR/run_seed${SEEDS}.log" 2>&1
echo "Campaign finished; failures=$(wc -l < "$MATRIX_DIR/failures.txt")"
