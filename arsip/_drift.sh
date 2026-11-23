#!/usr/bin/env bash
# Bandingkan file lokal vs upstream: jumlah baris + diff kasar.
set -u
Q=/home/xsar/_karantina_proto_20261117
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
mkdir -p "$Q/upstream_ref"
cd "$Q/upstream_ref" || exit 1
for f in aqua-sim-routing-vbf.cc aqua-sim-routing-vbva.cc aqua-sim-routing-dbr.cc aqua-sim-routing-vbf.h aqua-sim-routing-vbva.h; do
  [ -s "$f" ] || curl -sS -o "$f" "https://raw.githubusercontent.com/rmartin5/aqua-sim-ng/master/model/$f"
done
echo "=== ukuran ==="
wc -l "$Q/upstream_ref"/*.cc 2>/dev/null
echo
for p in vbf vbva; do
  echo "=== DIFF aqua-sim-routing-$p.cc (upstream vs lokal) ==="
  U="$Q/upstream_ref/aqua-sim-routing-$p.cc"
  L="$Q/model/aqua-sim-routing-$p.cc"
  if [ -s "$U" ] && [ -s "$L" ]; then
    echo "upstream=$(wc -l < "$U") lokal=$(wc -l < "$L")"
    echo "baris berbeda: $(diff -u "$U" "$L" | grep -cE '^[+-][^+-]' || true)"
    echo "--- contoh 12 baris diff ---"
    diff -u "$U" "$L" | grep -E '^[+-][^+-]' | head -12
  else
    echo "file hilang"
  fi
  echo
done
echo "=== DIFF dbr.cc (upstream vs lokal) ==="
U="$Q/upstream_ref/aqua-sim-routing-dbr.cc"; L="$M/aqua-sim-routing-dbr.cc"
if [ -s "$U" ] && [ -s "$L" ]; then
  echo "upstream=$(wc -l < "$U") lokal=$(wc -l < "$L")"
  echo "baris berbeda: $(diff -u "$U" "$L" | grep -cE '^[+-][^+-]' || true)"
fi
