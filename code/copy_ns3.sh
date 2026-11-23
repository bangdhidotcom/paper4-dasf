#!/usr/bin/env bash
# copy_ns3.sh — copy ns-3.42 (source saja) ke Windows untuk dokumentasi/lihat-saja.
# Artefak build DIBUANG: build/, cmake-cache/, CMakeFiles/, results/, lock.
# Isi src/aqua-sim-ng (kode DASF) IKUT supaya struktur meniru WSL.
set -u
SRC=/home/xsar/ns-3.42
DST=/mnt/e/paper-4/research/code/ns-3.42
LOG=/home/xsar/copy_ns3.log

echo "=== [1] ukuran sumber tanpa artefak ==="
du -sh --exclude=build --exclude=cmake-cache --exclude=CMakeFiles --exclude=results "$SRC" 2>/dev/null

echo "=== [2] mulai copy (tar stream) ==="
mkdir -p "$DST"
START=$(date +%s)
tar -C "$SRC" \
    --exclude='./build' \
    --exclude='./cmake-cache' \
    --exclude='./CMakeFiles' \
    --exclude='./results' \
    --exclude='./.lock-ns3*' \
    -cf - . | tar -C "$DST" -xf -
RC=$?
END=$(date +%s)
echo "tar rc=$RC, durasi=$((END-START)) detik"
if [ "$RC" -ne 0 ]; then echo "COPY_GAGAL"; exit 1; fi

echo "=== [3] verifikasi ==="
du -sh "$DST"
echo "jumlah file: $(find "$DST" -type f | wc -l)"
for f in CMakeLists.txt ns3 src/aqua-sim-ng/CMakeLists.txt \
         src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc \
         src/aqua-sim-ng/model/aqua-sim-routing-eedbr.cc \
         src/aqua-sim-ng/examples/uwsn-microbench.cc \
         src/aqua-sim-ng/model/uwsn-topology-generator.cc; do
  if [ -f "$DST/$f" ]; then echo "ADA:   $f"; else echo "HILANG: $f"; fi
done
echo "sisa artefak build (harus 0): $(find "$DST" \( -name '*.o' -o -name '*.so' \) | wc -l)"
echo "COPY_SELESAI"
