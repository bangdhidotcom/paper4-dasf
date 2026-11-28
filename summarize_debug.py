#!/usr/bin/env python3
"""Ringkasan hasil uji debug + perbandingan terhadap subset baseline matrix4."""
import csv, json, os, sys
from collections import defaultdict

MATRIX_DIR = os.environ.get('MATRIX_DIR', os.path.expanduser('~/matrix4'))
BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'ws_results', 'experiment', 'matrix4')
SEEDS = int(os.environ.get('SEEDS', '3'))
COLS = ['density','void','protocol','seed','generated','delivered','pdr',
        'avgDelayMs','avgHops','txPerDelivered','energyPerDeliveredJ',
        'ctrlTx','totalEnergyJ','fallbackSharePct']

def load(d, p, v, s, root):
    fp = os.path.join(root, d, v, f'{p}_{s}.json')
    if not os.path.exists(fp):
        return None
    try:
        return json.load(open(fp, encoding='utf-8'))
    except Exception:
        return None

rows = []
for d in ['SPARSE','MEDIUM','DENSE']:
    for v in ['NO_VOID','SMALL_VOID','LARGE_VOID']:
        for p in ['DBR','EEDBR','VBF','DASF']:
            for s in range(1, SEEDS + 1):
                j = load(d, p, v, s, MATRIX_DIR)
                if not j:
                    continue
                m = j['metrics']
                rows.append([d, v, p, s] + [m.get(c, '') for c in COLS[4:]])

out_csv = os.path.join(MATRIX_DIR, f'summary_seed{SEEDS}.csv')
with open(out_csv, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(COLS)
    w.writerows(rows)

def avg(root, key):
    vals = defaultdict(list)
    for d in ['SPARSE','MEDIUM','DENSE']:
        for v in ['NO_VOID','SMALL_VOID','LARGE_VOID']:
            for p in ['DBR','EEDBR','VBF','DASF']:
                for s in range(1, SEEDS + 1):
                    j = load(d, p, v, s, root)
                    if j:
                        vals[p].append(j['metrics'][key])
    return {p: sum(vs)/len(vs) for p, vs in vals.items() if vs}

new = avg(MATRIX_DIR, 'pdr')
old = avg(BASE_DIR, 'pdr')
newd = avg(MATRIX_DIR, 'avgDelayMs')
oldd = avg(BASE_DIR, 'avgDelayMs')
newe = avg(MATRIX_DIR, 'energyPerDeliveredJ')
olde = avg(BASE_DIR, 'energyPerDeliveredJ')
newc = avg(MATRIX_DIR, 'ctrlTx')
oldc = avg(BASE_DIR, 'ctrlTx')
out_txt = os.path.join(MATRIX_DIR, f'bandingkan_seed{SEEDS}.txt')
with open(out_txt, 'w', encoding='utf-8') as f:
    f.write(f'Perbandingan rata-rata {SEEDS} seed (debug vs baseline matrix4 subset)\n')
    f.write(f'Jumlah baris ringkasan: {len(rows)}\n\n')
    f.write(f'{"PROTO":8} {"PDR_new":>9} {"PDR_old":>9} {"dPDR_pp":>9} '
            f'{"Delay_new":>10} {"Delay_old":>10} {"E_new":>8} {"E_old":>8} {"Ctrl_new":>9} {"Ctrl_old":>9}\n')
    for p in ['DBR','EEDBR','VBF','DASF']:
        dp = (new.get(p, 0) - old.get(p, 0)) * 100
        f.write(f'{p:8} {new.get(p,0):9.4f} {old.get(p,0):9.4f} {dp:9.2f} '
                f'{newd.get(p,0):10.1f} {oldd.get(p,0):10.1f} '
                f'{newe.get(p,0):8.3f} {olde.get(p,0):8.3f} '
                f'{newc.get(p,0):9.0f} {oldc.get(p,0):9.0f}\n')
print('Tulis', out_csv)
print('Tulis', out_txt)
