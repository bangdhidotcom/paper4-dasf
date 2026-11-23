#!/usr/bin/env python3
"""Pulihkan upstream defaults: vbfWidth=100, VBVA ControlPacketSize default."""
P="/home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc"
s=open(P,encoding="utf-8").read()
s=s.replace('  double vbfWidth = 300.0;  // VBF/VBVA pipe width (m); 100 m drops every hop here\n',
            '  double vbfWidth = 100.0;  // upstream VBF/VBVA default (m)\n')
old='''  } else if (protocol == "VBVA") {
    asHelper.SetRouting(protocolClass, "Width", DoubleValue(vbfWidth),
                        "ControlPacketSize", IntegerValue(60));
'''
new='''  } else if (protocol == "VBVA") {
    asHelper.SetRouting(protocolClass, "Width", DoubleValue(vbfWidth));
'''
if s.count(old)!=1: raise SystemExit(f"vbva anchor {s.count(old)}")
s=s.replace(old,new)
open(P,"w",encoding="utf-8").write(s)
print("upstream defaults restored")
