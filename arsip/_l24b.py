#!/usr/bin/env python3
"""L2-4 varian: basis sektor SMALL lebar, LARGE sempit; ekspansi +20 deg/hop."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
old = '''  const double expandDeg = static_cast<double>(spentHops) * 30.0;
  params.halfSectorDeg = std::min(120.0, params.halfSectorDeg + expandDeg);'''
new = '''  double baseDeg = params.halfSectorDeg;
  if (cls == VOID_SMALL)    baseDeg = 60.0;
  else if (cls == VOID_MEDIUM)  baseDeg = 45.0;
  else if (cls == VOID_LARGE)   baseDeg = 20.0;
  else if (cls == VOID_CRITICAL) baseDeg = 20.0;
  const double expandDeg = static_cast<double>(spentHops) * 20.0;
  params.halfSectorDeg = std::min(120.0, baseDeg + expandDeg);'''
if s.count(old) != 1:
    raise SystemExit(f"anchor {s.count(old)}")
open(P,"w",encoding="utf-8").write(s.replace(old,new))
print("L2-4 variant applied")
