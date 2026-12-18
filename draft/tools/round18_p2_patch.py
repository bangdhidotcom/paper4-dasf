#!/usr/bin/env python3
"""round18_p2_patch.py — Sisipkan 2 kalimat P2 (2026-12-18) ke DOCX Bab3, Bab4, final.
Teknik: append run-level saja (tanpa graft). Lihat round18_patch.py untuk aturan umum.
Pemakaian: python round18_p2_patch.py [--promote]
"""
import copy, os, shutil, sys, io, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.run import Run

BASE = r'E:\paper-4\research\draft'
WORK = os.path.join(BASE, 'tools', '_work', 'round18_p0_fixes')
STAGE = os.path.join(WORK, 'stage')
FINAL_NAME = '202310370311484_Bambang Adhi Nurbiyanto.docx'
PATHS = {
    'Bab3': os.path.join(BASE, 'per_bab', 'Bab 3.docx'),
    'Bab4': os.path.join(BASE, 'per_bab', 'Bab 4.docx'),
    'FINAL': os.path.join(BASE, 'final', FINAL_NAME),
}

P2_BAB3 = [
    (' Selama fase itu, penyetelan parameter sektor sempat menghasilkan PDR NO_VOID 51,4% pada ', ''),
    ('seed', 'i'),
    (' 1 tetapi tidak bertahan pada validasi lintas ', ''),
    ('seed', 'i'),
    (', sehingga parameter dikunci pada desain akhir tanpa penyetelan lanjutan (transparansi desain).', ''),
]
P2_BAB4 = [
    (' Interval kepercayaan 95% pada Tabel 4.1–4.9 dihitung per kombinasi secara individual, bukan simultan untuk seluruh keluarga interval.', ''),
]


def ptext(p):
    return ''.join(r.text for r in p.runs)


def find_para(doc, needle, where=''):
    hits = [p for p in doc.paragraphs if needle in ptext(p)]
    if len(hits) != 1:
        raise SystemExit(f'[{where}] NEEDLE {needle!r}: {len(hits)} hit (harus 1)')
    return hits[0]


def append_segments(p, segments, where=''):
    base_r = p.runs[-1]._r
    anchor = base_r
    for text, fmt in segments:
        new_r = copy.deepcopy(base_r)
        for child in list(new_r):
            if child.tag in (qn('w:t'), qn('w:br'), qn('w:tab'), qn('w:cr')):
                new_r.remove(child)
        rPr = new_r.find(qn('w:rPr'))
        if rPr is None:
            rPr = OxmlElement('w:rPr')
            new_r.insert(0, rPr)
        t = OxmlElement('w:t')
        t.text = text
        t.set(qn('xml:space'), 'preserve')
        new_r.append(t)
        r = Run(new_r, p)
        r.italic = True if 'i' in fmt else False
        r.bold = True if 'b' in fmt else False
        anchor.addnext(new_r)
        anchor = new_r


def counts(path):
    doc = Document(path)
    body = doc.element.body
    WPS = '{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}wsp'
    return dict(paras=len(doc.paragraphs), tables=len(doc.tables),
                drawings=len(body.findall('.//' + qn('w:drawing'))),
                wsp=len(body.findall('.//' + WPS)))


def operations(key, doc):
    log = []
    if key in ('Bab3', 'FINAL'):
        p = find_para(doc, 'Klaim final tetap mengikuti kedisiplinan K5 pada Bab IV.', key)
        append_segments(p, P2_BAB3, key)
        log.append('P2-1 append tuning-transparency OK')
    if key in ('Bab4', 'FINAL'):
        p = find_para(doc, 'perhitungan ulang Holm dan sensitivitas dapat direproduksi', key)
        append_segments(p, P2_BAB4, key)
        log.append('P2-2 append CI-individual OK')
    return log


def run_patch():
    ok = True
    for key, path in PATHS.items():
        doc = Document(path)
        log = operations(key, doc)
        out = os.path.join(STAGE, os.path.basename(path))
        doc.save(out)
        co, cs = counts(path), counts(out)
        same = (co['drawings'] == cs['drawings'] and co['wsp'] == cs['wsp']
                and co['tables'] == cs['tables'] and cs['paras'] == co['paras'])
        with zipfile.ZipFile(out) as z:
            z_ok = z.testzip() is None
        ok &= same and z_ok
        print(f'{"OK " if same and z_ok else "GAGAL"} {key}: {log} | drawings {co["drawings"]}->{cs["drawings"]} | '
              f'wsp {co["wsp"]}->{cs["wsp"]} | tables {co["tables"]}->{cs["tables"]} | paras {co["paras"]}->{cs["paras"]}')
    print('STAGE', 'LULUS' if ok else 'GAGAL')
    return ok


CHECKS = {
    'Bab3': ['penyetelan parameter sektor sempat menghasilkan PDR NO_VOID 51,4%'],
    'Bab4': ['dihitung per kombinasi secara individual, bukan simultan'],
    'FINAL': ['penyetelan parameter sektor sempat menghasilkan PDR NO_VOID 51,4%',
              'dihitung per kombinasi secara individual, bukan simultan'],
}


def run_verify(paths, label):
    ok = True
    print(f'-- VERIFIKASI {label} --')
    for key, path in paths.items():
        doc = Document(path)
        text = '\n'.join(p.text for p in doc.paragraphs)
        miss = [s for s in CHECKS[key] if s not in text]
        c = counts(path)
        cb = counts(os.path.join(WORK, 'before', os.path.basename(path)))
        shape_ok = (c['drawings'] == cb['drawings'] and c['wsp'] == cb['wsp'] and c['tables'] == cb['tables'])
        if miss or not shape_ok:
            ok = False
            print(f'GAGAL {key}: hilang={miss} shapes/tables identik backup={shape_ok}')
        else:
            print(f'OK   {key} (shapes {c["wsp"]} == backup {cb["wsp"]})')
    return ok


if __name__ == '__main__':
    if '--promote' in sys.argv:
        stage = {k: os.path.join(STAGE, os.path.basename(v)) for k, v in PATHS.items()}
        for k, p in stage.items():
            shutil.copy2(p, PATHS[k])
            print('promoted', os.path.basename(PATHS[k]))
        ok = run_verify(PATHS, 'BERKAS UTAMA')
    else:
        ok = run_patch()
    sys.exit(0 if ok else 1)
