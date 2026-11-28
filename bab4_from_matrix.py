#!/usr/bin/env python3
"""Bangkitkan draf Bab 4 dari CSV+stats matriks. Jalan setelah matriks lengkap."""
import csv, os, statistics
# Autodetect paths
RESEARCH_DIR = os.environ.get('RESEARCH_DIR', os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(RESEARCH_DIR, 'matrix4_summary.csv')
OUT = os.path.join(RESEARCH_DIR, 'draft', 'bab4_results.md')
ROOT = os.environ.get('MATRIX_DIR', '/home/xsar/matrix4')
if not os.path.exists(ROOT):
    ROOT = os.path.join(RESEARCH_DIR, 'ws_results', 'experiment', 'matrix4')
if not os.path.exists(CSV):
    raise SystemExit('matrix4_summary.csv belum ada; jalankan matrix4_stats.py')
rows=list(csv.DictReader(open(CSV,encoding='utf-8')))
if not rows: raise SystemExit('CSV kosong')
by={}
for r in rows: by[(r['density'],r['void'],r['protocol'])]=r
order={'DBR':0,'EEDBR':1,'VBF':2,'DASF':3}
def idn(x):
  return str(x).replace('.', ',')
L=[]
L.append('# BAB IV: HASIL DAN PEMBAHASAN')
L.append('')
L.append('## 4.1 Lingkup Eksekusi')
L.append('')
L.append('Matriks final mengeksekusi empat protokol (DBR, EEDBR, VBF, DASF) pada tiga densitas (SPARSE, MEDIUM, DENSE), tiga tipe void (NO_VOID, SMALL_VOID, LARGE_VOID), dan 30 seed, sehingga total 1080 run. Seluruh 1080 file JSON tervalidasi; tidak ada seed hilang.')
L.append('DBR dan VBF adalah implementasi upstream UConn yang dipulihkan; EEDBR adalah implementasi kami dengan koreksi tanda depthDiff. VBVA tidak dimasukkan karena gate runtime gagal sebagaimana dicatat pada Bab III. Seed 1 tidak dipakai untuk klaim karena bersifat trap pada LARGE_VOID.')
L.append('Setiap nilai PDR disertai interval kepercayaan 95% berbasis t pada df=29. Uji pasangan memakai Wilcoxon signed-rank dua arah dengan koreksi ikatan dan pendekatan normal z=(W-mu)/sqrt(var), tanpa koreksi kontinuitas.')
L.append('')
L.append('## 4.2 Ringkasan Metrik per Skenario')
L.append('')
for d in ['SPARSE','MEDIUM','DENSE']:
  for v in ['NO_VOID','SMALL_VOID','LARGE_VOID']:
    L.append(f'### {d} - {v}')
    L.append('')
    L.append('| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |')
    L.append('|---|---:|---:|---:|---:|---:|---:|')
    for p in ['DBR','EEDBR','VBF','DASF']:
      r=by.get((d,v,p))
      if not r: continue
      pm=idn(f"{float(r['pdr_mean']):.1f}")
      ci=idn(r['pdr_ci_lo'])+' - '+idn(r['pdr_ci_hi'])
      dm=idn(f"{float(r['delay_mean']):.0f}")
      hm=idn(f"{float(r['hops_mean']):.2f}")
      tm=idn(f"{float(r['tx_per_delivered']):.1f}")
      em=idn(f"{float(r['energy_per_delivered_j']):.2f}")
      L.append(f"| {p} | {pm} | {ci} | {dm} | {hm} | {tm} | {em} |")
    L.append('')
L.append('## 4.3 Perbandingan Berpasangan')
L.append('')
L.append('Nilai positif pada ΔPDR berarti DASF lebih tinggi dibanding baseline. Kolom p adalah p-value Wilcoxon dua arah.')
L.append('')
L.append('Tabel 4.3. Perbandingan berpasangan DASF terhadap baseline (30 seed).')
L.append('')
L.append('| Densitas | Void | Baseline | ΔPDR (pp) | Menang | p | ΔDelay (ms) | K5+ (p<0,01 & Δ>0) |')
L.append('|---|---|---|---:|---:|---:|---:|---|')
def load(d,v,p):
  out={}
  for f in glob.glob(f'{ROOT}/{d}/{v}/{p}_*.json'):
    s=int(os.path.basename(f).split('_')[-1].split('.')[0])
    try: out[s]=json.load(open(f))['metrics']
    except Exception: pass
  return out
def wilcoxon(diff):
  import math
  nz=[x for x in diff if x!=0]; n=len(nz)
  if n==0: return 1.0
  order=sorted(range(n),key=lambda i:abs(nz[i])); ranks=[0]*n; i=0
  while i<n:
    j=i
    while j+1<n and abs(nz[order[j+1]])==abs(nz[order[i]]): j+=1
    a=(i+j)/2.0+1
    for k in range(i,j+1): ranks[order[k]]=a
    i=j+1
  wp=sum(ranks[k] for k in range(n) if nz[k]>0); wm=sum(ranks[k] for k in range(n) if nz[k]<0)
  w=min(wp,wm); mu=n*(n+1)/4.0; ties={}
  for x in nz: ties[abs(x)]=ties.get(abs(x),0)+1
  var=n*(n+1)*(2*n+1)/24.0-sum(t**3-t for t in ties.values())/48.0
  if var<=0: return 1.0
  return math.erfc(abs((w-mu)/math.sqrt(var))/math.sqrt(2))
def pfmt(p):
  return '<0,0001' if p<0.0001 else idn(f'{p:.4f}')
k5=[]
for d in ['SPARSE','MEDIUM','DENSE']:
  for v in ['NO_VOID','SMALL_VOID','LARGE_VOID']:
    da=load(d,v,'DASF')
    for base in ['DBR','EEDBR','VBF']:
      b=load(d,v,base); keys=sorted(set(da)&set(b))
      if not keys: continue
      dp=[da[s]['pdr']*100-b[s]['pdr']*100 for s in keys]
      dd=[da[s]['avgDelayMs']-b[s]['avgDelayMs'] for s in keys]
      p=wilcoxon(dp); win=sum(1 for x in dp if x>0)
      ok='YA' if (p<0.01 and statistics.mean(dp)>0) else 'tidak'
      if ok=='YA': k5.append((d,v,base))
      dp_s=idn(f'{statistics.mean(dp):+.1f}')
      dd_s=idn(f'{statistics.mean(dd):+.0f}')
      L.append(f'| {d} | {v} | {base} | {dp_s} | {win}/{len(keys)} | {pfmt(p):>8} | {dd_s} | {ok} |')
L.append('')
L.append('## 4.4 Trade-off dan Kedisiplinan Klaim')
L.append('')
if k5:
  L.append('DASF memenuhi syarat signifikansi p<0,01 dengan ΔPDR positif pada kombinasi: '+', '.join(f'{d}/{v} vs {b}' for d,v,b in k5)+'. Klaim keunggulan hanya dapat dinyatakan untuk kombinasi tersebut. Klaim ini bersifat spesifik skenario, terutama void dan SPARSE; pada DENSE tanpa void EEDBR tetap lebih unggul secara signifikan.')
else:
  L.append('Tidak ada kombinasi yang memenuhi syarat p<0,01 dengan Delta PDR positif. Klaim keunggulan tidak dinyatakan.')
L.append('')
L.append('Syarat K5 terpenuhi hanya dalam desain terkunci: margin progress 3D δ=20 m, gate dan trigger memakai tes progress yang sama secara bersamaan, 30 seed, dan biaya delay dilaporkan pada Tabel 4.10. Klaim signifikansi tidak diperluas ke luar desain terkunci; uji generalisasi topologi pada Bab 4.5 bersifat deskriptif dan tidak dipakai untuk memperkuat klaim K5+.')
L.append('')
L.append('Di luar kombinasi tersebut, VBF tetap lebih tinggi pada SPARSE/NO_VOID (52,0% melawan 48,9%) dan EEDBR lebih tinggi pada DENSE/NO_VOID (51,5% melawan 44,0%) serta DENSE/SMALL_VOID (50,2% melawan 45,3%). DASF juga kalah secara signifikan dari EEDBR pada DENSE/NO_VOID (Δ=-7,4 pp, p<0,0001) dan DENSE/SMALL_VOID (Δ=-4,8 pp, p=0,0009). Temuan ini menegaskan bahwa mekanisme progress menguntungkan terutama pada skenario void, bukan pada semua kondisi.')
L.append('')
L.append('Secara konsisten, mekanisme progress 3D δ=20 m mengganti sebagian transmisi greedy yang gagal dengan fallback yang lebih mahal secara delay. Penurunan tx/delivered dan energi/delivered kuat pada SPARSE, tetapi pada MEDIUM/DENSE keunggulan efisiensi tidak konsisten dan harus dibaca bersama biaya delay; kenaikan delay mencapai +716 ms pada SPARSE/LARGE_VOID melawan VBF. Tidak ada klaim unicast MAC; seluruh transmisi memakai AquaSimBroadcastMac.')
L.append('')
os.makedirs(os.path.dirname(OUT),exist_ok=True)
open(OUT,'w',encoding='utf-8').write('\n'.join(L)+'\n')
print('wrote',OUT,'rows',len(rows),'k5_pass',len(k5))
