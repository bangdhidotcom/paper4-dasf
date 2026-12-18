# -*- coding: utf-8 -*-
"""Patch existing OOXML locally; never rebuild the thesis from Markdown."""
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile
import hashlib
import json
import re
import shutil
from lxml import etree as E

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'draft/tools/_work/round12_f1_f6_shapes'
NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
}
def q(name):
    prefix, local = name.split(':')
    return '{' + NS[prefix] + '}' + local

def text(p):
    return ''.join(t.text or '' for t in p.xpath('.//w:t[not(ancestor::w:txbxContent)]', namespaces=NS))

def paragraphs(root):
    return root.findall('w:body/w:p', NS)

def find(root, needle, exact=False):
    hits = [p for p in root.findall('.//w:body//w:p', NS)
            if (text(p) == needle if exact else needle in text(p))]
    if len(hits) != 1:
        raise ValueError(f'Expected unique paragraph ({len(hits)}): {needle[:100]}')
    return hits[0]

def replace(root, old, new):
    p = find(root, old)
    if text(p).count(old) != 1:
        raise ValueError('Ambiguous text span: ' + old)
    start = text(p).index(old)
    end = start + len(old)
    spans, pos = [], 0
    for t in p.xpath('.//w:t[not(ancestor::w:txbxContent)]', namespaces=NS):
        value = t.text or ''
        spans.append((t, pos, pos + len(value), value))
        pos += len(value)
    touched = [(t, a, b, value) for t, a, b, value in spans if a < end and b > start]
    if not touched:
        raise ValueError('No text nodes for span')
    for i, (t, a, b, value) in enumerate(touched):
        left = value[:max(0, start-a)] if i == 0 else ''
        right = value[end-a:] if i == len(touched)-1 else ''
        t.text = left + (new if i == 0 else '') + right
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    if new not in text(p):
        raise ValueError('Replacement read-back failed')
    return p

def plain(md):
    return md.replace('**', '').replace('*', '').replace('`', '').replace('$', '').replace('\\Delta', 'Δ')

def md_line(filename, starts):
    lines = (ROOT / 'draft' / filename).read_text(encoding='utf-8').splitlines()
    hits = [line for line in lines if line.startswith(starts)]
    if len(hits) != 1:
        raise ValueError('Markdown anchor: ' + starts)
    return hits[0]

def new_paragraph(md, template):
    p = E.Element(q('w:p'))
    pp = template.find('w:pPr', NS)
    if pp is not None:
        p.append(deepcopy(pp))
    tokens = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\$[^$]+\$)', md)
    for token in tokens:
        if not token:
            continue
        if token.startswith('$'):
            math = E.SubElement(p, q('m:oMath'))
            mr = E.SubElement(math, q('m:r'))
            E.SubElement(mr, q('m:t')).text = plain(token)
            continue
        r = E.SubElement(p, q('w:r'))
        if token.startswith(('**', '*')):
            rp = E.SubElement(r, q('w:rPr'))
            E.SubElement(rp, q('w:b' if token.startswith('**') else 'w:i'))
        t = E.SubElement(r, q('w:t'))
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        t.text = plain(token)
    return p

def after(anchor, nodes):
    for node in nodes:
        anchor.addnext(node)
        anchor = node
    return anchor

def bookmark(root, p, name):
    ids = [int(n.get(q('w:id'))) for n in root.findall('.//w:bookmarkStart', NS)]
    bid = str(max(ids, default=0) + 1)
    b = E.Element(q('w:bookmarkStart'), {q('w:id'): bid, q('w:name'): name})
    e = E.Element(q('w:bookmarkEnd'), {q('w:id'): bid})
    pp = p.find('w:pPr', NS)
    p.insert(1 if pp is not None else 0, b)
    p.append(e)

FIGURES = [
    ('fig3_3_dgsf_flow', 'DgsfFlow', 'Gambar 3.3 Alur Keputusan DGSF', 'DGSFFigure33'),
    ('fig4_2_fallback_share', 'FallbackShare', 'Gambar 4.2 Rata-rata Fallback Share per Skenario', 'DGSFFigure42'),
    ('fig4_3_tradeoff_scatter', 'TradeoffScatter', 'Gambar 4.3 Pertukaran Manfaat ΔPDR terhadap ΔDelay', 'DGSFFigure43'),
    ('fig4_4_generalisasi_delta', 'GeneralisasiDelta', 'Gambar 4.4 Selisih PDR pada 18 Kondisi Generalisasi', 'DGSFFigure44'),
]

def insert_figure(root, info, anchor, caption_template):
    base, name, caption, mark = info
    if root.xpath('.//wp:docPr[@name=$n]', namespaces=NS, n=name):
        raise ValueError('Figure already present: ' + name)
    drawing = E.fromstring((ROOT / 'draft/gambar' / (base+'.xml')).read_bytes())
    dp = E.Element(q('w:p'))
    pp = E.SubElement(dp, q('w:pPr'))
    E.SubElement(pp, q('w:keepNext'))
    E.SubElement(pp, q('w:keepLines'))
    E.SubElement(pp, q('w:spacing'), {q('w:before'): '120', q('w:after'): '0', q('w:line'): '240', q('w:lineRule'): 'auto'})
    E.SubElement(pp, q('w:ind'), {q('w:firstLine'): '0'})
    E.SubElement(pp, q('w:jc'), {q('w:val'): 'center'})
    E.SubElement(dp, q('w:r')).append(drawing)
    cp = new_paragraph(caption, caption_template)
    cpp = cp.find('w:pPr', NS)
    if cpp is not None:
        for n in list(cpp.findall('w:keepNext', NS)):
            cpp.remove(n)
        E.SubElement(cpp, q('w:keepLines'))
    bookmark(root, cp, mark)
    after(anchor, [dp, cp])
    return cp

def apply_chapter(root, chapter):
    if chapter == 1:
        replace(root, 'overhead kontrol (biaya paket kendali)',
                'overhead transmisi (jumlah transmisi data per paket diterima)')
        replace(root, 'Filtrasi ide dan ablasi berpasangan 10 seed',
                'Filtrasi ide dan ablasi awal (pra-eksperimen)')
        replace(root, 'Seed 1 tidak dipakai untuk klaim karena bersifat outlier (data yang menyimpang jauh) pada LARGE_VOID.',
                'Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri; seed tersebut tetap tercakup dalam ringkasan dan pengujian 30 seed.')
    elif chapter == 2:
        replace(root, 'Berdasarkan hasil pengujian, DGSF memenuhi syarat signifikansi pada 11 kombinasi',
                'Berdasarkan hasil pengujian pada Bab IV Subbab 4.4, DGSF memenuhi syarat signifikansi pada 11 kombinasi')
    elif chapter == 3:
        replace(root, 'aplikasi 4 kbps untuk 5 sumber',
                'aplikasi 4 kbps per sumber, di mana jumlah sumber mengikuti densitas yaitu 5, 10, atau 15 sumber')
        replace(root, 'muatan data (payload) 4 kbps, beban kanal efektif',
                'muatan data (payload) 4 kbps per sumber, beban kanal efektif')
        old = 'Mengadopsi perilaku DBR murni untuk efisiensi. Seleksi kandidat hanya berbasis kedalaman dengan holding time (waktu tunggu) gradien kedalaman yang identik dengan DBR.'
        replace(root, old, plain(md_line('bab3_draft.md', '   Mengadopsi penerusan').strip()))
        anchor = find(root, 'Aktif secara kondisional ketika terdeteksi bujur mati')
        template = find(root, 'Desain DGSF telah dikunci pada parameter operasional')
        intro = new_paragraph(md_line('bab3_draft.md', 'Gambar 3.3 membedakan'), template)
        after(anchor, [intro])
        cap = find(root, 'Gambar 3.2 Topologi Simulasi dan Skenario Void', exact=True)
        insert_figure(root, FIGURES[0], intro, cap)
    elif chapter == 4:
        replace(root, 'Seed 1 tidak dipakai untuk dasar klaim karena bersifat jebakan (trap, hasil yang menyesatkan) pada LARGE_VOID.',
                'Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri; seed tersebut tetap tercakup dalam ringkasan dan pengujian 30 seed.')
        heading = find(root, '4.3 Perbandingan Berpasangan', exact=True)
        template = find(root, 'Nilai positif pada')
        p1 = new_paragraph(md_line('bab4_results.md', 'Sebagai diagnostik jalur'), template)
        p2 = new_paragraph(md_line('bab4_results.md', 'Metrik ini bukan frekuensi'), template)
        heading.addprevious(p1)
        heading.addprevious(p2)
        cap = find(root, 'Gambar 4.1 Ringkasan PDR per Skenario', exact=True)
        insert_figure(root, FIGURES[1], p2, cap)
        trade = find(root, 'Secara konsisten, mekanisme kemajuan tiga dimensi')
        replace(root, 'Tidak ada klaim unicast MAC. Seluruh transmisi memakai AquaSimBroadcastMac.',
                'Gambar 4.3 memetakan pertukaran manfaat tersebut dalam satu bidang, yaitu ΔPDR terhadap Δdelay untuk seluruh 27 perbandingan berpasangan. Tidak ada klaim unicast MAC. Seluruh transmisi memakai AquaSimBroadcastMac.')
        insert_figure(root, FIGURES[2], trade, cap)
        gen = find(root, 'DGSF menang pada 16 dari 18 kondisi.')
        tail = 'namun mengorbankan delay lebih tinggi (rata-rata +672 ms).'
        replace(root, tail, tail + ' Gambar 4.4 menampilkan selisih PDR pada 18 kondisi tersebut berdasarkan 3 seed; dua kondisi yang berada di bawah garis nol kemudian diperluas menjadi 10 seed dengan selisih Δ −3,21 pp dan Δ −6,92 pp sebagaimana dibahas pada Subbab 4.5.3.')
        insert_figure(root, FIGURES[3], gen, cap)
    elif chapter == 5:
        old = 'Deteksi void dua tingkat yang diterapkan secara efektif menekan aktivasi mode pemulihan pada area tanpa void, sehingga mempertahankan karakteristik efisiensi DBR pada kondisi normal.'
        replace(root, old, plain(md_line('bab5_draft.md', '2. Pada skenario')[3:]))
        replace(root, 'Evaluasi terbatas pada muatan data (payload) 4 kbps dengan beban kanal efektif',
                'Evaluasi terbatas pada muatan data (payload) 4 kbps per sumber dengan beban kanal efektif')
        title_template = find(root, 'Variasi Link-Loss', exact=True)
        body_template = find(root, 'Model PHY pada kerangka pengujian (harness) tidak mensimulasikan')
        nodes = [
            new_paragraph('**Koreksi Perbandingan Ganda**', title_template),
            new_paragraph(md_line('bab5_draft.md', '  Sebanyak 27 uji').strip(), body_template),
            new_paragraph('**Topologi Statis dan Seleksi *Seed***', title_template),
            new_paragraph(md_line('bab5_draft.md', '  Seluruh skenario memakai topologi statis').strip(), body_template),
        ]
        # Avoid nested emphasis markers; retain the title's inherited native list.
        nodes[2] = new_paragraph('**Topologi Statis dan Seleksi Seed**', title_template)
        after(body_template, nodes)

def add_figure_list(root):
    ps = paragraphs(root)
    start = next(i for i, p in enumerate(ps) if text(p) == 'DAFTAR GAMBAR')
    end = next(i for i in range(start+1, len(ps)) if text(ps[i]) == 'DAFTAR TABEL')
    entries = ps[start+1:end]
    template = next(p for p in entries if text(p).startswith('Gambar 4.1 '))
    anchor33 = next(p for p in entries if text(p).startswith('Gambar 3.2 '))
    anchor4 = template
    for info in FIGURES:
        _, _, caption, mark = info
        p = E.Element(q('w:p'))
        p.append(deepcopy(template.find('w:pPr', NS)))
        number, title = caption.split(' ', 2)[1:]
        r = E.SubElement(p, q('w:r'))
        E.SubElement(E.SubElement(r, q('w:rPr')), q('w:b'))
        E.SubElement(r, q('w:t'), {'{http://www.w3.org/XML/1998/namespace}space': 'preserve'}).text = 'Gambar ' + number + ' '
        E.SubElement(E.SubElement(p, q('w:r')), q('w:t')).text = title
        E.SubElement(E.SubElement(p, q('w:r')), q('w:tab'))
        E.SubElement(E.SubElement(p, q('w:r')), q('w:fldChar'), {q('w:fldCharType'): 'begin'})
        E.SubElement(E.SubElement(p, q('w:r')), q('w:instrText'), {'{http://www.w3.org/XML/1998/namespace}space': 'preserve'}).text = ' PAGEREF ' + mark + ' \\h '
        E.SubElement(E.SubElement(p, q('w:r')), q('w:fldChar'), {q('w:fldCharType'): 'separate'})
        E.SubElement(E.SubElement(p, q('w:r')), q('w:t')).text = '0'
        E.SubElement(E.SubElement(p, q('w:r')), q('w:fldChar'), {q('w:fldCharType'): 'end'})
        if number == '3.3':
            anchor33.addnext(p)
        else:
            anchor4.addnext(p)
            anchor4 = p

def refresh_research_flow(root):
    hits = root.xpath('.//wp:docPr[@name="AlurPenelitian"]', namespaces=NS)
    if len(hits) != 1:
        raise ValueError('Missing research-flow figure')
    old = hits[0]
    while old.tag != q('w:drawing'):
        old = old.getparent()
    replacement = E.fromstring((ROOT / 'draft/gambar/fig3_1_alur_penelitian.xml').read_bytes())
    old.getparent().replace(old, replacement)

def serialize(root):
    return E.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)

def run():
    if (WORK / 'manifest.json').exists():
        raise RuntimeError('Stage already exists; inspect before rerunning')
    WORK.mkdir(parents=True, exist_ok=True)
    sources = [(ROOT / f'draft/per_bab/Bab {n}.docx', [n]) for n in range(1, 6)]
    sources.append((ROOT / 'draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx', list(range(1, 6))))
    records = []
    for source, chapters in sources:
        rel = source.relative_to(ROOT / 'draft')
        backup, target = WORK/'before'/rel, WORK/'stage'/rel
        backup.parent.mkdir(parents=True, exist_ok=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        if backup.exists():
            raise RuntimeError('Backup exists; inspect partial state: ' + str(backup))
        shutil.copy2(source, backup)
        with ZipFile(source) as z:
            root = E.fromstring(z.read('word/document.xml'))
            original_math = [E.tostring(x) for x in root.findall('.//m:oMath', NS)]
            original_tables = len(root.findall('.//w:tbl', NS))
            original_sections = len(root.findall('.//w:sectPr', NS))
            marks = [n.get(q('w:name')) for n in root.findall('.//w:bookmarkStart', NS)]
            for chapter in chapters:
                apply_chapter(root, chapter)
            if len(chapters) > 1:
                refresh_research_flow(root)
                add_figure_list(root)
            for math in original_math:
                if math not in [E.tostring(x) for x in root.findall('.//m:oMath', NS)]:
                    raise RuntimeError('Existing equation changed')
            assert original_tables == len(root.findall('.//w:tbl', NS))
            assert original_sections == len(root.findall('.//w:sectPr', NS))
            assert set(marks) <= {n.get(q('w:name')) for n in root.findall('.//w:bookmarkStart', NS)}
            with ZipFile(target, 'w') as out:
                for item in z.infolist():
                    out.writestr(item, serialize(root) if item.filename == 'word/document.xml' else z.read(item.filename))
        with ZipFile(target) as check:
            rr = E.fromstring(check.read('word/document.xml'))
            assert len(rr.findall('.//w:drawing', NS)) == (11 if len(chapters)>1 else {1:2,2:1,3:3,4:4,5:0}[chapters[0]])
        records.append({'source': str(source), 'stage': str(target), 'backup': str(backup),
                        'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                        'tables': original_tables, 'sections': original_sections,
                        'drawings': len(rr.findall('.//w:drawing', NS))})
    pdf = ROOT / 'draft/final/202310370311484_Bambang Adhi Nurbiyanto.pdf'
    shutil.copy2(pdf, WORK/'before/final'/pdf.name)
    (WORK/'manifest.json').write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(records, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    run()
