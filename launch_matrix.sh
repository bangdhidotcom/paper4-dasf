#!/usr/bin/env bash
export RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
cd "$HOME"
nohup setsid bash "$RESEARCH_DIR/run_matrix4.sh" > "$HOME/matrix4_resume.log" 2>&1 < /dev/null &
echo $! > "$HOME/matrix4.pid"
sleep 5
echo "pid=$(cat "$HOME/matrix4.pid")"
ps -eo pid,etime,cmd | grep -E 'run_matrix4|run_one4|uwsn-microbench' | grep -v grep | head -8
