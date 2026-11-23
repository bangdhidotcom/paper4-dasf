#!/usr/bin/env python3
"""Tandai pktId yang punya pending fallback agar refutasi tak membatalkan forward normal."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
s = open(P, encoding="utf-8").read()
old = "  std::map<uint32_t, EventId> m_scheduledForwards;  // pktId -> scheduled forward event\n"
new = old + "  std::set<uint32_t> m_pendingVoidPkts;              // IDE 1: pending fallback confirmations\n"
if s.count(old) != 1:
    raise SystemExit(f"anchor {s.count(old)}")
open(P,"w",encoding="utf-8").write(s.replace(old,new))
print("header set added")
