import json
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

ROOT = Path(r"E:\paper-4\research")
DOC = ROOT / "draft" / "per_bab" / "Bab 5.docx"
REFS = ROOT / "draft" / "references.json"

ORDER = [
    "Akyildiz2002", "Akyildiz2005", "Coutinho2016GEDAR", "Haque2020",
    "Heidemann2011", "Luo2021", "Martin2015AquaSimNG", "Mhemed2022",
    "Noh2013VAPR", "Wahid2011EEDBR", "Wang2018EAVARP", "Xie2006VBF",
    "Xie2010HHVBF", "Yan2008DBR",
]

refs = json.loads(REFS.read_text(encoding="utf-8"))
doc = Document(DOC)

# Hapus DAFTAR PUSTAKA lama dan semua sesudahnya
idx = None
for i, p in enumerate(doc.paragraphs):
    if p.text.strip().upper() == "DAFTAR PUSTAKA":
        idx = i
        break
if idx is None:
    raise SystemExit("DAFTAR PUSTAKA heading not found")
for p in list(doc.paragraphs)[idx:]:
    el = p._element
    el.getparent().remove(el)

h = doc.add_paragraph("DAFTAR PUSTAKA", style="Heading 1")
h.paragraph_format.page_break_before = False
h.paragraph_format.keep_with_next = True
for r in h.runs:
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True

for n, key in enumerate(ORDER, 1):
    m = refs[key]
    vol = m.get("volume", "")
    num = m.get("number", "")
    pages = m.get("pages", "")
    venue = m.get("venue", "")
    tail = venue
    if vol:
        tail += ", " + vol
    if num:
        tail += "(" + num + ")"
    if pages:
        tail += ", " + pages
    text = "[{0}]\t{1}. {2}. {3}. {4}. DOI: {5}.".format(
        n, m["authors"], m["year"], m["title"], tail, m["doi"]
    )
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.first_line_indent = Cm(-1.25)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)

doc.save(DOC)
print("bibliography rebuilt", len(ORDER), "entries")
