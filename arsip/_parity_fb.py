#!/usr/bin/env python3
"""Set pemulihan DASF ke paritas DBR: sektor = 180 deg (praktis tanpa filter),
T_hold ~ 0 (broadcast langsung seperti DBR). Kalau PDR melonjak ke ~43%,
mekanisme pemulihan (bukan mode normal) yang menjadi penyebab."""
import re
S = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
s = open(S, encoding="utf-8").read()

# gate kembali ke desain semula
s = s.replace("DASF_VOID_MIN_NEIGHBOURS = 12;", "DASF_VOID_MIN_NEIGHBOURS = 3;")

# T_hold fallback -> praktis nol (paritas DBR: recovery broadcast segera)
s = re.sub(r"static constexpr double DASF_T_HOLD_MAX = [0-9.]+;",
           "static constexpr double DASF_T_HOLD_MAX = 0.001;", s)
open(S, "w", encoding="utf-8").write(s)

C = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
c = open(C, encoding="utf-8").read()
# sektor jadi 180 deg = tanpa filter, di default atribut
for name in ("SectorHalfAngleSmall", "SectorHalfAngleMedium",
             "SectorHalfAngleLarge", "SectorHalfAngleCritical"):
    c = re.sub(rf'(\.AddAttribute\("{name}",[^)]*?DoubleValue\()[0-9.]+',
               r"\g<1>180.0", c, flags=re.S)
open(C, "w", encoding="utf-8").write(c)
print("parity-recovery patch applied (gate=3, T_hold=0.001, sector=180deg)")
