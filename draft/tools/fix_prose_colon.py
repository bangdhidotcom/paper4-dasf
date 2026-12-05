# Perbaikan titik dua di tengah penjelasan (prosa) pada DOCX bertahap.
# Hanya mengganti rentang teks paragraf; format (italic dsb.) di luar rentang
# dipertahankan. Tidak menyentuh gambar, tabel, rumus, atau field.
import sys
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from apply_f1_f6_shapes import NS, replace, serialize  # noqa: E402

WORK = HERE / '_work' / 'round12_f1_f6_shapes' / 'stage'
TARGETS = [
    WORK / 'per_bab' / 'Bab 3.docx',
    WORK / 'final' / '202310370311484_Bambang Adhi Nurbiyanto.docx',
]

EDITS = [
    ('di relay: tidak ada kandidat kemajuan tiga dimensi, jarak ke ',
     'di relay, yaitu tidak adanya kandidat kemajuan tiga dimensi, jarak ke '),
    ('melebihi jangkauan transmisi, dan jumlah tetangga dalam jangkauan memenuhi ambang',
     'yang melebihi jangkauan transmisi, serta jumlah tetangga dalam jangkauan yang memenuhi ambang'),
]


def patch(path: Path) -> dict:
    tmp = path.with_suffix('.patched.docx')
    with ZipFile(path) as z:
        root = E.fromstring(z.read('word/document.xml'))
        for old, new in EDITS:
            replace(root, old, new)
        data = serialize(root)
        with ZipFile(tmp, 'w') as out:
            for item in z.infolist():
                out.writestr(item, data if item.filename == 'word/document.xml' else z.read(item.filename))
    tmp.replace(path)
    # read-back
    with ZipFile(path) as z:
        root = E.fromstring(z.read('word/document.xml'))
    full = ''.join(t.text or '' for t in root.xpath('.//w:body//w:t[not(ancestor::w:txbxContent)]', namespaces=NS))
    assert 'relay: tidak ada' not in full, 'kolon lama masih ada'
    assert 'di relay, yaitu tidak adnya' not in full
    assert 'di relay, yaitu tidak adanya kandidat kemajuan tiga dimensi' in full
    assert 'yang melebihi jangkauan transmisi, serta jumlah tetangga' in full
    return {'file': str(path), 'edits': len(EDITS), 'old_colon_left': full.count('relay: tidak ada')}


if __name__ == '__main__':
    import json
    print(json.dumps([patch(p) for p in TARGETS], indent=2, ensure_ascii=False))
