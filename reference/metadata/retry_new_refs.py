#!/usr/bin/env python3
"""retry_new_refs.py — Retry 4 referensi yang gagal (ligatur + URL alternatif + sci-hub)."""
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
        return False, 'bukan-PDF/kecil %d B' % size
    return True, '%d B' % size


def validate(path, frag):
    import fitz
    d = fitz.open(path)
    t = ''
    for i in range(min(2, d.page_count)):
        t += norm(d[i].get_text())
    d.close()
    return frag in t


def sci_hub(doi, out):
    for host in ('sci-hub.se', 'sci-hub.st', 'sci-hub.ru', 'sci-hub.ee', 'sci-hub.cat', 'sci-hub.wf'):
        page = os.path.join(DL, '_sh2.html')
        if os.path.exists(page):
            os.remove(page)
        curl('https://%s/%s' % (host, doi), page)
        if not os.path.exists(page):
            continue
        html = open(page, encoding='utf-8', errors='replace').read()
        for pat in (r'(?:src|href)="((?:https?:)?//[^"]+\.pdf[^"]*)"',
                    r'"(//[^"]+\.pdf[^"]*)"'):
            m = re.search(pat, html)
            if m:
                pdf = m.group(1)
                if pdf.startswith('//'):
                    pdf = 'https:' + pdf
                elif pdf.startswith('/'):
                    pdf = 'https://%s%s' % (host, pdf)
                ok, _ = curl(pdf, out, referer='https://%s/%s' % (host, doi))
                if ok:
                    return True, 'via ' + host
        m2 = re.search(r'curl\.sh\?[^"]*url=([^"&]+)', html)
        if m2:
            pdf = urllib.parse.unquote(m2.group(1))
            ok, _ = curl(pdf, out, referer='https://%s/%s' % (host, doi))
            if ok:
                return True, 'via %s (blob)' % host
    return False, 'semua mirror gagal'


def sanitize(title):
    t = title.replace(': ', ' - ').replace(':', ' -')
    for ch in '\\/*?"<>|':
        t = t.replace(ch, '')
    return re.sub(r'\s+', ' ', t).strip()


ITEMS = [
    dict(key='Alqahtani2023', num=15,
         title='Routing protocols based on node selection for freely floating underwater wireless sensor networks: a survey',
         frag='routingprotocolsbasedonnodeselectionforfreelyfloating',
         urls=['https://link.springer.com/content/pdf/10.1186/s13638-023-02324-6.pdf',
               'https://jwcn-eurasipjournals.springeropen.com/counter/pdf/10.1186/s13638-023-02324-6.pdf']),
    dict(key='Jouhari2019', num=18,
         title='Underwater Wireless Sensor Networks: A Survey on Enabling Technologies, Localization Protocols, and Internet of Underwater Things',
         frag='underwaterwirelesssensornetworksasurveyonenable',
         urls=[]),   # file sudah ada di _dl -> cukup validasi ulang
    dict(key='Kumar2022EESR', num=22,
         title='EESR: Energy efficient sector-based routing protocol for reliable data communication in UWSNs',
         frag='eesrenergyefficientsectorbasedroutingprotocolforreli',
         urls=['sci-hub:10.1016/j.comcom.2022.06.011']),
    dict(key='Lu2020EDORQ', num=23,
         title='Energy-Efficient Depth-Based Opportunistic Routing with Q-Learning for Underwater Wireless Sensor Networks',
         frag='energyefficientdepthbasedopportunisticroutingwithqlea',
         urls=[]),   # file sudah ada di _dl -> cukup validasi ulang
]

print('RETRY:')
manual = []
for it in ITEMS:
    out = os.path.join(DL, it['key'] + '.pdf')
    got = os.path.exists(out) and os.path.getsize(out) > 40_000
    how = 'file lama di _dl'
    if not got:
        for u in it['urls']:
            if u.startswith('sci-hub:'):
                got, how = sci_hub(u.split(':', 1)[1], out)
            else:
                got, how = curl(u, out)
            if got:
                break
    if not got:
        print('  [GAGAL-UNDUH] %s (%s)' % (it['key'], how))
        manual.append(it)
        continue
    if not validate(out, it['frag']):
        print('  [GAGAL-VALIDASI] %s — judul tetap tidak cocok' % it['key'])
        manual.append(it)
        continue
    final = '%d. %s.pdf' % (it['num'], sanitize(it['title']))
    shutil.move(out, os.path.join(PAPERS, final))
    print('  [OK] %s -> %s' % (it['key'], final))

if manual:
    print('\nDAFTAR UNDUH-MANUAL (jika tetap gagal):')
    for m in manual:
        print('  Judul : %s' % m['title'])
        print('  DOI   : %s' % {'Alqahtani2023': '10.1186/s13638-023-02324-6',
                                'Kumar2022EESR': '10.1016/j.comcom.2022.06.011'}[m['key']])
        print('  Jurnal: %s' % {'Alqahtani2023': 'EURASIP J. Wireless Commun. Netw. (SpringerOpen, OA)',
                                'Kumar2022EESR': 'Computer Communications 192 (Elsevier, berbayar)'}[m['key']])
        print()
