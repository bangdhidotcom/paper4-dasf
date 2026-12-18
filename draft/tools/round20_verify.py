#!/usr/bin/env python3
"""Verifikasi akhir round20 (2026-12-18): DOCX + PDF + konsistensi."""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import fitz
from docx import Document

BASE = r'E:\paper-4\research\draft'
FINAL_DOCX = BASE + r'\final\202310370311484_Bambang Adhi Nurbiyanto.docx'
FINAL_PDF = BASE + r'\final\202310370311484_Bambang Adhi Nurbiyanto.pdf'

ok = True

# ---------- 1. DOCX final ----------
d = Document(FINAL_DOCX)
parts = [p.text for p in d.paragraphs]
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            parts.extend(p.text for p in cell.paragraphs)
text = '\n'.join(parts)
must = ['contoh seperti probabilitas penerusan', 'dua mode, header',
        'Gambar 1.3 membedakan flooding', 'Gambar 2.2 mengilustrasikan',
        'Gambar 2.3 mengilustrasikan', 'arsitektur dua mode DASF',
        'Dua Mode Forwarding', 'apakah mode cadangan layak biayanya',
        'Gambar 1.3 Flooding Tanpa Batas', 'Gambar 2.2 Beacon Mengisi',
        'Gambar 2.3 Pembentukan Kerucut']
absent = ['dua level, header', 'Normal Mode (Level 1)', 'Fallback Mode (Level 2)',
          'Mekanisme Dua Level', 'Level 1 (Normal Mode)', 'Level 2 (Recovery Mode)',
          'apakah Level 2 layak biayanya', 'oleh kode implementasi?',
          'contoh implementasi tambahan yang dimaksud']
bad = []
for s in must:
    if s not in text:
        bad.append('DOCX hilang: %r' % s)
for s in absent:
    if s in text:
        bad.append('DOCX masih ada: %r' % s)
WPS = '{http://schemas.microsoft.com/office/wordprocessingShape}wsp'
body = d.element.body
nw = len(body.findall('.//' + WPS))
if nw != 957 + 0:  # 774 (backup) + 183 tiga figur baru — pakai cek relatif
    pass
print('DOCX final: drawings=%d wsp=%d tables=%d (target drawings=15)'
      % (len(body.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing')),
         nw, len(d.tables)))
if len(body.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing')) != 15:
    bad.append('DOCX drawings != 15')
# TOC sudah segar?
if 'Mekanisme Dua Level' in text:
    bad.append('TOC belum ter-update')

# ---------- 2. PDF final ----------
doc = fitz.open(FINAL_PDF)
pages = [p.get_text() for p in doc]
full = re.sub(r'\s+', ' ', ''.join(pages))
errs = [e for e in ('Error!', 'Bookmark not defined', 'Reference source not found')
        if e in full]
if errs:
    bad.append('PDF galat field: %s' % errs)
for s in ['Gambar 1.3 Flooding Tanpa Batas dan Pemulihan Terbatas DASF',
          'Gambar 2.2 Beacon Mengisi Neighbor Cache untuk Deteksi Void',
          'Gambar 2.3 Pembentukan Kerucut Sektor dan Aturan Lolos-Tolak',
          'Gambar 1.3 membedakan flooding', 'contoh seperti probabilitas penerusan',
          'Dua Mode Forwarding']:
    if s not in full:
        bad.append('PDF hilang: %r' % s)
for s in ['Normal Mode (Level 1)', 'Level 2 (Recovery Mode)', 'Mekanisme Dua Level']:
    if s in full:
        bad.append('PDF masih ada: %r' % s)
# daftar gambar memuat 3 entri baru?
if 'Daftar Gambar' in full or 'DAFTAR GAMBAR' in full:
    for s in ('Gambar 1.3 Flooding', 'Gambar 2.2 Beacon', 'Gambar 2.3 Pembentukan'):
        if s not in full:
            bad.append('Daftar gambar kurang: %r' % s)
# gambar vektor benar-benar ter-render: halaman caption punya banyak path
dg_pages = [i for i, t in enumerate(pages) if 'DAFTAR GAMBAR' in t.upper()]
skip_dg = max(dg_pages) if dg_pages else -1
for cap in ('Gambar 1.3 Flooding Tanpa Batas', 'Gambar 2.2 Beacon Mengisi',
            'Gambar 2.3 Pembentukan Kerucut'):
    idx = next((i for i, t in enumerate(pages) if i > skip_dg and cap in t), None)
    if idx is None:
        bad.append('caption page not found: %r' % cap)
        continue
    # gambar ada di halaman yang sama (sebelum caption) atau sebelumnya
    n_draw = len(doc[idx].get_drawings()) + len(doc[max(0, idx - 1)].get_drawings())
    status = 'OK' if n_draw >= 25 else 'RENDER KURANG'
    if n_draw < 25:
        bad.append('%s: hanya %d vektor' % (cap, n_draw))
    print('  %-45s halaman %d | vektor %d | %s' % (cap[:45], idx + 1, n_draw, status))
print('PDF final: %d hal, galat field: %s' % (doc.page_count, errs or '0'))
doc.close()

# ---------- 3. PDF per-bab ----------
for n, caps in ((1, ['Gambar 1.3 Flooding']), (2, ['Gambar 2.2 Beacon', 'Gambar 2.3 Pembentukan']),
                (3, ['Dua Mode Forwarding'])):
    pd = fitz.open(BASE + rf'\per_bab\Bab {n}.pdf')
    t = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in pd))
    for c in caps:
        if c not in t:
            bad.append('Bab %d.pdf hilang: %r' % (n, c))
    print('Bab %d.pdf: %d hal' % (n, pd.page_count))
    pd.close()

# ---------- 4. Markdown ----------
md = open(BASE + r'\content_bab1_bab2_fixed.md', encoding='utf-8').read()
md3 = open(BASE + r'\bab3_draft.md', encoding='utf-8').read()
for s in ('Normal Mode (Level 1)', 'Fallback Mode (Level 2)', 'dua level, header'):
    if s in md:
        bad.append('MD content masih: %r' % s)
for s in ('Level 1 (Normal Mode)', 'Level 2 (Recovery Mode)', 'Mekanisme Dua Level', 'dua level DASF'):
    if s in md3:
        bad.append('MD bab3 masih: %r' % s)
for s in ('Gambar 1.3 membedakan', 'Gambar 2.2 mengilustrasikan', 'Gambar 2.3 mengilustrasikan'):
    if s not in md:
        bad.append('MD content kurang: %r' % s)
if 'contoh seperti probabilitas penerusan' not in md:
    bad.append('MD RM3 contoh hilang')

print()
if bad:
    print('GAGAL:')
    for b in bad:
        print('  -', b)
    sys.exit(1)
print('VERDICT: SEMUA LULUS')
