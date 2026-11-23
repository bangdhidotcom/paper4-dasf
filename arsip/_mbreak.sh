#!/usr/bin/env bash
echo "TOTAL $(find /home/xsar/matrix4 -name '*.json' | wc -l)/1080"
for d in SPARSE MEDIUM DENSE; do
  for p in DBR EEDBR VBF DASF; do
    n=$(find /home/xsar/matrix4/$d -name "${p}_*.json" 2>/dev/null | wc -l)
    printf "%-7s %-5s %3d/90\n" "$d" "$p" "$n"
  done
done
