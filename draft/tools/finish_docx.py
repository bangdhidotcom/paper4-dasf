from pathlib import Path
from lxml import etree as ET
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm

ROOT = Path(r"E:\paper-4\research")
PER = ROOT / "draft" / "per_bab"
GAM = ROOT / "draft" / "gambar"

CAPTIONS = {
    "Bab 1.docx": ["Gambar 1.1 Arsitektur UWSN", "Gambar 1.2 Masalah Void pada DBR"],
    "Bab 2.docx": ["Gambar 2.1 Taksonomi Protokol Routing UWSN"],
}
SHAPE_FILES = {
    "Bab 1.docx": ["fig1_1_arsitektur_uwsn.xml", "fig1_2_masalah_void.xml"],
    "Bab 2.docx": ["fig2_1_taksonomi_routing.xml"],
}

def ensure_caption_style(doc):
    if "Caption" in [s.name for s in doc.styles]:
        st = doc.styles["Caption"]
    else:
        st = doc.styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
    st.font.name = "Times New Roman"
    st.font.size = Pt(10)
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    st.paragraph_format.space_before = Pt(6)
    st.paragraph_format.space_after = Pt(12)
    st.paragraph_format.first_line_indent = Cm(0)
    return st

def add_caption_after(paragraph, text):
    new_p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    pStyle = OxmlElement("w:pStyle")
    pStyle.set(qn("w:val"), "Caption")
    pPr.append(pStyle)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    pPr.append(jc)
    new_p.append(pPr)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    new_p.append(r)
    paragraph._p.addnext(new_p)

def set_page_number(section):
    section.footer.is_linked_to_previous = False
    footer = section.footer
    for p in list(footer.paragraphs)[1:]:
        p._element.getparent().remove(p._element)
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    run._r.append(b)
    run._r.append(instr)
    run._r.append(e)
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:start"), "1")
    pg.set(qn("w:fmt"), "decimal")

def finish_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Cm(1.25)
    for p in doc.paragraphs:
        sn = p.style.name if p.style else ""
        if sn in ("FirstParagraph", "ListParagraph", "Caption", "Heading 1", "Heading 2", "Heading 3") or p._p.xpath(".//w:pict"):
            p.paragraph_format.first_line_indent = Cm(0)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.first_line_indent = Cm(0)
                    p.paragraph_format.line_spacing = 1.0

for name in ["Bab 1.docx", "Bab 2.docx", "Bab 3.docx", "Bab 4.docx", "Bab 5.docx"]:
    path = PER / name
    doc = Document(path)
    ensure_caption_style(doc)
    shape_paras = [p for p in doc.paragraphs if p._p.xpath(".//w:pict")]
    if name in CAPTIONS:
        assert len(shape_paras) >= len(CAPTIONS[name]), (name, len(shape_paras))
        for p, cap in zip(shape_paras[:len(CAPTIONS[name])], CAPTIONS[name]):
            if cap not in "".join(x.text for x in doc.paragraphs):
                add_caption_after(p, cap)
    if name in SHAPE_FILES:
        for p, out in zip(shape_paras[:len(SHAPE_FILES[name])], SHAPE_FILES[name]):
            data = ET.tostring(p._p, xml_declaration=True, encoding="UTF-8", standalone=True)
            ET.fromstring(data)
            (GAM / out).write_bytes(data)
    for section in doc.sections:
        set_page_number(section)
    finish_styles(doc)
    doc.save(path)
    print("finished", name, "shapes", len(shape_paras))
