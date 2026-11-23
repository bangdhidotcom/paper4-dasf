#!/usr/bin/env python3
"""Distribusi prog/fwd saat trigger — cari kriteria pemisah void."""
import re, collections, statistics
VOIDS = ["NO_VOID", "SMALL_VOID", "LARGE_VOID"]
pat = re.compile(r"DASF TRIGGER pos=([-\d.]+),([-\d.]+),([-\d.]+) "
                 r"depth=([-\d.]+) sinkDist=([-\d.]+) cands=(\d+) "
                 r"prog=(\d+) fwd=(\d+) neigh=(\d+) class=(\d+)")
for v in VOIDS:
    d = open(f"/tmp/trigpos/{v}.log", "rb").read().decode("utf-8", "replace")
    rows = []
    for m in pat.finditer(d):
        x, y, z, dep, sd, cands, prog, fwd, neigh, cls = m.groups()
        rows.append((float(x), float(y), float(z), float(sd),
                     int(cands), int(prog), int(fwd), int(neigh)))
    if not rows:
        print(v, "NO MATCH"); continue
    prog = [r[5] for r in rows]; fwd = [r[6] for r in rows]
    print(f"\n===== {v}: {len(rows)} =====")
    print("prog :", dict(sorted(collections.Counter(prog).items())))
    print("fwd90:", dict(sorted(collections.Counter(fwd).items())))
    print("prog>0 :", sum(1 for p in prog if p>0), "/", len(prog))
    print("fwd>0  :", sum(1 for f in fwd if f>0), "/", len(fwd))
