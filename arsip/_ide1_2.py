#!/usr/bin/env python3
"""Lengkapi Ide 1: tandai/bersihkan pendingVoidPkts, batasi refutasi."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

old = '''    m_scheduledForwards[pktId] = Simulator::Schedule(
        Seconds(confirmW), &AquaSimRouting::SendDown, this,
        pkt, AquaSimAddress::GetBroadcast(), Seconds(0));'''
new = '''    m_pendingVoidPkts.insert(pktId);
    m_scheduledForwards[pktId] = Simulator::Schedule(
        Seconds(confirmW), &AquaSimRouting::SendDown, this,
        pkt, AquaSimAddress::GetBroadcast(), Seconds(0));'''
if s.count(old) != 1:
    raise SystemExit(f"timer {s.count(old)}")
s = s.replace(old, new)

old2 = '''  if (pit != m_scheduledForwards.end() && pit->second.IsPending() &&
      senderDepth < myDepth) {
    pit->second.Cancel();
    m_scheduledForwards.erase(pit);'''
new2 = '''  if (pit != m_scheduledForwards.end() && pit->second.IsPending() &&
      m_pendingVoidPkts.count(pktId) && senderDepth < myDepth) {
    pit->second.Cancel();
    m_scheduledForwards.erase(pit);
    m_pendingVoidPkts.erase(pktId);'''
if s.count(old2) != 1:
    raise SystemExit(f"refute {s.count(old2)}")
s = s.replace(old2, new2)
open(P,"w",encoding="utf-8").write(s)
print("pending set wired")
