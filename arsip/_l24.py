#!/usr/bin/env python3
"""L2-4: sektor melebar per recovery hop yang terpakai.
Arah: mulai SEMPIT untuk LARGE, melebar bertahap kalau belum ada penerus.
Tidak pakai timer/state baru — pakai recoveryHops di header."""
import shutil
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
shutil.copy2(P, P + ".prel24")
s = open(P, encoding="utf-8").read()

old = '''  VoidParams params = GetVoidParams(cls);

  NS_LOG_INFO("DASF FALLBACK: Processing at depth='''
new = '''  VoidParams params = GetVoidParams(cls);
  // L2-4: expanding sector search. recoveryHops starts at DASF_RECOVERY_HOPS and
  // decreases, so spent = DASF_RECOVERY_HOPS - remaining. The measured direction
  // is NARROW FIRST for LARGE voids (a wide sector destroyed LARGE PDR), widening
  // only on later hops when the narrow cone found no forwarder.
  const uint8_t spentHops = static_cast<uint8_t>(
      DASF_RECOVERY_HOPS > dbrDafHeader.GetRecoveryHops()
      ? DASF_RECOVERY_HOPS - dbrDafHeader.GetRecoveryHops() : 0);
  const double expandDeg = static_cast<double>(spentHops) * 30.0;
  params.halfSectorDeg = std::min(120.0, params.halfSectorDeg + expandDeg);

  NS_LOG_INFO("DASF FALLBACK: Processing at depth='''
if s.count(old) != 1:
    raise SystemExit(f"anchor {s.count(old)}")
s = s.replace(old, new)
open(P,"w",encoding="utf-8").write(s)
print("L2-4 expanding sector applied")
