#!/usr/bin/env python3
"""count_dasd.py — Hitung kemunculan DASF per area (read-only) untuk estimasi dampak rename."""
import os, re, sys, io, glob, json, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = r'E:\paper-4\research'
PAT = re.compile(r'DASF|Dasf|dasf')


def n_matches(path, binary=False):
    try:
        if binary:
            with zipfile.ZipFile(path) as z:
                txt = ''
                for n in z.namelist():
                    if n.endswith('.xml') and ('document' in n or 'header' in n):
                        txt += z.read(n).decode('utf-8', 'replace')
        else:
            txt = open(path, encoding='utf-8', errors='replace').read()
        return len(PAT.findall(txt))
    except Exception:
        return -1


report = []

# 1. Naskah markdown
tot = f = 0
for p in glob.glob(os.path.join(ROOT, 'draft', '*.md')):
    c = n_matches(p)
    if c > 0:
        f += 1
        tot += c
        report.append(('  draft/%s' % os.path.basename(p), c))
report.append(('NASKAH MD: %d file, %d kemunculan' % (f, tot), None))

# 2. DOCX (teks document.xml — termasuk isi shape)
tot = f = 0
for p in glob.glob(os.path.join(ROOT, 'draft', 'per_bab', '*.docx')) + \
         glob.glob(os.path.join(ROOT, 'draft', 'final', '*.docx')):
    c = n_matches(p, binary=True)
    if c > 0:
        f += 1
        tot += c
        report.append(('  %s' % os.path.basename(p), c))
report.append(('DOCX: %d file, %d kemunculan (termasuk teks shape)' % (f, tot), None))

# 3. Gambar aset (xml/json berisi teks label/caption)
tot = f = 0
for p in glob.glob(os.path.join(ROOT, 'draft', 'gambar', '*')):
    if p.lower().endswith(('.xml', '.json')):
        c = n_matches(p)
        if c > 0:
            f += 1
            tot += c
            report.append(('  gambar/%s' % os.path.basename(p), c))
report.append(('ASET GAMBAR (xml+json): %d file, %d kemunculan' % (f, tot), None))
fn = [os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'draft', 'gambar', '*'))
      if 'dasf' in os.path.basename(p).lower()]
report.append(('  nama file gambar mengandung dasf: %d (%s)' % (len(fn), ', '.join(fn) or '-'), None))

# 4. Data hasil (nama file + isi JSON)
f = tot = 0
for p in glob.glob(os.path.join(ROOT, 'ws_results', '**', 'DASF_*.json'), recursive=True):
    f += 1
    tot += 1
report.append(('DATA JSON bernama DASF_*: %d file' % f, None))
inner = 0
for p in glob.glob(os.path.join(ROOT, 'ws_results', '**', '*.json'), recursive=True)[:4000]:
    try:
        if '"DASF"' in open(p, encoding='utf-8', errors='replace').read():
            inner += 1
    except Exception:
        pass
report.append(('  JSON berisi token "DASF" (isi): %d file' % inner, None))

# 5. CSV / manifest data
for name in ('matrix4_summary.csv', 'summary_all_runs.csv'):
    p = os.path.join(ROOT, name)
    if os.path.exists(p):
        c = n_matches(p)
        report.append(('  %s: %d baris/token' % (name, c), None))
p = os.path.join(ROOT, 'ws_results', 'generalization', 'summary_gen.csv')
if os.path.exists(p):
    report.append(('  summary_gen.csv: %d' % n_matches(p), None))
for mf in glob.glob(os.path.join(ROOT, 'gen_*.txt')):
    report.append(('  %s: %d' % (os.path.basename(mf), n_matches(mf)), None))

# 6. Skrip akar (pipeline)
tot = f = 0
for p in glob.glob(os.path.join(ROOT, '*.py')) + glob.glob(os.path.join(ROOT, '*.sh')):
    c = n_matches(p)
    if c > 0:
        f += 1
        tot += c
        report.append(('  %s' % os.path.basename(p), c))
report.append(('SKRIP AKAR: %d file, %d kemunculan' % (f, tot), None))

# 7. Skrip draft/tools
tot = f = 0
for p in glob.glob(os.path.join(ROOT, 'draft', 'tools', '*.py')):
    c = n_matches(p)
    if c > 0:
        f += 1
        tot += c
        report.append(('  tools/%s' % os.path.basename(p), c))
report.append(('SKRIP TOOLS: %d file, %d kemunculan' % (f, tot), None))

# 8. Kode simulator (mirror aqua-sim-ng + copy ns-3.42)
for sub in ('code\\aqua-sim-ng', 'code\\ns-3.42'):
    base = os.path.join(ROOT, sub)
    if not os.path.isdir(base):
        continue
    tot = f = 0
    files = []
    for dp, dn, fnames in os.walk(base):
        if '.git' in dp:
            continue
        for fn in fnames:
            if fn.endswith(('.cc', '.h', '.txt', 'wscript')) or fn == 'CMakeLists.txt':
                p = os.path.join(dp, fn)
                c = n_matches(p)
                if c > 0:
                    f += 1
                    tot += c
                    files.append(os.path.relpath(p, ROOT))
    report.append(('%s: %d file kode, %d kemunculan' % (sub, f, tot), None))
    for x in files[:12]:
        report.append(('    ' + x, None))
    # nama file mengandung dasf
    dfiles = []
    for dp, dn, fnames in os.walk(base):
        for fn in fnames:
            if 'dasf' in fn.lower():
                dfiles.append(os.path.relpath(os.path.join(dp, fn), ROOT))
    report.append(('    nama file ber- dasf: %d -> %s' % (len(dfiles), '; '.join(dfiles[:8])), None))

# 9. Dokumen md akar (buku sakti dll)
tot = f = 0
for p in glob.glob(os.path.join(ROOT, '*.md')):
    c = n_matches(p)
    if c > 0:
        f += 1
        tot += c
        report.append(('  %s' % os.path.basename(p), c))
report.append(('MD AKAR: %d file, %d kemunculan' % (f, tot), None))

for line, _ in report:
    print(line)
