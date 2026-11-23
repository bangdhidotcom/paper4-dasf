#!/usr/bin/env bash
# FASE 1B — bersihkan sisa /tmp (semua file milik user xsar, bukan sistem).
set -u
cd /tmp || exit 1
echo "-- sebelum: $(du -sh /tmp | cut -f1), $(ls -A | wc -l) entri"
# sisakan hanya yang dipakai sistem
KEEP=".X11-unix .ICE-unix .font-unix .XIM-unix"
for e in /tmp/* /tmp/.[!.]*; do
  [ -e "$e" ] || continue
  b=$(basename "$e")
  skip=0
  for k in $KEEP; do [ "$b" = "$k" ] && skip=1; done
  [ $skip -eq 1 ] && continue
  rm -rf "$e"
done
echo "-- sesudah: $(du -sh /tmp | cut -f1), $(ls -A | wc -l) entri"
ls -A /tmp
