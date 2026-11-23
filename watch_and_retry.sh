#!/usr/bin/env bash
export RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
PID=$(cat "$HOME/matrix4.pid" 2>/dev/null)
while [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; do
  sleep 30
done
nohup setsid bash "$RESEARCH_DIR/retry_failed.sh" > "$HOME/matrix4_retry.log" 2>&1 < /dev/null &
echo $! > "$HOME/matrix4_retry.pid"
echo "retry watcher done, launcher pid=$(cat "$HOME/matrix4_retry.pid")"
