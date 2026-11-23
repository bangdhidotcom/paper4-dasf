#!/usr/bin/env python3
"""Tambahkan CountProgressCandidates ke log trigger."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
old = '''                << " cands=" << CountShallowerCandidates()
                << " neigh=" << CountInRangeNeighbours()
                << " class=" << static_cast<uint32_t>(cls) << " -> FALLBACK");'''
new = '''                << " cands=" << CountShallowerCandidates()
                << " prog=" << CountProgressCandidates(DistanceToSink(myPos))
                << " fwd=" << CountForwardCandidates(90.0)
                << " neigh=" << CountInRangeNeighbours()
                << " class=" << static_cast<uint32_t>(cls) << " -> FALLBACK");'''
if s.count(old) != 1:
    raise SystemExit(f"expected 1, got {s.count(old)}")
open(P, "w", encoding="utf-8").write(s.replace(old, new))
print("progress counters logged")
