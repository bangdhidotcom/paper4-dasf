import json, glob, statistics, os
D="/tmp/pair30p"
keys=("pdr","avgDelayMs","avgHops","txPerDelivered","energyPerDeliveredJ","fallbackSharePct")
for v in ("NO_VOID","SMALL_VOID","LARGE_VOID"):
    print("==",v)
    for p in ("DBR","DASF"):
        rows=[json.load(open(f))["metrics"] for f in glob.glob(f"{D}/{v}_{p}_*.json")]
        out=[]
        for k in keys:
            vals=[r[k] for r in rows]
            out.append(f"{k}={statistics.mean(vals):.1f}")
        print(f"  {p:5s}", " ".join(out))
