#!/usr/bin/env python3
"""Hipotesis: gate tetangga (>=3) menolak pemulihan tepat di tempat DBR memulihkan.
DBR memulihkan TANPA syarat. Di SPARSE, node dengan 1-2 tetangga adalah persis titik
itu. Uji gate=0 (pemulihan tanpa syarat, paritas DBR) sambil mempertahankan
filter sektor + T_hold sebagai kecerdasan di dalamnya.
"""
import re, sys
H = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
h = open(H, encoding="utf-8").read()
new = int(sys.argv[1]) if len(sys.argv) > 1 else 0
h = re.sub(r"static constexpr int DASF_VOID_MIN_NEIGHBOURS = \d+;",
           f"static constexpr int DASF_VOID_MIN_NEIGHBOURS = {new};", h)
open(H, "w", encoding="utf-8").write(h)
print("gate =", new)
