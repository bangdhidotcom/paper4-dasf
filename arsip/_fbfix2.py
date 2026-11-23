#!/usr/bin/env python3
"""Perbaiki blok log fallback (baris 919-924) via index, tahan whitespace."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
a = s.index('NS_LOG_INFO("DASF FALLBACK: Processing at depth="')
b = s.index(';', a) + 1
print("OLD:", repr(s[a:b]))
new = '''NS_LOG_INFO("DASF FALLBACK: Processing at depth=" << myDepth
               << " senderDepth=" << senderDepth
               << " class=" << static_cast<uint32_t>(cls)
               << " cands=" << CountShallowerCandidates()
               << " progress=" << CountProgressCandidates(DistanceToSink(myPos))
               << " pForward=" << params.pForward);'''
s = s[:a] + new + s[b:]
open(P,"w",encoding="utf-8").write(s)
print("fixed")
