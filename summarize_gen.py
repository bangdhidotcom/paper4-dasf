import os, json, csv, statistics
ROOT = r'E:\paper-4\research\ws_results\generalization'
conds = {}
for line in open(r'E:\paper-4\research\gen_conditions.txt', encoding='utf-8'):
    p = line.split()
    if len(p) == 4:
        conds[p[0]] = dict(r=int(p[1]), v=int(p[2]), d=p[3])

rows = []
for cid, meta in conds.items():
    folder = f"{cid}_R{meta['r']}_V{meta['v']}_{meta['d']}"
    per = {}
    for proto in ('DASF', 'DBR'):
        vals = []
        for s in (1, 2, 3):
            fp = os.path.join(ROOT, folder, f'{proto}_{s}.json')
            if not os.path.exists(fp):
                vals = None
                break
            try:
                d = json.load(open(fp, encoding='utf-8'))
                m = d['metrics']
                vals.append(dict(pdr=m['pdr'], gen=m['generated'], deliv=m['delivered'],
                                 e=m['energyPerDeliveredJ'], delay=m['avgDelayMs'],
                                 ctrl=m['ctrlTx'], hops=m['avgHops'],
                                 dropNotShallower=m.get('dropNotShallower', 0)))
            except Exception:
                vals = None
                break
        per[proto] = vals
    if any(per[p] is None for p in per):
        continue
    def avg(proto, key):
        return statistics.mean(x[key] for x in per[proto])
    dasf, dbr = avg('DASF', 'pdr'), avg('DBR', 'pdr')
    rows.append(dict(cond=cid, R=meta['r'], V=meta['v'], D=meta['d'],
                     dasf=dasf, dbr=dbr, delta_pp=100*(dasf-dbr),
                     dasf_e=avg('DASF', 'e'), dbr_e=avg('DBR', 'e'),
                     dasf_delay=avg('DASF', 'delay'), dbr_delay=avg('DBR', 'delay'),
                     dasf_ctrl=avg('DASF', 'ctrl'), dasf_hops=avg('DASF', 'hops'),
                     dasf_gen=avg('DASF', 'gen'), dasf_deliv=avg('DASF', 'deliv')))

with open(os.path.join(ROOT, 'summary_gen.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    for r in rows:
        w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})

L = []
L.append('# Generalisasi Topologi — Baseline DASF vs DBR\n')
L.append('Kode = baseline 30 seed (rollback terverifikasi bit-exact). 18 kondisi × 2 protokol × 3 seed = 108 run.\n')
L.append(f'Kondisi lengkap: {len(rows)}/18\n')
L.append('| Kondisi | R (m) | Void (m) | Density | DASF PDR | DBR PDR | Δ pp | DASF E/del (J) | DBR E/del (J) | Δ delay (ms) |')
L.append('|---|---|---|---|---|---|---|---|---|---|')
for r in sorted(rows, key=lambda x: (x['R'], x['V'], x['D'])):
    L.append(f"| {r['cond']} | {r['R']} | {r['V']} | {r['D']} | {r['dasf']:.4f} | {r['dbr']:.4f} | {r['delta_pp']:+.2f} | "
             f"{r['dasf_e']:.3f} | {r['dbr_e']:.3f} | {r['dasf_delay']-r['dbr_delay']:+.0f} |")
wins = sum(1 for r in rows if r['delta_pp'] > 0)
if rows:
    L.append(f"\n**Ringkasan:** DASF menang {wins}/{len(rows)} kondisi; Δ pp rata-rata "
             f"{statistics.mean(r['delta_pp'] for r in rows):+.2f}; kalah terbesar "
             f"{min(r['delta_pp'] for r in rows):+.2f} pp.\n")
L.append('\nCatatan: R=250, V=0/80/150, density SPARSE/MEDIUM/DENSE adalah titik baseline; selain itu adalah ekstrapolasi.\n')
open(os.path.join(ROOT, 'LAPORAN_GENERALIZATION.md'), 'w', encoding='utf-8').write('\n'.join(L))
print(f'summarized {len(rows)}/18 conditions')
