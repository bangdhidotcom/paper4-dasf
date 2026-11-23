#!/usr/bin/env bash
export RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
nohup setsid bash "$RESEARCH_DIR/watch_and_retry.sh" > "$HOME/matrix4_watch.log" 2>&1 < /dev/null &
echo $! > "$HOME/matrix4_watch.pid"
sleep 3
echo "watch pid=$(cat "$HOME/matrix4_watch.pid")"
ps -eo pid,etime,cmd | grep -E 'watch_and_retry|run_matrix4' | grep -v grep | head -8
