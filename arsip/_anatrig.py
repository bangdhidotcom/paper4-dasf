#!/usr/bin/env python3
"""Analisis offline posisi trigger fallback.
Tidak ada void info yang masuk ke protokol — ini cuma baca log."""
import re, collections, statistics, math

VOIDS = {"NO_VOID": None, "SMALL_VOID": 80.0, "LARGE_VOID": 150.0}
SINK = (500.0, 40.0)
HOLE = (500.0, 225.0)
RANGE = 250.0

pat = re.compile(
    r"DASF TRIGGER pos=([-\d.]+),([-\d.]+),([-\d.]+) "
    r"depth=([-\d.]+) sinkDist=([-\d.]+) cands=(\d+) neigh=(\d+) class=(\d+)")

for v, radius in VOIDS.items():
    path = f"/tmp/trigpos/{v}.log"
    data = open(path, "rb").read().decode("utf-8", "replace")
    rows = []
    for m in pat.finditer(data):
        x, y, z, depth, sd, cands, neigh, cls = m.groups()
        rows.append((float(x), float(y), float(z), float(sd),
                     int(cands), int(neigh), int(cls)))
    if not rows:
        print(v, "NO TRIGGER"); continue
    print(f"\n===== {v} : {len(rows)} trigger =====")
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    zs = [r[2] for r in rows]; sds = [r[3] for r in rows]
    neighs = [r[5] for r in rows]
    print("x  : min %6.0f med %6.0f max %6.0f" %
          (min(xs), statistics.median(xs), max(xs)))
    print("y  : min %6.0f med %6.0f max %6.0f" %
          (min(ys), statistics.median(ys), max(ys)))
    print("z  : min %6.1f med %6.1f max %6.1f" %
          (min(zs), statistics.median(zs), max(zs)))
    print("sinkDist: min %5.0f med %5.0f max %5.0f" %
          (min(sds), statistics.median(sds), max(sds)))
    print("neigh   : min %d med %.0f max %d, dist" %
          (min(neighs), statistics.median(neighs), max(neighs)),
          dict(sorted(collections.Counter(neighs).items())))
    # jarak ke hole
    if radius is not None:
        dh = [math.hypot(r[0]-HOLE[0], r[1]-HOLE[1]) for r in rows]
        inside = sum(1 for d in dh if d <= radius)
        edge = sum(1 for d in dh if radius < d <= radius + RANGE)
        far = len(dh) - inside - edge
        print("ke hole: inside %d edge(<=+250) %d far %d" % (inside, edge, far))
        print("        med dist hole %.0f" % statistics.median(dh))
    # histogram y (berguna: sink di y=40, hole di y=225)
    bins = collections.Counter(int(r[1] // 100) * 100 for r in rows)
    print("y hist:", dict(sorted(bins.items())))
