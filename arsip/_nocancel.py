#!/usr/bin/env python3
"""Ablasi: matikan CHECK 4 cancellation di ProcessFallbackPacket.
Simpan backup dulu."""
import shutil, re
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
shutil.copy2(P, P + ".precancel")
s = open(P, encoding="utf-8").read()
start = s.index("  // --- CHECK 4: Cancellation + purge (collision avoidance) ---")
end = s.index("  // --- CHECK 5: Duplicate detection ---", start)
s = s[:start] + "  // CHECK 4 disabled (ablation): spurious fallback cancelled healthy normal forwards.\n" + s[end:]
open(P, "w", encoding="utf-8").write(s)
print("cancellation disabled")
