#!/usr/bin/env python3
"""round20_docx_patch.py — Patch teks round20 (2026-12-18):
  Opsi A (hapus "Level" dari mode), contoh RM3, "dua level"->"dua mode",
  rujukan Gambar 1.3/2.2/2.3 ke paragraf anchor.
Backup: draft/tools/_work/round20_text/before/. Stage: _work/round20_text/stage/.
Pemakaian: python round20_docx_patch.py [--promote]
"""
import copy, os, shutil, subprocess, sys, io, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.run import Run

BASE = r'E:\paper-4\research\draft'
PANDOC = r'C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe'
WORK = os.path.join(BASE, 'tools', '_work', 'round20_text')
BEFORE = os.path.join(WORK, 'before')
STAGE = os.path.join(WORK, 'stage')
for p in (BEFORE, STAGE):
    os.makedirs(p, exist_ok=True)

FINAL_NAME = '202310370311484_Bambang Adhi Nurbiyanto.docx'
PATHS = {
    'Bab1': os.path.join(BASE, 'per_bab', 'Bab 1.docx'),
    'Bab2': os.path.join(BASE, 'per_bab', 'Bab 2.docx'),
    'Bab3': os.path.join(BASE, 'per_bab', 'Bab 3.docx'),
    'FINAL': os.path.join(BASE, 'final', FINAL_NAME),
}
MD_B12 = os.path.join(BASE, 'content_bab1_bab2_fixed.md')


def md_line(path, startswith):
    for line in open(path, encoding='utf-8'):
        if line.startswith(startswith):
            return line.strip()
    raise SystemExit('MD line tidak ditemukan: %r' % startswith)


def ptext(p):
    return ''.join(r.text for r in p.runs)


def find_para(doc, needle, where=''):
    hits = [p for p in doc.paragraphs if needle in ptext(p)]
    if len(hits) != 1:
        raise SystemExit('[%s] NEEDLE %r: %d hit (harus 1)' % (where, needle, len(hits)))
    return hits[0]


def find_cell_para(doc, needle, where=''):
    hits = []
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if needle in ptext(p):
                        hits.append(p)
    if len(hits) != 1:
        raise SystemExit('[%s] CELL NEEDLE %r: %d hit (harus 1)' % (where, needle, len(hits)))
    return hits[0]


def replace_in_para(p, old, new, where=''):
    runs = p.runs
    texts = [r.text for r in runs]
    full = ''.join(texts)
    idx = full.find(old)
    if idx < 0:
        raise SystemExit('[%s] OLD tidak ada: %r\n  para=%r' % (where, old[:70], full[:160]))
    end = idx + len(old)
    spans, pos = [], 0
    for t in texts:
        spans.append((pos, pos + len(t)))
        pos += len(t)
    aff = [i for i, (s, e) in enumerate(spans) if e > idx and s < end]
    first, last = aff[0], aff[-1]
    prefix = texts[first][:max(0, idx - spans[first][0])]
    suffix = texts[last][max(0, end - spans[last][0]):]
    runs[first].text = prefix + new + (suffix if first == last else '')
    for i in aff[1:-1]:
        runs[i].text = ''
    if first != last:
        runs[last].text = suffix


def append_run(p, text):
    base_r = p.runs[-1]._r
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
    Run(new_r, p).italic = False
    base_r.addnext(new_r)


def graft_para(p_old, md_text, ref_path, where=''):
    frag_md = os.path.join(STAGE, 'frag.md')
    frag_docx = os.path.join(STAGE, 'frag.docx')
    with open(frag_md, 'w', encoding='utf-8') as f:
        f.write(md_text.strip() + '\n')
    r = subprocess.run([PANDOC, frag_md, '-f', 'markdown', '-t', 'docx',
                        f'--reference-doc={ref_path}', '-o', frag_docx],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('[%s] pandoc gagal: %s' % (where, r.stderr))
    fdoc = Document(frag_docx)
    ps = [p for p in fdoc.paragraphs if p.text.strip()]
    new_p = copy.deepcopy(ps[0]._p)
    old_pPr = p_old._p.find(qn('w:pPr'))
    new_pPr = new_p.find(qn('w:pPr'))
    if new_pPr is not None:
        new_p.remove(new_pPr)
    if old_pPr is not None:
        new_p.insert(0, copy.deepcopy(old_pPr))
    p_old._p.addprevious(new_p)
    p_old._p.getparent().remove(p_old._p)


def counts(path):
    doc = Document(path)
    body = doc.element.body
    WPS = '{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}wsp'
    return dict(paras=len(doc.paragraphs), tables=len(doc.tables),
                drawings=len(body.findall('.//' + qn('w:drawing'))),
                wsp=len(body.findall('.//' + WPS)),
                omml=len(body.findall('.//' + qn('m:oMath'))))


def operations(key, doc, ref_path):
    log = []
    if key in ('Bab1', 'FINAL'):
        p = find_para(doc, 'tanpa menambahkan parameter keputusan baru', key)
        frag = md_line(MD_B12, '3. Bagaimana cara kerja mode cadangan berbasis sektor')
        if frag.startswith('3. '):
            frag = frag[3:]
        graft_para(p, frag, ref_path, key)
        log.append('G1 graft RM3 + contoh OK')
        p = find_cell_para(doc, 'dua level, header', key)
        replace_in_para(p, 'dua level, header', 'dua mode, header', key)
        log.append('G2 sel Tabel 1.1 dua mode OK')
        p = find_para(doc, 'kolisi paket (tabrakan antarpaket)', key)
        append_run(p, ' Gambar 1.3 membedakan flooding tanpa batas dengan pemulihan terbatas DASF.')
        log.append('G3 rujukan Gambar 1.3 OK')

    if key in ('Bab2', 'FINAL'):
        p = find_para(doc, 'Normal Mode (Level 1)', key)
        replace_in_para(p, 'Normal Mode (Level 1)', 'Normal Mode', key)
        log.append('T1 buang (Level 1) OK')
        p = find_para(doc, 'Fallback Mode (Level 2)', key)
        replace_in_para(p, 'Fallback Mode (Level 2)', 'Fallback Mode', key)
        log.append('T2 buang (Level 2) OK')
        p = find_para(doc, 'paket ditandai FALLBACK sejak awal', key)
        append_run(p, ' Gambar 2.2 mengilustrasikan bagaimana beacon mengisi cache tetangga yang menjadi bahan kedua deteksi tersebut.')
        log.append('T3 rujukan Gambar 2.2 OK')
        p = find_para(doc, 'tidak memengaruhi keputusan routing', key)
        append_run(p, ' Gambar 2.3 mengilustrasikan pembentukan kerucut sektor dan aturan lolos-tolak kandidat.')
        log.append('T4 rujukan Gambar 2.3 OK')

    if key in ('Bab3', 'FINAL'):
        p = find_para(doc, 'arsitektur dua level DASF', key)
        replace_in_para(p, 'arsitektur dua level DASF', 'arsitektur dua mode DASF', key)
        log.append('T5 arsitektur dua mode OK')
        p = find_para(doc, 'Mekanisme Dua Level', key)
        replace_in_para(p, 'Mekanisme Dua Level', 'Dua Mode Forwarding', key)
        log.append('T6 judul 3.3.1 OK')
        p = find_para(doc, 'Level 1 (Normal Mode)', key)
        replace_in_para(p, 'Level 1 (Normal Mode)', 'Normal Mode', key)
        log.append('T7 list Mode 1 OK')
        p = find_para(doc, 'Level 2 (Recovery Mode)', key)
        replace_in_para(p, 'Level 2 (Recovery Mode)', 'Fallback Mode', key)
        log.append('T8 list Mode 2 OK')
        p = find_cell_para(doc, 'apakah Level 2 layak biayanya', key)
        replace_in_para(p, 'apakah Level 2 layak biayanya', 'apakah mode cadangan layak biayanya', key)
        log.append('T9 sel Tabel 3.1 OK')
    return log


def run_patch():
    # backup sekali
    if not os.path.exists(os.path.join(BEFORE, os.path.basename(PATHS['FINAL']))):
        for k, p in PATHS.items():
            shutil.copy2(p, os.path.join(BEFORE, os.path.basename(p)))
        print('backup dibuat di', BEFORE)
    ok = True
    for key, path in PATHS.items():
        doc = Document(path)
        log = operations(key, doc, path)
        out = os.path.join(STAGE, os.path.basename(path))
        doc.save(out)
        co, cs = counts(path), counts(out)
        same = (co['drawings'] == cs['drawings'] and co['wsp'] == cs['wsp']
                and co['tables'] == cs['tables'] and co['paras'] == cs['paras'])
        with zipfile.ZipFile(out) as z:
            z_ok = z.testzip() is None
        ok &= same and z_ok
        print('%s %s: %s | drawings %d->%d wsp %d->%d tables %d->%d paras %d->%d'
              % ('OK ' if same and z_ok else 'GAGAL', key, '; '.join(log),
                 co['drawings'], cs['drawings'], co['wsp'], cs['wsp'],
                 co['tables'], cs['tables'], co['paras'], cs['paras']))
    print('STAGE', 'LULUS' if ok else 'GAGAL')
    return ok


CHECKS = {
    'Bab1': [('BARU', 'contoh implementasi tambahan yang dimaksud'),
             ('BARU', 'dua mode, header'),
             ('BARU', 'Gambar 1.3 membedakan flooding'),
             ('LAMA', 'dua level, header'),
             ('LAMA', 'oleh kode implementasi?'),
             ('LAMA', 'Normal Mode (Level 1)')],
    'Bab2': [('BARU', 'Gambar 2.2 mengilustrasikan'),
             ('BARU', 'Gambar 2.3 mengilustrasikan'),
             ('LAMA', 'Normal Mode (Level 1)'),
             ('LAMA', 'Fallback Mode (Level 2)'),
             ('LAMA', 'Level 1'),
             ('LAMA', 'Level 2')],
    'Bab3': [('BARU', 'arsitektur dua mode DASF'),
             ('BARU', 'Dua Mode Forwarding'),
             ('BARU', 'apakah mode cadangan layak biayanya'),
             ('LAMA', 'dua level DASF'),
             ('LAMA', 'Mekanisme Dua Level'),
             ('LAMA', 'Level 1 (Normal Mode)'),
             ('LAMA', 'Level 2 (Recovery Mode)'),
             ('LAMA', 'apakah Level 2 layak biayanya')],
    'FINAL': [('BARU', 'contoh implementasi tambahan yang dimaksud'),
              ('BARU', 'dua mode, header'),
              ('BARU', 'Gambar 1.3 membedakan flooding'),
              ('BARU', 'Gambar 2.2 mengilustrasikan'),
              ('BARU', 'Gambar 2.3 mengilustrasikan'),
              ('BARU', 'arsitektur dua mode DASF'),
              ('BARU', 'Dua Mode Forwarding'),
              ('BARU', 'apakah mode cadangan layak biayanya'),
              ('LAMA', 'dua level, header'),
              ('LAMA', 'Normal Mode (Level 1)'),
              ('LAMA', 'Fallback Mode (Level 2)'),
              ('LAMA', 'Mekanisme Dua Level'),
              ('LAMA', 'Level 1 (Normal Mode)'),
              ('LAMA', 'Level 2 (Recovery Mode)'),
              ('LAMA', 'apakah Level 2 layak biayanya')],
}


def all_text(doc):
    parts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                parts.extend(p.text for p in cell.paragraphs)
    return '\n'.join(parts)


def run_verify(paths, label):
    ok = True
    print('-- VERIFIKASI %s --' % label)
    for key, path in paths.items():
        doc = Document(path)
        text = all_text(doc)
        bad = []
        for kind, s in CHECKS[key]:
            found = s in text
            if kind == 'BARU' and not found:
                bad.append('BARU hilang: %r' % s)
            if kind == 'LAMA' and found:
                bad.append('LAMA masih ada: %r' % s)
        c = counts(path)
        cb = counts(os.path.join(BEFORE, os.path.basename(path)))
        for k in ('drawings', 'wsp', 'tables'):
            if c[k] != cb[k]:
                bad.append('%s %d->%d (harus identik backup)' % (k, cb[k], c[k]))
        if key == 'FINAL' and c['paras'] != cb['paras']:
            bad.append('paras %d->%d (harus delta 0)' % (cb['paras'], c['paras']))
        if bad:
            ok = False
            print('GAGAL %s:' % key)
            for b in bad:
                print('   -', b)
        else:
            print('OK   %s (drawings %d, tables %d)' % (key, c['drawings'], c['tables']))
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
