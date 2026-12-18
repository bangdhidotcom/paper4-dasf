#!/usr/bin/env python3
"""round20_daftar.py — Tambah 3 entri DAFTAR GAMBAR + bookmark PAGEREF
untuk Gambar 1.3 / 2.2 / 2.3 di DOCX final (idempoten).

Pola meniru apply_f1_f6_shapes.add_figure_list (round19).
"""
import sys, io, copy
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FIN = r'E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx'

ITEMS = [
    # (caption, number, title, anchor_prefix, bookmark)
    ("Gambar 1.3 Flooding Tanpa Batas dan Pemulihan Terbatas GDSF", "1.3",
     "Flooding Tanpa Batas dan Pemulihan Terbatas GDSF", "Gambar 1.2 ", "FigR20_13"),
    ("Gambar 2.2 Beacon Mengisi Neighbor Cache untuk Deteksi Void", "2.2",
     "Beacon Mengisi Neighbor Cache untuk Deteksi Void", "Gambar 2.1 ", "FigR20_22"),
    ("Gambar 2.3 Pembentukan Kerucut Sektor dan Aturan Lolos-Tolak", "2.3",
     "Pembentukan Kerucut Sektor dan Aturan Lolos-Tolak", "Gambar 2.2 ", "FigR20_23"),
]


def ptext(p):
    return ''.join(n.text or '' for n in p._p.iter(qn('w:t')))


def main():
    doc = Document(FIN)
    ps = doc.paragraphs

    # ---- 1. bookmark unik di tiap caption
    existing_names = {b.get(qn('w:name')) for b in doc.element.body.iter(qn('w:bookmarkStart'))}
    ids = [int(b.get(qn('w:id'))) for b in doc.element.body.iter(qn('w:bookmarkStart'))
           if (b.get(qn('w:id')) or '').isdigit()]
    next_id = max(ids) + 1 if ids else 1

    for cap, num, title, anchor_prefix, mark in ITEMS:
        caps = [p for p in ps if ptext(p).strip() == cap]
        if len(caps) != 1:
            raise SystemExit('caption %r: %d hit (harus 1)' % (cap, len(caps)))
        cp = caps[0]
        if mark not in existing_names:
            bs = OxmlElement('w:bookmarkStart')
            bs.set(qn('w:id'), str(next_id))
            bs.set(qn('w:name'), mark)
            be = OxmlElement('w:bookmarkEnd')
            be.set(qn('w:id'), str(next_id))
            next_id += 1
            # sisip setelah pPr (atau anak pertama)
            pPr = cp._p.find(qn('w:pPr'))
            if pPr is not None:
                pPr.addnext(bs)
            else:
                cp._p.insert(0, bs)
            cp._p.append(be)
            print('bookmark %s ditambahkan' % mark)
        else:
            print('bookmark %s sudah ada' % mark)

    # ---- 2. entri daftar (idempoten)
    ps = doc.paragraphs
    start = next(i for i, p in enumerate(ps) if ptext(p).strip() == 'DAFTAR GAMBAR')
    end = next(i for i in range(start + 1, len(ps)) if ptext(ps[i]).strip() == 'DAFTAR TABEL')
    entries = ps[start + 1:end]
    have = {ptext(p).strip()[:11] for p in entries}   # "Gambar X.Y "
    template = next((p for p in entries if ptext(p).startswith('Gambar 4.1 ')), None)
    if template is None:
        raise SystemExit('template entri Gambar 4.1 tidak ditemukan')

    def make_entry(num, title, mark):
        p = OxmlElement('w:p')
        tpl_pPr = template._p.find(qn('w:pPr'))
        if tpl_pPr is not None:
            p.append(copy.deepcopy(tpl_pPr))
        r1 = OxmlElement('w:r')
        rpr = OxmlElement('w:rPr')
        rpr.append(OxmlElement('w:b'))
        r1.append(rpr)
        t1 = OxmlElement('w:t')
        t1.set(qn('xml:space'), 'preserve')
        t1.text = 'Gambar %s ' % num
        r1.append(t1)
        p.append(r1)
        r2 = OxmlElement('w:r')
        t2 = OxmlElement('w:t')
        t2.text = title
        r2.append(t2)
        p.append(r2)
        r3 = OxmlElement('w:r')
        r3.append(OxmlElement('w:tab'))
        p.append(r3)
        # field PAGEREF
        rb = OxmlElement('w:r')
        fb = OxmlElement('w:fldChar')
        fb.set(qn('w:fldCharType'), 'begin')
        rb.append(fb)
        p.append(rb)
        ri = OxmlElement('w:r')
        it = OxmlElement('w:instrText')
        it.set(qn('xml:space'), 'preserve')
        it.text = ' PAGEREF %s \\h ' % mark
        ri.append(it)
        p.append(ri)
        rs = OxmlElement('w:r')
        fs = OxmlElement('w:fldChar')
        fs.set(qn('w:fldCharType'), 'separate')
        rs.append(fs)
        p.append(rs)
        rt = OxmlElement('w:r')
        tt = OxmlElement('w:t')
        tt.text = '0'
        rt.append(tt)
        p.append(rt)
        re_ = OxmlElement('w:r')
        fe = OxmlElement('w:fldChar')
        fe.set(qn('w:fldCharType'), 'end')
        re_.append(fe)
        p.append(re_)
        return p

    for cap, num, title, anchor_prefix, mark in ITEMS:
        # muat ulang daftar entri tiap iterasi (entri baru dari iterasi sebelumnya ikut terlihat)
        ps_now = doc.paragraphs
        start = next(i for i, p in enumerate(ps_now) if ptext(p).strip() == 'DAFTAR GAMBAR')
        end = next(i for i in range(start + 1, len(ps_now)) if ptext(ps_now[i]).strip() == 'DAFTAR TABEL')
        entries = ps_now[start + 1:end]
        key = 'Gambar %s ' % num
        if any(ptext(p).startswith(key) for p in entries):
            print('entri %s sudah ada' % key)
            continue
        tgt = None
        for p in entries:
            if ptext(p).startswith(anchor_prefix):
                tgt = p
        if tgt is None:
            raise SystemExit('anchor entri %r tidak ditemukan' % anchor_prefix)
        newp = make_entry(num, title, mark)
        tgt._p.addnext(newp)
        print('entri %s disisipkan setelah %s' % (key.strip(), anchor_prefix.strip()))

    doc.save(FIN)
    print('disimpan:', FIN)


if __name__ == '__main__':
    main()
