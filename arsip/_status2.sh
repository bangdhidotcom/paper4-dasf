#!/usr/bin/env bash
echo "COUNT $(find /home/xsar/matrix4 -name '*.json' | wc -l)"
echo "MISSING"
python3 - <<'PY'
import os
for p in ['DBR','EEDBR']:
    miss=[s for s in range(1,31) if not os.path.exists(f'/home/xsar/matrix4/DENSE/NO_VOID/{p}_{s}.json')]
    print(p, len(miss), miss)
PY
echo "PROCS"
ps -eo pid,etime,cmd | grep -E 'xargs|run_one4.sh|uwsn-microbench-debug' | grep -v grep | head -12
echo "RETRY_PID $(cat /home/xsar/matrix4_retry.pid 2>/dev/null)"
