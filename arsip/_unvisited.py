#!/usr/bin/env python3
"""Revert L2-2 visited list."""
H = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
h = open(H, encoding="utf-8").read()
h = h.replace('''
  /** L2-2: last 5 relay addresses in FALLBACK mode. Prevents ping-pong between
   *  adjacent void-edge nodes. Zero entries mean "not visited". */
  void ResetVisited();
  void AppendVisited(uint16_t addr);
  bool IsVisited(uint16_t addr) const;
  static constexpr uint8_t VISITED_MAX = 5;
''', '\n')
h = h.replace('  uint16_t m_visited[VISITED_MAX];  // L2-2: 10 bytes, FALLBACK only\n','')
open(H,"w",encoding="utf-8").write(h)

s = open(P, encoding="utf-8").read()
s = s.replace("      m_nextHop(0) {\n  ResetVisited();\n}", "      m_nextHop(0) {}")
import re
s = re.sub(r'\nvoid DASFHeader::ResetVisited\(\) \{.*?\n\}\n', '\n', s, flags=re.S)
s = s.replace("       + VISITED_MAX * sizeof(uint16_t);   // L2-2: 10 bytes\n", ";\n")
# perbaiki baris size yang sekarang "sizeof(uint16_t)\n;\n" -> "sizeof(uint16_t);\n"
s = s.replace("       + sizeof(uint16_t)\n;\n", "       + sizeof(uint16_t);\n")
s = s.replace("  for (uint8_t k = 0; k < VISITED_MAX; ++k) i.WriteU16(m_visited[k]);\n","")
s = s.replace("  for (uint8_t k = 0; k < VISITED_MAX; ++k) m_visited[k] = i.ReadU16();\n","")
s = s.replace('''    dbrDafHeader.ResetVisited();
    dbrDafHeader.AppendVisited(
        static_cast<uint16_t>(AquaSimAddress::ConvertFrom(
            GetNetDevice()->GetAddress()).GetAsInt()));
''','')
s = re.sub(r'  // --- CHECK 2b \(L2-2\):.*?\n\n  // --- CHECK 3:', '  // --- CHECK 3:', s, flags=re.S)
s = s.replace("  dbrDafHeader.AppendVisited(myAddrVisited);\n","")
open(P,"w",encoding="utf-8").write(s)
print("L2-2 reverted")
