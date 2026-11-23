#!/usr/bin/env python3
"""Return-to-greedy dengan forwarder terpilih (paritas DBR)."""
import shutil
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
src = P + ".prereturn"
shutil.copy2(src, P)   # mulai dari bersih, hapus instrumentasi return lama
s = open(P, encoding="utf-8").read()

anchor = '''  // --- CHECK 0: recovery-hop budget (DBR's DBRH_DATA_RECOVER nhops analogue) ---'''
insert = '''  // --- RETURN-TO-GREEDY (DBR parity) ---
  // DBR switches recovery back to greedy as soon as EntFindShadowest() finds a
  // shallower neighbour. Measured: 88.6%-99.0% of fallback receivers already have
  // one; keeping them in FALLBACK for 3 hops caused the extra collisions.
  int nextAddr = 0;
  if (CountShallowerCandidates() > 0 &&
      SelectForwarder(ash.GetSAddr(), nextAddr)) {
    packet->RemoveHeader(ash);
    packet->RemoveHeader(dbrDafHeader);
    dbrDafHeader.SetPktType(DASFHeader::DATA);
    dbrDafHeader.SetVoidDetected(false);
    dbrDafHeader.SetFallbackMode(false);
    dbrDafHeader.SetVoidClass(0);
    dbrDafHeader.SetFwdPos(myPos);
    dbrDafHeader.SetSenderDepth(myDepth);
    dbrDafHeader.SetNextHop(static_cast<uint16_t>(nextAddr));
    packet->AddHeader(dbrDafHeader);
    packet->AddHeader(ash);
    NS_LOG_INFO("DASF FALLBACK: RETURN-TO-GREEDY depth=" << myDepth
                << " next=" << nextAddr);
    ProcessDataPacket(packet);
    return;
  }

'''
if s.count(anchor) != 1:
    raise SystemExit(f"expected 1 anchor, got {s.count(anchor)}")
s = s.replace(anchor, insert + anchor)
open(P, "w", encoding="utf-8").write(s)
print("return-to-greedy v2 inserted")
