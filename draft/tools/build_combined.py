"""Susun DOCX gabungan dari bagian depan lama + 5 DOCX per bab + pustaka terverifikasi."""
import json, shutil, subprocess
from copy import deepcopy
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"E:\paper-4\research")
DRAFT = ROOT / "draft"
PER = DRAFT / "per_bab"
FINAL = DRAFT / "final"
OUT = FINAL / "202310370311484_Bambang Adhi Nurbiyanto.docx"
BACKUP = DRAFT / "tools" / "_work" / "old_combined.docx"

CIT = [
    ('Akyildiz2002', '[1]'), ('Akyildiz2005', '[2]'), ('Coutinho2016GEDAR', '[3]'),
    ('Haque2020', '[4]'), ('Heidemann2011', '[5]'), ('Luo2021', '[6]'),
    ('Martin2015AquaSimNG', '[7]'), ('Mhemed2022', '[8]'), ('Noh2013VAPR', '[9]'),
    ('Wahid2011EEDBR', '[10]'), ('Wang2018EAVARP', '[11]'), ('Xie2006VBF', '[12]'),
    ('Xie2010HHVBF', '[13]'), ('Yan2008DBR', '[14]'),
]

FIGURES = [
    'Gambar 1.1 Arsitektur UWSN',
    'Gambar 1.2 Masalah Void pada DBR',
    'Gambar 2.1 Taksonomi Protokol Routing UWSN',
    'Gambar 3.1 Alur Penelitian',
    'Gambar 3.2 Topologi Simulasi dan Skenario Void',
    'Gambar 4.1 Ringkasan PDR per Skenario',
]

TABLES = [f'Tabel Placeholder {i}' for i in range(1, 16)]
EQUATIONS = [f'Rumus 3.{i} Placeholder' for i in range(1, 8)]


def set_page(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.right_margin = Cm(4), Cm(3)
    section.top_margin, section.bottom_margin = Cm(4), Cm(3)


def set_pg_num(section, fmt, start):
    sectPr = section._sectPr
    pg = sectPr.find(qn('w:pgNumType'))
    if pg is None:
        pg = OxmlElement('w:pgNumType')
        sectPr.append(pg)
    pg.set(qn('w:fmt'), fmt)
    if start is None:
        if qn('w:start') in pg.attrib:
            del pg.attrib[qn('w:start')]
    else:
        pg.set(qn('w:start'), str(start))


def set_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = ' PAGE '
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end')
    run._r.extend([b, it, e])


def add_toc_field(paragraph):
    p = paragraph._p

    def run(child):
        r = OxmlElement('w:r')
        r.append(child)
        p.append(r)

    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin'); run(b)
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = ' TOC \\o "1-3" \\h \\z \\u '; run(it)
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate'); run(sep)
    t = OxmlElement('w:t'); t.text = 'Daftar isi diperbarui otomatis oleh Microsoft Word.'
    run(t)
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end'); run(e)


def _int_attr(el, attr, default=0):
    """Baca atribut numerik pada elemen OOXML dengan aman."""
    if el is None:
        return default
    value = el.get(qn(attr))
    return int(value) if value and str(value).lstrip('-').isdigit() else default


def merge_source_numbering(base, src):
    """Salin definisi numbering sumber ke dokumen gabungan dengan ID baru.

    Pandoc menulis daftar bernomor dan bullet dengan numId 1001+ yang berbeda
    setiap dokumen. Tanpa penggabungan ini, paragraf hasil append merujuk ke
    numId yang tidak ada di numbering.xml gabungan sehingga semua daftar
    dianggap desimal dan penomoran ulang. Fungsi ini menyalin abstractNum dan
    num dengan ID segar, lalu mengembalikan pemetaan numId lama ke baru.
    """
    base_nr = base.part.numbering_part.element
    src_nr = src.part.numbering_part.element

    used_abs = [_int_attr(a, 'w:abstractNumId')
                for a in base_nr.findall(qn('w:abstractNum'))]
    used_num = [_int_attr(n, 'w:numId') for n in base_nr.findall(qn('w:num'))]
    next_abs = max(used_abs, default=0) + 1
    next_num = max(used_num, default=0) + 1

    abs_map = {}
    for ab in src_nr.findall(qn('w:abstractNum')):
        old = _int_attr(ab, 'w:abstractNumId')
        new = next_abs
        next_abs += 1
        cp = deepcopy(ab)
        cp.set(qn('w:abstractNumId'), str(new))
        abs_map[old] = new
        first_num = base_nr.find(qn('w:num'))
        if first_num is not None:
            first_num.addprevious(cp)
        else:
            base_nr.append(cp)

    num_map = {}
    insert_at = base_nr.find(qn('w:numIdMacAtCleanup'))
    for n in src_nr.findall(qn('w:num')):
        old = _int_attr(n, 'w:numId')
        new = next_num
        next_num += 1
        cp = deepcopy(n)
        cp.set(qn('w:numId'), str(new))
        aid = cp.find(qn('w:abstractNumId'))
        if aid is not None:
            oval = _int_attr(aid, 'w:val')
            if oval in abs_map:
                aid.set(qn('w:val'), str(abs_map[oval]))
        num_map[old] = new
        if insert_at is not None:
            insert_at.addprevious(cp)
        else:
            base_nr.append(cp)
    return num_map


def append_body_elements(base, src_path):
    src = Document(src_path)
    num_map = merge_source_numbering(base, src)
    body = base.element.body
    sectPr = body.find(qn('w:sectPr'))
    idx = list(body).index(sectPr)
    for ch in list(src.element.body):
        if ch.tag == qn('w:sectPr'):
            continue
        cp = deepcopy(ch)
        for num_el in cp.iter(qn('w:numId')):
            val = num_el.get(qn('w:val'))
            if val and val.isdigit() and int(val) in num_map:
                num_el.set(qn('w:val'), str(num_map[int(val)]))
        body.insert(idx, cp)
        idx += 1


def main():
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        shutil.copy2(OUT, BACKUP)
    doc = Document(OUT)
    body = doc.element.body

    # Buang semua konten lama sejak "DAFTAR ISI" (TOC/daftar usang + Bab I-II lama + pustaka 20)
    children = list(body)
    cut = None
    for i, ch in enumerate(children):
        if ch.tag == qn('w:p') and 'DAFTAR ISI' in ''.join(ch.itertext()):
            cut = i
            break
    if cut is None:
        raise SystemExit('DAFTAR ISI tidak ditemukan')
    for ch in children[cut:]:
        if ch.tag != qn('w:sectPr'):
            body.remove(ch)

    # ---- Bagian awal (Romawi) ----
    # Dokumen lama sudah memuat section break setelah halaman judul,
    # sehingga bagian depan terdiri dari dua section; keduanya memakai Romawi.
    set_page(doc.sections[0])
    set_pg_num(doc.sections[0], 'lowerRoman', 1)
    set_page(doc.sections[1])
    set_pg_num(doc.sections[1], 'lowerRoman', None)

    h = doc.add_paragraph('DAFTAR ISI', style='Heading 1')
    h.paragraph_format.page_break_before = True
    add_toc_field(doc.add_paragraph())

    h = doc.add_paragraph('DAFTAR GAMBAR', style='Heading 1')
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.page_break_before = True
    for item in FIGURES:
        doc.add_paragraph(item)

    h = doc.add_paragraph('DAFTAR TABEL', style='Heading 1')
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.page_break_before = True
    for item in TABLES:
        doc.add_paragraph(item)

    h = doc.add_paragraph('DAFTAR RUMUS', style='Heading 1')
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.page_break_before = True
    for item in EQUATIONS:
        doc.add_paragraph(item)

    # ---- Bagian isi (Arab, mulai 1) ----
    doc.add_section(WD_SECTION.NEW_PAGE)
    set_page(doc.sections[2])
    set_pg_num(doc.sections[2], 'decimal', 1)

    for name in ['Bab 1.docx', 'Bab 2.docx', 'Bab 3.docx', 'Bab 4.docx', 'Bab 5.docx']:
        append_body_elements(doc, PER / name)

    # ---- Pustaka 14 entri terverifikasi, urutan sesuai nomor sitasi ----
    refs = json.load(open(DRAFT / 'references.json', encoding='utf-8'))
    h = doc.add_paragraph('DAFTAR PUSTAKA', style='Heading 1')
    h.paragraph_format.page_break_before = True
    for key, num in CIT:
        r = refs[key]
        vol = r.get('volume', '')
        numv = r.get('number', '')
        volpart = f'{vol}({numv})' if vol and numv else vol
        text = (f'{num}\t{r["authors"]}. {r["year"]}. {r["title"]}. '
                f'{r["venue"]}' + (f', {volpart}' if volpart else '') +
                f', {r.get("pages", "")}. DOI: {r["doi"]}.')
        p = doc.add_paragraph(text)
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)
        p.paragraph_format.line_spacing = 1.0

    # ---- Lampiran A: tabel per-seed ----
    lamp_md = DRAFT / 'lampiran_per_seed.md'
    lamp_docx = DRAFT / 'tools' / '_work_math' / 'lampiran_per_seed.docx'
    pandoc = Path(r'C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe')
    ref = BACKUP if BACKUP.exists() else OUT
    r = subprocess.run([str(pandoc), str(lamp_md), '-f', 'markdown+pipe_tables',
                        '-t', 'docx', f'--reference-doc={ref}', '-o', str(lamp_docx)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('Pandoc lampiran gagal: ' + r.stderr)
    append_body_elements(doc, lamp_docx)

    # ---- Lampiran B: ringkasan generalisasi topologi (jika tersedia) ----
    lamp_b_md = DRAFT / 'lampiran_generalisasi.md'
    if lamp_b_md.exists():
        lamp_b_docx = DRAFT / 'tools' / '_work_math' / 'lampiran_generalisasi.docx'
        rb = subprocess.run([str(pandoc), str(lamp_b_md), '-f', 'markdown+pipe_tables',
                             '-t', 'docx', f'--reference-doc={ref}', '-o', str(lamp_b_docx)],
                            capture_output=True, text=True)
        if rb.returncode:
            raise SystemExit('Pandoc Lampiran B gagal: ' + rb.stderr)
        append_body_elements(doc, lamp_b_docx)

    for section in doc.sections:
        set_footer(section)

    doc.save(OUT)
    print('combined saved:', OUT)


if __name__ == '__main__':
    main()
