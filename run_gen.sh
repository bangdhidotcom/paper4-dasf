#!/usr/bin/env bash
set -u
RESEARCH_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export GEN_DIR=$RESEARCH_DIR/ws_results/generalization
mkdir -p "$GEN_DIR"
MAN=$RESEARCH_DIR/gen_manifest.txt
: > "$MAN"
while read -r CID RANGE RADIUS DENSITY; do
  [ -z "$CID" ] && continue
  for P in DASF DBR; do
    for S in 1 2 3; do
      echo "$CID $RANGE $RADIUS $DENSITY $P $S" >> "$MAN"
    done
  done
done < "$RESEARCH_DIR/gen_conditions.txt"
echo "manifest=$(wc -l < "$MAN") runs"
xargs -P 4 -L 1 bash "$RESEARCH_DIR/run_one_gen.sh" < "$MAN"
echo "DONE"
