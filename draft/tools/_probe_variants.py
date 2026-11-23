# -*- coding: utf-8 -*-
"""Probe A/B: format mana dari text-box DrawingML yang dirender Word sesuai spek.

5 varian bodyPr/pPr, masing-masing pil biru 3,45 x 0,65 cm berisi teks putih
"PERMUKAAN / UDARA" 7 pt bold. Hasil diukur dari PDF Word vs spek.
"""
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
OUT = HERE / "_work"
OUT.mkdir(exist_ok=True)
DOCX = OUT / "probe_variants.docx"
PDF = OUT / "probe_variants.pdf"

A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
WPS = 'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"'
WPG = 'xmlns:wpg="http://schemas.microsoft.com/office/wordprocessing/2010/wordprocessingGroup"'
WP = 'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"'

TEXT = "PERMUKAAN / UDARA"
PT = 7.0
CM_W, CM_H = 3.45, 0.65
TB_W = 3.705           # lebar kotak teks (1,14 x inner) seperti emitter
TB_X = (CM_W - TB_W) / 2.0


def emu(cm):
    return int(round(cm * 360000))


def shape_xml(x, y, fill="174EA6", text=None, body="", ppr="", w=CM_W, h=CM_H,
              single=False):
    """satu wsp: isi + (opsional) teks di dalam wsp yang sama."""
    tx = ""
    if text is not None:
        tx = ("<wps:txbx><w:txbxContent><w:p><w:pPr>%s</w:pPr>"
              '<w:r><w:rPr><w:rFonts w:ascii="Segoe UI" w:hAnsi="Segoe UI"/>'
              "<w:b/><w:color w:val=\"FFFFFF\"/><w:sz w:val=\"%d\"/></w:rPr>"
              "<w:t>%s</w:t></w:r></w:p></w:txbxContent></wps:txbx>"
              % (ppr, int(PT * 2), text))
    return ('<wps:wsp><wps:cNvSpPr/><wps:spPr><a:xfrm>'
            '<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="roundRect"><a:avLst>'
            '<a:gd name="adj" fmla="val 20000"/></a:avLst></a:prstGeom>'
            '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>'
            '<a:ln w="12700"><a:solidFill><a:srgbClr val="0F3C8C"/>'
            "</a:solidFill></a:ln></wps:spPr>%s<wps:bodyPr lIns=\"0\" "
            "tIns=\"0\" rIns=\"0\" bIns=\"0\" %s</wps:bodyPr>"
            "</wps:wsp>" % (emu(x), emu(y), emu(w), emu(h), fill, tx, body))


def textbox_xml(x, y, text, body, ppr, w=TB_W, h=CM_H):
    """terpisah: satu wsp shape + satu wsp txBox (seperti emitter kita)."""
    sp = ('<wps:wsp><wps:cNvSpPr/><wps:spPr><a:xfrm>'
          '<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
          '<a:prstGeom prst="roundRect"><a:avLst>'
          '<a:gd name="adj" fmla="val 20000"/></a:avLst></a:prstGeom>'
          '<a:solidFill><a:srgbClr val="174EA6"/></a:solidFill>'
          '<a:ln w="12700"><a:solidFill><a:srgbClr val="0F3C8C"/>'
          "</a:solidFill></a:ln></wps:spPr>"
          '<wps:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr">'
          "<a:noAutofit/></wps:bodyPr></wps:wsp>"
          % (emu(x), emu(y), emu(CM_W), emu(CM_H)))
    tb = ('<wps:wsp><wps:cNvSpPr txBox="1"/><wps:spPr><a:xfrm>'
          '<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
          '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
          "<a:noFill/><a:ln><a:noFill/></a:ln></wps:spPr>"
          "<wps:txbx><w:txbxContent><w:p><w:pPr>%s</w:pPr>"
          '<w:r><w:rPr><w:rFonts w:ascii="Segoe UI" w:hAnsi="Segoe UI"/>'
          "<w:b/><w:color w:val=\"FFFFFF\"/><w:sz w:val=\"%d\"/></w:rPr>"
          "<w:t>%s</w:t></w:r></w:p></w:txbxContent></wps:txbx>"
          "<wps:bodyPr %s></wps:bodyPr></wps:wsp>"
          % (emu(x + TB_X), emu(y + (CM_H - h) / 2), emu(TB_W), emu(h),
             ppr, int(PT * 2), text, body))
    return sp + tb


PPR_EXACT = ('<w:snapToGrid w:val="0"/><w:widowControl w:val="0"/>'
             '<w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/>'
             '<w:spacing w:before="0" w:after="0" w:line="171" '
             'w:lineRule="exact"/><w:jc w:val="center"/>')
PPR_AUTO = ('<w:snapToGrid w:val="0"/><w:widowControl w:val="0"/>'
            '<w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/>'
            '<w:jc w:val="center"/>')

BODY_NOWRAP_NOW = ('wrap="none" anchor="ctr"><a:noWrap/><a:noAutofit/>')
BODY_NOWRAP_ONLY = 'wrap="none" anchor="ctr"><a:noAutofit/>'
BODY_WORD = ('wrap="none" horzOverflow="overflow" vertOverflow="overflow" '
             'anchor="ctr" anchorCtr="0" compatLnSpc="1">'
             '<a:prstTxWarp prst="textNoShape"><a:avLst/></a:prstTxWarp>'
             "<a:noAutofit/>")
BODY_SQUARE = 'anchor="ctr"><a:noAutofit/>'

VARIANTS = [
    ("V1 emitter-skrg", "tb", BODY_NOWRAP_NOW, PPR_EXACT),
    ("V2 tanpa noWrap", "tb", BODY_NOWRAP_ONLY, PPR_EXACT),
    ("V3 bodyPr-Words", "tb", BODY_WORD, PPR_EXACT),
    ("V4 bodyPr+lineauto", "tb", BODY_WORD, PPR_AUTO),
    ("V5 teks-dlm-shape", "single", BODY_WORD, PPR_EXACT),
    ("V6 square+lineauto", "tb", BODY_SQUARE, PPR_AUTO),
]

ROW_H = 1.6


def build():
    doc = Document()
    p = doc.add_paragraph()
    body_parts = []
    for i, (name, kind, body, ppr) in enumerate(VARIANTS):
        y = 0.25 + i * ROW_H
        if kind == "tb":
            body_parts.append(textbox_xml(1.0, y, TEXT, body, ppr))
        else:
            body_parts.append(shape_xml(1.0, y, text=TEXT, body=body,
                                        ppr=ppr, single=True))
    xml = ('<w:drawing xmlns:w="http://schemas.openxmlformats.org/'
           'wordprocessingml/2006/main" %s %s %s %s>'
           '<wp:inline distT="0" distB="0" distL="0" distR="0">'
           '<wp:extent cx="%d" cy="%d"/><wp:docPr id="900" name="Probe"/>'
           '<wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="http://'
           'schemas.microsoft.com/office/wordprocessing/2010/'
           'wordprocessingGroup"><wpg:wgp><wpg:cNvGrpSpPr/>'
           '<wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/>'
           '<a:chOff x="0" y="0"/><a:chExt cx="%d" cy="%d"/></a:xfrm>'
           "</wpg:grpSpPr>%s</wpg:wgp></a:graphicData></a:graphic>"
           "</wp:inline></w:drawing>"
           % (WP, A, WPG, WPS, emu(6.0), emu(ROW_H * len(VARIANTS) + 0.5),
              emu(6.0), emu(ROW_H * len(VARIANTS) + 0.5),
              emu(6.0), emu(ROW_H * len(VARIANTS) + 0.5),
              "".join(body_parts)))
    p._p.append(etree.fromstring(xml))
    doc.save(str(DOCX))
    print("tulis", DOCX)


def convert():
    ps1 = HERE / "word_to_pdf.ps1"
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-File", str(ps1), "-Doc", str(DOCX), "-Pdf", str(PDF)],
                   check=True)
    print("pdf", PDF)


if __name__ == "__main__":
    build()
    convert()
