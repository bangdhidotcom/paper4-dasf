#!/usr/bin/env python3
"""Apakah penerima fallback punya jalur greedy?"""
import re, collections
pat = re.compile(r"DASF FALLBACK: Processing at depth=([-\d.]+) senderDepth=([-\d.]+) "
                 r"class=(\d+) cands=(\d+) progress=(\d+)")
for v in ("NO_VOID","SMALL_VOID","LARGE_VOID"):
    d = open(f"/tmp/trigpos/fb_{v}.log","rb").read().decode("utf-8","replace")
    rows = [(int(m.group(4)), int(m.group(5))) for m in pat.finditer(d)]
    if not rows:
        print(v,"NO MATCH"); continue
    c = [r[0] for r in rows]; p = [r[1] for r in rows]
    print("\n====",v,len(rows),"====")
    nz = sum(1 for x in c if x>0)
    print("cands>0: %d/%d (%.1f%%)" % (nz, len(c), 100*nz/len(c)))
    print("cands dist:",dict(sorted(collections.Counter(c).items())))
