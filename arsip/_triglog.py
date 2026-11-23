#!/usr/bin/env python3
"""Tambahkan posisi + jarak sink ke log trigger fallback.
Ini HANYA instrumentasi untuk analisis offline — protokol tetap tidak tahu void."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

old = '''    NS_LOG_INFO("DASF NORMAL: void (class=" << static_cast<uint32_t>(cls)
                << ", neighbours=" << CountInRangeNeighbours() << ") -> FALLBACK");'''
new = '''    NS_LOG_INFO("DASF TRIGGER pos=" << myPos.x << "," << myPos.y << "," << myPos.z
                << " depth=" << myDepth
                << " sinkDist=" << DistanceToSink(myPos)
                << " cands=" << CountShallowerCandidates()
                << " neigh=" << CountInRangeNeighbours()
                << " class=" << static_cast<uint32_t>(cls) << " -> FALLBACK");'''
if s.count(old) != 1:
    raise SystemExit(f"expected 1 trigger log, got {s.count(old)}")
s = s.replace(old, new)
open(P, "w", encoding="utf-8").write(s)
print("trigger log instrumented")
