# -*- coding: utf-8 -*-
"""Probe wrap Word: ukur lebar bungkus efektif sebagai fungsi cx.

Baris 1-12 : "Satelit" 6,5pt bold, cx 0,50..1,60 step 0,10, pPr referensi
Baris 13-24: "Satelit" 6,5pt bold, cx sama,           pPr KITA (lengkap)
Baris 25-32: "PERMUKAAN / UDARA" 7pt bold, cx 1,6..3,7, pPr referensi

Dibangun mentah (zip) persis pola _tes_wrap.py proyek referensi -> terbukti
bisa dibuka Word.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
OUT = HERE / "_work"
OUT.mkdir(exist_ok=True)
DOCX = OUT / "probe_wrap.docx"
PDF = OUT / "probe_wrap.pdf"
EMU = 360000

PPR_REF = ('<w:pPr><w:spacing w:before="0" w:after="0" w:line="%d" '
           'w:lineRule="exact"/><w:jc w:val="center"/></w:pPr>')
PPR_OURS = ('<w:pPr><w:snapToGrid w:val="0"/><w:widowControl w:val="0"/>'
            '<w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/>'
            '<w:spacing w:before="0" w:after="0" w:line="%d" '
            'w:lineRule="exact"/><w:jc w:val="center"/></w:pPr>')


def emu(cm):
    return int(round(cm * EMU))


def tbox(nid, x, y, cx, cy, text, pt, ppr, bold=True, color="000000"):
    sz = max(int(round(pt * 2)), 4)
    line_tw = max(int(round(pt * 1.22 * 20)), 40)
    return (
        '<wps:wsp><wps:cNvSpPr><a:cNvPr id="%d" name="t%d"/>'
        '<a:cNvSpPr txBox="1"/></wps:cNvSpPr><wps:spPr><a:xfrm>'
        '<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:noFill/><a:ln><a:noFill/></a:ln></wps:spPr>'
        '<wps:txbx><w:txbxContent><w:p>%s'
        '<w:r><w:rPr><w:rFonts w:ascii="Segoe UI" w:hAnsi="Segoe UI" '
        'w:cs="Segoe UI"/>%s<w:color w:val="%s"/><w:sz w:val="%d"/></w:rPr>'
        '<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
        '</w:txbxContent></wps:txbx>'
        '<wps:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" wrap="square" '
        'anchor="ctr"><a:noAutofit/></wps:bodyPr></wps:wsp>'
        % (nid, nid, emu(x), emu(y), emu(cx), emu(cy),
           ppr % line_tw, "<w:b/>" if bold else "", color, sz, text))


ROWS = []          # (label, cx, pt, text, ppr)
for i in range(12):
    ROWS.append(("sat-ref cx=%.2f" % (0.50 + 0.10 * i),
                 0.50 + 0.10 * i, 6.5, "Satelit", PPR_REF))
for i in range(12):
    ROWS.append(("sat-OURS cx=%.2f" % (0.50 + 0.10 * i),
                 0.50 + 0.10 * i, 6.5, "Satelit", PPR_OURS))
for cx in (1.6, 1.9, 2.2, 2.5, 2.8, 3.1, 3.4, 3.7):
    ROWS.append(("tit-ref cx=%.2f" % cx, cx, 7.0,
                 "PERMUKAAN / UDARA", PPR_REF))

PITCH = 0.72
shapes = ""
for i, (lab, cx, pt, text, ppr) in enumerate(ROWS):
    y = 0.8 + i * PITCH
    shapes += tbox(71000 + i, 1.0, y, cx, 0.44, text, pt, ppr)

W_CM, H_CM = 7.0, 0.8 + len(ROWS) * PITCH + 0.6
cx_e, cy_e = emu(W_CM), emu(H_CM)

drawing = (
    '<w:drawing xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
    'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup">'
    '<wp:inline distT="0" distB="0" distL="0" distR="0">'
    '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
    '<wp:docPr id="710" name="ProbeWrap"/><wp:cNvGraphicFramePr/>'
    '<a:graphic><a:graphicData uri="http://schemas.microsoft.com/office/'
    'word/2010/wordprocessingGroup"><wpg:wgp><wpg:cNvGrpSpPr/>'
    '<wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/>'
    '<a:chOff x="0" y="0"/><a:chExt cx="%d" cy="%d"/></a:xfrm></wpg:grpSpPr>'
    '%s</wpg:wgp></a:graphicData></a:graphic></wp:inline></w:drawing>'
    % (cx_e, cy_e, cx_e, cy_e, cx_e, cy_e, shapes))

document = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<w:document '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
    'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup">'
    '<w:body><w:p><w:r>' + drawing + '</w:r></w:p>'
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
    '<w:pgMar w:top="720" w:right="720" w:bottom="720" w:left="720" '
    'w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>'
    '</w:body></w:document>')

ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" '
      'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/word/document.xml" ContentType="application/vnd.'
      'openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
      '</Types>')
rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
        'officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>')

with zipfile.ZipFile(DOCX, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct)
    z.writestr("_rels/.rels", rels)
    z.writestr("word/document.xml", document)
print("tulis", DOCX, "rows:", len(ROWS))

subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(HERE / "word_to_pdf.ps1"),
                "-Doc", str(DOCX), "-Pdf", str(PDF)], check=True)
print("pdf", PDF)

# ---------------------------------------------------------------- analisis
import fitz                                        # noqa: E402

doc = fitz.open(PDF)
page = doc[0]
PT2CM = 1.0 / 28.3465
raw = []
for blk in page.get_text("dict")["blocks"]:
    if blk["type"] != 0:
        continue
    for ln in blk["lines"]:
        txt = "".join(sp["text"] for sp in ln["spans"]).strip()
        if txt:
            raw.append([ln["bbox"][1], ln["bbox"][0], ln["bbox"][2], txt])
raw.sort()

# klasterkan baris PDF per blok vertikal (toleransi 0,35 cm) -> 1 klaster/row
clusters = []
for r in raw:
    if clusters and (r[0] - clusters[-1][-1][0]) * PT2CM < 0.35:
        clusters[-1].append(r)
    else:
        clusters.append([r])

print("\nklaster=%d  rows=%d" % (len(clusters), len(ROWS)))
print("%-18s %-4s %s" % ("baris", "n", "teks per baris (x0..x1 cm)"))
wrapped = 0
for i, (lab, cx, pt, text, ppr) in enumerate(ROWS):
    hit = clusters[i] if i < len(clusters) else []
    n = len(hit)
    if n > 1:
        wrapped += 1
    desc = " | ".join("%s (%.2f..%.2f)" % (h[3], h[1] * PT2CM, h[2] * PT2CM)
                      for h in hit)
    print("%-18s %-4d %s%s" % (lab, n, desc, "   <== WRAP" if n > 1 else ""))
print("\ntotal baris wrap: %d / %d" % (wrapped, len(ROWS)))
