#!/usr/bin/env python3
"""Sektor adaptif monoton menurun terhadap ukuran void.

Temuan: sektor lebar (180) membantu NO_VOID/SMALL (-2 pp) tetapi MERUSAK LARGE
(30.2 vs 37.6). Artinya arah adaptasi sekarang salah: SMALL=22.5 (sempit) dan
LARGE=30 (hampir sama). Fisikanya kebalikan: void kecil -> hampir semua tetangga
sudah di luar void, jadi sektor lebar benar; void besar -> hanya kerucut sempit
menuju pintu keluar yang berguna.
"""
import re, sys

C = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
H = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"

DESIGN = {"SectorHalfAngleSmall": "22.5", "SectorHalfAngleMedium": "22.5",
          "SectorHalfAngleLarge": "30.0", "SectorHalfAngleCritical": "30.0"}
NEW = {"SectorHalfAngleSmall": "115.0", "SectorHalfAngleMedium": "60.0",
       "SectorHalfAngleLarge": "30.0", "SectorHalfAngleCritical": "20.0"}

mode = sys.argv[1] if len(sys.argv) > 1 else "NEW"
vals = DESIGN if mode == "RESTORE" else NEW

c = open(C, encoding="utf-8").read()
for name, v in vals.items():
    c = re.sub(rf'(\.AddAttribute\("{name}",\s*"[^"]*",\s*DoubleValue\()[0-9.]+',
               rf"\g<1>{v}", c)
open(C, "w", encoding="utf-8").write(c)

h = open(H, encoding="utf-8").read()
h = re.sub(r"static constexpr double DASF_T_HOLD_MAX = [0-9.]+;",
           "static constexpr double DASF_T_HOLD_MAX = 0.2;", h)
open(H, "w", encoding="utf-8").write(h)
print(mode, vals)
