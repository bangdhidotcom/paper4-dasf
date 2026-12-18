#!/usr/bin/env python3
"""Inspeksi paragraf target patch round18 (2026-12-17). Read-only."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.oxml.ns import qn

BASE = r'E:\paper-4\research\draft'
TARGETS = [
    (BASE + r'\per_bab\Bab 1.docx', [
        'kolisi paket (tabrakan antarpaket)',
        'kompatibilitas struktur tetapi tidak dibaca',
    ]),
    (BASE + r'\per_bab\Bab 2.docx', [
        'memenuhi syarat signifikansi pada 11 kombinasi',
    ]),
    (BASE + r'\per_bab\Bab 3.docx', [
        'aplikasi 4 kbps per sumber',
        'diaktifkan secara penuh',
        '4 kbps per sumber, beban kanal',
    ]),
    (BASE + r'\per_bab\Bab 4.docx', [
        '27 uji Wilcoxon berpasangan belum',
        'Rata-rata dihitung dari 18 kondisi',
        'Kemenangan terbesar terjadi',
        'Tidak ada klaim unicast',
    ]),
    (BASE + r'\per_bab\Bab 5.docx', [
        'terbukti secara signifikan pada 11 kombinasi',
        'Seluruh transmisi protokol menggunakan',
        'Evaluasi terbatas pada muatan data',
        'bukan pengendalian tingkat kesalahan',
    ]),
    (BASE + r'\final\202310370311484_Bambang Adhi Nurbiyanto.docx', [
        '1216-1229',
        'Peng, Z., Cui, J.H.',
        'Tidak ada klaim unicast',
        'Seluruh transmisi protokol menggunakan',
    ]),
]

for path, needles in TARGETS:
    print('=' * 90)
    print(path.split('\\')[-1])
    doc = Document(path)
    paras = doc.paragraphs
    for nd in needles:
        hits = [(i, p) for i, p in enumerate(paras) if nd in p.text]
        print(f'\n-- NEEDLE: {nd!r} -> {len(hits)} hit(s)')
        for i, p in hits[:3]:
            pPr = p._p.find(qn('w:pPr'))
            style = p.style.name if p.style is not None else '?'
            num = ''
            if pPr is not None and pPr.find(qn('w:numPr')) is not None:
                num = ' [numPr]'
            runs = p.runs
            rinfo = ' | '.join(f'{r.text[:28]!r}{"i" if r.italic else ""}{"b" if r.bold else ""}' for r in runs[:6])
            print(f'   idx={i} style={style!r}{num} nruns={len(runs)}')
            print(f'   text={p.text[:170]!r}')
            print(f'   runs[:6]= {rinfo}')
print('\nDONE')
