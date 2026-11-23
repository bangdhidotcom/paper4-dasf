#!/usr/bin/env python3
"""L2-2: implementasi method + serialisasi visited list (anchor diperbaiki)."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

old = "      m_nextHop(0) {}"
new = "      m_nextHop(0) {\n  ResetVisited();\n}"
if s.count(old) != 1:
    raise SystemExit(f"ctor {s.count(old)}")
s = s.replace(old, new)

old = '''uint16_t DASFHeader::GetNextHop() const             { return m_nextHop; }
'''
new = '''uint16_t DASFHeader::GetNextHop() const             { return m_nextHop; }

void DASFHeader::ResetVisited() {
  for (uint8_t k = 0; k < VISITED_MAX; ++k) m_visited[k] = 0;
}
void DASFHeader::AppendVisited(uint16_t addr) {
  if (addr == 0) return;
  for (uint8_t k = 0; k + 1 < VISITED_MAX; ++k) m_visited[k] = m_visited[k + 1];
  m_visited[VISITED_MAX - 1] = addr;
}
bool DASFHeader::IsVisited(uint16_t addr) const {
  if (addr == 0) return false;
  for (uint8_t k = 0; k < VISITED_MAX; ++k) {
    if (m_visited[k] == addr) return true;
  }
  return false;
}
'''
if s.count(old) != 1:
    raise SystemExit(f"methods {s.count(old)}")
s = s.replace(old, new)

# size
old = '''       + sizeof(uint8_t)
       + sizeof(uint16_t);
}'''
new = '''       + sizeof(uint8_t)
       + sizeof(uint16_t)
       + VISITED_MAX * sizeof(uint16_t);   // L2-2: 10 bytes
}'''
if s.count(old) != 1:
    raise SystemExit(f"size {s.count(old)}")
s = s.replace(old, new)

old = '''  i.WriteU16(m_nextHop);
}'''
new = '''  i.WriteU16(m_nextHop);
  for (uint8_t k = 0; k < VISITED_MAX; ++k) i.WriteU16(m_visited[k]);
}'''
if s.count(old) != 1:
    raise SystemExit(f"serialize {s.count(old)}")
s = s.replace(old, new)

old = '''  m_nextHop        = i.ReadU16();
  return GetSerializedSize();'''
new = '''  m_nextHop        = i.ReadU16();
  for (uint8_t k = 0; k < VISITED_MAX; ++k) m_visited[k] = i.ReadU16();
  return GetSerializedSize();'''
if s.count(old) != 1:
    raise SystemExit(f"deserialize {s.count(old)}")
s = s.replace(old, new)
open(P,"w",encoding="utf-8").write(s)
print("visited methods + serialization added")
