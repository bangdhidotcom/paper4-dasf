#!/usr/bin/env python3
P="/home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc"
import shutil
shutil.copy2(P,P+".prectrl")
s=open(P,encoding="utf-8").read()
old='''  } else if (protocol == "VBVA") {
    asHelper.SetRouting(protocolClass, "Width", DoubleValue(vbfWidth));
'''
new='''  } else if (protocol == "VBVA") {
    asHelper.SetRouting(protocolClass, "Width", DoubleValue(vbfWidth),
                        "ControlPacketSize", IntegerValue(60));
'''
if s.count(old)!=1: raise SystemExit(f"anchor {s.count(old)}")
open(P,"w",encoding="utf-8").write(s.replace(old,new))
print("VBVA ControlPacketSize=60")
