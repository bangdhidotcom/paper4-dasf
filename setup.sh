#!/usr/bin/env bash
# setup.sh - Setup sekali jalan untuk riset DASF (ns-3.42 + Aqua-Sim-NG)
# Idempoten: aman dijalankan lebih dari sekali.
# Pakai: bash setup.sh
set -euo pipefail

# ---------------------------------------------------------------
# 1. Auto-detect path (bisa di-override lewat env)
# ---------------------------------------------------------------
export RESEARCH_DIR="${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
export NS3_DIR="${NS3_DIR:-$HOME/ns-3.42}"
# MATRIX_DIR sengaja TIDAK di-set di sini: tiap skrip (matrix4_stats.py dsb.)
# auto-detect sendiri ($HOME/matrix4 kalau ada, else mirror di RESEARCH_DIR).

echo "--- Lingkungan ---"
echo "RESEARCH_DIR: $RESEARCH_DIR"
echo "NS3_DIR:      $NS3_DIR"

# ---------------------------------------------------------------
# 2. Cek dependensi
# ---------------------------------------------------------------
echo "--- Cek dependensi ---"
for cmd in cmake g++ python3 curl tar git; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "ERROR: '$cmd' tidak ditemukan. Install dulu (mis. sudo apt install build-essential cmake python3 curl tar git)."
        exit 1
    fi
done
echo "cmake: $(cmake --version | head -1)"

# ---------------------------------------------------------------
# 3. Unduh ns-3.42 (kalau belum ada)
#    Catatan: URL resmi nsnam.org untuk 3.42 mengembalikan 404;
#    arsip GitLab ns-3-dev adalah sumber yang berfungsi (dicek 2026-11-23).
# ---------------------------------------------------------------
if [ ! -f "$NS3_DIR/CMakeLists.txt" ]; then
    echo "--- Unduh ns-3.42 ---"
    TEMP_DIR="$(mktemp -d)"
    URL="https://gitlab.com/nsnam/ns-3-dev/-/archive/ns-3.42/ns-3-dev-ns-3.42.tar.gz"
    OK=0
    for i in 1 2 3; do
        echo "percobaan $i/3: $URL"
        if curl -fL --retry 3 --connect-timeout 20 "$URL" -o "$TEMP_DIR/ns-3.42.tar.gz"; then
            OK=1; break
        fi
        sleep 3
    done
    if [ "$OK" != "1" ]; then echo "GAGAL: unduhan ns-3.42 gagal 3 kali."; exit 1; fi
    SIZE=$(stat -c%s "$TEMP_DIR/ns-3.42.tar.gz")
    echo "ukuran tarball: $SIZE byte"
    if [ "$SIZE" -lt 15000000 ]; then echo "GAGAL: file terlalu kecil ($SIZE byte) - unduhan rusak."; exit 1; fi
    tar -xzf "$TEMP_DIR/ns-3.42.tar.gz" -C "$HOME"
    mv "$HOME/ns-3-dev-ns-3.42" "$NS3_DIR"
    rm -rf "$TEMP_DIR"
    echo "ns-3.42 siap di $NS3_DIR"
else
    echo "--- ns-3.42 sudah ada, lewati unduhan ---"
fi

# ---------------------------------------------------------------
# 4. Aqua-Sim-NG (fork berisi DASF + EEDBR + harness)
# ---------------------------------------------------------------
if [ ! -d "$NS3_DIR/src/aqua-sim-ng/.git" ]; then
    echo "--- Clone Aqua-Sim-NG ---"
    rm -rf "$NS3_DIR/src/aqua-sim-ng"
    git clone https://github.com/bangdhidotcom/aqua-sim-ng "$NS3_DIR/src/aqua-sim-ng"
else
    echo "--- aqua-sim-ng sudah ada, lewati clone ---"
fi

# ---------------------------------------------------------------
# 5. Configure + build (sama persis dengan kondisi mesin referensi:
#    generator Unix Makefiles, build type Debug, cache di cmake-cache/)
# ---------------------------------------------------------------
echo "--- Build ---"
cd "$NS3_DIR"
if [ ! -f "cmake-cache/CMakeCache.txt" ]; then
    cmake -B cmake-cache -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Debug
fi
cmake --build cmake-cache -j "$(nproc)" --target uwsn-microbench

# ---------------------------------------------------------------
# 6. Smoke test: 1 run pendek, verifikasi JSON keluaran valid
# ---------------------------------------------------------------
echo "--- Smoke test ---"
BIN="$NS3_DIR/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"
if [ ! -x "$BIN" ]; then echo "GAGAL: binary $BIN tidak ada."; exit 1; fi
OUT="$(mktemp /tmp/smoke-XXXXXX.json)"
timeout 180 "$BIN" --protocol=DASF --density=SPARSE --voidType=NO_VOID \
    --seed=1 --simTime=10 --outputFile="$OUT" >/dev/null 2>&1
RC=$?
if [ "$RC" -ne 0 ]; then echo "GAGAL: smoke test rc=$RC"; exit 1; fi
python3 - "$OUT" <<'PYEOF'
import json, sys
d = json.load(open(sys.argv[1]))
m = d["metrics"]
assert d["experiment"]["protocol"] == "DASF"
assert m["generated"] > 0, "generated=0"
assert 0.0 <= m["pdr"] <= 1.0, "pdr di luar [0,1]"
print(f"smoke OK: generated={m['generated']} delivered={m['delivered']} pdr={m['pdr']:.2f}")
PYEOF
echo "PASS. Langkah berikutnya: ./run_matrix4.sh (1080 run) lalu python3 matrix4_stats.py"
