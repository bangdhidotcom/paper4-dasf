#!/usr/bin/env bash
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
MATRIX_DIR=${MATRIX_DIR:-$HOME/matrix4}
cat "$MATRIX_DIR/failures_600s.txt" "$MATRIX_DIR/failures_watch.txt" "$MATRIX_DIR/failures.txt" 2>/dev/null | awk '{print $1,$2,$3,$4}' | sort -u > "$MATRIX_DIR/retry_manifest.txt"
echo "retry lines: $(wc -l < "$MATRIX_DIR/retry_manifest.txt")"
nohup setsid xargs -P4 -n4 bash "$RESEARCH_DIR/run_one4.sh" < "$MATRIX_DIR/retry_manifest.txt" > "$HOME/matrix4_retry_children.log" 2>&1 &
echo $! > "$HOME/matrix4_retry.pid"
sleep 3
echo "retry pid=$(cat "$HOME/matrix4_retry.pid")"
ps -eo pid,etime,cmd | grep -E 'xargs|run_one4.sh|uwsn-microbench-debug' | grep -v grep | head -10
