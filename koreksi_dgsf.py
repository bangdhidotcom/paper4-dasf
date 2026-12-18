#!/usr/bin/env python3
"""koreksi_dgsf.py — Perbaikan inkonsistensi akronim: GDSF -> DGSF (Depth-Guided Sector Forwarding).

Konteks: rename sebelumnya salah di bagian kapital (DASF->GDSF, seharusnya
DASF->DGSF). Skrip ini mengoreksi SEMUA token kita: GDSF->DGSF, Gdsf->Dgsf,
dan ekspansi lama "Depth-Aware Sector-based Forwarding" ->
"Depth-Guided Sector Forwarding".

DILINDUNGI (milik Dao et al. [26] — memang GDSF):
  - token "Dao2016GDSF" (label metadata)
  - frasa "akronim GDSF lain"
  - paper/CATATAN_PERSIAPAN.md (dikecualikan penuh; sudah benar isinya)

Mode:
  python koreksi_dgsf.py apply   : sed teks area aktif + zip-sed 6 DOCX + rename file
  python koreksi_dgsf.py sweep   : verifikasi sisa GDSF/Gdsf/ekspansi lama
"""
import os, re, sys, io, zipfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))

SKIP_DIRS = {'.git', '__pycache__', 'arsip', '_audit_reports', '_analysis',
             '_discard', '_quarantine', '_dl', '_work', '_work_math'}
SKIP_FILES = {'RESEARCH_LOG.md', 'refactor_dgsf.py', 'koreksi_dgsf.py',
              'count_dasd.py', '_crossref_raw.txt', '_crossref_lookup.json',
              'verify_docx_dgsf.py', 'verify_pdf_dgsf.py',
              'render_stale_dgsf.py', 'list_docpr.py',
              'wsl_refactor_dgsf.sh', 'wsl_root_refactor.sh',
              'wsl_smoke_direct.sh', 'wsl_proto_check.sh',
              'wsl_koreksi_dgsf.sh', 'wsl_commit_push2.sh',
              # dokumen riwayat keputusan (sudah benar: DGSF=kita, GDSF=Dao)
              'CATATAN_PERSIAPAN.md'}
TEXT_EXT = {'.py', '.sh', '.md', '.txt', '.csv', '.json', '.xml', '.cc', '.h',
            '.ps1', '.bib', '.svg', '.html', '.wscript', '.yml', '.yaml'}
DOCX_LIST = [
    r'draft\per_bab\Bab 1.docx', r'draft\per_bab\Bab 2.docx',
    r'draft\per_bab\Bab 3.docx', r'draft\per_bab\Bab 4.docx',
    r'draft\per_bab\Bab 5.docx',
    r'draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx',
]
RENAME_MAP = {
    'ARAH_PENELITIAN_GDSF.md': 'ARAH_PENELITIAN_DGSF.md',
    'RENCANA_OPTIMASI_GDSF.md': 'RENCANA_OPTIMASI_DGSF.md',
}

PH = [('Dao2016GDSF', '__PH_DAO_KEY__'),
      ('akronim GDSF lain', '__PH_DAO_FRASA__')]


def transform(data: bytes) -> bytes:
    # 1) lindungi milik Dao
    for a, b in PH:
        data = data.replace(a.encode(), b.encode())
    # 2) ekspansi lama -> ekspansi baru
    data = data.replace(b'Depth-Aware Sector-based Forwarding',
                        b'Depth-Guided Sector Forwarding')
    # 3) akronim kita
    data = data.replace(b'GDSF', b'DGSF')
    data = data.replace(b'Gdsf', b'Dgsf')
    # 4) kembalikan milik Dao
    for a, b in PH:
        data = data.replace(b.encode(), a.encode())
    return data


def has_token(data: bytes) -> bool:
    return (b'GDSF' in data or b'Gdsf' in data
            or b'Depth-Aware Sector-based' in data)


def should_skip_dir(rel: str) -> bool:
    parts = rel.replace('/', '\\').split('\\')
    for p in parts:
        if p in SKIP_DIRS:
            return True
    if 'ns-3.42' in parts:
        i = parts.index('ns-3.42')
        rest = parts[i + 1:]
        if not rest:
            return False
        if rest[0] == 'src':
            return len(rest) > 1 and rest[1] != 'aqua-sim-ng'
        return True
    if 'aqua-sim-ng' in parts and parts[0] == 'code':
        return True
    return False


def iter_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        dirnames[:] = [d for d in dirnames
                       if not should_skip_dir(os.path.join(rel, d))]
        for fn in filenames:
            if fn in SKIP_FILES:
                continue
            p = os.path.join(dirpath, fn)
            yield p, os.path.relpath(p, ROOT)


def cmd_apply():
    n_text = n_docx = n_rename = 0
    for p, relf in iter_files():
        ext = os.path.splitext(p)[1].lower()
        if ext == '.docx':
            continue
        if (ext not in TEXT_EXT
                and os.path.basename(p) not in ('wscript', '.gitignore',
                                                'CMakeLists.txt')):
            continue
        try:
            data = open(p, 'rb').read()
        except Exception:
            continue
        if not has_token(data):
            continue
        new = transform(data)
        if new != data:
            open(p, 'wb').write(new)
            n_text += 1

    for relf in DOCX_LIST:
        path = os.path.join(ROOT, relf)
        if not os.path.exists(path):
            print('  DOCX hilang:', relf)
            continue
        tmp = path + '.tmp'
        zin = zipfile.ZipFile(path, 'r')
        zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
        hit = 0
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith('.xml') and has_token(data):
                data = transform(data)
                hit += 1
            zout.writestr(item, data)
        zin.close()
        zout.close()
        if hit:
            os.replace(tmp, path)
            n_docx += 1
            print('  DOCX sed %d bagian xml: %s' % (hit, os.path.basename(relf)))
        else:
            os.remove(tmp)
            print('  DOCX tanpa token:', os.path.basename(relf))

    for src_name, dst_name in RENAME_MAP.items():
        src = os.path.join(ROOT, src_name)
        dst = os.path.join(ROOT, dst_name)
        if os.path.exists(src):
            if os.path.exists(dst):
                print('  DEST ADA:', dst_name)
            else:
                os.rename(src, dst)
                n_rename += 1
                print('  rename:', src_name, '->', dst_name)

    print('\nKOREKSI SELESAI: %d file teks, %d DOCX, %d rename'
          % (n_text, n_docx, n_rename))
    return 0


def cmd_sweep():
    hits = 0
    print('SWEEP sisa GDSF/Gdsf/ekspansi lama (area aktif; milik Dao dilindungi):')
    for p, relf in iter_files():
        ext = os.path.splitext(p)[1].lower()
        if ext == '.docx':
            try:
                z = zipfile.ZipFile(p)
                for nm in z.namelist():
                    if nm.endswith('.xml'):
                        d = transform_probe(z.read(nm))
                        for pat, c in d.items():
                            if c:
                                print('  DOCX %s :: %s :: %s x%d'
                                      % (relf, nm, pat, c))
                                hits += c
            except Exception as e:
                print('  DOCX error', relf, e)
            continue
        if (ext not in TEXT_EXT
                and os.path.basename(p) not in ('wscript', '.gitignore',
                                                'CMakeLists.txt')):
            continue
        try:
            data = open(p, 'rb').read()
        except Exception:
            continue
        # lindungi milik Dao saat hitung
        probe = data
        for a, _ in PH:
            probe = probe.replace(a.encode(), b'__PH__')
        pats = {'GDSF': probe.count(b'GDSF'),
                'Gdsf': probe.count(b'Gdsf'),
                'Depth-Aware Sector-based': probe.count(b'Depth-Aware Sector-based')}
        for pat, c in pats.items():
            if c:
                print('  %s :: %s x%d' % (relf, pat, c))
                hits += c
    print('\nSWEEP:', 'BERSIH — 0 sisa' if hits == 0
          else 'MASIH ADA %d sisa' % hits)
    return 0 if hits == 0 else 1


def transform_probe(data: bytes) -> dict:
    probe = data
    for a, _ in PH:
        probe = probe.replace(a.encode(), b'__PH__')
    return {'GDSF': probe.count(b'GDSF'),
            'Gdsf': probe.count(b'Gdsf'),
            'Depth-Aware Sector-based': probe.count(b'Depth-Aware Sector-based')}


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'apply'
    sys.exit(cmd_apply() if mode == 'apply' else cmd_sweep())
