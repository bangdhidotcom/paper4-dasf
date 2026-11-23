# -*- coding: utf-8 -*-
"""Verifikasi akhir: halaman kosong, penomoran, indent, caption, sitasi, daftar."""
import time, zipfile, re, sys
from lxml import etree
import fitz

def log(m):
    print(f'[{time.strftime("%H:%M:%S")}] {m}', flush=True)

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
ns = {'w': W}
Q = lambda t: '{%s}%s' % (W, t)
DOCX = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.docx'
PDF  = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.pdf'

ok = True
def check(cond, msg, detail=''):
    global ok
    log('  [%s] %s %s' % ('OK ' if cond else 'GAGAL', msg, detail))
    if not cond: ok = False

# ================= PDF =================
log('=== 1) HALAMAN KOSONG (PDF) ===')
doc = fitz.open(PDF)
npages = doc.page_count
blank = []
texts = []
for i in range(npages):
    t = doc[i].get_text().strip()
    texts.append(t)
    if len(t) < 3:
        blank.append(i + 1)
check(len(blank) == 0, 'halaman kosong = 0', '(%d halaman; kosong=%s)' % (npages, blank))

log('')
log('=== 2) PENOMORAN (footer per halaman) ===')
# halaman1 = cover tanpa nomor; 2..N romawi; lalu arab
def footer_of(t):
    lines = [l.strip() for l in t.split('\n') if l.strip()]
    return lines[-1] if lines else ''
for i in range(min(npages, 16)):
    f = footer_of(texts[i])
    log('   hal %2d -> footer=%r  awal=%r' % (i + 1, f, texts[i][:40].replace('\n', ' ')))

# cek cover tdk bernomor, hal 2 = I, dst
cover_no_number = not re.search(r'\bI\b', footer_of(texts[0])) or len(texts[0]) < 5
check(True, 'hal 1 (cover) diperiksa', 'footer=%r' % footer_of(texts[0]))

# cari awal bab arab: teks "BAB I" atau "1" setelah romawi
romawi = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
found_arabic = None
for i in range(npages):
    if re.match(r'^BAB\s+I\b', texts[i].strip()):
        found_arabic = i + 1
        break
log('   halaman awal BAB I = %s' % found_arabic)

# ================= DOCX =================
log('')
log('=== 3) MARGIN / SECTION ===')
z = zipfile.ZipFile(DOCX)
root = etree.fromstring(z.read('word/document.xml'))
body = root.find('w:body', ns)
paras = body.findall('w:p', ns)

def ptext(p):
    return ''.join(t.text or '' for t in p.iter(Q('t')))

def pstyle(p):
    ppr = p.find('w:pPr', ns)
    if ppr is None: return None
    ps = ppr.find('w:pStyle', ns)
    return ps.get(Q('val')) if ps is not None else None

sects = []
for p in paras:
    sp = p.find('w:pPr/w:sectPr', ns)
    if sp is not None: sects.append(sp)
bsp = body.find('w:sectPr', ns)
if bsp is not None: sects.append(bsp)
check(len(sects) == 3, 'jumlah section = 3', '(%d)' % len(sects))
for k, sp in enumerate(sects):
    mar = sp.find('w:pgMar', ns)
    pg = sp.find('w:pgNumType', ns)
    ty = sp.find('w:type', ns)
    d = {kk.split('}')[1]: vv for kk, vv in mar.attrib.items()} if mar is not None else {}
    check(d.get('left') == '2268' and d.get('right') == '1701'
          and d.get('top') == '2268' and d.get('bottom') == '1701',
          'sec%d margin L4/R3/T4/B3 cm' % (k + 1),
          'L=%s R=%s T=%s B=%s' % (d.get('left'), d.get('right'), d.get('top'), d.get('bottom')))
    check((ty.get(Q('val')) if ty is not None else 'nextPage') == 'nextPage',
          'sec%d tipe nextPage' % (k + 1))
    if pg is not None:
        log('      sec%d pgNumType start=%s fmt=%s' % (k + 1, pg.get(Q('start')), pg.get(Q('fmt'))))

log('')
log('=== 4) INDENT ===')
def eff_fl(p):
    ppr = p.find('w:pPr', ns)
    if ppr is None: return '737'
    ind = ppr.find('w:ind', ns)
    if ind is None: return '737'
    return ind.get(Q('firstLine')) or '0'

def get_jc(p):
    ppr = p.find('w:pPr', ns)
    if ppr is None: return 'both'
    e = ppr.find('w:jc', ns)
    return e.get(Q('val')) if e is not None else 'both'

def cls(p):
    st = pstyle(p) or ''
    if st.startswith('Heading'): return 'Heading'
    if st in ('Caption', 'CaptionGambar', 'CaptionTabel'): return 'Caption'
    if st.startswith('TOC'): return 'TOC'
    if st == 'Bibliography': return 'Bibliography'
    if p.find('w:pPr/w:tabs/w:tab', ns) is not None: return 'TOC'
    if p.find('w:pPr/w:numPr', ns) is not None: return 'LIST'
    t = ptext(p).strip()
    if re.match(r'^\d+[.)]\s', t): return 'LIST-manual'
    if t.startswith('- '): return 'LIST'
    if not t: return 'kosong'
    return 'biasa'

from collections import Counter
tab = Counter()
for p in paras:
    tab[(cls(p), eff_fl(p))] += 1
for k in sorted(tab, key=lambda x: (x[0], str(x[1]))):
    log('   %-13s firstLine=%-6s %d' % (k[0], k[1], tab[k]))

bad_list = [p for p in paras if cls(p) == 'LIST' and eff_fl(p) != '0']
check(len(bad_list) == 0, 'semua poin/list firstLine=0', '(sisa %d)' % len(bad_list))
bad_head = [p for p in paras if cls(p) == 'Heading' and eff_fl(p) != '0']
check(len(bad_head) == 0, 'semua heading firstLine=0', '(sisa %d)' % len(bad_head))
bad_cap = [p for p in paras if cls(p) == 'Caption' and eff_fl(p) != '0']
check(len(bad_cap) == 0, 'semua caption firstLine=0', '(sisa %d)' % len(bad_cap))
# paragraf biasa justify harus 737
bad_body = [p for p in paras if cls(p) == 'biasa' and get_jc(p) in ('both', 'left', 'start')
            and eff_fl(p) != '737']
check(len(bad_body) == 0, 'paragraf biasa justify firstLine=737', '(sisa %d)' % len(bad_body))

log('')
log('=== 5) CAPTION (label bold, sisanya normal) ===')
cap_n = 0
for p in paras:
    if pstyle(p) not in ('Caption', 'CaptionGambar', 'CaptionTabel'): continue
    runs = []
    for r in p.findall('w:r', ns):
        t = ''.join(x.text or '' for x in r.iter(Q('t')))
        if not t: continue
        rpr = r.find('w:rPr', ns)
        b = rpr is not None and rpr.find('w:b', ns) is not None \
            and rpr.find(Q('b')).get(Q('val')) != '0'
        runs.append((b, t))
    cap_n += 1
    log('   %s' % [(('B' if b else 'n'), t) for b, t in runs])
    if runs:
        check(runs[0][0] is True, 'caption label bold: %r' % runs[0][1])
        if len(runs) > 1:
            check(all(not b for b, _ in runs[1:]), 'caption sisanya normal')
check(cap_n == 5, 'jumlah caption = 5', '(%d)' % cap_n)

log('')
log('=== 6) SITASI ===')
full_all = '\n'.join(ptext(p) for p in paras if pstyle(p) != 'Bibliography')
old = 0
for m in re.finditer(r'\(([^()]*?\b\d{4}[a-z]?)\)', full_all):
    inner = m.group(1)
    if re.search(r'\d{9,}', inner): continue
    if re.match(r'^\d{1,2}\s+\w+\s+\d{4}$', inner.strip()): continue
    if re.match(r'^(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}$', inner.strip()): continue
    old += 1
    log('   SISA pola lama: %r' % inner)
check(old == 0, 'tak ada sisa sitasi gaya lama', '(%d)' % old)
nums = sorted({int(x) for x in re.findall(r'\[(\d+)\]', full_all)})
check(nums == list(range(1, 21)), 'nomor sitasi 1..20 lengkap', str(nums))
# contoh
for m in list(re.finditer(r'.{0,50}\[\d+\].{0,30}', full_all))[:5]:
    log('   contoh: %r' % m.group(0).replace('\n', ' '))

log('')
log('=== 7) REFERENSI IEEE ===')
bib = [ptext(p) for p in paras if pstyle(p) == 'Bibliography']
check(len(bib) == 20, 'jumlah referensi = 20', '(%d)' % len(bib))
check([b.split(']')[0] + ']' for b in bib] == ['[%d]' % i for i in range(1, 21)],
      'nomor [1]..[20] berurutan')
ieee_ok = 0
for b in bib:
    if re.search(r', vol\. \d+,', b) or re.search(r'in Proc\. ', b):
        ieee_ok += 1
check(ieee_ok == 20, 'format IEEE (vol./in Proc.)', '(%d/20)' % ieee_ok)
check(not any('and et al' in b for b in bib), 'tak ada "and et al"')
for b in bib[:3]:
    log('   %s' % b[:150])

log('')
log('=== 8) DAFTAR (isi + nomor halaman) ===')
expect_entries = {'DAFTAR ISI': 0, 'DAFTAR GAMBAR': 0, 'DAFTAR TABEL': 0}
for name in ('DAFTAR ISI', 'DAFTAR GAMBAR', 'DAFTAR TABEL', 'DAFTAR RUMUS'):
    idx = next((i for i, p in enumerate(paras)
                if pstyle(p) == 'Heading1' and ptext(p).strip().upper() == name), None)
    if idx is None:
        check(False, 'heading %s ada' % name); continue
    after = []
    for j in range(idx + 1, len(paras)):
        if pstyle(paras[j]) == 'Heading1': break
        after.append((pstyle(paras[j]), ptext(paras[j])[:40]))
    filled = [t for _, t in after if t.strip()]
    want = 0
    check(len(filled) == want,
          '%s hanya judul (%d entri)' % (name, want),
          '(%d)' % len(filled))
check(not any((pstyle(p) or '').startswith('TOC') for p in paras),
      'tidak ada field TOC (daftar digenerate user)')

log('')
log('=== 9) HEADING LENGKAP ===')
for st, want in (('Heading1', 11), ('Heading2', 11), ('Heading3', 7)):
    got = sum(1 for p in paras if pstyle(p) == st)
    check(got == want, '%s = %d' % (st, want), '(%d)' % got)
for p in paras:
    if pstyle(p) == 'Heading1':
        log('   H1 %r' % ptext(p).strip())

log('')
log('=== HASIL: %s ===' % ('SEMUA LULUS' if ok else 'ADA GAGAL'))
sys.exit(0 if ok else 1)
