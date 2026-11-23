#!/usr/bin/env python3
"""L2-2: wiring di routing — init saat trigger, cek+append saat relay fallback."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

# 1. Saat inisiasi FALLBACK: reset + append alamat sendiri
old = '''    dbrDafHeader.SetRecoveryHops(DASF_RECOVERY_HOPS);
    dbrDafHeader.SetNextHop(0);'''
new = '''    dbrDafHeader.SetRecoveryHops(DASF_RECOVERY_HOPS);
    dbrDafHeader.ResetVisited();
    dbrDafHeader.AppendVisited(
        static_cast<uint16_t>(AquaSimAddress::ConvertFrom(
            GetNetDevice()->GetAddress()).GetAsInt()));
    dbrDafHeader.SetNextHop(0);'''
if s.count(old) != 1:
    raise SystemExit(f"init {s.count(old)}")
s = s.replace(old, new)

# 2. Di ProcessFallbackPacket: cek visited SEBELUM filter sektor
anchor = '''  // --- CHECK 3: Receiver-side sectorisation = FILTER ---'''
check = '''  // --- CHECK 2b (L2-2): visited-node anti ping-pong ---
  // A relay that already appears in the visited list must not carry the packet
  // again. Drop outright; choosing an "alternative sector" needs extra state and
  // reintroduces loops. Only FALLBACK packets carry a non-empty list.
  const uint16_t myAddrVisited =
      static_cast<uint16_t>(AquaSimAddress::ConvertFrom(
          GetNetDevice()->GetAddress()).GetAsInt());
  if (dbrDafHeader.IsVisited(myAddrVisited)) {
    NS_LOG_DEBUG("DASF FALLBACK: visited-loop drop at " << myAddrVisited);
    return;
  }

'''
if s.count(anchor) != 1:
    raise SystemExit(f"check anchor {s.count(anchor)}")
s = s.replace(anchor, check + anchor)

# 3. Saat relay fallback: append alamat sendiri sebelum broadcast
old2 = '''  dbrDafHeader.SetFwdPos(myPos);
  dbrDafHeader.SetSenderDepth(myDepth);
  dbrDafHeader.SetNextHop(0);
  if (dbrDafHeader.GetRecoveryHops() > 0) {'''
new2 = '''  dbrDafHeader.SetFwdPos(myPos);
  dbrDafHeader.SetSenderDepth(myDepth);
  dbrDafHeader.SetNextHop(0);
  dbrDafHeader.AppendVisited(myAddrVisited);
  if (dbrDafHeader.GetRecoveryHops() > 0) {'''
if s.count(old2) != 1:
    raise SystemExit(f"append {s.count(old2)}")
s = s.replace(old2, new2)
open(P,"w",encoding="utf-8").write(s)
print("visited routing wired")
