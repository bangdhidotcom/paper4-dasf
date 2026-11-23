#!/usr/bin/env bash
# Provenance final: header verbatim + diff HH-VBF vs VBF upstream.
set -u
M=/home/xsar/ns-3.42/src/aqua-sim-ng/model
Q=/home/xsar/_karantina_proto_20261117
U=$Q/upstream_ref

echo "########## VERBATIM HEAD (7 baris) ##########"
for p in dbr eedbr idbr sdbr dbr-sa pdbr qdbr dasf; do
  echo "== aqua-sim-routing-$p.cc"
  head -7 "$M/aqua-sim-routing-$p.cc" | sed 's/^/   /'
done

echo
echo "########## ADA COPYRIGHT / LICENSE? ##########"
for p in dbr eedbr idbr sdbr dbr-sa pdbr qdbr dasf; do
  f="$M/aqua-sim-routing-$p.cc"
  c=$(grep -ci 'copyright' "$f" || true)
  l=$(grep -ci 'GNU General Public License\|SPDX' "$f" || true)
  printf '%-14s copyright=%s license=%s\n' "$p" "$c" "$l"
done

echo
echo "########## HH-VBF vs VBF upstream (ukuran drift) ##########"
H=$Q/model/aqua-sim-routing-hhvbf.cc
V=$U/aqua-sim-routing-vbf.cc
if [ -s "$H" ] && [ -s "$V" ]; then
  echo "hhvbf lokal=$(wc -l < "$H")  vbf upstream=$(wc -l < "$V")"
  echo "baris beda: $(diff -u "$V" "$H" | grep -cE '^[+-][^+-]' || true)"
  echo "--- include hhvbf ---"
  grep -nE '#include' "$H" | head -12
else
  echo "file tidak lengkap"
fi

echo
echo "########## VBVA: jalan atau tidak (smoke pernah?) ##########"
grep -rln 'AquaSimVBVA\|vbva' /home/xsar/ns-3.42/src/aqua-sim-ng/examples/ 2>/dev/null | head
grep -n 'vbva' /home/xsar/ns-3.42/src/aqua-sim-ng/CMakeLists.txt 2>/dev/null | head
