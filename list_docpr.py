#!/usr/bin/env python3
"""Daftar wp:docPr name di 6 DOCX (untuk memastikan studio mana yang idempoten)."""
import zipfile, re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DOCX = [
    r'draft\per_bab\Bab 1.docx', r'draft\per_bab\Bab 2.docx',
    r'draft\per_bab\Bab 3.docx', r'draft\per_bab\Bab 4.docx',
    r'draft\per_bab\Bab 5.docx',
    r'draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx',
]
for rel in DOCX:
    z = zipfile.ZipFile(rel)
    d = z.read('word/document.xml').decode('utf-8', 'replace')
    names = re.findall(r'<wp:docPr[^>]*name="([^"]+)"', d)
    print(os.path.basename(rel) + ':')
    print('   ' + ', '.join(names))
