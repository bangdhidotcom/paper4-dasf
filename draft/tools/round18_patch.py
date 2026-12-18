#!/usr/bin/env python3
"""round18_patch.py — Sinkron DOCX per-bab + final dengan Markdown P0/P1 (audit 2026-12-17).

Teknik: run-level replace/append (teks polos) + pandoc-graft (paragraf ber-OMML).
DILARANG: build_combined.py / rebuild_all_per_bab.py / polish_docx.py.
Backup sudah ada: draft/tools/_work/round18_p0_fixes/before/.

Pemakaian:
  python round18_patch.py            # patch ke stage/ + verifikasi stage (belum menimpa asli)
  python round18_patch.py --promote  # salin stage -> berkas utama + verifikasi akhir
"""
import copy, os, shutil, subprocess, sys, io, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.run import Run

BASE = r'E:\paper-4\research\draft'
PANDOC = r'C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe'
WORK = os.path.join(BASE, 'tools', '_work', 'round18_p0_fixes')
STAGE = os.path.join(WORK, 'stage')
os.makedirs(STAGE, exist_ok=True)

FINAL_NAME = '202310370311484_Bambang Adhi Nurbiyanto.docx'
PATHS = {
    'Bab1': os.path.join(BASE, 'per_bab', 'Bab 1.docx'),
    'Bab2': os.path.join(BASE, 'per_bab', 'Bab 2.docx'),
    'Bab3': os.path.join(BASE, 'per_bab', 'Bab 3.docx'),
    'Bab4': os.path.join(BASE, 'per_bab', 'Bab 4.docx'),
    'Bab5': os.path.join(BASE, 'per_bab', 'Bab 5.docx'),
    'FINAL': os.path.join(BASE, 'final', FINAL_NAME),
}

MD_B1 = os.path.join(BASE, 'content_bab1_bab2_fixed.md')
MD_B3 = os.path.join(BASE, 'bab3_draft.md')
MD_B4 = os.path.join(BASE, 'bab4_results.md')
MD_B5 = os.path.join(BASE, 'bab5_draft.md')


def md_line(path, startswith):
    for line in open(path, encoding='utf-8'):
        if line.startswith(startswith):
            return line.strip()
    raise SystemExit(f'MD line tidak ditemukan di {os.path.basename(path)}: {startswith!r}')


def ptext(p):
    return ''.join(r.text for r in p.runs)


def find_para(doc, needle, where=''):
    hits = [p for p in doc.paragraphs if needle in ptext(p)]
    if len(hits) != 1:
        # diagnosis
        alt = [i for i, p in enumerate(doc.paragraphs) if needle in p.text]
        raise SystemExit(f'[{where}] NEEDLE {needle!r}: {len(hits)} hit via runs, {len(alt)} via p.text (harus 1)')
    return hits[0]


def _fmt_run(new_r, p, fmt):
    """Terapkan italic/bold lewat API python-docx (urutan rPr aman). fmt: '' | 'i' | 'b'."""
    r = Run(new_r, p)
    r.italic = True if 'i' in fmt else False
    r.bold = True if 'b' in fmt else False
    return r


def _make_run(base_r, text, p, fmt):
    new_r = copy.deepcopy(base_r)
    for child in list(new_r):
        if child.tag in (qn('w:t'), qn('w:br'), qn('w:tab'), qn('w:cr')):
            new_r.remove(child)
    rPr = new_r.find(qn('w:rPr'))
    if rPr is None:
        rPr = OxmlElement('w:rPr')
        new_r.insert(0, rPr)
    t = OxmlElement('w:t')
    t.text = text
    t.set(qn('xml:space'), 'preserve')
    new_r.append(t)
    _fmt_run(new_r, p, fmt)
    return new_r


def replace_in_para(p, old, segments, where=''):
    """Ganti substring `old` dengan gabungan segments [(text, fmt), ...]."""
    runs = p.runs
    texts = [r.text for r in runs]
    full = ''.join(texts)
    idx = full.find(old)
    if idx < 0:
        raise SystemExit(f'[{where}] OLD tidak ada: {old[:70]!r}\n  para={full[:170]!r}')
    end = idx + len(old)
    spans, pos = [], 0
    for t in texts:
        spans.append((pos, pos + len(t)))
        pos += len(t)
    aff = [i for i, (s, e) in enumerate(spans) if e > idx and s < end]
    first, last = aff[0], aff[-1]
    prefix = texts[first][:max(0, idx - spans[first][0])]
    suffix = texts[last][max(0, end - spans[last][0]):]
    if first == last:
        new_all = prefix + ''.join(t for t, _ in segments) + suffix
        runs[first].text = new_all
        # fmt diterapkan bila satu segmen saja bergaya; untuk kasus uniform biarkan apa adanya
        if len(segments) == 1:
            _fmt_run(runs[first]._r, p, segments[0][1])
        return
    runs[first].text = prefix
    for i in aff[1:-1]:
        runs[i].text = ''
    runs[last].text = suffix
    base_r = runs[first]._r
    anchor = runs[last]._r
    for text, fmt in segments:
        if text == '':
            continue
        new_r = _make_run(base_r, text, p, fmt)
        anchor.addprevious(new_r)


def append_segments(p, segments, where=''):
    """Tambah run di akhir paragraf, menyalin format run terakhir sebagai basis."""
    if not p.runs:
        raise SystemExit(f'[{where}] paragraf tanpa run')
    base_r = p.runs[-1]._r
    anchor = base_r
    for text, fmt in segments:
        if text == '':
            continue
        new_r = _make_run(base_r, text, p, fmt)
        anchor.addnext(new_r)
        anchor = new_r


def graft_para(p_old, md_text, ref_path, where=''):
    frag_md = os.path.join(STAGE, 'frag.md')
    frag_docx = os.path.join(STAGE, 'frag.docx')
    with open(frag_md, 'w', encoding='utf-8') as f:
        f.write(md_text.strip() + '\n')
    r = subprocess.run([PANDOC, frag_md, '-f', 'markdown', '-t', 'docx',
                        f'--reference-doc={ref_path}', '-o', frag_docx],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'[{where}] pandoc gagal: {r.stderr}')
    fdoc = Document(frag_docx)
    ps = [p for p in fdoc.paragraphs if p.text.strip()]
    if not ps:
        raise SystemExit(f'[{where}] fragmd menghasilkan paragraf kosong')
    new_p = copy.deepcopy(ps[0]._p)
    old_pPr = p_old._p.find(qn('w:pPr'))
    new_pPr = new_p.find(qn('w:pPr'))
    if new_pPr is not None:
        new_p.remove(new_pPr)
    if old_pPr is not None:
        new_p.insert(0, copy.deepcopy(old_pPr))
    p_old._p.addprevious(new_p)
    p_old._p.getparent().remove(p_old._p)


def delete_para(p):
    p._p.getparent().remove(p._p)


def counts(path):
    doc = Document(path)
    body = doc.element.body
    WPS = '{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}wsp'
    return dict(
        paras=len(doc.paragraphs),
        tables=len(doc.tables),
        drawings=len(body.findall('.//' + qn('w:drawing'))),
        wsp=len(body.findall('.//' + WPS)),
        omml=len(body.findall('.//' + qn('m:oMath'))),
    )


def operations(key, doc, ref_path):
    """Terapkan daftar operasi ke dokumen. Return list log."""
    log = []
    W = key

    if key in ('Bab1', 'FINAL'):
        p = find_para(doc, 'kolisi paket (tabrakan antarpaket)', W)
        append_segments(p, [(' [8]', '')], W)
        log.append('B1-1 append [8] OK')

    if key in ('Bab1', 'Bab2', 'FINAL'):
        # F9a: bisa ada di Bab 2 (2.6.4); cari di dokumen ini
        try:
            p = find_para(doc, 'kompatibilitas struktur tetapi tidak dibaca', W)
            replace_in_para(p,
                'masih diatur untuk kompatibilitas struktur tetapi tidak dibaca oleh logika forwarding',
                [('masih diatur untuk kompatibilitas struktur dengan nilai default tetap, tetapi tidak dibaca dan tidak memengaruhi keputusan routing', '')], W)
            log.append(f'B1-2/F9a replace OK ({W})')
        except SystemExit as e:
            if key == 'FINAL':
                raise
            log.append(f'B1-2/F9a SKIP di {W} (teks ada di bab lain)')

    if key in ('Bab2', 'FINAL'):
        p = find_para(doc, 'memenuhi syarat signifikansi pada 11 kombinasi', W)
        frag = md_line(MD_B1, 'Berdasarkan hasil pengujian pada Bab IV Subbab 4.4')
        graft_para(p, frag, ref_path, W)
        log.append('B2-3 graft paragraf gate-nominal OK')

    if key in ('Bab3', 'FINAL'):
        p = find_para(doc, 'aplikasi 4 kbps per sumber', W)
        old4 = 'dengan laju trafik 1 paket per detik per sumber dengan muatan data (payload) aplikasi 4 kbps per sumber, di mana jumlah sumber mengikuti densitas yaitu 5, 10, atau 15 sumber.'
        new4 = [
            ('dengan laju trafik 1 paket per detik per sumber dan muatan data (', ''),
            ('payload', 'i'),
            (') aplikasi 100 B per paket, sehingga laju muatan 0,8 kbps per sumber (total 4 kbps pada SPARSE, 8 kbps pada MEDIUM, dan 12 kbps pada DENSE untuk 5, 10, atau 15 sumber sesuai densitas).', ''),
        ]
        replace_in_para(p, old4, new4, W)
        log.append('B3-4a replace trafik OK')
        append_segments(p, [
            (' Perbandingan antarprotokol bersifat ', ''),
            ('berpasangan (paired)', 'b'),
            (': untuk setiap nomor ', ''),
            ('seed', 'i'),
            (', generator topologi dan urutan bilangan acak (RNG) dihasilkan identik untuk keempat protokol (topologi hanya fungsi ', ''),
            ('seed', 'i'),
            (', densitas, dan tipe void), sehingga selisih antarprotokol pada ', ''),
            ('seed', 'i'),
            (' yang sama bebas dari variasi topologi.', ''),
        ], W)
        log.append('B3-4b append paired OK')

        p = find_para(doc, 'diaktifkan secara penuh', W)
        replace_in_para(p,
            'diaktifkan secara penuh untuk menekan tabrakan saat mode cadangan (fallback) terjadi.',
            [('diaktifkan secara penuh pada ', ''), ('kedua mode', 'b'),
             (' (normal dan cadangan/fallback) untuk menekan tabrakan pada setiap hop broadcast, bukan hanya saat mode cadangan terjadi.', '')], W)
        log.append('B3-5 F7 cancellation OK')

        p = find_para(doc, '4 kbps per sumber, beban kanal', W)
        replace_in_para(p,
            'muatan data (payload) 4 kbps per sumber, beban kanal efektif sekitar 75 kbps',
            [('muatan data (', ''), ('payload', 'i'),
             (') 100 B per paket (0,8 kbps per sumber), beban kanal efektif sekitar 75 kbps', '')], W)
        log.append('B3-6 trafik 3.7 OK')

    if key in ('Bab4', 'FINAL'):
        p = find_para(doc, '27 uji Wilcoxon berpasangan belum', W)
        frag = md_line(MD_B4, '27 uji Wilcoxon berpasangan memakai ambang pembuka')
        graft_para(p, frag, ref_path, W)
        log.append('B4-7 graft paragraf 4.1 (Holm/sensitivitas) OK')

        p = find_para(doc, 'Rata-rata dihitung dari 18 kondisi', W)
        replace_in_para(p,
            'Rata-rata dihitung dari 18 kondisi dengan masing-masing kondisi dirata-ratakan dari 3 seed.',
            [('Rata-rata dihitung dari 18 kondisi dengan masing-masing kondisi dirata-ratakan dari 3 ', ''),
             ('seed', 'i'),
             (' — termasuk C10 dan C13; nilai 10 ', ''),
             ('seed', 'i'),
             (' pada kedua kondisi tersebut (Subbab 4.5.3) hanya dilaporkan secara deskriptif dan tidak dicampur ke dalam agregat ini.', '')], W)
        log.append('B4-8 agregat 3 vs 10 seed OK')

        p = find_para(doc, 'Kemenangan terbesar terjadi', W)
        frag = md_line(MD_B4, 'DGSF menang pada **16 dari 18 kondisi**')
        graft_para(p, frag, ref_path, W)
        log.append('B4-9 graft F8 kemenangan OK')

        p = find_para(doc, 'Tidak ada klaim unicast', W)
        full = ptext(p)
        i = full.find('Tidak ada klaim unicast')
        if i > 0 and full[i - 1] == ' ':
            i -= 1
        replace_in_para(p, full[i:], [], W)
        log.append('B4-10 hapus klaim unicast OK')

    if key in ('Bab5', 'FINAL'):
        p = find_para(doc, 'terbukti secara signifikan pada 11 kombinasi', W)
        frag = md_line(MD_B5, '3. Berdasarkan analisis statistik')
        if frag.startswith('3. '):
            frag = frag[3:]
        graft_para(p, frag, ref_path, W)
        log.append('B5-11 graft kesimpulan 3 OK')

        p = find_para(doc, 'Seluruh transmisi protokol menggunakan', W)
        delete_para(p)
        log.append('B5-12 hapus kesimpulan 6 OK')

        p = find_para(doc, 'Evaluasi terbatas pada muatan data', W)
        replace_in_para(p,
            'Evaluasi terbatas pada muatan data (payload) 4 kbps per sumber dengan beban kanal efektif sekitar 75 kbps.',
            [('Evaluasi terbatas pada laju muatan data (', ''), ('payload', 'i'),
             (') aplikasi 0,8 kbps per sumber (1 paket per detik × 100 B), sehingga total 4 kbps pada SPARSE, 8 kbps pada MEDIUM, dan 12 kbps pada DENSE, dengan beban kanal efektif sekitar 75 kbps.', '')], W)
        log.append('B5-13 trafik keterbatasan OK')

        p = find_para(doc, 'bukan pengendalian tingkat kesalahan', W)
        append_segments(p, [
            (' Sebagai rujukan, koreksi Holm-Bonferroni menyisakan 6 kombinasi pada taraf keluarga 0,05 dan 3 kombinasi pada 0,01 (Subbab 4.1).', '')], W)
        log.append('B5-14 append Holm OK')

    if key == 'FINAL':
        p = find_para(doc, '1216-1229', W)
        replace_in_para(p, '1216-1229', [('1216-1221', '')], W)
        log.append('F-15 daftar [12] halaman OK')

        p = find_para(doc, 'Xie, P., Zhou, Z., Peng, Z., Cui, J.H.. 2010', W)
        replace_in_para(p, 'Xie, P., Zhou, Z., Peng, Z., Cui, J.H.',
                        [('Xie, P., Zhou, Z., Nicolaou, N., See, A., Cui, J.H., Shi, Z.', '')], W)
        log.append('F-16 daftar [13] penulis OK')

    return log


def run_patch():
    report = {}
    for key, path in PATHS.items():
        doc = Document(path)
        ref = path  # reference-doc = dokumen itu sendiri (gaya identik)
        log = operations(key, doc, ref)
        out = os.path.join(STAGE, os.path.basename(path))
        doc.save(out)
        report[key] = (out, log)
        print(f'== {key} -> stage')
        for l in log:
            print('   ', l)
    # verifikasi stage vs asli
    print('\n-- VERIFIKASI STAGE --')
    ok = True
    for key, (out, _) in report.items():
        orig = PATHS[key]
        co, cs = counts(orig), counts(out)
        d_ok = co['drawings'] == cs['drawings'] and co['wsp'] == cs['wsp']
        t_ok = co['tables'] == cs['tables']
        delta = cs['paras'] - co['paras']
        exp_delta = -1 if key in ('Bab5', 'FINAL') else 0
        p_ok = delta == exp_delta
        with zipfile.ZipFile(out) as z:
            z_ok = z.testzip() is None
        flag = 'OK ' if (d_ok and t_ok and p_ok and z_ok) else 'GAGAL'
        if not (d_ok and t_ok and p_ok and z_ok):
            ok = False
        print(f'{flag} {key}: drawings {co["drawings"]}->{cs["drawings"]} (harus sama) | '
              f'wsp {co["wsp"]}->{cs["wsp"]} | tables {co["tables"]}->{cs["tables"]} | '
              f'paras {co["paras"]}->{cs["paras"]} (delta {delta}, expected {exp_delta}) | '
              f'omml {co["omml"]}->{cs["omml"]} | zip={"OK" if z_ok else "RUSAK"}')
    print('\nSTAGE', 'LULUS — jalankan --promote untuk menimpa berkas utama' if ok else 'GAGAL — jangan promote')
    return ok


PROMOTE_CHECKS = {
    'Bab1': [('BARU', ' [8]'),
             ('LAMA', 'kompatibilitas struktur tetapi tidak dibaca')],
    'Bab2': [('BARU', 'gate nominal'), ('BARU', 'dengan nilai default tetap'),
             ('LAMA', 'memenuhi syarat signifikansi pada 11 kombinasi skenario terutama pada kondisi void dan SPARSE.')],
    'Bab3': [('BARU', '0,8 kbps per sumber'), ('BARU', 'berpasangan (paired)'),
             ('BARU', 'pada kedua mode (normal dan cadangan/fallback)'),
             ('LAMA', 'aplikasi 4 kbps per sumber'),
             ('LAMA', 'saat mode cadangan (fallback) terjadi')],
    'Bab4': [('BARU', 'Holm-Bonferroni'), ('BARU', 'rank-biserial'), ('BARU', 'Kemenangan terbesar adalah C17'),
             ('BARU', 'tidak dicampur ke dalam agregat ini'),
             ('LAMA', '27 uji Wilcoxon berpasangan belum dikoreksi'),
             ('LAMA', 'Kemenangan terbesar terjadi pada jangkauan 150 m'),
             ('LAMA', 'Tidak ada klaim unicast MAC')],
    'Bab5': [('BARU', 'gate nominal'), ('BARU', '0,8 kbps per sumber (1 paket per detik'),
             ('BARU', 'menyisakan 6 kombinasi pada taraf keluarga 0,05'),
             ('LAMA', 'terbukti secara signifikan pada 11 kombinasi'),
             ('LAMA', 'Seluruh transmisi protokol menggunakan'),
             ('LAMA', 'Evaluasi terbatas pada muatan data (payload) 4 kbps per sumber dengan beban')],
    'FINAL': [('BARU', '1216-1221'), ('BARU', 'Nicolaou, N., See, A., Cui, J.H., Shi, Z.'),
              ('BARU', 'Holm-Bonferroni'), ('BARU', 'berpasangan (paired)'),
              ('LAMA', '1216-1229'), ('LAMA', 'Peng, Z., Cui, J.H.. 2010'),
              ('LAMA', 'Tidak ada klaim unicast MAC'),
              ('LAMA', 'Seluruh transmisi protokol menggunakan')],
}


def run_verify_files(paths, label):
    print(f'\n-- VERIFIKASI {label} --')
    ok = True
    for key, path in paths.items():
        doc = Document(path)
        alltext = '\n'.join(p.text for p in doc.paragraphs)
        bad = []
        for kind, s in PROMOTE_CHECKS[key]:
            found = s in alltext
            if kind == 'BARU' and not found:
                bad.append(f'BARU hilang: {s[:60]!r}')
            if kind == 'LAMA' and found:
                bad.append(f'LAMA masih ada: {s[:60]!r}')
        if key == 'FINAL':
            n_uni = alltext.count('unicast')
            if n_uni != 2:
                bad.append(f'jumlah "unicast" = {n_uni} (harus 2)')
            c = counts(path)
            cb = counts(os.path.join(WORK, 'before', os.path.basename(path)))
            if c['tables'] != cb['tables']:
                bad.append(f'tabel {cb["tables"]}->{c["tables"]} (harus identik backup)')
            if c['drawings'] != cb['drawings']:
                bad.append(f'drawings {cb["drawings"]}->{c["drawings"]} (harus identik backup)')
            if c['wsp'] != cb['wsp']:
                bad.append(f'wps:wsp {cb["wsp"]}->{c["wsp"]} (shapes gambar berubah!)')
        if bad:
            ok = False
            print(f'GAGAL {key}:')
            for b in bad:
                print('    -', b)
        else:
            print(f'OK   {key}')
    return ok


def run_promote():
    stage_paths = {k: os.path.join(STAGE, os.path.basename(v)) for k, v in PATHS.items()}
    if not all(os.path.exists(p) for p in stage_paths.values()):
        raise SystemExit('stage belum lengkap — jalankan patch dulu')
    for k, p in stage_paths.items():
        shutil.copy2(p, PATHS[k])
        print('promoted', os.path.basename(PATHS[k]))
    return run_verify_files(PATHS, 'BERKAS UTAMA')


if __name__ == '__main__':
    if '--promote' in sys.argv:
        ok = run_promote()
    else:
        ok = run_patch()
    sys.exit(0 if ok else 1)
