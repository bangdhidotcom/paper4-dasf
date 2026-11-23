#!/usr/bin/env python3
"""Bersihkan sisa method visited."""
import re
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
s = re.sub(r'\nvoid DASFHeader::AppendVisited\(uint16_t addr\) \{.*?\n\}\n', '\n', s, flags=re.S)
s = re.sub(r'\nbool DASFHeader::IsVisited\(uint16_t addr\) const \{.*?\n\}\n', '\n', s, flags=re.S)
open(P,"w",encoding="utf-8").write(s)
print("remaining removed")
