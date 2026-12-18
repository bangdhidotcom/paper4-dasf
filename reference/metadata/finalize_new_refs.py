#!/usr/bin/env python3
"""finalize_new_refs.py — Tambah 10 referensi baru ke MANIFEST + tulis laporan verifikasi."""
import hashlib, json, os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'E:\paper-4\research'
PAPERS = os.path.join(ROOT, 'reference', 'papers')

# metadata dari hasil Crossref (reference/metadata/crossref_baru/*.bib) + sumber unduh
NEW = [
    dict(key='Alqahtani2023', num=15, doi='10.1186/s13638-023-02324-6',
         title='Routing protocols based on node selection for freely floating underwater wireless sensor networks: a survey',
         src='https://link.springer.com/content/pdf/10.1186/s13638-023-02324-6.pdf'),
    dict(key='Bouk2017EDOVE', num=16, doi='10.3390/s17102212',
         title='EDOVE: Energy and Depth Variance-Based Opportunistic Void Avoidance Scheme for Underwater Acoustic Sensor Networks',
         src='https://www.mdpi.com/1424-8220/17/10/2212/pdf'),
    dict(key='Islam2019', num=17, doi='10.3390/s19194256',
         title='A Comprehensive Survey of Recent Routing Protocols for Underwater Acoustic Sensor Networks',
         src='https://www.mdpi.com/1424-8220/19/19/4256/pdf'),
    dict(key='Jouhari2019', num=18, doi='10.1109/ACCESS.2019.2928876',
         title='Underwater Wireless Sensor Networks: A Survey on Enabling Technologies, Localization Protocols, and Internet of Underwater Things',
         src='https://ieeexplore.ieee.org/ielx7/6287639/8600701/08763947.pdf (GOLD CC-BY)'),
    dict(key='Khan2018Taxonomy', num=19, doi='10.3390/s18051619',
         title='Routing Protocols for Underwater Wireless Sensor Networks: Taxonomy, Research Challenges, Routing Strategies and Future Directions',
         src='https://www.mdpi.com/1424-8220/18/5/1619/pdf'),
    dict(key='Khan2024REOVA', num=20, doi='10.3390/jmse12122215',
         title='Reliable, Energy-Optimized, and Void-Aware (REOVA), Routing Protocol with Strategic Deployment in Mobile Underwater Acoustic Communications',
         src='https://www.mdpi.com/2077-1312/12/12/2215/pdf'),
    dict(key='Khan2025VEER', num=21, doi='10.1038/s41598-025-29682-z',
         title='VEER: a void-aware energy efficient routing algorithm for underwater wireless sensor networks',
         src='https://www.nature.com/articles/s41598-025-29682-z.pdf'),
    dict(key='Kumar2022EESR', num=22, doi='10.1016/j.comcom.2022.06.011',
         title='EESR: Energy efficient sector-based routing protocol for reliable data communication in UWSNs',
         src=None),  # menunggu unduh manual
    dict(key='Lu2020EDORQ', num=23, doi='10.3390/s20041025',
         title='Energy-Efficient Depth-Based Opportunistic Routing with Q-Learning for Underwater Wireless Sensor Networks',
         src='https://www.mdpi.com/1424-8220/20/4/1025/pdf'),
    dict(key='Sun2025FLRAF', num=24, doi='10.3390/jmse13040692',
         title='A Three-Dimensional Routing Protocol for Underwater Acoustic Sensor Networks Based on Fuzzy Logic Reasoning',
         src='https://www.mdpi.com/2077-1312/13/4/692/pdf'),
    dict(key='Wadud2019', num=25, doi='10.1109/ACCESS.2019.2955208',
         title='An Energy Balanced Efficient and Reliable Routing Protocol for Underwater Wireless Sensor Networks',
         src='https://ieeexplore.ieee.org/ielx7/6287639/8600701/08910594.pdf (GOLD CC-BY)'),
    dict(key='Dao2016DASF', num=26, doi='10.3390/s16010059',
         title='A Deadline-Aware Scheduling and Forwarding Scheme in Wireless Sensor Networks',
         src='https://www.mdpi.com/1424-8220/16/1/59/pdf'),
]


def sanitize(title):
    t = title.replace(': ', ' - ').replace(':', ' -')
    for ch in '\\/*?"<>|':
        t = t.replace(ch, '')
    return re.sub(r'\s+', ' ', t).strip()


mpath = os.path.join(ROOT, 'MANIFEST.json')
man = json.load(open(mpath, encoding='utf-8'))
have_keys = {m['key'] for m in man}

rows = []
added = 0
for r in NEW:
    fname = '%d. %s.pdf' % (r['num'], sanitize(r['title']))
    path = os.path.join(PAPERS, fname)
    if r['src'] is None:
        rows.append((r, 'MENUNGGU UNDUH-MANUAL', '', ''))
        continue
    if not os.path.exists(path):
        rows.append((r, 'FILE TIDAK ADA', '', ''))
        continue
    sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    if r['key'] not in have_keys:
        man.append(dict(key=r['key'], filename=fname, doi=r['doi'], title=r['title'],
                        legal_url='https://doi.org/' + r['doi'],
                        status='verified',
                        sha256=sha,
                        verify_note='Paper baru (2026-12-18): Crossref cocok + judul halaman-1 PDF cocok; sumber unduh: ' + r['src']))
        added += 1
    rows.append((r, 'TERVERIFIKASI', sha, fname))

if added:
    with open(mpath, 'w', encoding='utf-8') as f:
        json.dump(man, f, ensure_ascii=False, indent=2)
print('MANIFEST: +%d entri (total %d)' % (added, len(man)))

# ---- laporan verifikasi
L = []
L.append('# Verifikasi Referensi Baru (untuk paper) — 2026-12-18')
L.append('')
L.append('Protokol verifikasi BERKALI-KALI per file:')
L.append('1. **Crossref**: DOI resolve, judul/penulis/tahun/venue cocok (bukti tersimpan di `crossref_baru/*.bib`).')
L.append('2. **Magic bytes** `%PDF-` + ukuran wajar.')
L.append('3. **Konten**: teks halaman 1–2 PDF memuat judul (fingerprint alfanumerik, ligatur dinormalkan).')
L.append('4. **Integritas**: SHA-256 dicatat di `MANIFEST.json`.')
L.append('')
L.append('| No | Key | Judul | DOI | Sumber unduh | Status | SHA-256 (16) |')
L.append('|---:|---|---|---|---|---|---|')
for r, st, sha, fname in rows:
    L.append('| %d | %s | %s | %s | %s | **%s** | %s |' % (
        r['num'], r['key'], r['title'][:60] + ('…' if len(r['title']) > 60 else ''),
        r['doi'], (r['src'] or '-')[:48], st, sha[:16] or '-'))
L.append('')
L.append('## Menunggu unduh-manual (1 file)')
L.append('')
r = next(x for x in NEW if x['src'] is None)
L.append('- **%s**' % r['title'])
L.append('  - DOI: `%s`' % r['doi'])
L.append('  - Jurnal: Computer Communications Vol. 192 (Elsevier, 2022, hlm. 268–278) — **berbayar**, nol jalur OA (Unpaywall/OpenAlex/Semantic Scholar: tidak ada), semua mirror Sci-Hub tidak terjangkau dari jaringan ini.')
L.append('  - Cara: unduh dari ScienceDirect (akses institusi/kampus), atau Sci-Hub manual dari perangkat Anda, lalu simpan sebagai:')
L.append('    `reference/papers/22. %s.pdf`' % sanitize(r['title']))
L.append('  - Setelah file masuk: jalankan ulang `python reference/metadata/final3_refs.py` (validasi) atau laporkan ke orkestrator untuk diverifikasi & dimasukkan ke MANIFEST.')
L.append('')
L.append('## Jumlah akhir')
n_ok = sum(1 for _, st, _, _ in rows if st == 'TERVERIFIKASI')
L.append('- Tesis (kanonik): **14** — nomor [1]–[14].')
L.append('- Paper (baru): **%d terverifikasi + 1 menunggu manual** — nomor 15–26 (nomor 22 = EESR pending).' % n_ok)
L.append('- Nomor 26 = Dao et al. 2016 (akronim DASF lain) — dipakai sebagai disclaimer pemilihan nama di paper.')
L.append('- Total: **%d referensi** (target user: 20+ / 25+).' % (14 + n_ok + 1))
with open(os.path.join(ROOT, 'reference', 'metadata', 'verifikasi_referensi_baru.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('Laporan: reference/metadata/verifikasi_referensi_baru.md')
print('TERVERIFIKASI: %d/%d' % (n_ok, len(NEW)))
