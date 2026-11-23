#!/usr/bin/env python3
"""Pindahkan blok method IDE 1 ke top-level (sebelum ProcessFallbackPacket)."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
a = s.index("// ============================================================================\n// IDE 1: IMPLICIT OVERHEARING")
b = s.index("void AquaSimDASF::ProcessFallbackPacket", a)
block = s[a:b]
s = s[:a] + s[b:]
anchor = "void AquaSimDASF::ProcessFallbackPacket"
if s.count(anchor) != 1:
    raise SystemExit(f"anchor {s.count(anchor)}")
s = s.replace(anchor, block + anchor)
open(P,"w",encoding="utf-8").write(s)
print("moved", len(block), "bytes")
