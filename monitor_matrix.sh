#!/usr/bin/env bash
# Monitor matriks realtime. Usage: bash monitor_matrix.sh [detik]
INTERVAL=${1:-30}
MATRIX_DIR=${MATRIX_DIR:-$HOME/matrix4}
PREV=0
PREV_T=0
while true; do
  clear
  N=$(find "$MATRIX_DIR" -name '*.json' | wc -l)
  NOW=$(date +%s)
  echo "TIME $(date '+%F %T')   TOTAL $N/1080   SISA $((1080-N))"
  if [ "$PREV" -gt 0 ] && [ "$N" -gt "$PREV" ]; then
    DT=$((NOW-PREV_T))
    DN=$((N-PREV))
    if [ "$DT" -gt 0 ]; then
      RATE=$(awk -v dn="$DN" -v dt="$DT" 'BEGIN{printf "%.3f", dn/dt}')
      ETA=$(awk -v s="$((1080-N))" -v r="$RATE" 'BEGIN{if(r>0) printf "%.0f", s/r/60; else printf "n/a"}')
      echo "RATE $RATE run/detik   ETA ~${ETA} menit"
    fi
  fi
  echo ""
  printf "%-8s %-6s %8s\n" DENS PROTO PROGRESS
  for d in SPARSE MEDIUM DENSE; do
    for p in DBR EEDBR VBF DASF; do
      n=$(find "$MATRIX_DIR/$d" -name "${p}_*.json" 2>/dev/null | wc -l)
      printf "%-8s %-6s %3d/90\n" "$d" "$p" "$n"
    done
  done
  echo ""
  PROC=$(ps -eo cmd | grep -c 'uwsn-microbench-debug --protocol' || true)
  FAIL=0
  [ -f "$MATRIX_DIR/failures.txt" ] && FAIL=$(wc -l < "$MATRIX_DIR/failures.txt")
  echo "PROSES AKTIF: $PROC   FAILURES: $FAIL"
  echo "CTRL+C untuk berhenti. Interval ${INTERVAL}s."
  PREV=$N
  PREV_T=$NOW
  sleep "$INTERVAL"
done
