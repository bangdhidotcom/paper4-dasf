#!/usr/bin/env python3
"""Pulihkan parameter desain (sektor 22.5/22.5/30/30, T_hold 0.2),
tetap pakai gate yang lebih diskriminatif (DASF_VOID_MIN_NEIGHBOURS=12).
Dasar: gate=12 menurunkan trigger NO_VOID 673->127 (-81%) tapi SMALL hanya
663->457 (-31%), jadi gate itu MEMANG memisahkan 'laut kosong' dari 'void'."""
import re
H = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
C = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"

h = open(H, encoding="utf-8").read()
h = re.sub(r"static constexpr double DASF_T_HOLD_MAX = [0-9.]+;",
           "static constexpr double DASF_T_HOLD_MAX = 0.2;", h)
h = re.sub(r"static constexpr int DASF_VOID_MIN_NEIGHBOURS = \d+;",
           "static constexpr int DASF_VOID_MIN_NEIGHBOURS = 12;", h)
open(H, "w", encoding="utf-8").write(h)

c = open(C, encoding="utf-8").read()
for name, val in (("SectorHalfAngleSmall", "22.5"), ("SectorHalfAngleMedium", "22.5"),
                  ("SectorHalfAngleLarge", "30.0"), ("SectorHalfAngleCritical", "30.0")):
    c = re.sub(rf'(\.AddAttribute\("{name}",\s*"[^"]*",\s*DoubleValue\()180\.0',
               rf"\g<1>{val}", c)
open(C, "w", encoding="utf-8").write(c)

print("restored: T_hold=0.2, sector=22.5/22.5/30/30, gate=12")
print("check:", re.findall(r"DASF_T_HOLD_MAX = [0-9.]+|DASF_VOID_MIN_NEIGHBOURS = \d+", h))
