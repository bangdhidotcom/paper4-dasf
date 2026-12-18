#!/usr/bin/env python3
"""rename_refs.py — Fase 2: rename 14 PDF referensi ke format "<n>. <Judul>.pdf"
sesuai penomoran daftar pustaka draft (urutan CIT = nomor [1]-[14]), lalu perbarui
rujukan aktif: MANIFEST.json, VERIFICATION_REPORT.md, references_master.{csv,json,bib}.
"""
import json, os, re, sys, io, hashlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'
PAPERS = os.path.join(ROOT, 'reference', 'papers')

# urutan CIT (build_combined.py) = nomor daftar pustaka draft
CIT = [
    ('Akyildiz2002', 1), ('Akyildiz2005', 2), ('Coutinho2016GEDAR', 3),
    ('Haque2020', 4), ('Heidemann2011', 5), ('Luo2021', 6),
    ('Martin2015AquaSimNG', 7), ('Mhemed2022', 8), ('Noh2013VAPR', 9),
    ('Wahid2011EEDBR', 10), ('Wang2018EAVARP', 11), ('Xie2006VBF', 12),
    ('Xie2010HHVBF', 13), ('Yan2008DBR', 14),
]
OLD = {k: k + '.pdf' for k, _ in CIT}

refs = json.load(open(os.path.join(ROOT, 'draft', 'references.json'), encoding='utf-8'))


def sanitize(title):
    # karakter ilegal Windows: \ / : * ? " < > |
    t = title.replace(': ', ' - ').replace(':', ' -')
    for ch in '\\/*?"<>|':
        t = t.replace(ch, '')
    return re.sub(r'\s+', ' ', t).strip()


mapping = {}   # key -> new filename
for key, num in CIT:
    mapping[key] = '%d. %s.pdf' % (num, sanitize(refs[key]['title']))

print('RENCANA RENAME:')
for key, num in CIT:
    print('  %-22s -> %s' % (key, mapping[key]))

# validasi dulu: semua file lama ada, tujuan belum bentrok
for key, num in CIT:
    src = os.path.join(PAPERS, OLD[key])
    dst = os.path.join(PAPERS, mapping[key])
    if not os.path.exists(src):
        raise SystemExit('SUMBER TIDAK ADA: ' + src)
    if os.path.exists(dst) and os.path.abspath(src) != os.path.abspath(dst):
        raise SystemExit('TUJUAN SUDAH TERPAKAI: ' + dst)

# simpan sha lama untuk verifikasi pasca-rename
sha_before = {}
for key, _ in CIT:
    sha_before[key] = hashlib.sha256(open(os.path.join(PAPERS, OLD[key]), 'rb').read()).hexdigest()

# eksekusi rename
for key, num in CIT:
    os.rename(os.path.join(PAPERS, OLD[key]), os.path.join(PAPERS, mapping[key]))
print('\nrename selesai:', len(CIT), 'file')

# ---- MANIFEST.json: perbarui filename per key
mpath = os.path.join(ROOT, 'MANIFEST.json')
man = json.load(open(mpath, encoding='utf-8'))
for m in man:
    if m['key'] in mapping:
        m['filename'] = mapping[m['key']]
with open(mpath, 'w', encoding='utf-8') as f:
    json.dump(man, f, ensure_ascii=False, indent=2)
print('MANIFEST.json diperbarui')

# ---- VERIFICATION_REPORT.md: tabel audit offline
vpath = os.path.join(ROOT, 'VERIFICATION_REPORT.md')
vt = open(vpath, encoding='utf-8').read()
n = 0
for key, _ in CIT:
    pat = '| %s | %s |' % (key, OLD[key])
    rep = '| %s | %s |' % (key, mapping[key])
    if pat in vt:
        vt = vt.replace(pat, rep)
        n += 1
open(vpath, 'w', encoding='utf-8').write(vt)
print('VERIFICATION_REPORT.md: %d baris tabel diperbarui' % n)

# ---- references_master.json: local_file_path utk entri kanonik (cocok via judul entri)
jpath = os.path.join(ROOT, 'reference', 'metadata', 'references_master.json')
data = json.load(open(jpath, encoding='utf-8'))
canon_by_title = {sanitize(refs[k]['title']).lower(): k for k, _ in CIT}
nj = 0
for ent in data.get('papers', []):
    t = sanitize(str(ent.get('title', ''))).lower()
    key = canon_by_title.get(t)
    if key and 'local_file_path' in ent:
        ent['local_file_path'] = 'reference/papers/' + mapping[key]
        nj += 1
with open(jpath, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print('references_master.json: %d local_file_path diperbarui' % nj)

# ---- references_master.csv: path kolom terakhir untuk baris kanonik
cpath = os.path.join(ROOT, 'reference', 'metadata', 'references_master.csv')
lines = open(cpath, encoding='utf-8').read().splitlines()
doi2key = {refs[k]['doi'].lower(): k for k, _ in CIT}
nc = 0
out = []
for ln in lines:
    key = None
    for doi, k in doi2key.items():
        if doi in ln.lower():
            key = k
            break
    if key and '"reference/papers/' in ln:
        ln = re.sub(r'"reference/papers/[^"]+"', '"reference/papers/%s"' % mapping[key], ln)
        nc += 1
    out.append(ln)
open(cpath, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('references_master.csv: %d baris path diperbarui' % nc)

# ---- references_master.bib: catatan lokal file quarantine (akurasi lokasi)
bpath = os.path.join(ROOT, 'reference', 'metadata', 'references_master.bib')
bt = open(bpath, encoding='utf-8').read()
bt2 = bt.replace('local file reference/papers/12_Wahid_2012_EEDBR.pdf',
                 'local file reference/papers/_quarantine/12_Wahid_2012_EEDBR.pdf')
if bt2 != bt:
    open(bpath, 'w', encoding='utf-8').write(bt2)
    print('references_master.bib: path quarantine diperbaiki')

# ---- VERIFIKASI PASCA-RENAME: sha identik + manifest cocok
print('\nVERIFIKASI PASCA-RENAME:')
ok = True
for key, _ in CIT:
    p = os.path.join(PAPERS, mapping[key])
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    same = h == sha_before[key]
    ok &= same
    print('  %s %-70s sha %s' % ('OK ' if same else 'BEDA', mapping[key], h[:12]))
man = json.load(open(mpath, encoding='utf-8'))
disk = {f for f in os.listdir(PAPERS) if os.path.isfile(os.path.join(PAPERS, f))}
mf = {m['filename'] for m in man}
print('manifest == disk:', mf == disk)
print('RINGKASAN:', 'LULUS' if ok and mf == disk else 'GAGAL')
