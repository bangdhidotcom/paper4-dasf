#!/usr/bin/env python3
"""Log di awal ProcessFallbackPacket: apakah penerima punya forwarder lebih dangkal."""
import re
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
pat = re.compile(r'(NS_LOG_INFO\("DASF FALLBACK: Processing at depth=" << myDepth\s*<< " senderDepth=" << senderDepth\s*<< " class=")')
m = pat.search(s)
if not m:
    raise SystemExit("pattern not found")
s = s[:m.start()] + m.group(1) + \
    '\n                << " cands=" << CountShallowerCandidates()' + \
    '\n                << " progress=" << CountProgressCandidates(DistanceToSink(myPos))' + \
    s[m.end():]
open(P, "w", encoding="utf-8").write(s)
print("fallback receiver counters logged")
