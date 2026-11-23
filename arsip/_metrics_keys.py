import json
for v in ("NO_VOID","SMALL_VOID","LARGE_VOID"):
    f=f"/tmp/pair30/{v}_DASF_1.json"
    d=json.load(open(f))
    print(v, "topology", d["topology"])
    m=d["metrics"]
    print("  vals", {k:m.get(k) for k in ("generated","delivered","pdr","dataTx","ctrlTx","txPerGenerated","fallbackSharePct")})
