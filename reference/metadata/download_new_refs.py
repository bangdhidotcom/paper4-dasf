#!/usr/bin/env python3
"""download_new_refs.py — Unduh 11 referensi baru (kandidat paper) + validasi isi.

Validasi BERKALI-KALI per file:
  1. Crossref (sudah dilakukan terpisah -> disimpan di metadata/crossref_baru/*.bib)
  2. Magic bytes %PDF + ukuran wajar
  3. Teks halaman-1 PDF memuat judul (fingerprint alfanumerik)
Berhasil -> dipindah ke reference/papers dengan nama "<n>. <Judul>.pdf".
Gagal total -> dilaporkan sebagai daftar unduh-manual (DOI+jurnal).
"""
import os, re, subprocess, sys, io, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'
DL = os.path.join(ROOT, 'reference', 'metadata', '_dl')
PAPERS = os.path.join(ROOT, 'reference', 'papers')
os.makedirs(DL, exist_ok=True)

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'

REFS = [
    dict(key='Alqahtani2023', num=15,
         title='Routing protocols based on node selection for freely floating underwater wireless sensor networks: a survey',
         frag='routingprotocolsbasedonnodeselectionforfreelyfloating',
         urls=['https://jwcn-eurasipjournals.springeropen.com/articles/10.1186/s13638-023-02324-6.pdf']),
    dict(key='Bouk2017EDOVE', num=16,
         title='EDOVE: Energy and Depth Variance-Based Opportunistic Void Avoidance Scheme for Underwater Acoustic Sensor Networks',
         frag='edoveenergyanddepthvariancebasedopportunisticvoidavoida',
         urls=['https://www.mdpi.com/1424-8220/17/10/2212/pdf']),
    dict(key='Islam2019', num=17,
         title='A Comprehensive Survey of Recent Routing Protocols for Underwater Acoustic Sensor Networks',
         frag='acomprehensivesurveyofrecentroutingprotocolsforund',
         urls=['https://www.mdpi.com/1424-8220/19/19/4256/pdf']),
    dict(key='Jouhari2019', num=18,
         title='Underwater Wireless Sensor Networks: A Survey on Enabling Technologies, Localization Protocols, and Internet of Underwater Things',
         frag='underwaterwirelesssensornetworksasurveyonenable',
         urls=['https://ieeexplore.ieee.org/ielx7/6287639/8600701/08763947.pdf']),
    dict(key='Khan2018Taxonomy', num=19,
         title='Routing Protocols for Underwater Wireless Sensor Networks: Taxonomy, Research Challenges, Routing Strategies and Future Directions',
         frag='routingprotocolsforunderwaterwirelesssensornetworks',
         urls=['https://www.mdpi.com/1424-8220/18/5/1619/pdf']),
    dict(key='Khan2024REOVA', num=20,
         title='Reliable, Energy-Optimized, and Void-Aware (REOVA), Routing Protocol with Strategic Deployment in Mobile Underwater Acoustic Communications',
         frag='reliableenergyoptimizedandvoidawarereova',
         urls=['https://www.mdpi.com/2077-1312/12/12/2215/pdf']),
    dict(key='Khan2025VEER', num=21,
         title='VEER: a void-aware energy efficient routing algorithm for underwater wireless sensor networks',
         frag='veeravoidawareenergyefficientroutingalgorithmforund',
         urls=['https://www.nature.com/articles/s41598-025-29682-z.pdf']),
    dict(key='Kumar2022EESR', num=22,
         title='EESR: Energy efficient sector-based routing protocol for reliable data communication in UWSNs',
         frag='eesrenergyefficientsectorbasedroutingprotocolforreli',
         urls=['sci-hub:10.1016/j.comcom.2022.06.011']),
    dict(key='Lu2020EDORQ', num=23,
         title='Energy-Efficient Depth-Based Opportunistic Routing with Q-Learning for Underwater Wireless Sensor Networks',
         frag='energyefficientdepthbasedopportunisticroutingwithqlea',
         urls=['https://www.mdpi.com/1424-8220/20/4/1025/pdf']),
    dict(key='Sun2025FLRAF', num=24,
         title='A Three-Dimensional Routing Protocol for Underwater Acoustic Sensor Networks Based on Fuzzy Logic Reasoning',
         frag='athreedimensionalroutingprotocolforunderwateracoust',
         urls=['https://www.mdpi.com/2077-1312/13/4/692/pdf']),
    dict(key='Wadud2019', num=25,
         title='An Energy Balanced Efficient and Reliable Routing Protocol for Underwater Wireless Sensor Networks',
         frag='anenergybalancedefficientandreliableR'.lower() + 'outingprotocolforunderwaterwireless',
         urls=['https://ieeexplore.ieee.org/ielx7/6287639/8600701/08910594.pdf']),
]


def curl(url, out, referer=None):
    cmd = ['curl.exe', '-sS', '-L', '-m', '70', '-A', UA, '-o', out]
    if referer:
        cmd += ['-e', referer]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not os.path.exists(out):
        return False, 'no-file ' + (r.stderr or '')[:80]
    size = os.path.getsize(out)
    with open(out, 'rb') as f:
        magic = f.read(5)
    if magic != b'%PDF-':
        return False, 'bukan-PDF (magic=%r, %d B)' % (magic, size)
    if size < 40_000:
        return False, 'terlalu kecil %d B' % size
    return True, '%d B' % size


def sci_hub(doi, out):
    for host in ('sci-hub.se', 'sci-hub.st', 'sci-hub.ru', 'sci-hub.ee'):
        page = os.path.join(DL, '_sh.html')
        ok, msg = curl('https://%s/%s' % (host, doi), page)
        if not ok and not os.path.exists(page):
            continue
        try:
            html = open(page, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        m = re.search(r'(?:src|href)="((?:https?:)?//[^"]+\.pdf[^"]*)"', html)
        if not m:
            m = re.search(r'"(//[^"]+\.pdf[^"]*)"', html)
        if m:
            pdf = m.group(1)
            if pdf.startswith('//'):
                pdf = 'https:' + pdf
            elif pdf.startswith('/'):
                pdf = 'https://%s%s' % (host, pdf)
            ok2, msg2 = curl(pdf, out, referer='https://%s/%s' % (host, doi))
            if ok2:
                return True, 'via %s' % host
        # kadang memakai blob:style
        m2 = re.search(r'curl\.sh\?[^"]*url=([^"&]+)', html)
        if m2:
            import urllib.parse
            pdf = urllib.parse.unquote(m2.group(1))
            ok2, msg2 = curl(pdf, out, referer='https://%s/%s' % (host, doi))
            if ok2:
                return True, 'via %s (curl.sh)' % host
    return False, 'sci-hub tidak tersedia'


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def validate(path, frag):
    try:
        import fitz
        d = fitz.open(path)
        t = norm(d[0].get_text())
        # sebagian PDF menaruh judul di halaman depan; izinkan juga halaman 1-2
        if len(d) > 1:
            t += norm(d[1].get_text())
        d.close()
        return frag in t
    except Exception as e:
        return False


def sanitize(title):
    t = title.replace(': ', ' - ').replace(':', ' -')
    for ch in '\\/*?"<>|':
        t = t.replace(ch, '')
    return re.sub(r'\s+', ' ', t).strip()


results = []
for r in REFS:
    out = os.path.join(DL, r['key'] + '.pdf')
    if os.path.exists(out):
        os.remove(out)
    got, how = False, ''
    for u in r['urls']:
        if u.startswith('sci-hub:'):
            got, how = sci_hub(u.split(':', 1)[1], out)
        else:
            referer = 'https://ieeexplore.ieee.org/' if 'ieee' in u else None
            got, how = curl(u, out, referer=referer)
        if got:
            break
    if not got:
        results.append((r, 'GAGAL-UNDUH', how))
        continue
    if not validate(out, r['frag']):
        results.append((r, 'GAGAL-VALIDASI', 'judul halaman-1 tidak cocok'))
        continue
    final = '%d. %s.pdf' % (r['num'], sanitize(r['title']))
    shutil.move(out, os.path.join(PAPERS, final))
    results.append((r, 'OK', how + ' | ' + final))

print('HASIL UNDUH + VALIDASI:')
ok = 0
for r, st, note in results:
    print('  [%s] %-18s %s' % (st, r['key'], note))
    if st == 'OK':
        ok += 1
print('LULUS %d/%d' % (ok, len(REFS)))
manual = [r for r, st, _ in results if st != 'OK']
if manual:
    print('\nPERLU UNDUH-MANUAL / GAGAL:')
    for r in manual:
        print('  - %s | %s | DOI: %s' % (r['title'][:70], '', ''))
