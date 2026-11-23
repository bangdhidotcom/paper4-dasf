#!/usr/bin/env python3
"""Matriks 2x2 komponen fallback: sektor (filter) x T_hold (serialisasi).
A = sektor nyata + T_hold 0.2  (sudah terukur: 40.8 / 31.0 / 37.6)
B = sektor 180  + T_hold 0.001 (sudah terukur: 45.9 / 33.1 / 28.4)
C = sektor 180  + T_hold 0.2   -> mengisolasi efek FILTER sektor
D = sektor nyata + T_hold 0.001 -> mengisolasi efek T_HOLD
"""
import re, sys

H = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
C = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
REAL = {"SectorHalfAngleSmall": "22.5", "SectorHalfAngleMedium": "22.5",
        "SectorHalfAngleLarge": "30.0", "SectorHalfAngleCritical": "30.0"}


def set_sector(val):
    c = open(C, encoding="utf-8").read()
    for name in REAL:
        c = re.sub(rf'(\.AddAttribute\("{name}",\s*"[^"]*",\s*DoubleValue\()[0-9.]+',
                   rf"\g<1>{val}", c)
        c = re.sub(rf'(\.AddAttribute\("{name}",\s*"[^"]*",\s*DoubleValue\()180\.0',
                   rf"\g<1>{val}", c)
    open(C, "w", encoding="utf-8").write(c)


def set_thold(v):
    h = open(H, encoding="utf-8").read()
    h = re.sub(r"static constexpr double DASF_T_HOLD_MAX = [0-9.]+;",
               f"static constexpr double DASF_T_HOLD_MAX = {v};", h)
    open(H, "w", encoding="utf-8").write(h)


combo = sys.argv[1]
if combo == "C":
    set_sector("180.0"); set_thold("0.2")
elif combo == "D":
    for n, v in REAL.items():
        c = open(C, encoding="utf-8").read()
        c = re.sub(rf'(\.AddAttribute\("{n}",\s*"[^"]*",\s*DoubleValue\()[0-9.]+',
                   rf"\g<1>{v}", c)
        open(C, "w", encoding="utf-8").write(c)
    set_thold("0.001")
elif combo == "RESTORE":
    for n, v in REAL.items():
        c = open(C, encoding="utf-8").read()
        c = re.sub(rf'(\.AddAttribute\("{n}",\s*"[^"]*",\s*DoubleValue\()[0-9.]+',
                   rf"\g<1>{v}", c)
        open(C, "w", encoding="utf-8").write(c)
    set_thold("0.2")
print("combo", combo, "applied")
