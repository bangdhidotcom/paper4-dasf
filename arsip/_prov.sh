#!/usr/bin/env bash
# Provenance tiap protokol pembanding: upstream (UConn 2016) vs tulisan kami (UWSN-B-01).
set -u
Q=/home/xsar/_karantina_proto_20261117/model
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model

echo "###### KARANTINA (dibuang fase 2) ######"
for p in vbf hhvbf vapr vbva ddbr; do
  for ext in h cc; do
    f="$Q/aqua-sim-routing-$p.$ext"
    [ -e "$f" ] || continue
    printf '%-42s ' "aqua-sim-routing-$p.$ext"
    if grep -q 'UWSN-B-01' "$f"; then echo "KAMI (UWSN-B-01)"
    elif grep -q 'University of Connecticut' "$f"; then echo "upstream (UConn)"
    else echo "? header lain"; fi
  done
done

echo
echo "###### MODEL SEKARANG (yang dipakai) ######"
for p in dbr eedbr idbr sdbr dbr-sa pdbr qdbr dasf; do
  f="$M/aqua-sim-routing-$p.cc"
  [ -e "$f" ] || continue
  printf '%-42s ' "aqua-sim-routing-$p.cc"
  if grep -q 'UWSN-B-01' "$f"; then echo "KAMI (UWSN-B-01)"
  elif grep -q 'University of Connecticut' "$f"; then echo "upstream (UConn)"
  else echo "? header lain"; fi
done

echo
echo "###### GIT TRACKING ######"
cd /home/xsar/ns-3.42 || exit 1
if [ -d .git ]; then
  echo "repo git: ADA"
  for f in model/aqua-sim-routing-vbf.cc model/aqua-sim-routing-hhvbf.cc \
           model/aqua-sim-routing-vbva.cc model/aqua-sim-routing-dbr.cc \
           model/aqua-sim-routing-eedbr.cc model/aqua-sim-routing-sdbr.cc; do
    printf '%-40s ' "$f"
    git log --oneline -1 -- "src/aqua-sim-ng/$f" 2>/dev/null | head -1 || true
    echo
  done
  echo "--- status file protokol ---"
  git status --porcelain src/aqua-sim-ng/model/ 2>/dev/null | grep -E 'routing-(vbf|hhvbf|vbva|dbr|eedbr)' | head -20
else
  echo "repo git: TIDAK ADA (tidak bisa lacak provenance dari git)"
fi
