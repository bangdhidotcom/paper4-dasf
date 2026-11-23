# -*- coding: utf-8 -*-
"""Render PDF -> PNG utk verifikasi visual + cek pageBreakBefore heading."""
import time, os, zipfile, re, glob
from lxml import etree
import fitz

def log(m):
    print(f'[{time.strftime("%H:%M:%S")}] {m}', flush=True)

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
ns = {'w': W}
Q = lambda t: '{%s}%s' % (W, t)
DOCX = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.docx'
PDF  = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.pdf'
OUT  = r'E:\paper-4\research\draft\preview_final'

# --- pageBreakBefore ---
z = zipfile.ZipFile(DOCX)
root = etree.fromstring(z.read('word/document.xml'))
styles = etree.fromstring(z.read('word/styles.xml'))
paras = root.find('w:body', ns).findall('w:p', ns)

def ptext(p):
    return ''.join(t.text or '' for t in p.iter(Q('t')))
def pstyle(p):
    ppr = p.find('w:pPr', ns)
    if ppr is None: return None
    ps = ppr.find('w:pStyle', ns)
    return ps.get(Q('val')) if ps is not None else None

h1s = styles.find('.//w:style[@w:styleId="Heading1"]', ns)
pbb_style = h1s is not None and h1s.find('w:pPr/w:pageBreakBefore', ns) is not None
log('Heading1 style pageBreakBefore: %s' % pbb_style)
for p in paras:
    if pstyle(p) == 'Heading1':
        pbb = p.find('w:pPr/w:pageBreakBefore', ns)
        log('   %-24s paragraf pageBreakBefore=%s' %
            (ptext(p).strip()[:24],
             (pbb.get(Q('val')) if pbb is not None and pbb.get(Q('val')) else ('ada' if pbb is not None else 'tidak'))))

# --- render ---
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, '*.png')):
    os.remove(f)
doc = fitz.open(PDF)
log('render %d halaman -> %s' % (doc.page_count, OUT))
for i in range(doc.page_count):
    pix = doc[i].get_pixmap(dpi=110)
    pix.save(os.path.join(OUT, 'page_%02d.png' % (i + 1)))
sizes = [(os.path.basename(f), os.path.getsize(f)) for f in sorted(glob.glob(os.path.join(OUT, '*.png')))]
small = [s for s in sizes if s[1] < 8000]
log('file PNG: %d ; kecil(<8KB): %s' % (len(sizes), small))
log('done')
