#!/usr/bin/env bash
D=/tmp/pair30
for v in NO_VOID SMALL_VOID LARGE_VOID; do
  printf '%s dbr=%s dasf=%s\n' "$v" \
    "$(ls "$D"/${v}_DBR_*.json 2>/dev/null | wc -l)" \
    "$(ls "$D"/${v}_DASF_*.json 2>/dev/null | wc -l)"
done
