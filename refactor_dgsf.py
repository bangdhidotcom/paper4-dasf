#!/usr/bin/env python3
"""refactor_dgsf.py — Rename protokol DASF -> DGSF (Depth-Guided Sector Forwarding).

Mode:
  python refactor_dgsf.py apply   : sed byte-level semua file teks + rename file
                                    + zip-sed DOCX (6 berkas) + hapus PDF basi
  python refactor_dgsf.py sweep   : sapuan verifikasi — mencari sisa DASF/Dasf/dasf
                                    (case-sensitive) + dbrDaf/DBR-DAF di area AKTIF

Aturan byte (berurutan, idempoten):
  DBR-DAF (i) -> GDSF ; DBRDAF -> GDSF ; dbrDaf (i) -> dgsf ;
  DASF -> GDSF ; Dasf -> Gdsf ; dasf -> dgsf

Pengecualian (sengaja TIDAK disentuh): .git, arsip/, _audit_reports/, _analysis/,
RESEARCH_LOG.md (log bersejarah), draft/tools/_work*, draft/_discard/,
code/aqua-sim-ng (git repo — di-sync via pull setelah fork di-push),
reference/metadata/count_dasd.py (detektor), _crossref_raw.txt (bukti mentah),
ns-3.42 selain src/aqua-sim-ng + dasf_test.sh, file biner (pdf/png/docx/dll).
"""
import os, re, sys, io, zipfile, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))

SKIP_DIRS = {'.git', '__pycache__', 'arsip', '_audit_reports', '_analysis',
             '_discard', '_quarantine', '_dl', '_work', '_work_math'}
SKIP_FILES = {'RESEARCH_LOG.md', 'refactor_dgsf.py', 'count_dasd.py',
              '_crossref_raw.txt', '_crossref_lookup.json',
              # skrip detektor/refactor (memuat pola token secara sengaja)
              'verify_docx_dgsf.py', 'verify_pdf_dgsf.py',
              'render_stale_dgsf.py', 'list_docpr.py',
              'wsl_refactor_dgsf.sh', 'wsl_root_refactor.sh',
              'wsl_post_refactor.sh', 'wsl_debug_smoke.sh',
              'wsl_debug_ns3.sh', 'wsl_debug_ns3b.sh', 'wsl_debug_ns3c.sh',
              'wsl_debug_ns3d.sh', 'wsl_debug_stdin.sh',
              'wsl_smoke_direct.sh', 'wsl_patient_run.sh',
              # dokumen riwayat keputusan rename (menyebut nama lama dgn sengaja)
              'CATATAN_PERSIAPAN.md'}
TEXT_EXT = {'.py', '.sh', '.md', '.txt', '.csv', '.json', '.xml', '.cc', '.h',
            '.ps1', '.bib', '.svg', '.html', '.wscript', '.yml', '.yaml'}
DOCX_LIST = [
    r'draft\per_bab\Bab 1.docx', r'draft\per_bab\Bab 2.docx',
    r'draft\per_bab\Bab 3.docx', r'draft\per_bab\Bab 4.docx',
    r'draft\per_bab\Bab 5.docx',
    r'draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx',
]
DELETE = [r'draft\final\202310370311484-BambangAdhiNurbiyanto.pdf']

# ---------------------------------------------------------------- transform
R1 = re.compile(rb'DBR-DAF', re.I)
R2 = re.compile(rb'DBRDAF')
R3 = re.compile(rb'dbrDaf', re.I)


def transform(data: bytes) -> bytes:
    data = R1.sub(b'GDSF', data)
    data = R2.sub(b'GDSF', data)
    data = R3.sub(b'dgsf', data)
    data = data.replace(b'DASF', b'GDSF')
    data = data.replace(b'Dasf', b'Gdsf')
    data = data.replace(b'dasf', b'dgsf')
    return data


def has_token(data: bytes) -> bool:
    return (b'DASF' in data or b'Dasf' in data or b'dasf' in data
            or b'DBR-DAF' in data or b'DBRDAF' in data or b'dbrDaf' in data
            or b'dbrdaf' in data)


def should_skip_dir(rel: str) -> bool:
    parts = rel.replace('/', '\\').split('\\')
    for p in parts:
        if p in SKIP_DIRS:
            return True
    # ns-3.42: hanya subtree src/aqua-sim-ng yang diproses (root -> lewati utk dir;
    # file root spt dasf_test.sh tetap tercapai lewat loop file)
    if 'ns-3.42' in parts:
        i = parts.index('ns-3.42')
        rest = parts[i + 1:]
        if not rest:
            return False                       # dir ns-3.42 itu sendiri -> turuni
        if rest[0] == 'src':
            # src -> turuni; src/<lain> -> lewati; src/aqua-sim-ng -> proses
            return len(rest) > 1 and rest[1] != 'aqua-sim-ng'
        return True                            # subdir ns-3.42 lain -> lewati
    if 'aqua-sim-ng' in parts and parts[0] == 'code':
        return True                            # git mirror -> sync via pull
    return False


def iter_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        dirnames[:] = [d for d in dirnames
                       if not should_skip_dir(os.path.join(rel, d))]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            relf = os.path.relpath(p, ROOT)
            if fn in SKIP_FILES:
                continue
            yield p, relf


def rename_target(relf: str):
    base = os.path.basename(relf)
    nb = (base.replace('DBR-DAF', 'GDSF').replace('DBRDAF', 'GDSF')
             .replace('DASF', 'GDSF').replace('Dasf', 'Gdsf')
             .replace('dasf', 'dgsf'))
    if nb == base:
        return None
    return os.path.join(os.path.dirname(relf), nb)


# ---------------------------------------------------------------- apply
def cmd_apply():
    n_text = n_docx = n_rename = 0
    changed = []

    # 1) file teks biasa
    for p, relf in iter_files():
        ext = os.path.splitext(p)[1].lower()
        if ext == '.docx':
            continue
        if ext not in TEXT_EXT and os.path.basename(p) not in ('wscript', '.gitignore', 'CMakeLists.txt'):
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
            changed.append(relf)

    # 2) DOCX (zip-level, semua word/*.xml)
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

    # 3) rename file
    renames = []
    for p, relf in iter_files():
        t = rename_target(relf)
        if t:
            renames.append((p, t))
    # juga file biner yang namanya mengandung dasf (png/json sudah tercakup json=teks,
    # png biner tapi rename saja isinya diregenerasi studio)
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            t = rename_target(os.path.relpath(p, ROOT))
            if t and (p, t) not in renames:
                # lewati yang sudah di-skip area (aqua-sim-ng dll)
                relf = os.path.relpath(p, ROOT)
                if not should_skip_dir(os.path.dirname(relf)):
                    renames.append((p, t))
    for src, dst in sorted(renames, key=lambda x: -len(x[0])):
        if os.path.exists(dst):
            print('  DEST ADA, lewati:', dst)
            continue
        os.rename(src, dst)
        n_rename += 1
        print('  rename:', os.path.basename(src), '->', os.path.basename(dst))

    # 4) hapus PDF basi (duplikat lama, tercatat di git)
    for relf in DELETE:
        path = os.path.join(ROOT, relf)
        if os.path.exists(path):
            os.remove(path)
            print('  hapus PDF basi:', relf)

    print('\nAPPLY SELESAI: %d file teks, %d DOCX, %d rename' %
          (n_text, n_docx, n_rename))
    return 0


# ---------------------------------------------------------------- sweep
PAT = [b'DASF', b'Dasf', b'dasf', b'DBR-DAF', b'DBRDAF', b'dbrDaf', b'dbrdaf']


def cmd_sweep():
    hits = 0
    print('SWEEP sisa DASF (area aktif; historis dikecualikan):')
    for p, relf in iter_files():
        ext = os.path.splitext(p)[1].lower()
        if ext == '.docx':
            try:
                z = zipfile.ZipFile(p)
                for nm in z.namelist():
                    if nm.endswith('.xml'):
                        d = z.read(nm)
                        for pat in PAT:
                            if pat in d:
                                print('  DOCX %s :: %s :: %s' % (relf, nm, pat.decode()))
                                hits += 1
            except Exception as e:
                print('  DOCX error', relf, e)
            continue
        if ext not in TEXT_EXT and os.path.basename(p) not in ('wscript', '.gitignore', 'CMakeLists.txt'):
            continue
        try:
            data = open(p, 'rb').read()
        except Exception:
            continue
        for pat in PAT:
            c = data.count(pat)
            if c:
                print('  %s :: %s x%d' % (relf, pat.decode(), c))
                hits += c
    print('\nSWEEP:', 'BERSIH — 0 sisa' if hits == 0 else 'MASIH ADA %d sisa' % hits)
    return 0 if hits == 0 else 1


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'apply'
    sys.exit(cmd_apply() if mode == 'apply' else cmd_sweep())
