#!/usr/bin/env python3
"""Verifikasi DOI langsung ke Crossref. Tulis hasil ke file UTF-8."""
import json, urllib.request, urllib.parse, sys

DOIS = [
    ("DBR",        "10.1007/978-3-540-79549-0_7"),
    ("EEDBR",      "10.1155/2012/307246"),
    ("IDBR",       "10.1155/2021/7777181"),
    ("SDBR",       "10.1109/ACCESS.2018.2805804"),
    ("DBR-SA",     "10.1109/ACCESS.2021.3090623"),
    ("PDBR",       "10.1371/journal.pone.0263418"),
    ("QDBR",       "10.1109/TIV.2024.3359676"),
    ("Mhemed2022", "10.3390/s22239525"),
    ("Haque2020",  "10.3390/jsan9020013"),
    ("Heidemann",  "10.1098/rsta.2011.0220"),
    ("Akyildiz02A","10.1016/S1389-1286(01)00302-4"),
    ("Akyildiz02B","10.1016/S1389-1286(02)00302-4"),
]

def get(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "refcheck/1.0 (mailto:research@example.org)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)["message"]

lines = []
for tag, doi in DOIS:
    try:
        m = get(doi)
        title = (m.get("title") or [""])[0]
        auth = "; ".join(
            f"{a.get('family','')}, {a.get('given','')}" for a in (m.get("author") or [])
        )
        venue = (m.get("container-title") or [""])[0]
        yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
        lines.append(
            f"[OK] {tag}\n"
            f"   DOI   : {doi}\n"
            f"   Title : {title}\n"
            f"   Auth  : {auth}\n"
            f"   Venue : {venue}\n"
            f"   Vol/Iss/Page : {m.get('volume','-')}/{m.get('issue','-')}/{m.get('page', m.get('article-number','-'))}\n"
            f"   Year  : {yr}\n"
            f"   Type  : {m.get('type','-')}  Publisher: {m.get('publisher','-')}\n"
        )
    except Exception as e:
        lines.append(f"[FAIL] {tag}  {doi}\n   {type(e).__name__}: {e}\n")

open("/mnt/e/paper-4/research/reference/metadata/_crossref_raw.txt", "w", encoding="utf-8").write("\n".join(lines))
print("done, %d entries" % len(DOIS))
