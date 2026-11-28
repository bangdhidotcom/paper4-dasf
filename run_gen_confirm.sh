#!/usr/bin/env bash
set -u
RESEARCH_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export GEN_DIR=$RESEARCH_DIR/ws_results/generalization
mkdir -p "$GEN_DIR"
echo "manifest=$(wc -l < "$RESEARCH_DIR/gen_confirm_manifest.txt") runs"
xargs -P 4 -L 1 bash "$RESEARCH_DIR/run_one_gen.sh" < "$RESEARCH_DIR/gen_confirm_manifest.txt"
echo "DONE"
