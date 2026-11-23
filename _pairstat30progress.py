#!/usr/bin/env python3
"""Paired 30-seed stats for Ide 1 progress, corrected Wilcoxon."""
import json, glob, os, statistics, math
D = "/tmp/pair30p"
V = ["NO_VOID", "SMALL_VOID", "LARGE_VOID"]

def wilcoxon(d):
    nz = [x for x in d if x != 0]; n = len(nz)
    if n == 0: return 1.0
    order = sorted(range(n), key=lambda i: abs(nz[i])); ranks = [0]*n
    i = 0
    while i < n:
        j = i
        while j+1 < n and abs(nz[order[j+1]]) == abs(nz[order[i]]): j += 1
        avg = (i+j)/2.0 + 1
        for k in range(i, j+1): ranks[order[k]] = avg
        i = j+1
    wp = sum(ranks[k] for k in range(n) if nz[k] > 0)
    wm = sum(ranks[k] for k in range(n) if nz[k] < 0)
    w = min(wp, wm); mu = n*(n+1)/4.0
    ties = {}
    for x in nz: ties[abs(x)] = ties.get(abs(x),0)+1
    var = n*(n+1)*(2*n+1)/24.0 - sum(t**3-t for t in ties.values())/48.0
    if var <= 0: return 1.0
    return math.erfc(abs((w-mu)/math.sqrt(var))/math.sqrt(2))

print("%-12s %9s %9s %9s %8s %10s" % ("VOID","DBR_MEAN","DASF_MEAN","DIFF_PP","WINS","WILCOXON_p"))
for v in V:
    dbr, dasf = {}, {}
    for f in glob.glob(f"{D}/{v}_DBR_*.json"):
        dbr[int(os.path.basename(f).split('_')[-1].split('.')[0])] = json.load(open(f))['metrics']['pdr']*100
    for f in glob.glob(f"{D}/{v}_DASF_*.json"):
        dasf[int(os.path.basename(f).split('_')[-1].split('.')[0])] = json.load(open(f))['metrics']['pdr']*100
    keys = sorted(set(dbr)&set(dasf)); a=[dbr[k] for k in keys]; b=[dasf[k] for k in keys]
    diffs=[y-x for x,y in zip(a,b)]
    print("%-12s %9.1f %9.1f %+9.1f %4d/%-3d %10.4f" % (
        v, statistics.mean(a), statistics.mean(b), statistics.mean(diffs),
        sum(1 for d in diffs if d>0), len(keys), wilcoxon(diffs)))
