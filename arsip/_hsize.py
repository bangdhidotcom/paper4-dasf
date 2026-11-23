#!/usr/bin/env python3
"""Hitung DASFHeader::GetSerializedSize persis dari sumber."""
import re
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()
m = re.search(r"uint32_t DASFHeader::GetSerializedSize\(\) const \{(.*?)\n\}", s, re.S)
body = m.group(1)
print(body)
terms = re.findall(r"(\d+) \* sizeof\((\w+)\)|sizeof\((\w+)\)", body)
total = 0
for mult, t1, t2 in terms:
    size = {"uint32_t": 4, "uint8_t": 1, "uint16_t": 2}
    if t1:
        total += int(mult) * size[t1]
    elif t2:
        total += size[t2]
print("TOTAL DASFHeader bytes =", total)
