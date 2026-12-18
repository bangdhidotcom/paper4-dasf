#!/usr/bin/env python3
"""final3_refs.py — Selesaikan 3 sisa: Jouhari (fragmen), Alqahtani (unduh ulang), EESR (sci-hub terakhir)."""
import os, re, subprocess, sys, io, shutil, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'
DL = os.path.join(ROOT, 'reference', 'metadata', '_dl')
PAPERS = os.path.join(ROOT, 'reference', 'papers')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
LIG = {'\ufb00': 'ff', '\ufb01': 'fi', '\ufb02': 'fl', '\ufb03': 'ffi', '\ufb04': 'ffl',
       '\u2010': '-', '\u2011': '-', '\u2013': '-', '\u2014': '-', '\u00ad': ''}


def norm(s):
    for k, v in LIG.items():
        s = s.replace(k, v)
    return re.sub(r'[^a-z0-9]', '', s.lower())


def curl(url, out, referer=None):
    cmd = ['curl.exe', '-sS', '-L', '-m', '70', '-A', UA, '-o', out]
    if referer:
        cmd += ['-e', referer]
    cmd.append(url)
    subprocess.run(cmd, capture_output=True, text=True)
    if not os.path.exists(out):
        return False, 'no-file'
    size = os.path.getsize(out)
    with open(out, 'rb') as f:
        magic = f.read(5)
    if magic != b'%PDF-' or size < 40_000:
        return False, 'bukan-PDF %d B' % size
    return True, '%d B' % size


def validate(path, frag):
    import fitz
    d = fitz.open(path)
    t = ''
    for i in range(min(2, d.page_count)):
        t += norm(d[i].get_text())
    d.close()
    return frag in t


def sanitize(title):
    t = title.replace(': ', ' - ').replace(':', ' -')
    for ch in '\\/*?"<>|':
        t = t.replace(ch, '')
    return re.sub(r'\s+', ' ', t).strip()


def move_ok(src, num, title):
    final = '%d. %s.pdf' % (num, sanitize(title))
    shutil.move(src, os.path.join(PAPERS, final))
    print('  [OK] -> %s' % final)


# 1) Jouhari — fragmen benar, file sudah ada
J_T = 'Underwater Wireless Sensor Networks: A Survey on Enabling Technologies, Localization Protocols, and Internet of Underwater Things'
p = os.path.join(DL, 'Jouhari2019.pdf')
if os.path.exists(p) and validate(p, 'underwaterwirelesssensornetworksasurveyonenabling'):
    move_ok(p, 18, J_T)
else:
    print('  [Jouhari] validasi masih gagal')

# 2) Alqahtani — unduh ulang dari link.springer
A_T = 'Routing protocols based on node selection for freely floating underwater wireless sensor networks: a survey'
pa = os.path.join(DL, 'Alqahtani2023.pdf')
if os.path.exists(pa):
    os.remove(pa)
ok, how = curl('https://link.springer.com/content/pdf/10.1186/s13638-023-02324-6.pdf', pa)
print('  [Alqahtani] unduh:', how)
if ok and validate(pa, 'routingprotocolsbasedonnodeselectionforfreelyfloating'):
    move_ok(pa, 15, A_T)
elif ok:
    import fitz
    d = fitz.open(pa)
    print('   hal1:', repr(d[0].get_text()[:250]))
    d.close()
    print('  [Alqahtani] validasi gagal')

# 3) EESR — percobaan sci-hub terakhir (format path berbeda)
E_T = 'EESR: Energy efficient sector-based routing protocol for reliable data communication in UWSNs'
pe = os.path.join(DL, 'Kumar2022EESR.pdf')
got = False
if not os.path.exists(pe):
    for url in ('https://sci-hub.se/doi/10.1016/j.comcom.2022.06.011',
                'http://sci-hub.se/10.1016/j.comcom.2022.06.011',
                'https://sci-hub.ru/doi/10.1016/j.comcom.2022.06.011',
                'https://sci-hub.st/doi/10.1016/j.comcom.2022.06.011'):
        page = os.path.join(DL, '_sh3.html')
        if os.path.exists(page):
            os.remove(page)
        curl(url, page)
        if not os.path.exists(page):
            continue
        html = open(page, encoding='utf-8', errors='replace').read()
        m = re.search(r'(?:src|href)="((?:https?:)?//[^"]+\.pdf[^"]*)"', html) or \
            re.search(r'"(//[^"]+\.pdf[^"]*)"', html)
        if m:
            pdf = m.group(1)
            if pdf.startswith('//'):
                pdf = 'https:' + pdf
            elif pdf.startswith('/'):
                pdf = 'https://sci-hub.se' + pdf
            ok, _ = curl(pdf, pe, referer=url)
            if ok:
                got = True
                print('  [EESR] dapat via', url.split('/')[2])
                break
if os.path.exists(pe) and validate(pe, 'eesrenergyefficientsectorbasedroutingprotocolforreli'):
    move_ok(pe, 22, E_T)
    got = True
elif not got:
    print('  [EESR] GAGAL total -> masuk daftar unduh-manual')

print('\nSelesai.')
