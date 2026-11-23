#!/usr/bin/env bash
echo "PIDFILE: $(cat /home/xsar/matrix4.pid 2>/dev/null)"
echo "LOG:"
tail -20 /home/xsar/matrix4_resume.log 2>/dev/null
echo "PROCS:"
ps -eo pid,etime,cmd | grep -E 'run_matrix4|run_one4|uwsn-microbench' | grep -v grep | head -8
