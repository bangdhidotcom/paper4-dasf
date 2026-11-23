#!/usr/bin/env bash
echo "== COUNT =="
find /home/xsar/matrix4 -name '*.json' | wc -l
echo "== BREAKDOWN =="
bash /mnt/e/paper-4/research/_mbreak.sh
echo "== FAILURES =="
for f in /home/xsar/matrix4/failures.txt /home/xsar/matrix4/failures_600s.txt /home/xsar/matrix4/failures_watch.txt; do
  [ -f "$f" ] && echo "$f $(wc -l < "$f")"
done
echo "== PIDS =="
for f in /home/xsar/matrix4.pid /home/xsar/matrix4_watch.pid /home/xsar/matrix4_retry.pid; do
  if [ -f "$f" ]; then
    p=$(cat "$f")
    if kill -0 "$p" 2>/dev/null; then s=ALIVE; else s=DEAD; fi
    echo "$f $p $s"
  fi
done
echo "== PROCS =="
ps -eo pid,etime,cmd | grep -E 'run_matrix4|watch_and_retry|retry_failed|xargs|run_one4|uwsn-microbench-debug' | grep -v grep | head -20
echo "== RETRY MANIFEST =="
[ -f /home/xsar/matrix4/retry_manifest.txt ] && wc -l < /home/xsar/matrix4/retry_manifest.txt
echo "== JSON VALIDITY =="
python3 - <<'PY'
import glob,json
ok=0; bad=[]
for f in glob.glob('/home/xsar/matrix4/*/*/*.json'):
    try:
        json.load(open(f)); ok+=1
    except Exception:
        bad.append(f)
print('VALID',ok,'BAD',len(bad))
print('BAD_SAMPLE',bad[:5])
PY
echo "== LOGS TAIL =="
tail -5 /home/xsar/matrix4_resume.log 2>/dev/null
tail -5 /home/xsar/matrix4_retry.log 2>/dev/null
tail -5 /home/xsar/matrix4_watch.log 2>/dev/null
echo "== MIRROR =="
find /mnt/e/paper-4/research/ws_results/experiment/matrix4 -name '*.json' | wc -l
