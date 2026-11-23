#!/usr/bin/env python3
"""FASE 2b — bersihkan CMakeLists dari protokol yang dipindah ke karantina."""
import re, pathlib

S = pathlib.Path("/home/xsar/ns-3.42/src/aqua-sim-ng/CMakeLists.txt")
txt = S.read_text()

dropped = ["vbf", "hhvbf", "vapr", "vbva", "ddbr", "dynamic", "static",
           "flooding", "ddos", "dummy"]
removed = []
lines = []
for ln in txt.splitlines(keepends=True):
    m = re.search(r"model/aqua-sim-routing-(\w+)\.(cc|h)", ln)
    if m and m.group(1) in dropped:
        removed.append(ln.strip())
        continue
    lines.append(ln)

S.write_text("".join(lines))
print("baris dihapus: %d" % len(removed))
for r in removed:
    print("  - " + r)
