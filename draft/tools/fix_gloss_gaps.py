# Perbaikan 3 celah/kesalahan pemasangan glosarium pada DOCX bertahap:
#  1. Bab 2: glosarium salah sasaran "gangguan acak pada estimasi" pada kalimat parameter.
#  2. Bab 4 + final: glosarium noise belum terpasang (anchor unik " tetapi tidak menghilangkan").
#  3. final: glosarium "Model PHY" belum terpasang (dua paragraf; span run-level per paragraf).
import sys, json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from apply_f1_f6_shapes import NS, replace, serialize

STAGE = HERE / '_work' / 'round12_f1_f6_shapes' / 'stage'
B2 = STAGE / 'per_bab' / 'Bab 2.docx'
B4 = STAGE / 'per_bab' / 'Bab 4.docx'
FIN = STAGE / 'final' / '202310370311484_Bambang Adhi Nurbiyanto.docx'

# (dokumen, old, new) -- old/new di tingkat paragraf
PLAIN = [
    (B2, 'struktur (gangguan acak pada estimasi) tetapi', 'struktur tetapi'),
    (B4, ' tetapi tidak menghilangkan', ' (gangguan acak pada estimasi) tetapi tidak menghilangkan'),
    (FIN, ' tetapi tidak menghilangkan', ' (gangguan acak pada estimasi) tetapi tidak menghilangkan'),
]
# catatan: glosarium "Model PHY" pada final mencakup dua paragraf (Bab 4 dan Bab 5).

# span run-level terbatas pada satu paragraf tertentu (hindari crossing italic)
SCOPED = [
    (FIN, 'Model PHY harness', 'Model PHY ', 'Model PHY (lapisan fisik) '),
    (FIN, 'Model PHY pada kerangka', 'Model PHY ', 'Model PHY (lapisan fisik) '),
]


def run_scoped(root, para_needle, old, new):
    """Ganti span `old`->`new` hanya di paragraf yang mengandung para_needle."""
    hits = [p for p in root.findall('.//w:body//w:p', NS) if para_needle in text_of(p)]
    if len(hits) != 1:
        raise ValueError(f'paragraf {para_needle!r} tidak unik ({len(hits)})')
    p = hits[0]
    if text_of(p).count(old) != 1:
        raise ValueError('span tidak unik dalam paragraf: ' + old)
    start = text_of(p).index(old)
    end = start + len(old)
    spans, pos = [], 0
    for t in p.xpath('.//w:t[not(ancestor::w:txbxContent)]', namespaces=NS):
        v = t.text or ''
        spans.append((t, pos, pos + len(v), v))
        pos += len(v)
    touched = [s for s in spans if s[1] < end and s[2] > start]
    for i, (t, a, b, v) in enumerate(touched):
        left = v[:max(0, start - a)] if i == 0 else ''
        right = v[end - a:] if i == len(touched) - 1 else ''
        t.text = left + (new if i == 0 else '') + right
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    if new not in text_of(p):
        raise ValueError('read-back gagal')


def text_of(p):
    return ''.join(t.text or '' for t in p.xpath('.//w:t[not(ancestor::w:txbxContent)]', namespaces=NS))


def patch(path, ops):
    tmp = path.with_suffix('.fix.docx')
    with ZipFile(path) as z:
        root = E.fromstring(z.read('word/document.xml'))
        log = []
        for op in ops:
            if len(op) == 3:
                _, old, new = op
                replace(root, old, new)
                log.append('plain: ' + old[:50])
            else:
                _, needle, old, new = op
                run_scoped(root, needle, old, new)
                log.append(f'scoped[{needle[:26]}]: {old[:30]}')
        data = serialize(root)
        with ZipFile(tmp, 'w') as out:
            for item in z.infolist():
                out.writestr(item, data if item.filename == 'word/document.xml' else z.read(item.filename))
    tmp.replace(path)
    return log


if __name__ == '__main__':
    report = {}
    by_doc = {}
    for op in PLAIN + SCOPED:
        by_doc.setdefault(op[0], []).append(op)
    for path, ops in by_doc.items():
        report[path.name] = patch(path, ops)
    # verifikasi
    with ZipFile(FIN) as z:
        root = E.fromstring(z.read('word/document.xml'))
    full = '\n'.join(text_of(p) for p in root.findall('.//w:body//w:p', NS))
    checks = {
        'revert_b2': 'struktur (gangguan acak' not in '\n'.join(
            text_of(p) for p in E.fromstring(ZipFile(B2).read('word/document.xml')).findall('.//w:body//w:p', NS)),
        'noise_fin': 'noise (gangguan acak pada estimasi) tetapi' in full,
        'phy_fin': full.count('Model PHY (lapisan fisik) ') == 2,
        'rollback_ok': 'pengembalian penuh (full rollback) ke kode' in full,
        'extval_ok': 'external validity (keberluasaan hasil di luar kondisi uji)' in full,
    }
    report['verify'] = checks
    print(json.dumps(report, indent=2, ensure_ascii=False))
    assert all(checks.values()), checks
