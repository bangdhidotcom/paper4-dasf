#!/usr/bin/env python3
"""Verifikasi pasca-rename DGSF: 6 DOCX zip-valid + nol token lama + struktur utuh."""
import zipfile, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DOCX = [
    r'draft\per_bab\Bab 1.docx', r'draft\per_bab\Bab 2.docx',
    r'draft\per_bab\Bab 3.docx', r'draft\per_bab\Bab 4.docx',
    r'draft\per_bab\Bab 5.docx',
    r'draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx',
]
PAT = [b'DASF', b'Dasf', b'dasf', b'DBR-DAF', b'DBRDAF', b'dbrDaf', b'dbrdaf']
ok = True
for rel in DOCX:
    if not os.path.exists(rel):
        print('HILANG:', rel); ok = False; continue
    try:
        z = zipfile.ZipFile(rel)
        bad = z.testzip()
        if bad:
            print('CRC RUSAK:', rel, bad); ok = False; continue
        hits, ndraw, ntbl, nwsp = 0, 0, 0, 0
        for nm in z.namelist():
            d = z.read(nm)
            if nm.startswith('word/') and nm.endswith('.xml'):
                ndraw += d.count(b'<w:drawing')
                ntbl += d.count(b'<w:tbl>')
                nwsp += d.count(b'<wps:wsp>')
                for p in PAT:
                    c = d.count(p)
                    if c:
                        print('  SISA %s :: %s :: %s x%d' % (rel, nm, p.decode(), c))
                        hits += c
        status = 'OK' if hits == 0 else 'SISA %d' % hits
        print('%-58s zip=valid drawings=%d tbl=%d wsp=%d token_lama=%s' %
              (os.path.basename(rel), ndraw, ntbl, nwsp, status))
        if hits: ok = False
    except Exception as e:
        print('ERROR:', rel, e); ok = False

# DGSF harus ADA di dokumen final; GDSF (koreksi inkonsistensi) harus 0
z = zipfile.ZipFile(DOCX[-1])
allxml = b''.join(z.read(n) for n in z.namelist() if n.startswith('word/') and n.endswith('.xml'))
n_dgsf = allxml.count(b'DGSF')
n_gdsf = allxml.count(b'GDSF')
print('final: DGSF muncul %d kali, GDSF tersisa %d kali' % (n_dgsf, n_gdsf))
if n_dgsf == 0 or n_gdsf != 0:
    ok = False
print('\nVERIFIKASI DOCX:', 'LULUS' if ok else 'GAGAL')
sys.exit(0 if ok else 1)
