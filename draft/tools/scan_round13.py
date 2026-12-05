# Pindai stager DOCX: pronomina, titik koma prosa, label pengantar mandiri,
# istilah tanpa kurung penjelas, dan pola paragraf poin+penjelasan.
import re, json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
STAGE = Path(r'E:\paper-4\research\draft\tools\_work\round12_f1_f6_shapes\stage')
FILES = [STAGE / 'per_bab' / f'Bab {n}.docx' for n in range(1, 6)]
FILES += [STAGE / 'final' / '202310370311484_Bambang Adhi Nurbiyanto.docx']

PRON = re.compile(r'\b(aku|saya|kami|kita)\b', re.I)
SEMI = re.compile(r';')
LEADIN = {'catatan batas statistik', 'penting', 'catatan', 'perhatian', 'note'}

def para_text(p):
    return ''.join(t.text or '' for t in p.xpath('.//w:t[not(ancestor::w:txbxContent)]', namespaces=NS))

def is_bold_only(p):
    runs = p.xpath('.//w:r[w:t]', namespaces=NS)
    if not runs:
        return False
    for r in runs:
        rPr = r.find('w:rPr', NS)
        if rPr is None or rPr.find('w:b', NS) is None:
            return False
    return True

out = {}
for f in FILES:
    with ZipFile(f) as z:
        root = E.fromstring(z.read('word/document.xml'))
    body = root.find('w:body', NS)
    paras = body.findall('w:p', NS)
    rep = {'pron': [], 'semi': [], 'leadin': [], 'wilcoxon_no_gloss': [], 'terms': []}
    for i, p in enumerate(paras):
        t = para_text(p).strip()
        if not t:
            continue
        # front matter exclusion: sampai selesai Daftar Pustaka / mulai BAB I
        for m in PRON.finditer(t):
            rep['pron'].append((i, t[:90]))
            break
        if SEMI.search(t) and not t.startswith('|'):
            # lewati baris kode (rumus) & tabel: teks mengandung 'double ' atau 'std::'
            if 'double ' not in t and 'std::' not in t and 'Uniform(' not in t:
                rep['semi'].append((i, t[:90]))
        if t.lower() in LEADIN and is_bold_only(p):
            rep['leadin'].append((i, t))
        # istilah kandidat tanpa kurung pada paragraf yang memuatnya
        for term in ['post-hoc', 'kanonisasi', 'atenuasi', 'attenuasi', 'Euclidean',
                     'ekspektasi', 'varians', 'Wilcoxon']:
            if term in t and '(' not in t and term in ('post-hoc', 'kanonisasi', 'atenuasi', 'attenuasi'):
                rep['terms'].append((i, term, t[:90]))
        if 'Wilcoxon' in t and '(uji' not in t and '(uji statistik non-parametrik' not in t:
            rep['wilcoxon_no_gloss'].append((i, t[:90]))
    # pola poin+penjelasan: paragraf numPr bullet lalu paragraf ind left
    pat = []
    for i, p in enumerate(paras[:-1]):
        pPr = p.find('w:pPr', NS)
        if pPr is None:
            continue
        numPr = pPr.find('w:numPr', NS)
        if numPr is None:
            continue
        t1 = para_text(p).strip()
        if len(t1) > 60 or not t1:
            continue
        q = paras[i + 1]
        qPr = q.find('w:pPr', NS)
        if qPr is None or qPr.find('w:numPr', NS) is not None:
            continue
        ind = qPr.find('w:ind', NS)
        t2 = para_text(q).strip()
        if ind is not None and len(t2) > 40:
            pat.append((i, t1[:40], dict(ind.attrib), t2[:40]))
    rep['poin_penjelasan'] = pat
    out[f.name] = rep

print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
