#!/usr/bin/env python3
"""fix_paths.py — Perbaikan lanjutan path di references_master.{json,csv} pasca-rename.
  1. entri json yang gagal-cocok judul (karakter tak terlihat / judul versi pendek)
     dipetakan ke file kanonik nomor baru (fingerprint alfanumerik + prefix unik).
  2. path lama yang menunjuk file karantina dikoreksi ke lokasi _quarantine/ yang asli.
"""
import json, re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'
CIT_KEYS = ['Akyildiz2002', 'Akyildiz2005', 'Coutinho2016GEDAR', 'Haque2020',
            'Heidemann2011', 'Luo2021', 'Martin2015AquaSimNG', 'Mhemed2022',
            'Noh2013VAPR', 'Wahid2011EEDBR', 'Wang2018EAVARP', 'Xie2006VBF',
            'Xie2010HHVBF', 'Yan2008DBR']
refs = json.load(open(os.path.join(ROOT, 'draft', 'references.json'), encoding='utf-8'))
man = {m['key']: m['filename'] for m in json.load(open(os.path.join(ROOT, 'MANIFEST.json'), encoding='utf-8'))}


def fp(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())


canon_fp = {fp(refs[k]['title']): k for k in CIT_KEYS}

QUARANTINE = {  # path lama -> lokasi asli di _quarantine/
    '12_Wahid_2012_EEDBR.pdf': '_quarantine/12_Wahid_2012_EEDBR.pdf',
    'Pressure Routing for Underwater Sensor Networks.pdf': '_quarantine/1_Lee_2010_Pressure_Routing.pdf',
}

# ---------- json ----------
jpath = os.path.join(ROOT, 'reference', 'metadata', 'references_master.json')
data = json.load(open(jpath, encoding='utf-8'))
n_title = n_quar = 0
for ent in data.get('papers', []):
    p = ent.get('local_file_path', '')
    base = os.path.basename(p)
    # aturan karantina dulu (berbasis path yang tercatat)
    if base in QUARANTINE:
        ent['local_file_path'] = 'reference/papers/' + QUARANTINE[base]
        n_quar += 1
        continue
    if not p or os.path.basename(p)[0].isdigit():
        continue  # sudah benar / tanpa path
    f = fp(ent.get('title', ''))
    key = canon_fp.get(f)
    if key is None and len(f) >= 45:
        cands = [k for k2, k in canon_fp.items() if k2.startswith(f[:60])]
        if len(cands) == 1:
            key = cands[0]
    if key:
        ent['local_file_path'] = 'reference/papers/' + man[key]
        n_title += 1
with open(jpath, 'w', encoding='utf-8') as fh:
    json.dump(data, fh, ensure_ascii=False, indent=2)
print('json: %d path via judul, %d path karantina' % (n_title, n_quar))

# ---------- csv ----------
cpath = os.path.join(ROOT, 'reference', 'metadata', 'references_master.csv')
lines = open(cpath, encoding='utf-8').read().splitlines()
nq = 0
out = []
for ln in lines:
    for old, new in QUARANTINE.items():
        if '"reference/papers/%s"' % old in ln:
            ln = ln.replace('"reference/papers/%s"' % old, '"reference/papers/%s"' % new)
            nq += 1
    out.append(ln)
open(cpath, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('csv: %d path karantina diperbaiki' % nq)

# ---------- verifikasi ----------
print('\nVERIFIKASI:')
data = json.load(open(jpath, encoding='utf-8'))
stale = [e.get('local_file_path') for e in data['papers']
         if e.get('local_file_path') and not os.path.basename(e['local_file_path'])[0].isdigit()
         and not e['local_file_path'].split('papers/')[-1].startswith('_quarantine')]
print('json path kanonik yang belum benar:', stale or 'tidak ada (bersih)')
bad = []
for e in data['papers']:
    p = e.get('local_file_path', '')
    if p:
        full = os.path.join(ROOT, p.replace('/', os.sep))
        if not os.path.exists(full):
            bad.append(p)
print('json path yang menunjuk file TIDAK ADA di disk:')
for b in bad:
    print('   -', b)
