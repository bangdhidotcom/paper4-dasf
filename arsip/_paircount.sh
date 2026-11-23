#!/usr/bin/env bash
for v in NO_VOID SMALL_VOID LARGE_VOID; do
  printf '%s dbr=%s dasf=%s\n' "$v" \
    "$(ls /tmp/pair/${v}_DBR_*.json 2>/dev/null | wc -l)" \
    "$(ls /tmp/pair/${v}_DASF_*.json 2>/dev/null | wc -l)"
done
