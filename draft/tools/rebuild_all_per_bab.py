"""Rebuild seluruh DOCX per bab dari Markdown.

- Sitasi [@Key] diganti [n] TANPA menghapus $...$ (matematika tetap masuk Pandoc -> OMML).
- Pandoc langsung: -f markdown+pipe_tables+tex_math_dollars -t docx --reference-doc=...
- 5 diagram DrawingML disisipkan kembali dari draft/gambar/*.xml + caption.
- Page setup A4, footer PAGE, gaya TNR 12, 1,5 spasi, rata kanan-kiri.
"""
import os, re, shutil, subprocess
from pathlib import Path
from lxml import etree
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"E:\paper-4\research")
DRAFT = ROOT / "draft"
PER = DRAFT / "per_bab"
WORK = DRAFT / "tools" / "_work_math"
OLD = DRAFT / "tools" / "_work" / "old_per_bab"
GAM = DRAFT / "gambar"
PANDOC = Path(r"C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe")
REF = DRAFT / "final" / "202310370311484_Bambang Adhi Nurbiyanto.docx"

CIT = {
    'Akyildiz2002':'[1]', 'Akyildiz2005':'[2]', 'Coutinho2016GEDAR':'[3]',
    'Haque2020':'[4]', 'Heidemann2011':'[5]', 'Luo2021':'[6]',
    'Martin2015AquaSimNG':'[7]', 'Mhemed2022':'[8]', 'Noh2013VAPR':'[9]',
    'Wahid2011EEDBR':'[10]', 'Wang2018EAVARP':'[11]', 'Xie2006VBF':'[12]',
    'Xie2010HHVBF':'[13]', 'Yan2008DBR':'[14]',
}

FILES = [
    ("Bab 1.docx", "bab1.md"),
    ("Bab 2.docx", "bab2.md"),
    ("Bab 3.docx", "bab3_draft.md"),
    ("Bab 4.docx", "bab4_results.md"),
    ("Bab 5.docx", "bab5_draft.md"),
]

# (docx, anchor substring, xml file, caption)
FIGURES = [
    ("Bab 1.docx", "Gambar 1.1 mengilustrasikan", "fig1_1_arsitektur_uwsn.xml",
     "Gambar 1.1 Arsitektur UWSN"),
    ("Bab 1.docx", "Gambar 1.1 Arsitektur UWSN", "fig1_2_masalah_void.xml",
     "Gambar 1.2 Masalah Void pada DBR"),
    ("Bab 2.docx", "Pembatasan ini menjaga keselarasan", "fig2_1_taksonomi_routing.xml",
     "Gambar 2.1 Taksonomi Protokol Routing UWSN"),
    ("Bab 3.docx", "Penelitian dilakukan melalui tahapan sistematis", "fig3_1_alur_penelitian.xml",
     "Gambar 3.1 Alur Penelitian"),
    ("Bab 3.docx", "Lingkungan simulasi dikonfigurasi", "fig3_2_topologi_void.xml",
     "Gambar 3.2 Topologi Simulasi dan Skenario Void"),
    ("Bab 4.docx", "4.2 Ringkasan Metrik per Skenario", "fig4_1_pdr_skenario.xml",
     "Gambar 4.1 Ringkasan PDR per Skenario"),
]


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    OLD.mkdir(parents=True, exist_ok=True)
    for name, _ in FILES:
        src = PER / name
        if src.exists():
            shutil.copy2(src, OLD / name)

    def conv(text):
        for k, v in CIT.items():
            text = text.replace(f"[@{k}]", v)
        return text

    content = (DRAFT / "content_bab1_bab2_fixed.md").read_text(encoding="utf-8")
    marker = "# BAB II TINJAUAN PUSTAKA"
    if marker not in content:
        marker = "# BAB II: TINJAUAN PUSTAKA"
    parts = content.split(marker)
    if len(parts) != 2:
        raise SystemExit("split Bab I/II gagal")
    (WORK / "bab1.md").write_text(conv(parts[0]), encoding="utf-8")
    (WORK / "bab2.md").write_text(conv(marker + parts[1]), encoding="utf-8")
    for f in ["bab3_draft.md", "bab4_results.md", "bab5_draft.md"]:
        (WORK / f).write_text(conv((DRAFT / f).read_text(encoding="utf-8")), encoding="utf-8")


def convert():
    for name, md in FILES:
        out = PER / name
        cmd = [str(PANDOC), str(WORK / md),
               "-f", "markdown+pipe_tables+tex_math_dollars",
               "-t", "docx", f"--reference-doc={REF}", "-o", str(out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"Pandoc gagal {md}: {r.stderr}")
        print("pandoc", name)


def caption_p(text):
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    st = OxmlElement("w:pStyle"); st.set(qn("w:val"), "Caption"); pPr.append(st)
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "center"); pPr.append(jc)
    p.append(pPr)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t"); t.text = text
    r.append(t); p.append(r)
    return p


def figure_p(xml_path):
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "center"); pPr.append(jc)
    p.append(pPr)
    r = OxmlElement("w:r")
    root = etree.parse(str(xml_path)).getroot()
    r.append(root)
    p.append(r)
    return p


def insert_figures():
    for docx_name, anchor, xml_name, cap in FIGURES:
        doc = Document(PER / docx_name)
        paras = [p for p in doc.paragraphs if anchor in p.text]
        if len(paras) != 1:
            raise SystemExit(f"anchor gagal {docx_name} / {anchor}: {len(paras)}")
        target = paras[0]
        f = figure_p(GAM / xml_name)
        c = caption_p(cap)
        target._p.addnext(f)
        f.addnext(c)
        doc.save(PER / docx_name)
        print("figure", docx_name, xml_name)


def add_table_borders(doc):
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                tc = cell._tc
                tcPr = tc.get_or_add_tcPr()
                tcBorders = OxmlElement('w:tcBorders')
                for edge in ('top', 'left', 'bottom', 'right'):
                    e = OxmlElement('w:' + edge)
                    e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4')
                    e.set(qn('w:color'), '000000')
                    tcBorders.append(e)
                tcPr.append(tcBorders)

def finish():
    for name, _ in FILES:
        doc = Document(PER / name)
        add_table_borders(doc)
        sec = doc.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin, sec.right_margin = Cm(4), Cm(3)
        sec.top_margin, sec.bottom_margin = Cm(4), Cm(3)

        if "Caption" in [s.name for s in doc.styles]:
            st = doc.styles["Caption"]
        else:
            st = doc.styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
        st.font.name, st.font.size = "Times New Roman", Pt(10)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st.paragraph_format.first_line_indent = Cm(0)

        normal = doc.styles["Normal"]
        normal.font.name, normal.font.size = "Times New Roman", Pt(12)
        normal.paragraph_format.line_spacing = 1.5
        normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        normal.paragraph_format.first_line_indent = Cm(1.25)
        for p in doc.paragraphs:
            sn = p.style.name if p.style else ""
            if sn in ("First Paragraph", "FirstParagraph", "List Paragraph", "ListParagraph",
                      "Caption", "Heading 1", "Heading 2", "Heading 3", "Title") or \
               p._p.xpath(".//w:drawing") or p._p.xpath(".//w:pict"):
                p.paragraph_format.first_line_indent = Cm(0)
        for t in doc.tables:
            for row in t.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        p.paragraph_format.first_line_indent = Cm(0)
                        p.paragraph_format.line_spacing = 1.0

        for s in doc.sections:
            s.footer.is_linked_to_previous = False
            fp = s.footer.paragraphs[0] if s.footer.paragraphs else s.footer.add_paragraph()
            for r in list(fp.runs):
                r._element.getparent().remove(r._element)
            fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            fp.paragraph_format.first_line_indent = Cm(0)
            run = fp.add_run(); run.font.name = "Times New Roman"; run.font.size = Pt(12)
            b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
            it = OxmlElement("w:instrText"); it.text = " PAGE "
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
            run._r.extend([b, it, e])
        doc.save(PER / name)
        print("finish", name)


if __name__ == "__main__":
    prepare()
    convert()
    insert_figures()
    finish()
    print("SELESAI rebuild 5 docx per bab")
