#!/usr/bin/env python3
"""Log sementara spentHops/expandDeg."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
old = '''  NS_LOG_INFO("DASF FALLBACK: Processing at depth='''
new = '''  NS_LOG_INFO("DASF L24 spent=" << static_cast<uint32_t>(spentHops)
              << " half=" << params.halfSectorDeg << " rem="
              << static_cast<uint32_t>(dbrDafHeader.GetRecoveryHops()));
  NS_LOG_INFO("DASF FALLBACK: Processing at depth='''
if s.count(old) != 1:
    raise SystemExit(f"anchor {s.count(old)}")
open(P,"w",encoding="utf-8").write(s.replace(old,new))
print("log added")
