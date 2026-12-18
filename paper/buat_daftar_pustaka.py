#!/usr/bin/env python3
"""buat_daftar_pustaka.py — Susun paper/daftar_pustaka.md (nomor 1-25) dari
references.json (1-14) + crossref_baru/*.bib (15-25) + info EESR (22, pending)."""
import json, os, re, sys, io, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'

CIT = [('Akyildiz2002', 1), ('Akyildiz2005', 2), ('Coutinho2016GEDAR', 3),
       ('Haque2020', 4), ('Heidemann2011', 5), ('Luo2021', 6),
       ('Martin2015AquaSimNG', 7), ('Mhemed2022', 8), ('Noh2013VAPR', 9),
       ('Wahid2011EEDBR', 10), ('Wang2018EAVARP', 11), ('Xie2006VBF', 12),
       ('Xie2010HHVBF', 13), ('Yan2008DBR', 14)]
refs = json.load(open(os.path.join(ROOT, 'draft', 'references.json'), encoding='utf-8'))


def initials(given):
    out = []
    for w in given.strip().split():
        if '-' in w:
            out.append('-'.join(p[0] + '.' for p in w.split('-') if p))
        else:
            out.append(w[0] + '.')
    return ' '.join(out)


def bib_authors(a):
    # "Family, Given and Family2, Given2 ..." -> "Family, G., Family2, G2."
    parts = [p.strip() for p in a.split(' and ') if p.strip()]
    out = []
    for p in parts:
        if ',' in p:
            fam, giv = p.split(',', 1)
            out.append('%s, %s' % (fam.strip(), initials(giv)))
        else:
            out.append(p)
    return ', '.join(out)


def clean(s):
    return re.sub(r'\s+', ' ', s.replace('\u2013', '-').replace('\u2014', '-')
                  .replace('\ufffd', '-')).strip()


def parse_bib(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    def field(name):
        m = re.search(name + r'=\{([^{}]*)\}', t)
        return clean(m.group(1)) if m else ''
    return dict(authors=field('author'), title=field('title'), year=field('year'),
                journal=field('journal') or field('booktitle'), volume=field('volume'),
                number=field('number'), pages=field('pages'), doi=field('DOI'))


def fmt(authors, year, title, venue, vol, num, pages, doi):
    vp = ''
    if vol and num:
        vp = ', %s(%s)' % (vol, num)
    elif vol:
        vp = ', %s' % vol
    if pages:
        vp += ', ' + pages.replace('?', '-')
    sep = '' if authors.rstrip().endswith('.') else '.'
    return '%s%s %s. %s%s. DOI: %s' % (authors, sep, year, title + '.', vp, doi)


L = ['# DAFTAR PUSTAKA (Acuan Paper — 26 Referensi)', '',
     'Nomor [1]–[14] = daftar pustaka tesis (identik dengan DOCX final).',
     'Nomor 15–26 = referensi tambahan khusus paper (diverifikasi 2026-12-18, lihat',
     '`reference/metadata/verifikasi_referensi_baru.md`). Nomor 22 menunggu unduh-manual.', '',
     '## Nomor 1–14 (tesis)', '']
for k, n in CIT:
    r = refs[k]
    L.append('[%d] %s' % (n, fmt(r['authors'], r['year'], r['title'], r['venue'],
                                 r.get('volume', ''), r.get('number', ''),
                                 r.get('pages', ''), r['doi'])))
L.append('')
L.append('## Nomor 15–26 (tambahan paper)')
L.append('')
BIBDIR = os.path.join(ROOT, 'reference', 'metadata', 'crossref_baru')
bibmap = {
    15: '10_1186_s13638-023-02324-6.bib',
    16: '10_3390_s17102212.bib',
    17: '10_3390_s19194256.bib',
    18: '10_1109_ACCESS_2019_2928876.bib',
    19: '10_3390_s18051619.bib',
    20: '10_3390_jmse12122215.bib',
    21: '10_1038_s41598-025-29682-z.bib',
    23: '10_3390_s20041025.bib',
    24: '10_3390_jmse13040692.bib',
    25: '10_1109_ACCESS_2019_2955208.bib',
    26: '10_3390_s16010059.bib',
}
for n in range(15, 27):
    if n == 22:
        L.append('[22] Kumar, R., Shekhar, S., Garg, H., Kumar, M., Sharma, B., Kumar, S. 2022. '
                 'EESR: Energy efficient sector-based routing protocol for reliable data communication in UWSNs. '
                 'Computer Communications, 192, 268-278. DOI: 10.1016/j.comcom.2022.06.011. '
                 '*(file PDF menunggu unduh-manual — lihat verifikasi_referensi_baru.md)*')
        continue
    b = parse_bib(os.path.join(BIBDIR, bibmap[n]))
    L.append('[%d] %s' % (n, fmt(bib_authors(b['authors']), b['year'], b['title'],
                                 b['journal'], b['volume'], b['number'],
                                 b['pages'], b['doi'])))
out = os.path.join(ROOT, 'paper', 'daftar_pustaka.md')
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('ditulis:', out)
print('\n'.join(L[:8]))
print('...')
print('\n'.join(L[-6:]))
