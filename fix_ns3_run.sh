#!/usr/bin/env bash
# FIX wrapper ./ns3: kembalikan dest positional subcommand run: "target" -> "run"
# (versi resmi ns-3.42 memakai "run"; metavar "target" tetap utk tampilan help)
set -u
cd /home/xsar/ns-3.42 || exit 1

if [ ! -f ./ns3 ]; then echo "ns3 TIDAK ADA"; exit 1; fi

# backup sekali
if [ ! -f ./ns3.bak_dest_run ]; then
  cp -a ./ns3 ./ns3.bak_dest_run
  echo "backup: ./ns3.bak_dest_run"
fi

python3 - <<'PYEOF'
import re
src = open('./ns3', encoding='utf-8').read()

# Pola presisi: baris pertama add_argument parser_run yang memakai "target"
pat = re.compile(
    r'(parser_run\.add_argument\(\n(\s*)"target",)',
    re.M)
m = pat.search(src)
if not m:
    # mungkin sudah "run" (sudah diperbaiki) atau bentuk beda
    if re.search(r'parser_run\.add_argument\(\n\s*"run",', src):
        print('SUDAH BENAR: dest sudah "run"')
    else:
        print('POLA TIDAK DITEMUKAN - periksa manual!')
    raise SystemExit(0)

indent = m.group(2)
new = 'parser_run.add_argument(\n%s"run",' % indent
src2 = pat.sub(new, src, count=1)

# verifikasi: tak ada perubahan lain selain 1 baris
n_old = src.count('"target",')
n_new = src2.count('"target",')
print('sebelum: "%s, = %d ; sesudah: %d' % ('target",', n_old, n_new))

open('./ns3', 'w', encoding='utf-8').write(src2)
print('PATCH DITERAPKAN: parser_run positional -> "run"')
PYEOF

echo "=== uji cepat: ./ns3 run bench-scheduler (timeout 120) ==="
timeout 120 ./ns3 run bench-scheduler 2>&1 | head -8
echo "rc=${PIPESTATUS[0]}"
