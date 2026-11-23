#!/usr/bin/env python3
"""Instrument VBF/VBVA: UwsnAppTag + dataGenerated di source, seperti DBR/DASF."""
import shutil
BASE="/home/xsar/ns-3.42/src/aqua-sim-ng/model"
for stem in ("vbf","vbva"):
    p=f"{BASE}/aqua-sim-routing-{stem}.cc"
    shutil.copy2(p,p+".preinstr")
    s=open(p,encoding="utf-8").read()
    inc='#include "aqua-sim-propagation.h"\n'
    if s.count(inc)!=1: raise SystemExit(f"{stem} include {s.count(inc)}")
    s=s.replace(inc,inc+'#include "uwsn-app-tag.h"\n')
    tag='''    UwsnAppTag appTag;
    if (!packet->PeekPacketTag(appTag)) {
      appTag.Set(AquaSimAddress::ConvertFrom(GetNetDevice()->GetAddress()).GetAsInt(),
                 packet->GetUid(), Simulator::Now().GetNanoSeconds());
      packet->AddPacketTag(appTag);
      uwsn::GetStats().dataGenerated++;
    }
'''
    if stem=="vbf":
        anchor='''    vbh.SetExtraInfo_o(sModel->GetPosition());

    packet->AddHeader(vbh);
'''
        new='''    vbh.SetExtraInfo_o(sModel->GetPosition());

'''+tag+'''    packet->AddHeader(vbh);
'''
    else:
        anchor='''    vbh.SetTs(Simulator::Now().GetSeconds());

    packet->AddHeader(vbh);
'''
        new='''    vbh.SetTs(Simulator::Now().GetSeconds());

'''+tag+'''    packet->AddHeader(vbh);
'''
    if s.count(anchor)!=1: raise SystemExit(f"{stem} anchor {s.count(anchor)}")
    s=s.replace(anchor,new)
    open(p,"w",encoding="utf-8").write(s)
print("VBF/VBVA metric instrumentation added")
