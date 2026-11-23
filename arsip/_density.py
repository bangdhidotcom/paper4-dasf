#!/usr/bin/env python3
"""Ide 3: density-scaled jitter in DASF normal-mode holding time."""
import shutil
CC = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
H  = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
shutil.copy2(CC, CC + ".predensity")
shutil.copy2(H,  H  + ".predensity")

h = open(H, encoding="utf-8").read()
anchor = "  static constexpr double DASF_JITTER          = 0.005;  // tie-break jitter; must stay\n"
if h.count(anchor) != 1:
    raise SystemExit(f"header anchor {h.count(anchor)}")
h = h.replace(anchor, anchor +
    "  static constexpr double DASF_DENSITY_K       = 0.20;   // Ide 3: N*Ttx scale\n"
    "  static constexpr double DASF_DENSITY_W_MAX   = 0.50;   // Ide 3: window cap (s)\n")
open(H, "w", encoding="utf-8").write(h)

s = open(CC, encoding="utf-8").read()
old = '''  delay += m_rand->GetValue(0.0, DASF_JITTER);
  delay = std::max(0.001, delay);

  NS_LOG_INFO("DASF NORMAL: broadcast hop in " << delay << "s (depth=" << myDepth
              << " delta=" << delta_z << ")");
'''
new = '''  delay += m_rand->GetValue(0.0, DASF_JITTER);

  // --- Ide 3: Collision-aware density-scaled jitter ---
  // DASF_JITTER (5 ms) only breaks exact ties. With 8-12 in-range neighbours and
  // similar depth progress, several relays still transmit in the same T_tx slot.
  // Widen the random window with local neighbour count; cap it so delay stays
  // bounded. T_tx is ~0.128 s here (160 B @ 10 kbps), so kappa=0.2 gives W~0.31 s
  // at N=12 -- large enough to decorrelate, small enough not to dominate the hop.
  const int densityN = CountInRangeNeighbours();
  const double txTime = std::max(0.001, ash.GetTxTime().GetSeconds());
  const double wDensity = std::min(DASF_DENSITY_W_MAX,
                                   DASF_DENSITY_K * densityN * txTime);
  delay += m_rand->GetValue(0.0, wDensity);
  delay = std::max(0.001, delay);

  NS_LOG_INFO("DASF NORMAL: broadcast hop in " << delay << "s (depth=" << myDepth
              << " delta=" << delta_z << " N=" << densityN
              << " W=" << wDensity << ")");
'''
if s.count(old) != 1:
    raise SystemExit(f"cc anchor {s.count(old)}")
open(CC, "w", encoding="utf-8").write(s.replace(old, new))
print("Ide 3 density jitter applied")
