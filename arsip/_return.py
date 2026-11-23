#!/usr/bin/env python3
"""Redesign: penerima fallback yang punya forwarder lebih dangkal balik ke DATA."""
import shutil
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
shutil.copy2(P, P + ".prereturn")
s = open(P, encoding="utf-8").read()

anchor = '''  // --- CHECK 0: recovery-hop budget (DBR's DBRH_DATA_RECOVER nhops analogue) ---'''
insert = '''   // --- RETURN-TO-GREEDY (DBR parity) ---
   // DBR switches recovery back to greedy as soon as EntFindShadowest() finds a
   // shallower neighbour. Measured: 88.6%-99.0% of fallback receivers here already
   // have a shallower candidate but were kept in FALLBACK for the whole 3-hop budget.
   if (CountShallowerCandidates() > 0) {
     packet->RemoveHeader(ash);
     packet->RemoveHeader(dbrDafHeader);
     dbrDafHeader.SetPktType(DASFHeader::DATA);
     dbrDafHeader.SetVoidDetected(false);
     dbrDafHeader.SetFallbackMode(false);
     dbrDafHeader.SetVoidClass(0);
     packet->AddHeader(dbrDafHeader);
     packet->AddHeader(ash);
     NS_LOG_INFO("DASF FALLBACK: RETURN-TO-GREEDY at depth=" << myDepth);
     ProcessDataPacket(packet);
     return;
   }

'''
if s.count(anchor) != 1:
    raise SystemExit(f"expected 1 anchor, got {s.count(anchor)}")
s = s.replace(anchor, insert + anchor)
open(P, "w", encoding="utf-8").write(s)
print("return-to-greedy inserted")
