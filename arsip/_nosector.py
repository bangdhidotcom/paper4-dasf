#!/usr/bin/env python3
"""Fallback: sektor jadi prioritas delay, bukan filter keras."""
import shutil, re
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
shutil.copy2(P, P + ".presector")
s = open(P, encoding="utf-8").read()
pat = re.compile(r'  if \(!inSector\) \{\n    NS_LOG_DEBUG\("DASF FALLBACK: outside void-exit sector, filtered out"\);\n    return;\n  \}')
print("found:", len(pat.findall(s)))
if len(pat.findall(s)) != 1:
    raise SystemExit("abort")
s = pat.sub('''  if (!inSector) {
    NS_LOG_DEBUG("DASF FALLBACK: outside void-exit sector (priority only)");
  }''', s)
open(P, "w", encoding="utf-8").write(s)
print("sector filter disabled")
