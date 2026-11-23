#!/usr/bin/env python3
import csv, re, os
base='/mnt/e/paper-4/research'
rows=list(csv.DictReader(open(base+'/matrix4_summary.csv',encoding='utf-8')))
by={(r['density'],r['void'],r['protocol']):r for r in rows}
text=open(base+'/draft/bab4_results.md',encoding='utf-8').read()
parts=re.split(r'### (SPARSE|MEDIUM|DENSE) - (NO_VOID|SMALL_VOID|LARGE_VOID)',text)
bad=[]
for i in range(1,len(parts),3):
    d,v=parts[i],parts[i+1]
    for line in parts[i+2].splitlines():
        if not line.startswith('| '): continue
        c=[x.strip() for x in line.strip().strip('|').split('|')]
        if len(c)<7 or c[0]=='Protokol' or c[0].startswith('---'): continue
        p=c[0]
        r=by.get((d,v,p))
        if not r: bad.append(('NO_CSV',d,v,p)); continue
        exp=[f"{float(r['pdr_mean']):.1f}",r['pdr_ci_lo']+' - '+r['pdr_ci_hi'],f"{float(r['delay_mean']):.0f}",f"{float(r['hops_mean']):.2f}",f"{float(r['tx_per_delivered']):.1f}",f"{float(r['energy_per_delivered_j']):.2f}"]
        if c[1:7]!=exp: bad.append(('TABLE2',d,v,p,c[1:7],exp))
stats=open(base+'/matrix4_stats.txt',encoding='utf-8').read().split('PASANGAN Wilcoxon',1)[1]
ref={}
for line in stats.splitlines():
    m=re.match(r'^(SPARSE|MEDIUM|DENSE)\s+(NO_VOID|SMALL_VOID|LARGE_VOID)\s+(DBR|EEDBR|VBF)\s+([+-][\d.]+)\s+(\d+)/(\d+)\s+(<0\.0001|[\d.]+)\s+([+-]\d+)',line)
    if m:
        d,v,b,diff,w,wn,p,dd=m.groups()
        ref[(d,v,b)]=(f'{float(diff):+.1f}',f'{w}/{wn}',p,f'{int(dd):+d}')
for line in text.splitlines():
    if not line.startswith('| '): continue
    c=[x.strip() for x in line.strip().strip('|').split('|')]
    if len(c)<8 or c[0] not in ('SPARSE','MEDIUM','DENSE'): continue
    d,v,b,diff,w,p,dd,k5=c[:8]
    r=ref.get((d,v,b))
    if not r: bad.append(('NO_STAT',d,v,b)); continue
    if (diff,w,p,dd)!=r: bad.append(('TABLE3',d,v,b,(diff,w,p,dd),r))
    want='YA' if (p in ('<0.0001',) or float(p)<0.01) and float(diff)>0 else 'tidak'
    if k5!=want: bad.append(('K5',d,v,b,k5,want))
print('SUMMARY_ROWS',len(rows))
print('MISMATCHES',len(bad))
for x in bad[:30]: print(x)
print('BLANK_BEFORE_44', '\n\n## 4.4' in text)
print('HAS_DELTA20', '?=20 m' in text)
print('HAS_GATE_TRIGGER', 'gate dan trigger' in text)
print('HAS_30SEED', '30 seed' in text)
print('HAS_BROADCAST', 'AquaSimBroadcastMac' in text)
print('HAS_VBVA', 'VBVA' in text)
print('P_ZERO_LITERAL', bool(re.search(r'\|\s*0\.0000\s*\|',text)))
