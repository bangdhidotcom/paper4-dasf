#!/usr/bin/env python3
"""Tambah CLI vbfWidth (default 300 m) untuk VBF/VBVA."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc"
s = open(P, encoding="utf-8").read()
a = '  uint32_t packetSize = 100;\n'
if s.count(a) != 1: raise SystemExit(f"default anchor {s.count(a)}")
s = s.replace(a, a + '  double vbfWidth = 300.0;  // VBF/VBVA pipe width (m); 100 m drops every hop here\n')
a = '  cmd.AddValue("packetSize", "Packet size (bytes)", packetSize);\n'
if s.count(a) != 1: raise SystemExit(f"cli anchor {s.count(a)}")
s = s.replace(a, a + '  cmd.AddValue("vbfWidth", "VBF/VBVA pipe width (m)", vbfWidth);\n')
s = s.replace('"Width", DoubleValue(100.0));', '"Width", DoubleValue(vbfWidth));')
open(P,"w",encoding="utf-8").write(s)
print("vbfWidth CLI added")
