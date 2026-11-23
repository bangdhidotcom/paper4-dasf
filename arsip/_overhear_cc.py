#!/usr/bin/env python3
"""Ide 1: refactor fallback -> EnterFallback(), arm watch+timer, refute on overhear."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

start_marker = "  // --- CHECK 5: Dead-end detection -> recovery ---"
end_marker = "  // Committed to forward: remember this packet so a second copy is ignored."
i = s.index(start_marker)
j = s.index(end_marker, i)
old_block = s[i:j]
print("old block bytes:", len(old_block))

# Extract the conversion part (after the guard + log) into a method.
conv_start = old_block.index("    pkt->RemoveHeader(ash);")
conv_end = old_block.rindex("    return;\n") + len("    return;\n")
conversion = old_block[conv_start:conv_end]
# de-indent 4 spaces -> 2
conversion = "\n".join(line[2:] if line.startswith("    ") else line
                       for line in conversion.splitlines())

method = '''
// ============================================================================
// IDE 1: IMPLICIT OVERHEARING — void confirmation
// ============================================================================

void AquaSimDASF::EnterFallback(Ptr<Packet> pkt) {
  Vector myPos  = GetNodePosition();
  double myDepth = -myPos.z;
  uint32_t pktId = 0;

  DASFHeader dbrDafHeader;
  AquaSimHeader ash;
  pkt->RemoveHeader(ash);
  pkt->PeekHeader(dbrDafHeader);
  pktId = dbrDafHeader.GetPktId();

  VoidClass cls = ClassifyVoid(DistanceToSink(dbrDafHeader.GetFwdPos()));
  if (cls == VOID_NONE) cls = VOID_SMALL;
  if (m_fallbackActivatedPackets.insert(pktId).second) {
    m_fallbackActivatedCount++;
  }
  NS_LOG_INFO("DASF VOID-CONFIRMED pos=" << myPos.x << "," << myPos.y << ","
              << myPos.z << " depth=" << myDepth
              << " neigh=" << CountInRangeNeighbours()
              << " class=" << static_cast<uint32_t>(cls) << " -> FALLBACK");

''' + conversion + '''}

void AquaSimDASF::VoidConfirmTimeout(Ptr<Packet> pkt) {
  DASFHeader h;
  pkt->PeekHeader(h);
  uint32_t pktId = h.GetPktId();
  auto it = m_voidWatch.find(pktId);
  if (it == m_voidWatch.end()) return;   // already refuted by an overheard forward
  m_voidWatch.erase(it);
  m_voidTimers.erase(pktId);
  EnterFallback(pkt);
}

'''

# New CHECK 5: arm watch instead of immediate conversion.
new_check = '''  // --- CHECK 5: Dead-end candidate -> IDE 1 overhearing confirmation ---
  // A dead end is NOT declared a void from the neighbor cache alone (that produced
  // 673 false triggers on NO_VOID). The node first forwards normally, then listens
  // for W = maxT_hold + 2*(R/v_sound) ~ 0.53 s. A shallower forwarder heard in that
  // window refutes the void; silence confirms it.
  if (m_enableFallback &&
      CountShallowerCandidates() == 0 &&
      DistanceToSink(myPos) > m_transmissionRange &&
      CountInRangeNeighbours() >= DASF_VOID_MIN_NEIGHBOURS &&
      m_voidWatch.count(pktId) == 0) {
    m_voidWatch[pktId] = VoidWatch{myDepth, now};
    const double W = DASF_T_HOLD_MAX +
                     2.0 * m_transmissionRange / DASF_SOUND_SPEED;
    m_voidTimers[pktId] = Simulator::Schedule(
        Seconds(W), &AquaSimDASF::VoidConfirmTimeout, this, pkt);
    NS_LOG_INFO("DASF VOID-WATCH pkt=" << pktId << " depth=" << myDepth
                << " W=" << W << " -> listening for overheard forward");
  }

'''
s = s[:i] + new_check + s[j:]

# Insert method definitions before ProcessFallbackPacket.
anchor = "// FALLBACK MODE: Receiver-delegated parallel filtered broadcast"
pos = s.index(anchor)
# find start of comment block
line_start = s.rfind("\n", 0, pos - 200) + 1
s = s[:line_start] + method + s[line_start:]

# Overhear refutation: at top of ProcessDataPacket after pktId is known.
anchor2 = '''  Time now = Simulator::Now();
  uint32_t pktId = dbrDafHeader.GetPktId();
'''
refute = '''  Time now = Simulator::Now();
  uint32_t pktId = dbrDafHeader.GetPktId();

  // IDE 1: if this node is watching pktId as a suspected void and now overhears a
  // forward from a STRICTLY SHALLOWER node, the void hypothesis is refuted.
  auto wit = m_voidWatch.find(pktId);
  if (wit != m_voidWatch.end() && senderDepth < wit->second.depth) {
    auto tit = m_voidTimers.find(pktId);
    if (tit != m_voidTimers.end()) {
      if (tit->second.IsPending()) tit->second.Cancel();
      m_voidTimers.erase(tit);
    }
    NS_LOG_INFO("DASF VOID-REFUTED pkt=" << pktId << " by depth=" << senderDepth
                << " (watch=" << wit->second.depth << ")");
    m_voidWatch.erase(wit);
  }
'''
if s.count(anchor2) != 1:
    raise SystemExit(f"refute anchor {s.count(anchor2)}")
s = s.replace(anchor2, refute)

open(P, "w", encoding="utf-8").write(s)
print("cc patched")
