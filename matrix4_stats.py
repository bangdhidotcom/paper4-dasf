#!/usr/bin/env python3
"""Ringkasan matriks 4-protokol + CI + Wilcoxon pasangan (koreksi sqrt(var))."""
import json, glob, os, math, statistics, sys

PROTOS = ['DBR','EEDBR','VBF','DASF']
DENS   = ['SPARSE','MEDIUM','DENSE']
VOIDS  = ['NO_VOID','SMALL_VOID','LARGE_VOID']

# Autodetect paths
RESEARCH_DIR = os.environ.get('RESEARCH_DIR', os.path.dirname(os.path.abspath(__file__)))
ROOT = os.environ.get('MATRIX_DIR', '/home/xsar/matrix4')
if not os.path.exists(ROOT):
    # Fallback to research mirror if MATRIX_DIR is not found
    ROOT = os.path.join(RESEARCH_DIR, 'ws_results', 'experiment', 'matrix4')

def wilcoxon(d):
    nz = [x for x in d if x != 0]
    n = len(nz)
    if n == 0: return 1.0
    order = sorted(range(n), key=lambda i: abs(nz[i]))
    ranks = [0]*n
    i = 0
    while i < n:
        j = i
        while j+1 < n and abs(nz[order[j+1]]) == abs(nz[order[i]]): j += 1
        avg = (i+j)/2.0 + 1
        for k in range(i,j+1): ranks[order[k]] = avg
        i = j+1
    wp = sum(ranks[k] for k in range(n) if nz[k] > 0)
    wm = sum(ranks[k] for k in range(n) if nz[k] < 0)
    w = min(wp,wm)
    mu = n*(n+1)/4.0
    ties = {}
    for x in nz: ties[abs(x)] = ties.get(abs(x),0)+1
    var = n*(n+1)*(2*n+1)/24.0 - sum(t**3-t for t in ties.values())/48.0
    if var <= 0: return 1.0
    z = (w-mu)/math.sqrt(var)
    return math.erfc(abs(z)/math.sqrt(2))

def tcrit(n):
    if n >= 30: return 2.045
    if n >= 20: return 2.093
    if n >= 10: return 2.262
    return 2.776

def pfmt(p):
    return '<0.0001' if p < 0.0001 else f'{p:.4f}'

def load(d,v,p):
    out = {}
    for f in glob.glob(f'{ROOT}/{d}/{v}/{p}_*.json'):
        s = int(os.path.basename(f).split('_')[-1].split('.')[0])
        try: out[s] = json.load(open(f))['metrics']
        except Exception: pass
    return out

def mean_ci(xs):
    n = len(xs)
    if n == 0: return (0.0,0.0,0.0,0.0)
    m = statistics.mean(xs)
    sd = statistics.stdev(xs) if n > 1 else 0.0
    h = tcrit(n)*sd/math.sqrt(n) if n > 1 else 0.0
    return (m,m-h,m+h,sd)

rows = []
allp = {}
missing = []
for d in DENS:
    for v in VOIDS:
        for p in PROTOS:
            m = load(d,v,p)
            allp[(d,v,p)] = m
            seeds = sorted(m)
            miss = [s for s in range(1,31) if s not in m]
            if miss: missing.append((d,v,p,miss))
            if not seeds: continue
            pdr = [m[s]['pdr']*100 for s in seeds]
            delay = [m[s]['avgDelayMs'] for s in seeds]
            hops = [m[s]['avgHops'] for s in seeds]
            dtx = [m[s]['txPerDelivered'] for s in seeds]
            e = [m[s]['energyPerDeliveredJ'] for s in seeds]
            ctrl = [m[s]['ctrlTx'] for s in seeds]
            deliv = [m[s]['delivered'] for s in seeds]
            pm,plo,phi,psd = mean_ci(pdr)
            dm,dlo,dhi,dsd = mean_ci(delay)
            hm,_,_,_ = mean_ci(hops)
            tm,_,_,_ = mean_ci(dtx)
            em,_,_,_ = mean_ci(e)
            cm,_,_,_ = mean_ci(ctrl)
            lm,_,_,_ = mean_ci(deliv)
            rows.append([d,v,p,len(seeds),f'{pm:.2f}',f'{plo:.2f}',f'{phi:.2f}',f'{psd:.2f}',
                         f'{dm:.0f}',f'{dlo:.0f}',f'{dhi:.0f}',f'{hm:.2f}',f'{tm:.2f}',
                         f'{em:.2f}',f'{cm:.0f}',f'{lm:.0f}'])

outcsv = os.path.join(RESEARCH_DIR, 'matrix4_summary.csv')
with open(outcsv,'w',encoding='utf-8') as f:
    f.write('density,void,protocol,n,pdr_mean,pdr_ci_lo,pdr_ci_hi,pdr_sd,delay_mean,delay_ci_lo,delay_ci_hi,hops_mean,tx_per_delivered,energy_per_delivered_j,ctrl_tx_mean,delivered_mean\n')
    for r in rows: f.write(','.join(map(str,r))+'\n')

lines = []
lines.append('RINGKASAN MATRIKS 4 PROTOKOL (30 seed)')
lines.append('='*78)
lines.append(f'{"DENSITY":8s} {"VOID":12s} {"PROTO":6s} {"PDR%":>8s} {"95% CI":>18s} {"DELAYms":>8s} {"DTX":>6s} {"E/deliv":>7s}')
for r in rows:
    lines.append(f'{r[0]:8s} {r[1]:12s} {r[2]:6s} {float(r[4]):8.1f} {r[5]+".."+r[6]:>18s} {float(r[8]):8.0f} {float(r[12]):6.1f} {float(r[13]):7.2f}')
lines.append('')
lines.append('PASANGAN Wilcoxon signed-rank (DASF minus baseline; p<0.01 = K5 syarat statistik)')
lines.append('-'*78)
lines.append(f'{"DENSITY":8s} {"VOID":12s} {"BASE":6s} {"DIFF_PP":>8s} {"WINS":>8s} {"p":>9s} {"dDELAYms":>9s} {"K5+":>4s}')
lines.append('K5+ = p<0,01 DAN Delta PDR positif.')
for d in DENS:
    for v in VOIDS:
        dasf = allp.get((d,v,'DASF'),{})
        for base in ['DBR','VBF','EEDBR']:
            b = allp.get((d,v,base),{})
            keys = sorted(set(dasf)&set(b))
            if len(keys) < 5: continue
            dp = [dasf[s]['pdr']*100-b[s]['pdr']*100 for s in keys]
            dd = [dasf[s]['avgDelayMs']-b[s]['avgDelayMs'] for s in keys]
            p = wilcoxon(dp)
            wins = sum(1 for x in dp if x>0)
            lines.append(f'{d:8s} {v:12s} {base:6s} {statistics.mean(dp):+8.1f} {wins:4d}/{len(keys):<3d} {pfmt(p):>9s} {statistics.mean(dd):+9.0f} {"YES" if (p<0.01 and statistics.mean(dp)>0) else "no":>4s}')
lines.append('')
if missing:
    lines.append('SEED HILANG / GAGAL:')
    for d,v,p,ms in missing:
        lines.append(f'  {d} {v} {p}: {ms}')
else:
    lines.append('Semua kombinasi memiliki 30 seed lengkap.')
lines.append('')
lines.append('Catatan: VBVA tidak masuk matriks. Gate runtime gagal: 5 s~8.7 s wall, 10 s~83 s, 20 s>300 s, 100 s>900 s.')
open(os.path.join(RESEARCH_DIR, 'matrix4_stats.txt'),'w',encoding='utf-8').write('\n'.join(lines)+'\n')
print('\n'.join(lines))
print('\nCSV:',outcsv)
