import json
for v in ("NO_VOID","SMALL_VOID","LARGE_VOID"):
    d=json.load(open(f"/tmp/trigpos/{v}.json"))
    print(v, list(d.keys()))
    print(str(d)[:500])
