#!/usr/bin/env bash
echo count=$(find /home/xsar/matrix4 -name '*.json' | wc -l)
if [ -f /home/xsar/matrix4/failures.txt ]; then echo failures=$(wc -l < /home/xsar/matrix4/failures.txt); else echo failures=0; fi
