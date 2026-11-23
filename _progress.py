#!/usr/bin/env python3
"""Ide 1 bersyarat: Sink-Progress Gradient, δ = 20 m.

Gate + trigger + return-to-greedy + SelectForwarder dipakai bersamaan.
Hold, sektor, cancellation, header 60 B tidak berubah.
"""
import shutil
CC = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
H  = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
shutil.copy2(CC, CC + ".preprogress")
shutil.copy2(H,  H  + ".preprogress")

h = open(H, encoding="utf-8").read()
a = "  static constexpr double DASF_PROGRESS_EPS     = 5.0;  // min sink-progress to count as forwarder (m)\n"
if h.count(a) != 1:
    raise SystemExit(f"header anchor {h.count(a)}")
h = h.replace(a, a +
    "  static constexpr double DASF_PROGRESS_MARGIN  = 20.0; // Ide 1: 3D greedy margin (m)\n")
open(H,"w",encoding="utf-8").write(h)

s = open(CC, encoding="utf-8").read()

# 1. CountProgressCandidates pakai margin
old = "    if (DistanceToSink(ne.pos) < refDist) {\n      n++;\n    }"
new = "    if (DistanceToSink(ne.pos) < refDist - DASF_PROGRESS_MARGIN) {\n      n++;\n    }"
if s.count(old) != 1: raise SystemExit(f"countprog {s.count(old)}")
s = s.replace(old, new)

# 2. Gate penerima: depth -> 3D sink progress
old = '''  // --- CHECK 1: Shallower than sender (depth rule, DBR core) ---
  // Depth-only, deliberately: an earlier draft also accepted "any node closer to
  // the sink than the sender", which let a large lateral set qualify at every hop.
  // On SMALL_VOID that produced a broadcast storm -- 79 data transmissions per
  // delivered packet at 2.00 average hops.
  double delta_z = myPos.z - (-senderDepth);  // = myZ - senderZ, positive = shallower
  bool shallower = (delta_z >= DASF_DEPTH_THRESH);
'''
new = '''  // --- CHECK 1: 3D sink progress (Ide 1, δ = 20 m) ---
  // Depth-only created 673 false void triggers on NO_VOID: a node can be at the
  // same depth as the sender yet far closer to the sink horizontally. The earlier
  // "any node closer" draft used δ=0 and produced a broadcast storm (79 tx/pkt).
  // δ=20 m prunes the ~1 m lateral drift that a zero-margin rule always admits.
  // Hold time below stays depth-shaped on purpose.
  double delta_z = myPos.z - (-senderDepth);  // kept for the depth-shaped T_h
  const double senderDist = DistanceToSink(fwdPos);
  const double myDist     = DistanceToSink(myPos);
  bool shallower = (myDist < senderDist - DASF_PROGRESS_MARGIN);
'''
if s.count(old) != 1: raise SystemExit(f"gate {s.count(old)}")
s = s.replace(old, new)

s = s.replace('''    NS_LOG_DEBUG("DASF NORMAL: Not shallower (delta=" << delta_z << "), dropping");''',
              '''    NS_LOG_DEBUG("DASF NORMAL: No sink progress (delta=" << delta_z
                 << " prog=" << (senderDist - myDist) << "), dropping");''')

# 3. Trigger: depth dead-end -> 3D local minimum
old = '''  if (CountShallowerCandidates() == 0 &&
      DistanceToSink(myPos) > m_transmissionRange &&'''
new = '''  if (CountProgressCandidates(DistanceToSink(myPos)) == 0 &&
      DistanceToSink(myPos) > m_transmissionRange &&'''
if s.count(old) != 1: raise SystemExit(f"trigger {s.count(old)}")
s = s.replace(old, new)

# 4. ClassifyVoid: same 3D test
old = '''  const int cands = CountShallowerCandidates();
  const int all   = CountInRangeNeighbours();'''
new = '''  const int cands = CountProgressCandidates(DistanceToSink(GetNodePosition()));
  const int all   = CountInRangeNeighbours();'''
if s.count(old) != 1: raise SystemExit(f"classify {s.count(old)}")
s = s.replace(old, new)

# 5. Return-to-greedy guard: same 3D test
old = '''  if (CountShallowerCandidates() > 0 &&
      SelectForwarder(ash.GetSAddr(), nextAddr)) {'''
new = '''  if (CountProgressCandidates(DistanceToSink(myPos)) > 0 &&
      SelectForwarder(ash.GetSAddr(), nextAddr)) {'''
if s.count(old) != 1: raise SystemExit(f"rtg {s.count(old)}")
s = s.replace(old, new)

# 6. SelectForwarder: shallowest -> best 3D progress with margin
old = '''bool AquaSimDASF::SelectForwarder(AquaSimAddress prevHop, int& outAddr) const {
  Vector myPos = GetNodePosition();
  Time now = Simulator::Now();
  const double myDepth = -myPos.z;
  const uint32_t prevInt = prevHop.GetAsInt();
  bool found = false;
  double bestDepth = myDepth;   // strictly shallower than this node
  int bestAddr = 0;
'''
new = '''bool AquaSimDASF::SelectForwarder(AquaSimAddress prevHop, int& outAddr) const {
  Vector myPos = GetNodePosition();
  Time now = Simulator::Now();
  const double myDist = DistanceToSink(myPos);
  const uint32_t prevInt = prevHop.GetAsInt();
  bool found = false;
  double bestDist = myDist - DASF_PROGRESS_MARGIN;  // must improve by δ
  int bestAddr = 0;
'''
if s.count(old) != 1: raise SystemExit(f"select-head {s.count(old)}")
s = s.replace(old, new)

old = '''    // Ordered by DEPTH, exactly like DBR's EntFindShadowest. Selecting the node
    // closest to the sink instead was measured on SMALL_VOID: the chosen node was
    // often a lateral peer that is *deeper*, the receiver then rejected the packet
    // at the normal-mode depth gate, and PDR stayed at 24% against DBR's 43.5%.
    const double ndepth = -ne.pos.z;
    if (ndepth <= bestDepth + DASF_DEPTH_THRESH) {
      continue;
    }
'''
new = '''    // Ide 1: order by 3D distance to the sink. The earlier sink-distance attempt
    // failed only because the receiver still used the depth gate; here both sides
    // use the same δ=20 m progress test.
    const double nDist = DistanceToSink(ne.pos);
    if (nDist >= bestDist) {
      continue;
    }
'''
if s.count(old) != 1: raise SystemExit(f"select-body {s.count(old)}")
s = s.replace(old, new)

old = '''    bestDepth = ndepth;
    bestAddr = static_cast<int>(pair.first);'''
new = '''    bestDist = nDist;
    bestAddr = static_cast<int>(pair.first);'''
if s.count(old) != 1: raise SystemExit(f"select-tail {s.count(old)}")
s = s.replace(old, new)

open(CC,"w",encoding="utf-8").write(s)
print("Ide 1 progress gradient applied")
