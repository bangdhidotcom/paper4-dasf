#!/usr/bin/env python3
"""Recheck statistik P0 (2026-12-17): Holm-Bonferroni 27 uji, sensitivitas tanpa
seed 1 (n=29), rank-biserial effect size, dan MDES per kombinasi.

Hanya MEMBACA 1080 JSON; output ke _audit_reports/20_p0_stats_recheck.txt.
Implementasi Wilcoxon identik dengan matrix4_stats.py (tie-corrected, normal
approx, two-tailed, no continuity correction).
"""
import json, glob, os, math, statistics

RESEARCH_DIR = os.environ.get('RESEARCH_DIR', os.path.dirname(os.path.abspath(__file__)))
ROOT = os.environ.get('MATRIX_DIR', '/home/xsar/matrix4')
if not os.path.exists(ROOT):
    ROOT = os.path.join(RESEARCH_DIR, 'ws_results', 'experiment', 'matrix4')

PROTOS = ['DBR', 'EEDBR', 'VBF', 'DASF']
DENS = ['SPARSE', 'MEDIUM', 'DENSE']
VOIDS = ['NO_VOID', 'SMALL_VOID', 'LARGE_VOID']
BASES = ['DBR', 'VBF', 'EEDBR']


def wilcoxon(d):
    nz = [x for x in d if x != 0]
    n = len(nz)
    if n == 0:
        return 1.0
    order = sorted(range(n), key=lambda i: abs(nz[i]))
    ranks = [0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(nz[order[j + 1]]) == abs(nz[order[i]]):
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    wp = sum(ranks[k] for k in range(n) if nz[k] > 0)
    wm = sum(ranks[k] for k in range(n) if nz[k] < 0)
    w = min(wp, wm)
    mu = n * (n + 1) / 4.0
    ties = {}
    for x in nz:
        ties[abs(x)] = ties.get(abs(x), 0) + 1
    var = n * (n + 1) * (2 * n + 1) / 24.0 - sum(t ** 3 - t for t in ties.values()) / 48.0
    if var <= 0:
        return 1.0
    z = (w - mu) / math.sqrt(var)
    return math.erfc(abs(z) / math.sqrt(2))


def tcrit(n):
    if n >= 30:
        return 2.045
    if n >= 20:
        return 2.093
    if n >= 10:
        return 2.262
    return 2.776


def load(d, v, p):
    out = {}
    for f in glob.glob(f'{ROOT}/{d}/{v}/{p}_*.json'):
        s = int(os.path.basename(f).split('_')[-1].split('.')[0])
        try:
            out[s] = json.load(open(f, encoding='utf-8'))['metrics']
        except Exception:
            pass
    return out


# ---- muat semua data ----
allp = {}
for d in DENS:
    for v in VOIDS:
        for p in PROTOS:
            allp[(d, v, p)] = load(d, v, p)

# ---- 27 uji pasangan ----
tests = []  # (d, v, base, dp30, p30, dp29, p29)
for d in DENS:
    for v in VOIDS:
        dasf = allp[(d, v, 'DASF')]
        for base in BASES:
            b = allp[(d, v, base)]
            keys = sorted(set(dasf) & set(b))
            dp30 = [dasf[s]['pdr'] * 100 - b[s]['pdr'] * 100 for s in keys]
            p30 = wilcoxon(dp30)
            keys29 = [s for s in keys if s != 1]
            dp29 = [dasf[s]['pdr'] * 100 - b[s]['pdr'] * 100 for s in keys29]
            p29 = wilcoxon(dp29)
            tests.append(dict(d=d, v=v, base=base, dp30=dp30, p30=p30,
                              dp29=dp29, p29=p29))

# ---- Holm-Bonferroni atas27 p (family) ----
m = len(tests)
order = sorted(range(m), key=lambda i: tests[i]['p30'])
prev = 0.0
for rank, idx in enumerate(order):
    adj = min(1.0, max(prev, (m - rank) * tests[idx]['p30']))
    tests[idx]['holm'] = adj
    tests[idx]['holm_rank'] = rank
    prev = adj
holm05 = [t for t in tests if t['holm'] <= 0.05 and statistics.mean(t['dp30']) > 0]
holm01 = [t for t in tests if t['holm'] <= 0.01 and statistics.mean(t['dp30']) > 0]

k5 = [t for t in tests if t['p30'] < 0.01 and statistics.mean(t['dp30']) > 0]
k5_29 = [t for t in tests if t['p29'] < 0.01 and statistics.mean(t['dp29']) > 0]
k5_drop = [t for t in k5 if not (t['p29'] < 0.01 and statistics.mean(t['dp29']) > 0)]

# ---- rank-biserial untuk K5+ ----
def rank_biserial(dp):
    nz = [x for x in dp if x != 0]
    n = len(nz)
    if n == 0:
        return 0.0
    order_ = sorted(range(n), key=lambda i: abs(nz[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(nz[order_[j + 1]]) == abs(nz[order_[i]]):
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            ranks[order_[k]] = avg
        i = j + 1
    wp = sum(ranks[k] for k in range(n) if nz[k] > 0)
    total = n * (n + 1) / 2.0
    return (2.0 * wp / total) - 1.0


# ---- MDES (paired t-approx, 95%) per kombinasi ----
def mdes(dp):
    n = len(dp)
    sd = statistics.stdev(dp)
    return tcrit(n) * sd / math.sqrt(n)


# ---- laporan ----
L = []
L.append('RECHECK STATISTIK P0 (2026-12-17) — Holm, sensitivitas seed 1, effect size, MDES')
L.append('Sumber data: ws_results/experiment/matrix4 (1080 JSON, read-only).')
L.append('Implementasi Wilcoxon identik matrix4_stats.py (tie-corrected, normal approx, 2-tailed).')
L.append('=' * 100)
L.append('')
L.append('A. RINGKASAN 27 UJI (p30 = 30 seed; p29 = tanpa seed 1)')
L.append(f'{"DENSITY":8s} {"VOID":11s} {"BASE":6s} {"diff30":>7s} {"p30":>9s} {"K5+":>4s} {"holm":>9s} {"H.05":>5s} {"H.01":>5s} {"diff29":>7s} {"p29":>9s} {"K5+29":>5s}')
for t in tests:
    m30 = statistics.mean(t['dp30'])
    k5s = 'YES' if (t['p30'] < 0.01 and m30 > 0) else 'no'
    h05 = 'R' if (t['holm'] <= 0.05 and m30 > 0) else '.'
    h01 = 'R' if (t['holm'] <= 0.01 and m30 > 0) else '.'
    m29 = statistics.mean(t['dp29'])
    k529 = 'YES' if (t['p29'] < 0.01 and m29 > 0) else 'no'
    L.append(f'{t["d"]:8s} {t["v"]:11s} {t["base"]:6s} {m30:+7.1f} {t["p30"]:9.4f} {k5s:>4s} '
             f'{t["holm"]:9.4f} {h05:>5s} {h01:>5s} {m29:+7.1f} {t["p29"]:9.4f} {k529:>5s}')
L.append('')
L.append(f'K5+ (gate nominal p<0.01, delta>0): {len(k5)} kombinasi')
L.append(f'Holm-Bonferroni family alpha=0.05 (ditolak, delta>0): {len(holm05)} kombinasi')
for t in sorted(holm05, key=lambda x: x['holm']):
    L.append(f'   - {t["d"]}/{t["v"]} vs {t["base"]}: p={t["p30"]:.4f} holm={t["holm"]:.4f} diff={statistics.mean(t["dp30"]):+.1f} pp')
L.append(f'Holm-Bonferroni family alpha=0.01 (ditolak, delta>0): {len(holm01)} kombinasi')
for t in sorted(holm01, key=lambda x: x['holm']):
    L.append(f'   - {t["d"]}/{t["v"]} vs {t["base"]}: p={t["p30"]:.4f} holm={t["holm"]:.4f} diff={statistics.mean(t["dp30"]):+.1f} pp')
L.append('')
L.append(f'SENSITIVITAS tanpa seed 1 (n=29): K5+ = {len(k5_29)} kombinasi')
L.append(f'Kombinasi K5+ 30-seed yang TIDAK bertahan di n=29: {len(k5_drop)}')
for t in k5_drop:
    L.append(f'   - {t["d"]}/{t["v"]} vs {t["base"]}: p30={t["p30"]:.4f} -> p29={t["p29"]:.4f}, '
             f'diff {statistics.mean(t["dp30"]):+.1f} -> {statistics.mean(t["dp29"]):+.1f} pp')
new_in_29 = [t for t in k5_29 if t not in k5]
for t in new_in_29:
    L.append(f'   - BARU masuk di n=29: {t["d"]}/{t["v"]} vs {t["base"]}: p29={t["p29"]:.4f}, diff={statistics.mean(t["dp29"]):+.1f} pp')
L.append('')
L.append('B. RANK-BISERIAL (effect size) untuk kombinasi K5+ 30-seed')
L.append(f'{"DENSITY":8s} {"VOID":11s} {"BASE":6s} {"r":>7s}  interpretasi')
rs = []
for t in sorted(k5, key=lambda x: (x['d'], x['v'], x['base'])):
    r = rank_biserial(t['dp30'])
    rs.append(r)
    label = 'besar' if abs(r) >= 0.5 else ('sedang' if abs(r) >= 0.3 else 'kecil')
    L.append(f'{t["d"]:8s} {t["v"]:11s} {t["base"]:6s} {r:+7.3f}  {label}')
if rs:
    L.append(f'Rentang |r|: {min(abs(x) for x in rs):.3f} - {max(abs(x) for x in rs):.3f}; median {statistics.median([abs(x) for x in rs]):.3f}')
L.append('')
L.append('C. MDES (minimum detectable effect, paired t-approx 95%, per kombinasi, pp)')
md = []
for t in tests:
    md.append(mdes(t['dp30']))
L.append(f'Rentang MDES 27 kombinasi: {min(md):.1f} - {max(md):.1f} pp; median {statistics.median(md):.1f} pp')
L.append('Interpretasi: selisih rata-rata di bawah MDES kombinasi terkait tidak dapat dibedakan dari nol pada n=30.')
L.append('')
L.append('D. KESIMPULAN UNTUK NASKAH')
L.append(f'1. Gate nominal menghasilkan {len(k5)} K5+; setelah Holm family-wise: {len(holm05)} (alpha 0,05) / {len(holm01)} (alpha 0,01).')
L.append(f'2. Sensitivitas tanpa seed 1: {len(k5_29)} tetap K5+; {len(k5_drop)} gugur, {len(new_in_29)} masuk.')
L.append('3. Rekomendasi frasa naskah: "gate nominal p<0,01 belum dikoreksi untuk27 perbandingan (Holm-Bonferroni menyisakan N pada family-wise0,05)".')
L.append('4. Rekomendasi frasa seed: "sensitivity analysis tanpa seed 1 mempertahankan M dari 11 kombinasi K5+".')

out = os.path.join(RESEARCH_DIR, '_audit_reports', '20_p0_stats_recheck.txt')
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('\n'.join(L))
print('\n->', out)
