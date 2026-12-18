# Round 13: suntingan isi (poin 3-8) + hapus label pengantar + rapikan indent 5.2/5.3.
# MD (4 sumber) + DOCX stager (5 per bab + final). Verifikasi otomatis di akir.
import sys, json, re
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from apply_f1_f6_shapes import NS, replace, serialize  # noqa

ROOT = Path(r'E:\paper-4\research\draft')
STAGE = HERE / '_work' / 'round12_f1_f6_shapes' / 'stage'
DX = [STAGE / 'per_bab' / f'Bab {n}.docx' for n in range(1, 6)]
DX += [STAGE / 'final' / '202310370311484_Bambang Adhi Nurbiyanto.docx']
FINAL = DX[-1]

G = '(uji statistik non-parametrik untuk membandingkan dua data berpasangan)'

MD_EDITS = [
 # --- Bab I/II ---
 dict(f='content_bab1_bab2_fixed.md',
      old='interval kepercayaan 95%, dan uji Wilcoxon berpasangan.',
      new='interval kepercayaan 95%, dan uji Wilcoxon berpasangan ' + G + '.'),
 dict(f='content_bab1_bab2_fixed.md',
      old='uji Wilcoxon berpasangan (Bab IV).',
      new='uji Wilcoxon berpasangan ' + G + ' pada Bab IV.'),
 dict(f='content_bab1_bab2_fixed.md',
      old='tidak dijadikan dasar klaim tersendiri; seed tersebut',
      new='tidak dijadikan dasar klaim tersendiri. Seed tersebut'),
 dict(f='content_bab1_bab2_fixed.md',
      old='yang masih segar; jika terklasifikasi',
      new='yang masih segar. Jika terklasifikasi'),
 dict(f='content_bab1_bab2_fixed.md',
      old='*oracle*, statistik $z$',
      new='*oracle* (informasi tambahan di luar data lokal), statistik $z$'),
 # --- Bab III ---
 dict(f='bab3_draft.md',
      old='menghindari bias akibat penyesuaian parameter',
      new='menghindari bias (penyimpangan sistematis) akibat penyesuaian parameter'),
 dict(f='bab3_draft.md',
      old='penerus yang tersedia; bukan perpindahan',
      new='penerus yang tersedia, bukan perpindahan'),
 dict(f='bab3_draft.md',
      old='- $W$ adalah statistik jumlah peringkat Wilcoxon.',
      new='- $W$ adalah statistik jumlah peringkat Wilcoxon (uji non-parametrik untuk membandingkan dua data berpasangan).'),
 dict(f='bab3_draft.md',
      old='adalah garis vektor dari sumber $S$ ke sink $K$.',
      new='adalah garis vektor (garis lurus berarah) dari sumber $S$ ke sink $K$.'),
 dict(f='bab3_draft.md',
      old='adalah jarak Euclidean pengirim ke sink.',
      new='adalah jarak Euclidean (jarak lurus antara dua titik) pengirim ke sink.'),
 dict(f='bab3_draft.md',
      old='adalah nilai ekspektasi dari distribusi peringkat.',
      new='adalah ekspektasi (nilai rata-rata yang diharapkan) dari distribusi peringkat.'),
 dict(f='bab3_draft.md',
      old='adalah varians dari statistik peringkat.',
      new='adalah varians (sebaran nilai sekitar rata-rata) dari statistik peringkat.'),
 dict(f='bab3_draft.md',
      old='adalah nilai kemajuan ternormalisasi antara 0 dan 1.',
      new='adalah nilai kemajuan ternormalisasi yang dijepit fungsi clamp (penjepit nilai) agar berada antara 0 dan 1.'),
 dict(f='bab3_draft.md',
      old='pengungkapan trade-off delay secara transparan',
      new='pengungkapan trade-off delay (pertukaran manfaat dengan kenaikan delay) secara transparan'),
 # --- Bab IV ---
 dict(f='bab4_results.md',
      old='**Catatan batas statistik**\n\n27 uji', new='27 uji'),
 dict(f='bab4_results.md',
      old='**Penting**\n\n3 *seed* pada uji generalisasi',
      new='3 *seed* pada uji generalisasi'),
 dict(f='bab4_results.md',
      old='EEDBR adalah implementasi kami dengan koreksi',
      new='EEDBR adalah implementasi yang dibangun pada penelitian ini dengan koreksi'),
 dict(f='bab4_results.md',
      old='tidak dijadikan dasar klaim tersendiri; seed tersebut',
      new='tidak dijadikan dasar klaim tersendiri. Seed tersebut'),
 dict(f='bab4_results.md',
      old='memakai Wilcoxon signed-rank (uji peringkat bertanda berpasangan) dua arah',
      new='memakai Wilcoxon signed-rank ' + G + ' dua arah'),
 dict(f='bab4_results.md',
      old='(2 dari 30); skenario lainnya',
      new='(2 dari 30), sedangkan skenario lainnya'),
 dict(f='bab4_results.md',
      old='berasal dari *seed* 1; angka ini tetap',
      new='berasal dari *seed* 1. Angka ini tetap'),
 dict(f='bab4_results.md',
      old='berdasarkan 3 *seed*; dua kondisi yang berada',
      new='berdasarkan 3 *seed*, sedangkan dua kondisi yang berada'),
 dict(f='bab4_results.md',
      old='terkunci tersebut, kami melakukan pengembalian penuh',
      new='terkunci tersebut, dilakukan pengembalian penuh'),
 dict(f='bab4_results.md',
      old=') dan menjalankan eksperimen generalisasi pada *harness* yang sama.',
      new='), lalu eksperimen generalisasi dijalankan pada *harness* yang sama.'),
 dict(f='bab4_results.md',
      old='Setelah screening 3 *seed*, kami menambahkan 7 *seed* per kondisi',
      new='Setelah screening 3 *seed*, ada tambahan 7 *seed* per kondisi'),
 dict(f='bab4_results.md',
      old='dipilih *post-hoc* dari screening 3 *seed*',
      new='dipilih *post-hoc* (pemilihan setelah melihat data) dari screening 3 *seed*'),
 # --- Bab V ---
 dict(f='bab5_draft.md',
      old='menggunakan uji Wilcoxon signed-rank (uji peringkat bertanda berpasangan) dua arah',
      new='menggunakan uji Wilcoxon signed-rank ' + G + ' dua arah'),
 dict(f='bab5_draft.md',
      old='(*multiple comparisons*); ambang',
      new='(*multiple comparisons*), ambang'),
 dict(f='bab5_draft.md',
      old='dasar klaim tersendiri; *seed* tersebut',
      new='dasar klaim tersendiri. *Seed* tersebut'),
 dict(f='bab5_draft.md',
      old='secara *post-hoc* membatasi generalisasi',
      new='secara *post-hoc* (pemilihan setelah melihat data) membatasi generalisasi'),
]
# DX: needle harus unik per dokumen (find() menuntut tepat 1 paragraf).
DX_EDITS = [
 # Wilcoxon + abstrak
 ('uji Wilcoxon signed-rank berpasangan.',
  'uji Wilcoxon signed-rank berpasangan ' + G + '.'),
 ('atenuasi sinyal', 'atenuasi sinyal (pelemahan)'),
 ('menjadi trade-off yang dilaporkan',
  'menjadi trade-off (pertukaran manfaat) yang dilaporkan'),
 ('interval kepercayaan 95%, dan uji Wilcoxon berpasangan.',
  'interval kepercayaan 95%, dan uji Wilcoxon berpasangan ' + G + '.'),
 ('uji Wilcoxon berpasangan (Bab IV).',
  'uji Wilcoxon berpasangan ' + G + ' pada Bab IV.'),
 ('memakai Wilcoxon signed-rank (uji peringkat bertanda berpasangan) dua arah',
  'memakai Wilcoxon signed-rank ' + G + ' dua arah'),
 ('menggunakan uji Wilcoxon signed-rank (uji peringkat bertanda berpasangan) dua arah',
  'menggunakan uji Wilcoxon signed-rank ' + G + ' dua arah'),
 ('adalah statistik jumlah peringkat Wilcoxon.',
  'adalah statistik jumlah peringkat Wilcoxon (uji non-parametrik untuk membandingkan dua data berpasangan).'),
 # titik koma prosa (9)
 ('dua arah. Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri; seed tersebut',
  'dua arah. Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri. Seed tersebut'),
 ('depthDiff). Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri; seed tersebut',
  'depthDiff). Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri. Seed tersebut'),
 ('bersifat jebakan (trap) pada LARGE_VOID tidak dijadikan dasar klaim tersendiri; seed tersebut',
  'bersifat jebakan (trap) pada LARGE_VOID tidak dijadikan dasar klaim tersendiri. Seed tersebut'),
 ('yang masih segar; jika terklasifikasi', 'yang masih segar. Jika terklasifikasi'),
 ('penerus yang tersedia; bukan perpindahan', 'penerus yang tersedia, bukan perpindahan'),
 ('perbandingan ganda (multiple comparisons); ambang',
  'perbandingan ganda (multiple comparisons), ambang'),
 ('(2 dari 30); skenario lainnya', '(2 dari 30), sedangkan skenario lainnya'),
 ('berasal dari seed 1; angka ini tetap', 'berasal dari seed 1. Angka ini tetap'),
 ('berdasarkan 3 seed; dua kondisi yang berada',
  'berdasarkan 3 seed, sedangkan dua kondisi yang berada'),
 # pronomina (4)
 ('EEDBR adalah implementasi kami dengan koreksi',
  'EEDBR adalah implementasi yang dibangun pada penelitian ini dengan koreksi'),
 ('terkunci tersebut, kami melakukan pengembalian penuh',
  'terkunci tersebut, dilakukan pengembalian penuh'),
 (') dan menjalankan eksperimen generalisasi pada harness yang sama.',
  '), lalu eksperimen generalisasi dijalankan pada harness yang sama.'),
 ('Setelah screening 3 seed, kami menambahkan 7 seed per kondisi',
  'Setelah screening 3 seed, ada tambahan 7 seed per kondisi'),
 # glosarium tambahan
 ('dipilih post-hoc dari screening',
  'dipilih post-hoc (pemilihan setelah melihat data) dari screening'),
 ('secara post-hoc membatasi generalisasi',
  'secara post-hoc (pemilihan setelah melihat data) membatasi generalisasi'),
 ('menghindari bias akibat penyesuaian parameter',
  'menghindari bias (penyimpangan sistematis) akibat penyesuaian parameter'),
 ('adalah garis vektor dari sumber',
  'adalah garis vektor (garis lurus berarah) dari sumber'),
 ('adalah jarak Euclidean pengirim ke sink.',
  'adalah jarak Euclidean (jarak lurus antara dua titik) pengirim ke sink.'),
 ('adalah nilai ekspektasi dari distribusi peringkat.',
  'adalah ekspektasi (nilai rata-rata yang diharapkan) dari distribusi peringkat.'),
 ('adalah varians dari statistik peringkat.',
  'adalah varians (sebaran nilai sekitar rata-rata) dari statistik peringkat.'),
 ('adalah nilai kemajuan ternormalisasi antara 0 dan 1.',
  'adalah nilai kemajuan ternormalisasi yang dijepit fungsi clamp (penjepit nilai) agar berada antara 0 dan 1.'),
 ('pengungkapan trade-off delay secara transparan',
  'pengungkapan trade-off delay (pertukaran manfaat dengan kenaikan delay) secara transparan'),
 ('EEDBR, oracle, statistik',
  'EEDBR, oracle (informasi tambahan di luar data lokal), statistik'),
]

LEADIN = ['Catatan batas statistik', 'Penting']

POINT_LABELS_5253 = [
 'Arsitektur GDSF', 'Deteksi Void Dual-Level', 'Algoritma Fallback Adaptif',
 'Metodologi Evaluasi Rigor', 'Implementasi Komparator', 'Lapisan MAC',
 'Beban Lalu Lintas', 'Trade-off Delay', 'Uji Generalisasi Deskriptif',
 'Indikasi Penurunan pada Kondisi Ekstrem', 'Variasi Link-Loss',
 'Koreksi Perbandingan Ganda', 'Topologi Statis dan Seleksi Seed',
]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def ptext(p):
    return ''.join(t.text or '' for t in p.xpath('.//w:t[not(ancestor::w:txbxContent)]', namespaces=NS))

def apply_md():
    rep = []
    by = {}
    for e in MD_EDITS:
        by.setdefault(e['f'], []).append(e)
    for fn, items in by.items():
        p = ROOT / fn
        txt = p.read_text(encoding='utf-8')
        for e in items:
            c = txt.count(e['old'])
            if c != 1:
                rep.append({'md': fn, 'old': e['old'][:55], 'count': c, 'status': 'SKIP'})
                continue
            txt = txt.replace(e['old'], e['new'], 1)
            rep.append({'md': fn, 'old': e['old'][:55], 'status': 'ok'})
        p.write_text(txt, encoding='utf-8')
    return rep

def del_leadin(root, label):
    hits = [p for p in root.findall('.//w:body//w:p', NS) if ptext(p) == label]
    if len(hits) != 1:
        raise ValueError('leadin %r hits=%d' % (label, len(hits)))
    hits[0].getparent().remove(hits[0])

def indent_fix_final(root):
    done = []
    for lab in POINT_LABELS_5253:
        hits = [p for p in root.findall('.//w:body//w:p', NS)
                if ptext(p) == lab and p.find('w:pPr/w:numPr', NS) is not None]
        if len(hits) != 1:
            raise ValueError('label %r hits=%d' % (lab, len(hits)))
        pPr = hits[0].find('w:pPr', NS)
        ind = pPr.find('w:ind', NS)
        if ind is None:
            ind = E.SubElement(pPr, W + 'ind')
        for a in ('left', 'hanging', 'firstLine', 'firstLineChars', 'leftChars'):
            ind.attrib.pop(W + a, None)
        ind.set(W + 'left', '720')
        ind.set(W + 'hanging', '360')
        done.append(lab)
    return done

def patch_docx(path):
    tmp = path.with_suffix('.r13.docx')
    with ZipFile(path) as z:
        root = E.fromstring(z.read('word/document.xml'))
        applied, skipped = [], []
        for old, new in DX_EDITS:
            try:
                replace(root, old, new)
                applied.append(old[:55])
            except ValueError as ex:
                skipped.append({'old': old[:55], 'why': str(ex)[:70]})
        lead = []
        if path in (DX[3], FINAL):
            for lab in LEADIN:
                del_leadin(root, lab)
                lead.append(lab)
        ind = []
        if path == FINAL:
            ind = indent_fix_final(root)
        data = serialize(root)
        with ZipFile(tmp, 'w') as out:
            for item in z.infolist():
                out.writestr(item, data if item.filename == 'word/document.xml' else z.read(item.filename))
    tmp.replace(path)
    return {'file': path.name, 'applied': len(applied), 'skipped': skipped,
            'leadin_deleted': lead, 'indent_fixed': len(ind)}

def verify_docx(path, post):
    with ZipFile(path) as z:
        root = E.fromstring(z.read('word/document.xml'))
    paras = root.findall('.//w:body//w:p', NS)
    texts = [ptext(p) for p in paras]
    semi = [t[:60] for t in texts if ';' in t
            and 'double ' not in t and 'std::' not in t and 'Uniform(' not in t]
    # pronomina: final = hanya sebelum DAFTAR ISI (kata pengantar & lembar persetujuan)
    limit = len(texts)
    if path == FINAL:
        for i, t in enumerate(texts):
            if t.strip() == 'DAFTAR ISI':
                limit = i
                break
    pron = [(i, t[:60]) for i, t in enumerate(texts[:limit])
            if re.search(r'\b(aku|saya|kami|kita)\b', t, re.I)]
    lead = [t for t in texts if t in LEADIN]
    olds = [o[:50] for o, n in DX_EDITS
            if any(o in t for t in texts) and not any(n in t for t in texts)]
    glos = {
        'Bab 1.docx': 'Wilcoxon berpasangan (uji statistik non-parametrik',
        'Bab 2.docx': 'Wilcoxon berpasangan (uji statistik non-parametrik',
        'Bab 3.docx': 'Wilcoxon (uji non-parametrik untuk membandingkan',
        'Bab 4.docx': 'signed-rank (uji statistik non-parametrik',
        'Bab 5.docx': 'signed-rank (uji statistik non-parametrik',
    }
    gkey = glos.get(path.name, 'signed-rank berpasangan (uji statistik non-parametrik')
    gloss_ok = any(gkey in t for t in texts)
    ind_ok = True
    if path == FINAL:
        for lab in POINT_LABELS_5253:
            hits = [p for p in paras if ptext(p) == lab and p.find('w:pPr/w:numPr', NS) is not None]
            ind = hits[0].find('w:pPr/w:ind', NS) if hits else None
            if ind is None or ind.get(W + 'left') != '720':
                ind_ok = False
    post[path.name] = {'semi': semi, 'pron': pron, 'leadin': lead,
                       'old_tersisa': olds, 'gloss_ok': gloss_ok, 'indent_ok': ind_ok}

def verify_md():
    rep = []
    for e in MD_EDITS:
        txt = (ROOT / e['f']).read_text(encoding='utf-8')
        rep.append({'f': e['f'], 'old': e['old'][:45],
                    'old_sisa': txt.count(e['old']), 'new_ada': txt.count(e['new']) > 0})
    return rep

if __name__ == '__main__':
    md_rep = apply_md()
    dx_rep = [patch_docx(p) for p in DX]
    post = {}
    for p in DX:
        verify_docx(p, post)
    out = {'md': md_rep, 'docx': dx_rep, 'verify': post,
           'md_verify': verify_md()}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    bad = [r for r in md_rep if r['status'] != 'ok']
    bad += [k for k, v in post.items()
            if v['semi'] or v['pron'] or v['leadin'] or v['old_tersisa']
            or not v['gloss_ok'] or not v['indent_ok']]
    bad += [r for r in out['md_verify'] if r['old_sisa'] or not r['new_ada']]
    print('MASALAH:', len(bad))
    sys.exit(1 if bad else 0)
