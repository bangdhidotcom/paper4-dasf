import json, os
for p in ('DBR','EEDBR','VBF'):
    for v in ('NO_VOID','SMALL_VOID','LARGE_VOID'):
        f=f'/tmp/gate5/{p}_{v}.json'
        if not os.path.exists(f): print(p,v,'MISSING'); continue
        m=json.load(open(f))['metrics']
        print(f"{p:5s} {v:12s} PDR={m['pdr']*100:5.1f}% delay={m['avgDelayMs']:7.0f}ms hop={m['avgHops']:.2f} dtx={m['txPerDelivered']:6.1f} E={m['totalEnergyJ']:7.1f}")
