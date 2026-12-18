#!/usr/bin/env python3
"""Cek teks PDF final: GDSF ada, DASF hilang (case-sensitive)."""
import sys, io, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import fitz  # PyMuPDF

PDFS = [
    r'draft\final\202310370311484_Bambang Adhi Nurbiyanto.pdf',
] + sorted(glob.glob(r'draft\per_bab\*.pdf'))

ok = True
for rel in PDFS:
    if not os.path.exists(rel):
        print('HILANG:', rel); ok = False; continue
    d = fitz.open(rel)
    txt = ''.join(p.get_text() for p in d)
    n_dgsf = txt.count('DGSF')
    n_gdsf = txt.count('GDSF')
    n_dasf = txt.count('DASF') + txt.count('Dasf') + txt.count('dasf')
    n_dbr = txt.count('DBR-DAF') + txt.count('DBRDAF')
    status = 'OK' if (n_dasf == 0 and n_dbr == 0 and n_gdsf == 0
                      and n_dgsf > 0) else 'MASALAH'
    if status == 'MASALAH':
        ok = False
    print('%-52s hal=%d DGSF=%d GDSF=%d DASF=%d -> %s' %
          (os.path.basename(rel), d.page_count, n_dgsf, n_gdsf, n_dasf, status))
    d.close()

print('\nVERIFIKASI TEKS PDF:', 'LULUS' if ok else 'GAGAL')
sys.exit(0 if ok else 1)
