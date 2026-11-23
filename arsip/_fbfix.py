#!/usr/bin/env python3
"""Perbaiki log fallback yang rusak akibat regex."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
bad = '''   NS_LOG_INFO("DASF FALLBACK: Processing at depth=" << myDepth
               << " senderDepth=" << senderDepth
               << " class="
                 << " cands=" << CountShallowerCandidates()
                 << " progress=" << CountProgressCandidates(DistanceToSink(myPos)) << static_cast<uint32_t>(cls)
               << " pForward=" << params.pForward);'''
good = '''   NS_LOG_INFO("DASF FALLBACK: Processing at depth=" << myDepth
               << " senderDepth=" << senderDepth
               << " class=" << static_cast<uint32_t>(cls)
               << " cands=" << CountShallowerCandidates()
               << " progress=" << CountProgressCandidates(DistanceToSink(myPos))
               << " pForward=" << params.pForward);'''
print("found:", s.count(bad))
if s.count(bad) != 1:
    raise SystemExit("abort")
open(P,"w",encoding="utf-8").write(s.replace(bad,good))
print("fixed")
