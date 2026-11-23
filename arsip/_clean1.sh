#!/usr/bin/env bash
# FASE 1 — bersihkan output eksperimen lama + protokol tak terpakai.
# Semua yang dibuang masuk karantina, bukan rm langsung.
set -u
Q=/mnt/e/paper-4/_karantina_baru_20261117
R=/mnt/e/paper-4/research
mkdir -p "$Q"

echo "===== A. output eksperimen lama (invalid, akar bug sudah diperbaiki) ====="
du -sh "$R/ws_results"
rm -rf "$R/ws_results"
mkdir -p "$R/ws_results/experiment" "$R/ws_results/logs" "$R/ws_results/analysis"
echo "ws_results dikosongkan -> struktur baru dibuat"

echo
echo "===== B. arsip draft lama (3 docx usang, konteks ambigu) ====="
ls -l "$R/arsip"
mv "$R/arsip" "$Q/arsip_draft_lama"
echo "dipindah ke karantina"

echo
echo "===== C. skrip scratch root (dibuang, diganti toolchain baru) ====="
mkdir -p "$Q/scratch_root"
for f in _bf.sh _bt.sh _chk.sh _dbrbranch.sh _dbrgrep.sh _dbrlog.sh _dbrpath.sh \
         _diag.sh _dump.sh _fb.sh _funnel.sh _funnel2.sh _hops.sh _nlspec.sh \
         _one.sh _one2.sh _probe.sh _probe2.sh _rate.sh _raw.sh _verify_dbr.sh \
         _verify_dbr2.sh _inv1.txt _inv2.txt _p1.txt _p2.txt _q1.txt _q2.txt \
         _cml.txt _ci.txt DASF_BENCHMARK_SUMMARY.md DASF_BUG_ANALYSIS.md \
         THESIS_DASF_REFERENCE.md DASF_PARALLEL_FALLBACK_INSIGHT.md \
         check_progress.py 202310370311484-BambangAdhiNurbiyanto.pdf; do
  [ -e "$R/$f" ] && mv "$R/$f" "$Q/scratch_root/"
done
ls "$Q/scratch_root" | wc -l

echo
echo "===== D. WSL /tmp scratch ====="
rm -rf /tmp/smoke /tmp/cmp_*.json /tmp/one_*.json /tmp/one_*.err /tmp/one_*.log \
       /tmp/ab2_*.json /tmp/fb_*.json /tmp/t.json /tmp/t.log /tmp/probe.json \
       /tmp/probe.log /tmp/ifdef_probe /tmp/ifdef_probe.c /tmp/rate_*.json \
       /tmp/full_*.log /tmp/raw_*.json /tmp/diag_*.json /tmp/diag_*.log \
       /tmp/build*.log /tmp/experiment.log /tmp/progress.json 2>/dev/null
du -sh /tmp

echo
echo "===== SELESAI FASE 1A ====="
