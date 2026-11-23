#!/usr/bin/env python3
"""Verifikasi DOI + pencarian DOI yang benar via Crossref, dengan retry lambat."""
import json, time, urllib.request, urllib.parse

UA = {"User-Agent": "refcheck/1.0 (mailto:research@example.org)"}

def _get(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(4 * (i + 1))
                continue
            raise
        except Exception:
            time.sleep(3 * (i + 1))
    raise RuntimeError("gagal: " + url)

def by_doi(doi):
    return _get("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]

def search(q, rows=5):
    u = "https://api.crossref.org/works?rows=%d&query.bibliographic=%s" % (rows, urllib.parse.quote(q))
    return _get(u)["message"]["items"]

def fmt(m, doi=None):
    return {
        "doi": doi or m.get("DOI"),
        "title": (m.get("title") or [""])[0],
        "authors": [f"{a.get('family','')}, {a.get('given','')}" for a in (m.get("author") or [])],
        "venue": (m.get("container-title") or [""])[0],
        "volume": m.get("volume", ""),
        "issue": m.get("issue", ""),
        "page": m.get("page") or m.get("article-number", ""),
        "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
        "type": m.get("type", ""),
        "publisher": m.get("publisher", ""),
    }

out = []
def rec(label, data):
    out.append({"label": label, **data})

# --- 1. yang perlu dicari ulang (DOI di bib lama salah / 404) ---
QUERIES = [
    ("Heidemann2011", "Underwater sensor networks: applications, advances and challenges Heidemann Stojanovic Zorzi"),
    ("Haque2020", "Advancement of Routing Protocols and Applications of Underwater Wireless Sensor Networks Haque"),
    ("Mhemed2022", "Void Avoiding Opportunistic Routing Protocols for Underwater Wireless Sensor Networks A Survey Mhemed"),
    ("IDBR-Farooq2021", "IoT Enabled Depth Base Routing Method for Underwater Wireless Sensor Network Farooq"),
    ("DBR-SA-Wadud", "energy balanced efficient reliable routing protocol underwater Wadud EBER2"),
    ("Ye2024", "routing protocol underwater wireless sensor networks void Ye 2024"),
]

for label, q in QUERIES:
    try:
        items = search(q, rows=6)
        out.append({"label": label, "query": q, "candidates": [fmt(i) for i in items]})
    except Exception as e:
        out.append({"label": label, "query": q, "error": str(e)})
    time.sleep(2)

# --- 2. konfirmasi DOI yang sudah lolos / perlu dicek ulang ---
CONFIRM = [
    ("DBR", "10.1007/978-3-540-79549-0_7"),
    ("EEDBR", "10.1155/2012/307246"),
    ("SDBR", "10.1109/ACCESS.2018.2805804"),
    ("PDBR", "10.1371/journal.pone.0263418"),
    ("Akyildiz2002", "10.1016/S1389-1286(01)00302-4"),
]
for label, doi in CONFIRM:
    try:
        rec(label, fmt(by_doi(doi), doi))
    except Exception as e:
        out.append({"label": label, "doi": doi, "error": str(e)})
    time.sleep(2)

open("/mnt/e/paper-4/research/reference/metadata/_crossref_lookup.json", "w", encoding="utf-8").write(
    json.dumps(out, indent=2, ensure_ascii=False))
print("done %d records" % len(out))
