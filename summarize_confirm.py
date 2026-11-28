import os, json, statistics, math
R = r'E:\paper-4\research\ws_results\generalization'
CONDS = [('C10','R250_V200_DENSE','R250 m, void 200 m, DENSE'),
         ('C13','R350_V0_SPARSE','R350 m, NO_VOID, SPARSE')]
SEEDS = list(range(1,11))
out=[]
for cid, pat, label in CONDS:
    d=os.path.join(R,f'{cid}_{pat}')
    rows=[]
    for s in SEEDS:
        fp=os.path.join(d,f'DASF_{s}.json')
        if not os.path.exists(fp): continue
        a=json.load(open(fp,encoding='utf-8'))['metrics']
        b=json.load(open(os.path.join(d,f'DBR_{s}.json'),encoding='utf-8'))['metrics']
        rows.append((s,a['pdr'],b['pdr'],a['energyPerDeliveredJ'],b['energyPerDeliveredJ']))
    n=len(rows)
    da=[r[1] for r in rows]; db=[r[2] for r in rows]
    diff=[x-y for x,y in zip(da,db)]
    win=sum(1 for x in diff if x>0)
    # exact two-sided sign test
    p=2*sum(math.comb(n,k) for k in range(0,min(win,n-win)+1))/2**n
    p=min(1.0,p)
    out.append(f'## {cid}: {label} (n={n} seed)')
    out.append('| seed | DASF PDR | DBR PDR | Δ pp | DASF E/del | DBR E/del |')
    out.append('|---|---:|---:|---:|---:|---:|')
    for s,a,b,ea,eb in rows:
        out.append(f'| {s} | {a:.4f} | {b:.4f} | {100*(a-b):+.2f} | {ea:.3f} | {eb:.3f} |')
    out.append(f'\n- Rata-rata: DASF **{statistics.mean(da):.4f}** vs DBR **{statistics.mean(db):.4f}** → Δ **{100*statistics.mean(diff):+.2f} pp**')
    out.append(f'- Median Δ: {100*statistics.median(diff):+.2f} pp; simpang baku Δ: {100*statistics.stdev(diff):.2f} pp')
    out.append(f'- DASF lebih tinggi di {win}/{n} seed; sign-test dua arah eksak p = {p:.4f}')
    out.append(f'- Energi rata-rata: DASF {statistics.mean([r[3] for r in rows]):.3f} J vs DBR {statistics.mean([r[4] for r in rows]):.3f} J\n')
out.append('**Catatan metodologis:** kedua kondisi dipilih *post-hoc* karena tampak terburuk pada screening 3 seed. '
           'Penambahan seed menurunkan noise, tetapi tidak menghilangkan bias seleksi; hasil ini tetap bersifat '
           'deskriptif dan tidak boleh dipakai sebagai uji konfirmatori independen atau klaim populasi.')
open(os.path.join(R,'LAPORAN_KONFIRMASI.md'),'w',encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))
