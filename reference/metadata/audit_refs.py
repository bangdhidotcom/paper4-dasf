#!/usr/bin/env python3
"""audit_refs.py — Fase 1: audit reference/papers terhadap draft + MANIFEST (read-only)."""
import hashlib, json, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'
PAPERS = os.path.join(ROOT, 'reference', 'papers')
MANIFEST = os.path.join(ROOT, 'MANIFEST.json')
REFS_JSON = os.path.join(ROOT, 'draft', 'references.json')

man = json.load(open(MANIFEST, encoding='utf-8'))
refs = json.load(open(REFS_JSON, encoding='utf-8'))

print('MANIFEST entries :', len(man))
print('references.json  :', len(refs))
print()

# 1. file fisik (di luar _quarantine)
files = sorted(f for f in os.listdir(PAPERS) if os.path.isfile(os.path.join(PAPERS, f)))
print('File PDF di reference/papers (%d):' % len(files))
for f in files:
    print('   -', f)
print()

# 2. kecocokan key: MANIFEST vs references.json
mk = {m['key'] for m in man}
rk = set(refs)
print('Key di MANIFEST tapi tidak di references.json:', sorted(mk - rk) or 'tidak ada')
print('Key di references.json tapi tidak di MANIFEST :', sorted(rk - mk) or 'tidak ada')
print()

# 3. file fisik vs filename MANIFEST
mf = {m['filename'] for m in man}
extra = [f for f in files if f not in mf]
missing = sorted(mf - set(files))
print('File fisik TIDAK tercatat di MANIFEST:', extra or 'tidak ada')
print('File MANIFEST yang TIDAK ada di disk   :', missing or 'tidak ada')
print()

# 4. integritas SHA-256
print('Verifikasi SHA-256 vs MANIFEST:')
bad = 0
for m in man:
    p = os.path.join(PAPERS, m['filename'])
    if not os.path.exists(p):
        print('   MISSING', m['filename']); bad += 1; continue
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    ok = h == m['sha256']
    if not ok:
        bad += 1
    print('   %s %-40s %s' % ('OK  ' if ok else 'BEDA', m['filename'], h[:16]))
print('RINGKASAN: %d/%d cocok' % (len(man) - bad, len(man)))

# 5. magic bytes %PDF
print()
print('Magic bytes:')
for f in files:
    with open(os.path.join(PAPERS, f), 'rb') as fh:
        magic = fh.read(5)
    if magic != b'%PDF-':
        print('   BUKAN PDF:', f); bad += 1
print('   semua %PDF- OK' if bad == 0 else '   ADA MASALAH')
