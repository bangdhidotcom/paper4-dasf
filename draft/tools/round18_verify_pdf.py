#!/usr/bin/env python3
"""Verifikasi PDF round18 (2026-12-18): frasa baru/lama, field error, jumlah halaman."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import fitz

BASE = r'E:\paper-4\research\draft'
FINAL_PDF = BASE + r'\final\202310370311484_Bambang Adhi Nurbiyanto.pdf'

CHECKS = {
    'final': [
        ('BARU', 'Holm-Bonferroni'), ('BARU', 'Kemenangan terbesar adalah C17'),
        ('BARU', '0,8 kbps per sumber'), ('BARU', 'berpasangan (paired)'),
        ('BARU', 'gate nominal'), ('BARU', 're:1216-\s*1221'),
        ('BARU', 'Nicolaou, N., See, A., Cui, J.H., Shi, Z.'),
        ('BARU', 'menyisakan 6 kombinasi pada taraf keluarga'),
        ('BARU', 'tidak dicampur ke dalam agregat ini'),
        ('BARU', 'pada kedua mode (normal dan cadangan/fallback)'),
        ('LAMA', 're:1216-\s*1229'), ('LAMA', 'Peng, Z., Cui, J.H.. 2010'),
        ('LAMA', 'Tidak ada klaim unicast MAC'),
        ('LAMA', 'Seluruh transmisi protokol menggunakan'),
        ('LAMA', 'Kemenangan terbesar terjadi pada jangkauan'),
        ('LAMA', 'aplikasi 4 kbps per sumber'),
        ('LAMA', 'saat mode cadangan (fallback) terjadi'),
        ('LAMA', 'terbukti secara signifikan pada 11 kombinasi'),
    ],
    'Bab 1': [('BARU', '[8]'), ('BARU', 'kolisi paket (tabrakan antarpaket)')],
    'Bab 3': [('BARU', '0,8 kbps per sumber'), ('BARU', 'berpasangan (paired)'),
              ('BARU', 'pada kedua mode (normal dan cadangan/fallback)'),
              ('LAMA', 'aplikasi 4 kbps per sumber')],
    'Bab 4': [('BARU', 'Holm-Bonferroni'), ('BARU', 'Kemenangan terbesar adalah C17'),
              ('LAMA', 'Kemenangan terbesar terjadi pada jangkauan'),
              ('LAMA', 'Tidak ada klaim unicast MAC')],
    'Bab 5': [('BARU', '0,8 kbps per sumber'), ('BARU', 'menyisakan 6 kombinasi'),
              ('LAMA', 'Seluruh transmisi protokol menggunakan'),
              ('LAMA', 'Evaluasi terbatas pada muatan data (payload) 4 kbps per sumber dengan beban')],
}

def check_pdf(name, path):
    doc = fitz.open(path)
    raw = ''.join(pg.get_text() for pg in doc)
    import re
    text = re.sub(r'\s+', ' ', raw)  # normalisasi: frasa tidak boleh gagal karena line-wrap
    pages = doc.page_count
    doc.close()
    errs = [e for e in ('Error!', 'Bookmark not defined', '#VALUE!', 'Reference source not found') if e in text]
    bad = []
    for kind, s in CHECKS[name]:
        if s.startswith('re:'):
            found = bool(__import__('re').search(s[3:], text))
        else:
            found = s in text
        if kind == 'BARU' and not found:
            bad.append(f'BARU hilang: {s!r}')
        if kind == 'LAMA' and found:
            bad.append(f'LAMA masih ada: {s!r}')
    status = 'OK  ' if (not bad and not errs) else 'GAGAL'
    print(f'{status} {name}: {pages} hal | galat field: {errs if errs else "0"}')
    for b in bad:
        print('      -', b)
    return not bad and not errs

ok = True
ok &= check_pdf('final', FINAL_PDF)
for n in ('Bab 1', 'Bab 3', 'Bab 4', 'Bab 5'):
    ok &= check_pdf(n, BASE + rf'\per_bab\{n}.pdf')
# Bab 2 punya cek ringan
import re as _re
d = fitz.open(BASE + r'\per_bab\Bab 2.pdf')
t = _re.sub(r'\s+', ' ', ''.join(p.get_text() for p in d))
print(('OK   Bab 2' if ('gate nominal' in t and 'dengan nilai default tetap' in t) else 'GAGAL Bab 2'),
      f'| {d.page_count} hal')
d.close()
print('\nVERDICT PDF:', 'SEMUA LULUS' if ok else 'ADA GAGAL')
