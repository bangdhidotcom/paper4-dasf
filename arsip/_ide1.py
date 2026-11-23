#!/usr/bin/env python3
"""Ide 1 ringan: dead-end paket ditunda W; dibatalkan kalau overhear forward lebih dangkal."""
import shutil
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
shutil.copy2(P, P + ".preoverhear")
s = open(P, encoding="utf-8").read()

# 1. Timer W di blok fallback (ganti recDelay)
old = '''    double recDelay = DASF_MIN_BACKOFF + m_rand->GetValue(0.0, DASF_JITTER);
    m_scheduledForwards[pktId] = Simulator::Schedule(
        Seconds(std::max(0.0005, recDelay)), &AquaSimRouting::SendDown, this,
        pkt, AquaSimAddress::GetBroadcast(), Seconds(0));'''
new = '''    // IDE 1: implicit-overhearing confirmation. Hold the fallback broadcast for
    // W = maxT_hold + 2*(R/v_sound). If a shallower forwarder is overheard in that
    // window, ProcessDataPacket cancels this event and the void claim is refuted.
    const double soundSpeed = 1500.0;
    const double confirmW = DASF_T_HOLD_MAX +
                            2.0 * m_transmissionRange / soundSpeed;
    m_scheduledForwards[pktId] = Simulator::Schedule(
        Seconds(confirmW), &AquaSimRouting::SendDown, this,
        pkt, AquaSimAddress::GetBroadcast(), Seconds(0));'''
if s.count(old) != 1:
    raise SystemExit(f"timer anchor {s.count(old)}")
s = s.replace(old, new)

# 2. Refutasi di awal ProcessDataPacket, setelah pktId diketahui
old2 = '''  Time now = Simulator::Now();
  uint32_t pktId = dbrDafHeader.GetPktId();

  if (!shallower) {'''
new2 = '''  Time now = Simulator::Now();
  uint32_t pktId = dbrDafHeader.GetPktId();

  // IDE 1: this node may be holding a pending FALLBACK broadcast for pktId after
  // declaring a dead end. Overhearing a forward from a STRICTLY SHALLOWER node
  // refutes that claim; cancel the pending recovery and continue in normal mode.
  auto pit = m_scheduledForwards.find(pktId);
  if (pit != m_scheduledForwards.end() && pit->second.IsPending() &&
      senderDepth < myDepth) {
    pit->second.Cancel();
    m_scheduledForwards.erase(pit);
    NS_LOG_INFO("DASF VOID-REFUTED pkt=" << pktId << " by depth=" << senderDepth
                << " (self=" << myDepth << ")");
  }

  if (!shallower) {'''
if s.count(old2) != 1:
    raise SystemExit(f"refute anchor {s.count(old2)}")
s = s.replace(old2, new2)
open(P, "w", encoding="utf-8").write(s)
print("ide1 ringan applied")
