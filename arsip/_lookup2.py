#!/usr/bin/env python3
"""Cari DOI yang benar untuk 6 entri yang belum terverifikasi. Lambat + retry."""
import json, time, urllib.request, urllib.parse

UA = {"User-Agent": "uwsin-refcheck/1.0 (mailto:research@example.org)"}

def _get(url, tries=8):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            last = e
            time.sleep(5 * (i + 1))
    raise RuntimeError("gagal %s: %s" % (url, last))

def search(q, rows=6):
    u = ("https://api.crossref.org/works?rows=%d&select=DOI,title,author,container-title,"
         "volume,issue,page,issued,type,publisher&query.bibliographic=%s"
         % (rows, urllib.parse.quote(q)))
    return _get(u)["message"]["items"]

def fmt(m):
    return {
        "doi": m.get("DOI"),
        "title": (m.get("title") or [""])[0],
        "authors": [("%s, %s" % (a.get("family", ""), a.get("given", ""))) for a in (m.get("author") or [])],
        "venue": (m.get("container-title") or [""])[0],
        "volume": m.get("volume", ""), "issue": m.get("issue", ""),
        "page": m.get("page") or m.get("article-number", ""),
        "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
        "type": m.get("type", ""), "publisher": m.get("publisher", ""),
    }

QUERIES = [
    ("IDBR", "IoT enabled depth base routing method underwater wireless sensor network Farooq"),
    ("DBRSA", "energy balanced efficient reliable routing protocol underwater wireless sensor networks Wadud"),
    ("QDBR-Ye2024", "Ye routing protocol underwater wireless sensor networks 2024 void"),
    ("Mhemed2022", "Void avoiding opportunistic routing protocols underwater wireless sensor networks survey Mhemed Phillips Comeau Aslam"),
    ("Haque2020", "Advancement of routing protocols and applications of underwater wireless sensor networks Haque Kabir Abdelgawad"),
    ("Heidemann2011", "Underwater sensor networks applications advances and challenges Heidemann Stojanovic Zorzi"),
    ("AquaSim", "Aqua-Sim NG next generation network simulator underwater wireless sensor networks"),
]

out = []
for label, q in QUERIES:
    try:
        out.append({"label": label, "query": q, "candidates": [fmt(i) for i in search(q)]})
        print("ok", label)
    except Exception as e:
        out.append({"label": label, "query": q, "error": str(e)})
        print("fail", label)
    time.sleep(3)

path = "/mnt/e/paper-4/research/reference/metadata/_crossref_lookup.json"
open(path, "w", encoding="utf-8").write(json.dumps(out, indent=2, ensure_ascii=False))
print("wrote", path)
