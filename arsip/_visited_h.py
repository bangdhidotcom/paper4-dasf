#!/usr/bin/env python3
"""L2-2: visited-node list 5 alamat (10 byte) di DASFHeader."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
s = open(P, encoding="utf-8").read()

old = '''  void SetNextHop(uint16_t addr);
  uint16_t GetNextHop() const;
'''
new = '''  void SetNextHop(uint16_t addr);
  uint16_t GetNextHop() const;

  /** L2-2: last 5 relay addresses in FALLBACK mode. Prevents ping-pong between
   *  adjacent void-edge nodes. Zero entries mean "not visited". */
  void ResetVisited();
  void AppendVisited(uint16_t addr);
  bool IsVisited(uint16_t addr) const;
  static constexpr uint8_t VISITED_MAX = 5;
'''
if s.count(old) != 1:
    raise SystemExit(f"method anchor {s.count(old)}")
s = s.replace(old, new)

old2 = '''  uint16_t m_nextHop;     // designated forwarder for this hop (0 = any/broadcast)
};'''
new2 = '''  uint16_t m_nextHop;     // designated forwarder for this hop (0 = any/broadcast)
  uint16_t m_visited[VISITED_MAX];  // L2-2: 10 bytes, FALLBACK only
};'''
if s.count(old2) != 1:
    raise SystemExit(f"member anchor {s.count(old2)}")
s = s.replace(old2, new2)
open(P, "w", encoding="utf-8").write(s)
print("header visited fields added")
