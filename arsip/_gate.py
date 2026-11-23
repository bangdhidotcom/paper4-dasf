#!/usr/bin/env python3
"""Uji apakah gate DASF_VOID_MIN_NEIGHBOURS benar-benar dievaluasi.
Naikkan 3 -> 12. Kalau jumlah trigger identik, gate tidak berpengaruh."""
import re, sys
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
s = open(P, encoding="utf-8").read()
m = re.search(r"static constexpr int DASF_VOID_MIN_NEIGHBOURS = (\d+);", s)
old = int(m.group(1))
new = int(sys.argv[1])
s = s.replace(f"DASF_VOID_MIN_NEIGHBOURS = {old};", f"DASF_VOID_MIN_NEIGHBOURS = {new};")
open(P, "w", encoding="utf-8").write(s)
print(f"DASF_VOID_MIN_NEIGHBOURS {old} -> {new}")
