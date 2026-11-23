#!/usr/bin/env python3
"""Analisis pasangan lengkap + Wilcoxon signed-rank (tanpa scipy)."""
import json, glob, os, statistics, math

V = ["NO_VOID", "SMALL_VOID", "LARGE_VOID"]


def wilcoxon(d):
    nz = [x for x in d if x != 0]
    n = len(nz)
    if n == 0:
        return 1.0
    order = sorted(range(n), key=lambda i: abs(nz[i]))
    ranks = [0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(nz[order[j + 1]]) == abs(nz[order[i]]):
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    wp = sum(ranks[k] for k in range(n) if nz[k] > 0)
    wm = sum(ranks[k] for k in range(n) if nz[k] < 0)
    w = min(wp, wm)
    mu = n * (n + 1) / 4.0
    ties = {}
    for x in nz:
        ties[abs(x)] = ties.get(abs(x), 0) + 1
    denom = sum(t ** 3 - t for t in ties.values())
    sd = (n * (n + 1) * (2 * n + 1) / 24.0) - (denom / 48.0)
    if sd <= 0:
        return 1.0
    z = (w - mu) / math.sqrt(sd)
    return math.erfc(abs(z) / math.sqrt(2))


print("%-12s %9s %9s %9s %8s %10s" % (
    "VOID", "DBR_MEAN", "DASF_MEAN", "DIFF_PP", "WINS", "WILCOXON_p"))
for v in V:
    dbr, dasf = {}, {}
    for f in glob.glob(f"/tmp/pair/{v}_DBR_*.json"):
        s = int(os.path.basename(f).split('_')[-1].split('.')[0])
        dbr[s] = json.load(open(f))['metrics']['pdr'] * 100
    for f in glob.glob(f"/tmp/pair/{v}_DASF_*.json"):
        s = int(os.path.basename(f).split('_')[-1].split('.')[0])
        dasf[s] = json.load(open(f))['metrics']['pdr'] * 100
    keys = sorted(set(dbr) & set(dasf))
    a = [dbr[k] for k in keys]
    b = [dasf[k] for k in keys]
    diffs = [y - x for x, y in zip(a, b)]
    p = wilcoxon(diffs)
    print("%-12s %9.1f %9.1f %+9.1f %4d/%-3d %10.4f" % (
        v, statistics.mean(a), statistics.mean(b), statistics.mean(diffs),
        sum(1 for d in diffs if d > 0), len(keys), p))
    print("   diff/seed:", " ".join(f"{d:+.1f}" for d in diffs))
