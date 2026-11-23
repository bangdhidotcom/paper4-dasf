# -*- coding: utf-8 -*-
"""Pisahkan style caption gambar vs tabel agar daftar bisa digenerate terpisah."""
import zipfile, shutil
from lxml import etree

DOCX = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.docx'
TMP = DOCX + '.tmp'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
ns = {'w': W}
def q(t): return '{%s}%s' % (W, t)
def txt(p): return ''.join(t.text or '' for t in p.iter(q('t')))
def pstyle(p):
    ppr = p.find(q('pPr'))
    if ppr is None: return ''
    ps = ppr.find(q('pStyle'))
    return ps.get(q('val')) if ps is not None else ''

zin = zipfile.ZipFile(DOCX)
doc = etree.fromstring(zin.read('word/document.xml'))
body = doc.find(q('body'))
sty = etree.fromstring(zin.read('word/styles.xml'))

for sid, name in (('CaptionGambar', 'Caption Gambar'), ('CaptionTabel', 'Caption Tabel')):
    if not any(s.get(q('styleId')) == sid for s in sty.findall(q('style'), ns)):
        s = etree.SubElement(sty, q('style'))
        s.set(q('type'), 'paragraph'); s.set(q('customStyle'), '1'); s.set(q('styleId'), sid)
        nm = etree.SubElement(s, q('name')); nm.set(q('val'), name)
        bo = etree.SubElement(s, q('basedOn')); bo.set(q('val'), 'Caption')
        nx = etree.SubElement(s, q('next')); nx.set(q('val'), 'Normal')
        uip = etree.SubElement(s, q('uiPriority')); uip.set(q('val'), '9')
        etree.SubElement(s, q('qFormat'))
        print('added style', sid)

changed = 0
for p in body.findall(q('p'), ns):
    t = txt(p).strip()
    if pstyle(p) != 'Caption':
        continue
    target = None
    if t.startswith('Gambar '):
        target = 'CaptionGambar'
    elif t.startswith('Tabel '):
        target = 'CaptionTabel'
    if target:
        ppr = p.find(q('pPr'))
        ps = ppr.find(q('pStyle'))
        ps.set(q('val'), target)
        changed += 1
print('captions restyled:', changed)

new_doc = etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
new_sty = etree.tostring(sty, xml_declaration=True, encoding='UTF-8', standalone=True)
with zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        if item.filename == 'word/document.xml':
            zout.writestr(item, new_doc)
        elif item.filename == 'word/styles.xml':
            zout.writestr(item, new_sty)
        else:
            zout.writestr(item, zin.read(item.filename))
zin.close()
shutil.move(TMP, DOCX)
print('SELESAI caption styles')
