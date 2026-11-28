# -*- coding: utf-8 -*-
"""Post-process DOCX gabungan: daftar bergaya contoh, nomor list restart, spasi rumus.

Dijalankan setelah build_combined.py, sebelum finalize_word.ps1.
"""
import re
import zipfile
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from lxml import etree

ROOT = Path(r'E:\paper-4\research')
DOCX = ROOT / 'draft' / 'final' / '202310370311484_Bambang Adhi Nurbiyanto.docx'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
HEADS = ('DAFTAR GAMBAR', 'DAFTAR TABEL', 'DAFTAR RUMUS', 'DAFTAR PUSTAKA', 'DAFTAR ISI')
ORDER = ('DAFTAR GAMBAR', 'DAFTAR TABEL', 'DAFTAR RUMUS', 'DAFTAR PUSTAKA')
CAP_GAMBAR = re.compile(r'^Gambar\s+\d+\.\d+\s+[A-Z]')
CAP_TABEL = re.compile(r'^Tabel\s+\d+\.\d+\.\s')
CAP_RUMUS = re.compile(r'^Rumus\s+\d+\.\d+\.')
BAB_RE = re.compile(r'^BAB\s+[IVX]+\b')
HEADING_1_RE = re.compile(r'^BAB\s+[IVX]+\s')

TITLE = ('DASF: Depth-Aware Sector-based Forwarding dengan Deteksi Void '
         'Dual-Level untuk UWSN')
# Bentuk koma dipakai untuk normalisasi dua arah dari naskah lama.
TITLE_COMMA = TITLE.replace('DASF:', 'DASF,', 1)
KW_ID = 'Kata Kunci: UWSN, DBR, Deteksi Void, Sector-Based Forwarding, DASF, Dual-Mode, Energy-Aware.'
KW_EN = 'Keywords: UWSN, DBR, Void Detection, Sector-Based Forwarding, DASF, Dual-Mode, Energy-Aware.'


def text_of(p):
    return ''.join(t.text or '' for t in p.iter(W + 't')).strip()


def set_run_font(run, bold=False):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.bold = bold


def add_pagerun(p, bookmark):
    r = p.add_run()
    set_run_font(r)
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = f' PAGEREF {bookmark} \\h '
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = '1'
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end')
    r._r.extend([b, it, sep, t, e])


def bookmark_paragraph(p, name, bid):
    start = OxmlElement('w:bookmarkStart')
    start.set(qn('w:id'), str(bid)); start.set(qn('w:name'), name)
    p._p.insert(0, start)
    end = OxmlElement('w:bookmarkEnd'); end.set(qn('w:id'), str(bid))
    p._p.append(end)


def clear_old(paras):
    for p in paras:
        for el in list(p._p.iter()):
            if el.tag == qn('w:bookmarkStart') and (el.get(qn('w:name')) or '').startswith('DASFRef'):
                el.getparent().remove(el)
            elif el.tag == qn('w:bookmarkEnd'):
                el.getparent().remove(el)
            elif el.tag == qn('w:instrText') and 'PAGEREF DASFRef' in (el.text or ''):
                run = el.getparent()
                for child in list(run):
                    if child.tag in (qn('w:fldChar'), qn('w:instrText'), qn('w:t')):
                        run.remove(child)
                run.append(OxmlElement('w:t'))


def build_daftar(doc):
    paras = list(doc.paragraphs)
    clear_old(paras)

    heads = {}
    for i, p in enumerate(paras):
        t = text_of(p._p)
        if t in HEADS:
            heads[t] = i
    if not all(h in heads for h in ORDER):
        raise SystemExit('Heading daftar tidak lengkap')

    body_start = next(i for i, p in enumerate(paras) if re.match(r'^BAB\s+I\b', text_of(p._p)))
    ends = {a: (heads[b] if b != 'DAFTAR PUSTAKA' else body_start)
            for a, b in zip(ORDER, ORDER[1:])}
    daftar_idx = set()
    for a in ORDER[:-1]:
        daftar_idx.update(range(heads[a] + 1, ends[a]))

    # kumpulkan caption asli (di luar daftar) sebelum penghapusan
    caps = {'Gambar': [], 'Tabel': [], 'Rumus': []}
    for i, p in enumerate(paras):
        if i in daftar_idx:
            continue
        t = text_of(p._p)
        if CAP_GAMBAR.match(t):
            caps['Gambar'].append((p, t))
        elif CAP_TABEL.match(t):
            caps['Tabel'].append((p, t))
        elif CAP_RUMUS.match(t):
            caps['Rumus'].append((p, t))

    def sortkey(item):
        m = re.search(r'(\d+)\.(\d+)', text_of(item[0]._p))
        return (int(m.group(1)), int(m.group(2))) if m else (99, 99)
    caps['Gambar'].sort(key=sortkey)
    caps['Tabel'].sort(key=sortkey)
    caps['Rumus'].sort(key=sortkey)

    counts = {k: len(v) for k, v in caps.items()}
    print('CAPTIONS FOUND:', counts)

    bid = 1000
    refs = {}
    for kind in ('Gambar', 'Tabel', 'Rumus'):
        refs[kind] = []
        for p, title in caps[kind]:
            name = f'DASFRef{bid}'
            bookmark_paragraph(p, name, bid)
            refs[kind].append((title, name))
            bid += 1

    # hapus isi daftar lama
    for i in sorted(daftar_idx, reverse=True):
        el = paras[i]._p
        el.getparent().remove(el)

    # tulis entri baru sebelum heading berikutnya
    heads2 = {}
    for i, p in enumerate(doc.paragraphs):
        t = text_of(p._p)
        if t in HEADS:
            heads2[t] = p
    body_start_p = paras[body_start]
    for a, b in zip(ORDER, ORDER[1:]):
        ref = body_start_p if a == 'DAFTAR RUMUS' else heads2[b]
        for title, name in refs[a.split()[1].title()]:
            p = doc.add_paragraph()
            ref._p.addprevious(p._p)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(14), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            m = re.match(r'^(Gambar|Tabel|Rumus)\s+\d+\.\d+\.?(?:\s|$)', title)
            label = title[:m.end()].rstrip() if m else title.split()[0] + ' ' + title.split()[1]
            rest = title[m.end():].strip() if m else title
            r1 = p.add_run(label + ' ')
            set_run_font(r1, bold=True)
            r2 = p.add_run((rest + ' ') if rest else ' ')
            set_run_font(r2)
            r3 = p.add_run('\t')
            set_run_font(r3)
            add_pagerun(p, name)


def _insert_abstract(nr, ab):
    """Insert abstractNum before the first w:num element."""
    first_num = nr.find(W + 'num')
    if first_num is not None:
        first_num.addprevious(ab)
    else:
        nr.append(ab)


def _build_fmt_map(nr):
    """Return {numId: {ilvl: numFmt}} from current numbering."""
    abs_by_id = {}
    for ab in nr.findall(W + 'abstractNum'):
        abs_by_id[ab.get(W + 'abstractNumId')] = ab
    fmt_map = {}
    for n in nr.findall(W + 'num'):
        nid = n.get(W + 'numId')
        aid_el = n.find(W + 'abstractNumId')
        aid = aid_el.get(W + 'val') if aid_el is not None else None
        ab = abs_by_id.get(aid)
        lv = {}
        if ab is not None:
            for lvl in ab.findall(W + 'lvl'):
                nf = lvl.find(W + 'numFmt')
                lv[lvl.get(W + 'ilvl')] = nf.get(W + 'val') if nf is not None else 'decimal'
        fmt_map[nid] = lv
    return fmt_map


def _ensure_abstracts(nr):
    """Ensure abstractNum 901 (decimal) and 900 (bullet) exist with full 9 levels."""
    # Remove any existing 900/901 to recreate fresh each pass
    for ab in list(nr.findall(W + 'abstractNum')):
        if ab.get(W + 'abstractNumId') in ('900', '901'):
            nr.remove(ab)

    # Decimal parent abstract 901
    dec = OxmlElement('w:abstractNum'); dec.set(W + 'abstractNumId', '901')
    mlt = OxmlElement('w:multiLevelType'); mlt.set(W + 'val', 'hybridMultilevel'); dec.append(mlt)
    for ilvl in range(9):
        lvl = OxmlElement('w:lvl'); lvl.set(W + 'ilvl', str(ilvl))
        start = OxmlElement('w:start'); start.set(W + 'val', '1'); lvl.append(start)
        nf = OxmlElement('w:numFmt'); nf.set(W + 'val', 'decimal'); lvl.append(nf)
        lt = OxmlElement('w:lvlText'); lt.set(W + 'val', f'%{ilvl+1}.'); lvl.append(lt)
        lj = OxmlElement('w:lvlJc'); lj.set(W + 'val', 'left'); lvl.append(lj)
        ppr = OxmlElement('w:pPr')
        tabs = OxmlElement('w:tabs'); tab = OxmlElement('w:tab')
        tab.set(W + 'val', 'num'); tab.set(W + 'pos', str(720 + 720 * ilvl)); tabs.append(tab); ppr.append(tabs)
        ind = OxmlElement('w:ind'); ind.set(W + 'left', str(720 + 720 * ilvl)); ind.set(W + 'hanging', '360'); ppr.append(ind)
        lvl.append(ppr)
        dec.append(lvl)
    _insert_abstract(nr, dec)

    # Bullet abstract 900
    bul = OxmlElement('w:abstractNum'); bul.set(W + 'abstractNumId', '900')
    mlt = OxmlElement('w:multiLevelType'); mlt.set(W + 'val', 'hybridMultilevel'); bul.append(mlt)
    for ilvl in range(9):
        lvl = OxmlElement('w:lvl'); lvl.set(W + 'ilvl', str(ilvl))
        start = OxmlElement('w:start'); start.set(W + 'val', '1'); lvl.append(start)
        nf = OxmlElement('w:numFmt'); nf.set(W + 'val', 'bullet'); lvl.append(nf)
        lt = OxmlElement('w:lvlText'); lt.set(W + 'val', '\u2022'); lvl.append(lt)
        lj = OxmlElement('w:lvlJc'); lj.set(W + 'val', 'left'); lvl.append(lj)
        ppr = OxmlElement('w:pPr')
        tabs = OxmlElement('w:tabs'); tab = OxmlElement('w:tab')
        # bullet left indent deeper than corresponding decimal parent
        left = 720 + 360 * max(1, ilvl)
        tab.set(W + 'val', 'num'); tab.set(W + 'pos', str(left)); tabs.append(tab); ppr.append(tabs)
        ind = OxmlElement('w:ind'); ind.set(W + 'left', str(left)); ind.set(W + 'hanging', '360'); ppr.append(ind)
        lvl.append(ppr)
        rpr = OxmlElement('w:rPr'); fonts = OxmlElement('w:rFonts')
        for attr in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
            fonts.set(W + attr, 'Times New Roman')
        fonts.set(W + 'hint', 'default'); rpr.append(fonts); lvl.append(rpr)
        bul.append(lvl)
    _insert_abstract(nr, bul)


def _strip_firstline(ppr):
    """Remove firstLine/firstLineChars from w:ind on a paragraph with numPr."""
    ind = ppr.find(W + 'ind')
    if ind is None:
        ind = OxmlElement('w:ind'); ppr.append(ind)
    for attr in ('firstLine', 'firstLineChars'):
        if ind.get(W + attr) is not None:
            del ind.attrib[W + attr]


def fix_numbering(xml_bytes, numbering_bytes):
    """Renumber list blocks: decimal parents '1.' restart each block; bullets '•' deeper indent.
    Also unnumber explanations after bold labels (only for decimal numFmt)."""
    root = etree.fromstring(xml_bytes)
    nr = etree.fromstring(numbering_bytes)

    # Build fmt map from existing numbering (before we remove nums)
    fmt_map = _build_fmt_map(nr)

    # --- label tebal + penjelasannya: penjelasan tidak ikut bernomor (hanya untuk decimal) ---
    allp = list(root.iter(W + 'p'))
    unnum = 0
    for i, p in enumerate(allp):
        runs = [r for r in p.iter(W + 'r') if any(t.text for t in r.iter(W + 't'))]
        if not runs:
            continue
        boldish = all(any(rpr.find(W + 'b') is not None for rpr in r.iter(W + 'rPr')) for r in runs)
        txt = text_of(p)
        if not (boldish and txt and len(txt) <= 70 and not txt.endswith('.')):
            continue
        if i + 1 >= len(allp):
            continue
        q = allp[i + 1]
        qppr = q.find(W + 'pPr')
        if qppr is None:
            continue
        qnp = qppr.find(W + 'numPr')
        if qnp is None:
            continue
        qnid_el = qnp.find(W + 'numId')
        qilvl_el = qnp.find(W + 'ilvl')
        qnid = qnid_el.get(W + 'val') if qnid_el is not None else 'x'
        qilvl = qilvl_el.get(W + 'val') if qilvl_el is not None else '0'
        qfmt = fmt_map.get(qnid, {}).get(qilvl, 'decimal')
        if qfmt == 'bullet':
            continue  # don't unnumber bullet continuations
        qppr.remove(qnp)
        ind = qppr.find(W + 'ind')
        if ind is None:
            ind = OxmlElement('w:ind'); qppr.append(ind)
        ind.set(qn('w:left'), '680')
        unnum += 1
    print('LABEL explanation unnumbered', unnum)

    # Ensure our abstracts exist
    _ensure_abstracts(nr)

    # --- petakan blok ---
    blocks = []
    cur = None
    prev_sub = False
    pending_gap = True
    label_chain = None
    for p in allp:
        ppr = p.find(W + 'pPr')
        np = ppr.find(W + 'numPr') if ppr is not None else None
        if np is None:
            # Baris kosong di antara label dan penjelasan tidak memutus rantai
            # penomoran. Judul/section non-kosong memutus rantai tersebut.
            if text_of(p):
                label_chain = None
            ind = ppr.find(W + 'ind') if ppr is not None else None
            if ind is not None and ind.get(W + 'left') == '680':
                continue
            cur = None
            prev_sub = False
            pending_gap = True
            continue
        nid_el = np.find(W + 'numId'); ilvl_el = np.find(W + 'ilvl')
        nid = nid_el.get(W + 'val') if nid_el is not None else 'x'
        ilvl = int(ilvl_el.get(W + 'val')) if ilvl_el is not None else 0
        fmt = fmt_map.get(nid, {}).get(str(ilvl), 'decimal')
        is_bullet = (fmt == 'bullet')
        key = (nid, ilvl, is_bullet)
        ptxt = text_of(p)
        is_label = bool(not is_bullet and ilvl == 0 and ptxt
                        and len(ptxt) <= 80 and _bold_text(p) == ptxt)
        in_chain = label_chain is not None
        if ilvl == 0:
            if cur is None or cur['key'] != key:
                cur = {'key': key, 'paras': [], 'bullet': is_bullet,
                       'ilvl': 0, 'gap': pending_gap, 'label': is_label,
                       'chain': in_chain}
                blocks.append(cur)
                pending_gap = False
            cur['paras'].append(p)
            prev_sub = False
        else:
            if prev_sub and blocks and blocks[-1]['key'] == key:
                blocks[-1]['paras'].append(p)
            else:
                sub = {'key': key, 'paras': [p], 'bullet': is_bullet,
                       'ilvl': ilvl, 'gap': pending_gap, 'label': False,
                       'chain': in_chain}
                blocks.append(sub)
                pending_gap = False
            prev_sub = True
        if is_label and label_chain is None:
            label_chain = True

    # --- hapus semua num lama ---
    for n in list(nr.findall(W + 'num')):
        nr.remove(n)

    # --- assign new numId per block ---
    next_id = 1
    decimal_run_id = None
    last_label_id = None
    for bi, b in enumerate(blocks):
        if not b['paras']:
            continue
        if not b.get('chain'):
            last_label_id = None
        reuse = None
        if b.get('label') and b.get('chain') and last_label_id is not None:
            # Label dalam satu rangkaian memakai numId yang sama walaupun
            # dipisah baris kosong dan paragraf penjelasan.
            reuse = last_label_id
        elif (not b['bullet'] and b['ilvl'] == 0 and not b.get('gap')
                and bi > 0 and decimal_run_id is not None):
            prev = blocks[bi - 1]
            if prev['bullet'] and prev['ilvl'] == 0 and prev['paras']:
                reuse = decimal_run_id
        if reuse is not None:
            nid_val = reuse
        else:
            nid_val = str(next_id)
            num = OxmlElement('w:num'); num.set(W + 'numId', nid_val)
            aid = OxmlElement('w:abstractNumId')
            aid.set(W + 'val', '900' if b['bullet'] else '901')
            num.append(aid)
            ov = OxmlElement('w:lvlOverride'); ov.set(qn('w:ilvl'), str(b['ilvl']))
            so = OxmlElement('w:startOverride'); so.set(qn('w:val'), '1')
            ov.append(so); num.append(ov)
            nr.append(num)
            next_id += 1
            if not b['bullet'] and b['ilvl'] == 0:
                decimal_run_id = nid_val
        if b.get('label') and b.get('chain') and not b['bullet'] and b['ilvl'] == 0:
            last_label_id = nid_val
        for p in b['paras']:
            ppr = p.find(W + 'pPr')
            np = ppr.find(W + 'numPr')
            np.find(W + 'numId').set(W + 'val', nid_val)
            # set indentation on paragraph & strip firstLine
            _strip_firstline(ppr)
            ind = ppr.find(W + 'ind')
            if ind is None:
                ind = OxmlElement('w:ind'); ppr.append(ind)
            if b['bullet']:
                left = 720 + 360 * max(1, b['ilvl'])
            else:
                left = 720 + 720 * b['ilvl']
            ind.set(W + 'left', str(left))
            ind.set(W + 'hanging', '360')
    print('NUMBERING blocks', len(blocks), 'paragraphs retagged',
          sum(len(b['paras']) for b in blocks))
    return (etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True),
            etree.tostring(nr, xml_declaration=True, encoding='UTF-8', standalone=True))


def add_table_borders(xml_bytes):
    """Add 0.5pt black borders to all tables in document.xml."""
    root = etree.fromstring(xml_bytes)
    count = 0
    for tbl in root.iter(W + 'tbl'):
        tblPr = tbl.find(W + 'tblPr')
        if tblPr is None:
            tblPr = OxmlElement('w:tblPr'); tbl.insert(0, tblPr)
        # remove existing borders
        for old in tblPr.findall(W + 'tblBorders'):
            tblPr.remove(old)
        b = OxmlElement('w:tblBorders')
        for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            e = OxmlElement('w:' + edge)
            e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4')
            e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000')
            b.append(e)
        # insert before tblLayout/tblCellMar/tblLook/tblCaption/tblDescription if present
        ref = None
        for tag in ('tblLayout', 'tblCellMar', 'tblLook', 'tblCaption', 'tblDescription'):
            found = tblPr.find(W + tag)
            if found is not None:
                ref = found
                break
        if ref is not None:
            ref.addprevious(b)
        else:
            tblPr.append(b)
        count += 1
    print('TABLE borders applied to', count, 'tables')
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def add_chapter_page_breaks(xml_bytes):
    """Set pageBreakBefore on BAB II..V paragraphs, skip if preceded by sectPr."""
    root = etree.fromstring(xml_bytes)
    body = root.find(W + 'body')
    added = 0
    for ch in list(body):
        if ch.tag != W + 'p':
            continue
        t = text_of(ch)
        is_chapter = bool(BAB_RE.match(t))
        is_appendix = bool(re.match(r'^LAMPIRAN\s+[AB]\s', t))
        if not (is_chapter or is_appendix):
            continue
        # Hanya judul bab aktif (Heading 1), bukan paragraf sistematika yang diawali "BAB I ... berisi".
        ppr0 = ch.find(W + 'pPr')
        sty = ppr0.find(W + 'pStyle') if ppr0 is not None else None
        style_id = sty.get(W + 'val') if sty is not None else ''
        if style_id.lower() not in ('heading1', '1', 'heading2', '2'):
            continue
        if len(t) > 60 or (is_chapter and not HEADING_1_RE.match(t)):
            continue
        # skip BAB I (first chapter) if preceded by section break paragraph
        prv = ch.getprevious()
        already_section = False
        if prv is not None and prv.tag == W + 'p':
            ppr = prv.find(W + 'pPr')
            if ppr is not None and ppr.find(W + 'sectPr') is not None:
                already_section = True
        ppr = ch.find(W + 'pPr')
        if ppr is None:
            ppr = OxmlElement('w:pPr'); ch.insert(0, ppr)
        pbb = ppr.find(W + 'pageBreakBefore')
        if already_section:
            if pbb is not None:
                ppr.remove(pbb)
        else:
            if pbb is None:
                pbb = OxmlElement('w:pageBreakBefore')
                # insert after pStyle/keepNext/keepLines if present
                idx = 0
                for child in list(ppr):
                    if child.tag in (W + 'pStyle', W + 'keepNext', W + 'keepLines'):
                        idx = list(ppr).index(child) + 1
                ppr.insert(idx, pbb)
                added += 1
    print('CHAPTER page breaks added', added)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def audit_colons(xml_bytes):
    """Count ':' in prose paragraphs (exclude captions, DOI, URL, OMML)."""
    root = etree.fromstring(xml_bytes)
    total = 0
    samples = []
    for p in root.iter(W + 'p'):
        t = text_of(p)
        if ':' not in t:
            continue
        if p.find('.//' + M + 'oMath') is not None:
            continue
        if CAP_GAMBAR.match(t) or CAP_TABEL.match(t) or CAP_RUMUS.match(t):
            continue
        if 'DOI:' in t or 'http' in t or 'www.' in t or 'doi.org' in t:
            continue
        # Label judul dan kata kunci memakai titik dua sesuai permintaan akhir.
        clean = t.replace(TITLE, '').replace(TITLE_COMMA, '')
        clean = clean.replace('Kata Kunci:', '').replace('Keywords:', '')
        cnt = clean.count(':')
        if cnt == 0:
            continue
        total += cnt
        if len(samples) < 25:
            samples.append(t[:120])
    print('COLON AUDIT prose colons', total)
    for s in samples:
        print('  COLON:', s)
    return total


def set_heading_spacing(doc):
    """Set space_before/after on Heading 1/2/3 styles."""
    for nm in ('Heading 1', 'Heading 2', 'Heading 3'):
        try:
            st = doc.styles[nm]
        except KeyError:
            continue
        pf = st.paragraph_format
        pf.space_before = Pt(12)
        pf.space_after = Pt(6)
        pf.keep_with_next = True


def _set_para_text(p, txt):
    runs = p.runs
    if not runs:
        p.add_run(txt)
        return
    runs[0].text = txt
    for r in runs[1:]:
        r.text = ''


def fix_front_matter(doc):
    """Selaraskan abstrak dan label bagian depan dengan naskah final."""
    new_title = TITLE
    abstract_id = (
        'Perkembangan Jaringan Sensor Nirkabel (WSN) ke lingkungan bawah air '
        'menghasilkan Jaringan Sensor Bawah Air (Underwater Wireless Sensor '
        'Networks, UWSN). Jaringan ini menghadapi tantangan berupa rambatan '
        'suara yang lambat, kapasitas kirim data yang terbatas, atenuasi '
        'sinyal, dan kemunculan void yaitu area kosong tanpa node penerus. '
        'Penelitian ini mengusulkan DASF (Depth-Aware Sector-based Forwarding), '
        'protokol routing gabungan dengan dua mode kerja. Mode normal meniru '
        'DBR melalui holding time berbasis kedalaman dan pembatalan kiriman '
        'ganda. Mode cadangan berbasis sektor hanya aktif ketika void '
        'terdeteksi. Pengujian dilakukan dengan ns-3.42 dan Aqua-Sim-NG pada '
        'volume 1000 × 500 × 100 m dengan tiga densitas dan tiga skenario '
        'void. Matriks utama terdiri atas 1080 run dari empat protokol dengan '
        '30 seed. Analisis memakai interval kepercayaan 95% dan uji Wilcoxon '
        'signed-rank berpasangan. DASF mencapai keunggulan signifikan pada 11 '
        'kombinasi skenario terutama pada kondisi void dan densitas jarang, '
        'dengan penurunan energi per paket terkirim. Kenaikan delay hingga '
        '+716 ms menjadi trade-off yang dilaporkan secara transparan.'
    )
    abstract_en = (
        'Extending Wireless Sensor Networks (WSN) to underwater environments '
        'produces Underwater Wireless Sensor Networks (UWSN). This network '
        'faces slow sound propagation, limited data bandwidth, signal '
        'attenuation, and void regions without a forwarding node. This '
        'research proposes DASF (Depth-Aware Sector-based Forwarding), a '
        'hybrid routing protocol with two operating modes. The normal mode '
        'imitates DBR through depth-based holding time and duplicate '
        'cancellation. The sector-based fallback mode is activated only when '
        'a void is detected. Evaluation uses ns-3.42 with Aqua-Sim-NG on a '
        '1000 × 500 × 100 m volume with three densities and three void '
        'scenarios. The main matrix contains 1080 runs of four protocols '
        'with 30 seeds. Analysis uses 95% confidence intervals and paired '
        'Wilcoxon signed-rank tests. DASF achieves significant gains in 11 '
        'scenario combinations, mainly under void and sparse conditions, '
        'with lower energy per delivered packet. A delay increase of up to '
        '+716 ms is reported transparently as the trade-off.'
    )
    kw_id = KW_ID
    kw_en = KW_EN
    subs = [
        ('DASF: Depth-Aware Sector-based Forwarding', new_title),
        ('DASF, Depth-Aware Sector-based Forwarding', new_title),
        ('Disusun Oleh :', 'Disusun Oleh'),
        ('Perkembangan Jaringan Sensor Nirkabel (WSN) ke lingkungan', abstract_id),
        ('Extending Wireless Sensor Networks (WSN) to underwater', abstract_en),
        ('Kata Kunci', kw_id),
        ('Keywords', kw_en),
        ('kepada:', 'kepada pihak berikut.'),
        ('Sumber:', 'Sumber'),
        ('Total baris:', 'Total baris'),
    ]
    changed = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        for old, new in subs:
            if t.startswith(old):
                if t != new:
                    _set_para_text(p, new)
                    changed += 1
                break
    # Kalimat pengantar memuat judul dan frasa "kepada:" di tengah paragraf.
    for p in doc.paragraphs:
        t = p.text
        n = t
        n = n.replace(TITLE, new_title)
        n = n.replace(TITLE_COMMA, new_title)
        n = n.replace('Kata Kunci UWSN,', kw_id)
        n = n.replace('Keywords UWSN,', kw_en)
        n = n.replace('Kata Kunci: UWSN,', kw_id)
        n = n.replace('Keywords: UWSN,', kw_en)
        n = n.replace('kepada:', 'kepada pihak berikut.')
        if n != t:
            _set_para_text(p, n)
            changed += 1
    print('FRONT MATTER fixes', changed)


def set_toc_styles(doc):
    """Gaya TOC memakai TNR 12, rata kiri, dengan indent bertingkat per level.

    Entri level 2 dan 3 lebih menjorok ke dalam supaya hierarki heading
    tetap terbaca pada daftar isi.
    """
    changed = []
    for st in doc.styles:
        sid = st.style_id or ''
        nm = (st.name or '').lower().replace(' ', '')
        m = re.fullmatch(r'toc(\d+)', nm) or re.fullmatch(r'TOC(\d+)', sid)
        if not m:
            continue
        level = int(m.group(1))
        st.font.name = 'Times New Roman'
        st.font.size = Pt(12)
        pf = st.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.left_indent = Cm(0.6 * (level - 1)) if level > 1 else Cm(0)
        pf.first_line_indent = Cm(0)
        changed.append((sid, level))
    print('TOC styles normalized', changed)


def _is_empty_p(el):
    return el is not None and el.tag == W + 'p' and not text_of(el)


def _ensure_blank_before(el):
    prev = el.getprevious()
    if not _is_empty_p(prev):
        el.addprevious(OxmlElement('w:p'))
        return 1
    return 0


def _ensure_blank_after(el):
    nxt = el.getnext()
    if not _is_empty_p(nxt):
        el.addnext(OxmlElement('w:p'))
        return 1
    return 0


def _bold_text(p):
    """Teks yang memang ditebalkan langsung pada sebuah paragraf."""
    parts = []
    for r in p.findall(W + 'r'):
        rpr = r.find(W + 'rPr')
        bold = False
        if rpr is not None:
            for tag in ('b', 'bCs'):
                el = rpr.find(W + tag)
                if el is not None and el.get(W + 'val', '1') not in ('0', 'false', 'off'):
                    bold = True
        if bold:
            parts.append(''.join(t.text or '' for t in r.findall(W + 't')))
    return ''.join(parts).strip()


def remove_continuation_bullets(xml_bytes):
    """Hilangkan bullet pada paragraf penjelasan di bawah label tebal.

    Label bernomor dan penjelasannya kini dipisah oleh baris kosong di Markdown.
    Pandoc tetap memberi numPr pada paragraf kedua, sehingga Word menampilkan
    bullet di depan penjelasan. Fungsi ini membuang numPr hanya bila paragraf
    sebelumnya adalah label tebal pendek yang seluruhnya tebal.
    """
    root = etree.fromstring(xml_bytes)
    body = root.find(W + 'body')
    removed = 0
    for p in list(body.iter(W + 'p')):
        ppr = p.find(W + 'pPr')
        np = ppr.find(W + 'numPr') if ppr is not None else None
        if np is None:
            continue
        ilvl_el = np.find(W + 'ilvl')
        if ilvl_el is not None and ilvl_el.get(W + 'val') not in (None, '0'):
            continue
        t = text_of(p)
        if not t:
            continue
        prev = p.getprevious()
        while prev is not None and prev.tag == W + 'p' and not text_of(prev):
            prev = prev.getprevious()
        if prev is None or prev.tag != W + 'p':
            continue
        ppr0 = prev.find(W + 'pPr')
        np0 = ppr0.find(W + 'numPr') if ppr0 is not None else None
        if np0 is None:
            continue
        ilvl0 = np0.find(W + 'ilvl')
        if ilvl0 is not None and ilvl0.get(W + 'val') not in (None, '0'):
            continue
        pt = text_of(prev)
        bt = _bold_text(prev)
        if not pt or len(pt) > 80 or bt != pt or len(t) <= len(pt):
            continue
        ppr.remove(np)
        # Jangan biarkan label berada di bawah halaman tanpa penjelasannya.
        ppr0 = prev.find(W + 'pPr')
        if ppr0 is not None and ppr0.find(W + 'keepNext') is None:
            ppr0.insert(0, OxmlElement('w:keepNext'))
        ind = ppr.find(W + 'ind')
        if ind is None:
            ind = OxmlElement('w:ind'); ppr.append(ind)
        ind.set(W + 'left', '720')
        ind.set(W + 'hanging', '0')
        ind.set(W + 'firstLine', '0')
        removed += 1
    print('CONTINUATION bullets removed', removed)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def normalize_bullet_fonts(numbering_bytes):
    """Paksa semua bullet memakai U+2022 dengan font Times New Roman.

    Tanpa rFonts eksplisit Word memakai Symbol dan menulis glyph private-use
    F095 yang tampil sebagai kotak pada PDF.
    """
    nr = etree.fromstring(numbering_bytes)
    changed = 0
    for ab in nr.findall(W + 'abstractNum'):
        for lvl in ab.findall(W + 'lvl'):
            nf = lvl.find(W + 'numFmt')
            if nf is None or nf.get(W + 'val') != 'bullet':
                continue
            lt = lvl.find(W + 'lvlText')
            if lt is None:
                lt = OxmlElement('w:lvlText'); lvl.append(lt)
            lt.set(W + 'val', '\u2022')
            rpr = lvl.find(W + 'rPr')
            if rpr is None:
                rpr = OxmlElement('w:rPr'); lvl.append(rpr)
            rf = rpr.find(W + 'rFonts')
            if rf is None:
                rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
            for attr in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
                rf.set(W + attr, 'Times New Roman')
            rf.set(W + 'hint', 'default')
            for attr in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
                rf.attrib.pop(qn('w:' + attr), None)
            changed += 1
    print('BULLET glyph normalized', changed)
    return etree.tostring(nr, xml_declaration=True, encoding='UTF-8', standalone=True)


def center_and_space(xml_bytes, numbering_bytes):
    """Rata tengah tabel, caption, gambar, rumus; jarak kosong; notasi bullet."""
    root = etree.fromstring(xml_bytes)
    nr = etree.fromstring(numbering_bytes)

    # Pilih numId yang mengarah ke abstractNum bergaya bullet.
    bullet_abs = set()
    for ab in nr.findall(W + 'abstractNum'):
        lv = ab.find(W + 'lvl')
        nf = lv.find(W + 'numFmt') if lv is not None else None
        if nf is not None and nf.get(W + 'val') == 'bullet':
            bullet_abs.add(ab.get(W + 'abstractNumId'))
    bullet_num = None
    for n in nr.findall(W + 'num'):
        a = n.find(W + 'abstractNumId')
        if a is not None and a.get(W + 'val') in bullet_abs:
            bullet_num = n.get(W + 'numId')
            break
    if bullet_num is None and bullet_abs:
        new_id = max([int(n.get(W + 'numId')) for n in nr.findall(W + 'num')] + [0]) + 1
        n = OxmlElement('w:num'); n.set(qn('w:numId'), str(new_id))
        a = OxmlElement('w:abstractNumId'); a.set(qn('w:val'), sorted(bullet_abs)[0])
        n.append(a); nr.append(n)
        bullet_num = str(new_id)

    added = 0
    centered_tbl = 0
    centered_cap = 0
    bullet_notes = 0

    # Tabel: rata tengah dan jarak kosong sebelum/sesudah.
    for tbl in root.iter(W + 'tbl'):
        tblPr = tbl.find(W + 'tblPr')
        if tblPr is None:
            tblPr = OxmlElement('w:tblPr'); tbl.insert(0, tblPr)
        jc = tblPr.find(W + 'jc')
        if jc is None:
            jc = OxmlElement('w:jc'); tblPr.append(jc)
        jc.set(qn('w:val'), 'center')
        centered_tbl += 1
        added += _ensure_blank_before(tbl)
        added += _ensure_blank_after(tbl)

    # Paragraf caption, gambar, rumus, dan notasi.
    for p in list(root.iter(W + 'p')):
        t = text_of(p)
        is_caption = bool(CAP_GAMBAR.match(t) or CAP_TABEL.match(t) or CAP_RUMUS.match(t))
        if is_caption and 'PAGEREF DASFRef' not in etree.tostring(p, encoding='unicode'):
            ppr = p.find(W + 'pPr')
            if ppr is None:
                ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
            jc = ppr.find(W + 'jc')
            if jc is None:
                jc = OxmlElement('w:jc'); ppr.append(jc)
            jc.set(qn('w:val'), 'center')
            centered_cap += 1
            added += _ensure_blank_before(p)
        if p.find('.//' + W + 'drawing') is not None:
            ppr = p.find(W + 'pPr')
            if ppr is None:
                ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
            jc = ppr.find(W + 'jc')
            if jc is None:
                jc = OxmlElement('w:jc'); ppr.append(jc)
            jc.set(qn('w:val'), 'center')
            added += _ensure_blank_before(p)
            added += _ensure_blank_after(p)
        if p.find('.//' + M + 'oMathPara') is not None:
            ppr = p.find(W + 'pPr')
            if ppr is None:
                ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
            jc = ppr.find(W + 'jc')
            if jc is None:
                jc = OxmlElement('w:jc'); ppr.append(jc)
            jc.set(qn('w:val'), 'center')
        # Notasi rumus memakai bullet, bukan angka.
        if t.startswith('adalah') and p.find('.//' + M + 'oMath') is not None and bullet_num:
            ppr = p.find(W + 'pPr')
            if ppr is not None:
                np = ppr.find(W + 'numPr')
                if np is not None:
                    nid = np.find(W + 'numId')
                    if nid is None:
                        nid = OxmlElement('w:numId'); np.append(nid)
                    if nid.get(W + 'val') != bullet_num:
                        nid.set(qn('w:val'), bullet_num)
                        bullet_notes += 1

    print('CENTER tables', centered_tbl, 'captions', centered_cap)
    print('BLANK paragraphs added', added)
    print('NOTATION switched to bullet', bullet_notes)
    return (etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True),
            etree.tostring(nr, xml_declaration=True, encoding='UTF-8', standalone=True))


def _token_length(tc):
    """Panjang token terpanjang dalam satu sel, dipakai untuk alokasi kolom."""
    txt = text_of(tc).replace('\u0394', 'X').replace('\u00d7', 'x')
    toks = re.findall(r'[^\s]+', txt)
    return max([len(t) for t in toks] or [1])


def fix_table_widths(xml_bytes):
    """Atur lebar tabel agar muat area teks tanpa memotong kata.

    Tabel berskolom banyak mendapat alokasi berbasis token terpanjang per
    kolom, bukan sekadar skala proporsional, supaya LARGE_VOID dan EEDBR
    tetap utuh pada ukuran huruf 12 pt.
    """
    root = etree.fromstring(xml_bytes)
    scaled = 0
    max_width = 7800
    for tbl in root.iter(W + 'tbl'):
        tblPr = tbl.find(W + 'tblPr')
        if tblPr is None:
            continue
        lay = tblPr.find(W + 'tblLayout')
        if lay is None:
            lay = OxmlElement('w:tblLayout'); tblPr.append(lay)
        lay.set(qn('w:type'), 'fixed')
        w = tblPr.find(W + 'tblW')
        if w is None:
            w = OxmlElement('w:tblW'); tblPr.append(w)
        w.set(qn('w:w'), '5000')
        w.set(qn('w:type'), 'pct')
        mar = tblPr.find(W + 'tblCellMar')
        if mar is None:
            mar = OxmlElement('w:tblCellMar'); tblPr.append(mar)
        for side in ('left', 'right'):
            el = mar.find(W + side)
            if el is None:
                el = OxmlElement('w:' + side); mar.append(el)
            el.set(qn('w:w'), '40')
            el.set(qn('w:type'), 'dxa')

        grid = tbl.find(W + 'tblGrid')
        if grid is None:
            continue
        cols = grid.findall(W + 'gridCol')
        ncol = len(cols)
        if not ncol:
            continue
        widths = [int(c.get(W + 'w') or 0) for c in cols]

        if ncol >= 8:
            # Alokasi khusus untuk tabel perbandingan delapan kolom. Kolom Void
            # perlu lebih lebar agar LARGE_VOID tidak pecah pada ukuran 12 pt.
            preset = [900, 1800, 900, 750, 700, 700, 900, 1150]
            if ncol == 8:
                base = list(preset)
            else:
                longest = [1] * ncol
                for tr in tbl.findall(W + 'tr'):
                    tcs = tr.findall(W + 'tc')
                    for ci, tc in enumerate(tcs[:ncol]):
                        longest[ci] = max(longest[ci], _token_length(tc))
                base = [max(380, 118 * length + 50) for length in longest]
            factor = min(1.0, max_width / float(sum(base)))
            new = [max(340, round(v * factor)) for v in base]
        else:
            total = sum(widths)
            if not total:
                continue
            factor = min(1.0, max_width / float(total))
            new = [max(260, round(v * factor)) for v in widths]

        for c, v in zip(cols, new):
            c.set(qn('w:w'), str(v))
        # Tetapkan tcW menurut indeks kolom. Pandoc sering menulis tcW=0, sehingga
        # pemetaan berdasarkan lebar lama tidak bekerja dan Word menyamakan semua kolom.
        for tr in tbl.findall(W + 'tr'):
            ci = 0
            for tc in tr.findall(W + 'tc'):
                tcPr = tc.find(W + 'tcPr')
                if tcPr is None:
                    tcPr = OxmlElement('w:tcPr'); tc.insert(0, tcPr)
                tcw = tcPr.find(W + 'tcW')
                if tcw is None:
                    tcw = OxmlElement('w:tcW'); tcPr.append(tcw)
                span_el = tcPr.find(W + 'gridSpan')
                span = int(span_el.get(W + 'val')) if span_el is not None else 1
                span = max(1, min(span, max(1, ncol - ci)))
                width_new = sum(new[ci:ci + span]) if new else 0
                if width_new <= 0:
                    width_new = new[-1] if new else 0
                tcw.set(qn('w:w'), str(width_new))
                tcw.set(qn('w:type'), 'dxa')
                ci += span
        scaled += 1
    print('TABLE widths scaled', scaled)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def _set_cell_shading(tc, fill):
    tcPr = tc.find(W + 'tcPr')
    if tcPr is None:
        tcPr = OxmlElement('w:tcPr'); tc.insert(0, tcPr)
    shd = tcPr.find(W + 'shd')
    if shd is None:
        shd = OxmlElement('w:shd')
        ref = None
        for tag in ('tcMar', 'textDirection', 'tcFitText', 'vAlign', 'hideMark'):
            found = tcPr.find(W + tag)
            if found is not None:
                ref = found
                break
        if ref is not None:
            ref.addprevious(shd)
        else:
            tcPr.append(shd)
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)


def style_tables(xml_bytes):
    """Semua tabel TNR 12 pt, berwarna, dan rata tengah.

    Header memakai biru muda, baris isi bergantian putih dan biru sangat muda.
    Tidak ada penurunan ukuran huruf pada tabel lebar.
    """
    root = etree.fromstring(xml_bytes)
    tables = 0
    runs_fixed = 0
    for tbl in root.iter(W + 'tbl'):
        rows = [tr for tr in tbl.findall(W + 'tr')]
        for ri, tr in enumerate(rows):
            fill = 'D9E2F3' if ri == 0 else ('F2F6FA' if ri % 2 == 0 else 'FFFFFF')
            for tc in tr.findall(W + 'tc'):
                _set_cell_shading(tc, fill)
        for r in tbl.iter(W + 'r'):
            rpr = r.find(W + 'rPr')
            if rpr is None:
                rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
            rf = rpr.find(W + 'rFonts')
            if rf is None:
                rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
            for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
                rf.set(qn('w:' + a), 'Times New Roman')
            for tag, val in (('sz', '24'), ('szCs', '24')):
                el = rpr.find(W + tag)
                if el is None:
                    el = OxmlElement('w:' + tag); rpr.append(el)
                el.set(qn('w:val'), val)
            runs_fixed += 1
        tables += 1
    print('TABLE styled 12pt', tables, 'runs', runs_fixed)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def fix_table_cell_indent(xml_bytes):
    """Hilangkan firstLine warisan docDefaults pada paragraf di dalam sel tabel.

    docDefaults memakai firstLine=737 twips. Pada sel tabel yang lebarnya
    sekitar 1131 twips, indentasi itu mendorong huruf pertama ke kanan lalu
    memaksanya turun baris, sehingga tampak seperti teks terpotong per aksara.
    """
    root = etree.fromstring(xml_bytes)
    fixed = 0
    for tbl in root.iter(W + 'tbl'):
        for p in tbl.iter(W + 'p'):
            ppr = p.find(W + 'pPr')
            if ppr is None:
                ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
            ind = ppr.find(W + 'ind')
            if ind is None:
                ind = OxmlElement('w:ind'); ppr.append(ind)
            ind.set(qn('w:firstLine'), '0')
            ind.set(qn('w:firstLineChars'), '0')
            jc = ppr.find(W + 'jc')
            if jc is None:
                jc = OxmlElement('w:jc'); ppr.append(jc)
            jc.set(qn('w:val'), 'center')
            fixed += 1
    print('TABLE cell indent fixed', fixed)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def normalize_daftar_font(document_bytes, styles_bytes):
    """Paksa TNR 12 pada entri daftar dan gaya TOC, pasca Word COM."""
    root = etree.fromstring(document_bytes)
    fixed_runs = 0
    for p in root.iter(W + 'p'):
        if 'PAGEREF DASFRef' not in etree.tostring(p, encoding='unicode'):
            continue
        for r in p.findall(W + 'r'):
            rpr = r.find(W + 'rPr')
            if rpr is None:
                rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
            rf = rpr.find(W + 'rFonts')
            if rf is None:
                rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
            for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
                rf.set(qn('w:' + a), 'Times New Roman')
            sz = rpr.find(W + 'sz')
            if sz is None:
                sz = OxmlElement('w:sz'); rpr.append(sz)
            sz.set(qn('w:val'), '24')
            szcs = rpr.find(W + 'szCs')
            if szcs is None:
                szcs = OxmlElement('w:szCs'); rpr.append(szcs)
            szcs.set(qn('w:val'), '24')
            fixed_runs += 1

    sr = etree.fromstring(styles_bytes)
    changed = 0
    for st in sr.findall(W + 'style'):
        sid = st.get(W + 'styleId', '')
        if not re.match(r'^TOC\d+$', sid):
            continue
        rpr = st.find(W + 'rPr')
        if rpr is None:
            rpr = OxmlElement('w:rPr'); st.append(rpr)
        rf = rpr.find(W + 'rFonts')
        if rf is None:
            rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
        for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
            rf.set(qn('w:' + a), 'Times New Roman')
        sz = rpr.find(W + 'sz')
        if sz is None:
            sz = OxmlElement('w:sz'); rpr.append(sz)
        sz.set(qn('w:val'), '24')
        changed += 1
    print('DAFTAR runs normalized', fixed_runs, 'TOC styles', changed)
    return (etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True),
            etree.tostring(sr, xml_declaration=True, encoding='UTF-8', standalone=True))


def add_math_spacing(xml_bytes):
    root = etree.fromstring(xml_bytes)
    body = root.find(W + 'body')
    added = 0
    for p in list(body.iter(W + 'p')):
        if p.find('.//' + M + 'oMathPara') is None:
            continue
        prev = p.getprevious()
        if not (prev is not None and prev.tag == W + 'p' and not text_of(prev)):
            p.addprevious(OxmlElement('w:p')); added += 1
        nxt = p.getnext()
        if not (nxt is not None and nxt.tag == W + 'p' and not text_of(nxt)):
            p.addnext(OxmlElement('w:p')); added += 1
    print('MATH blank paragraphs added', added)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def _is_caption_p(el):
    if el is None or el.tag != W + 'p':
        return False
    t = text_of(el)
    return bool(CAP_GAMBAR.match(t) or CAP_TABEL.match(t) or CAP_RUMUS.match(t))


def _is_object(el):
    if el is None:
        return False
    if el.tag == W + 'tbl':
        return True
    return (el.tag == W + 'p'
            and (el.find('.//' + W + 'drawing') is not None
                 or el.find('.//' + M + 'oMathPara') is not None))


def remove_caption_object_gaps(xml_bytes):
    """Hapus paragraf kosong tepat di antara caption dan gambar/tabel/rumus.

    Caption boleh menempel langsung di atas atau di bawah objek. Penambahan
    spasi di center_and_space/add_math_spacing sengaja dirapikan di sini.
    """
    root = etree.fromstring(xml_bytes)
    body = root.find(W + 'body')
    removed = 0
    for el in list(body):
        if not _is_caption_p(el):
            continue
        # Cari objek ke depan, lewati paragraf kosong saja.
        j = el.getnext()
        empties = []
        while j is not None and _is_empty_p(j):
            empties.append(j)
            j = j.getnext()
        if j is not None and _is_object(j):
            for e in empties:
                body.remove(e)
                removed += 1
        # Cari objek ke belakang, lewati paragraf kosong saja.
        j = el.getprevious()
        empties = []
        while j is not None and _is_empty_p(j):
            empties.append(j)
            j = j.getprevious()
        if j is not None and _is_object(j):
            for e in empties:
                body.remove(e)
                removed += 1
    print('CAPTION-OBJECT blank gaps removed', removed)
    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def main():
    doc = Document(DOCX)
    build_daftar(doc)
    fix_front_matter(doc)
    set_heading_spacing(doc)
    set_toc_styles(doc)
    doc.save(DOCX)

    with zipfile.ZipFile(DOCX) as z:
        entries = [(i, z.read(i.filename)) for i in z.infolist()]
    data = {i.filename: b for i, b in entries}

    # numbering pass 1: normalize pandoc numIds
    # numbering pass 2: fix breaks and sub-points
    for _ in range(2):
        data['word/document.xml'], data['word/numbering.xml'] = fix_numbering(
            data['word/document.xml'], data['word/numbering.xml'])

    data['word/document.xml'] = remove_continuation_bullets(data['word/document.xml'])
    data['word/document.xml'] = add_table_borders(data['word/document.xml'])
    data['word/document.xml'] = add_chapter_page_breaks(data['word/document.xml'])
    data['word/document.xml'], data['word/numbering.xml'] = center_and_space(
        data['word/document.xml'], data['word/numbering.xml'])
    data['word/numbering.xml'] = normalize_bullet_fonts(data['word/numbering.xml'])
    data['word/document.xml'] = add_math_spacing(data['word/document.xml'])
    data['word/document.xml'] = remove_caption_object_gaps(data['word/document.xml'])
    data['word/document.xml'] = fix_table_widths(data['word/document.xml'])
    data['word/document.xml'] = style_tables(data['word/document.xml'])
    data['word/document.xml'] = fix_table_cell_indent(data['word/document.xml'])
    data['word/document.xml'], data['word/styles.xml'] = normalize_daftar_font(
        data['word/document.xml'], data['word/styles.xml'])
    audit_colons(data['word/document.xml'])

    tmp = DOCX.with_suffix('.docx.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for info, _ in entries:
            z.writestr(info, data[info.filename])
    tmp.replace(DOCX)
    print('POLISH DONE', DOCX)


if __name__ == '__main__':
    main()
