#!/usr/bin/env python3
"""Ide 1: tambah state watch + timer konfirmasi overhearing di header."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.h"
s = open(P, encoding="utf-8").read()

# 1. Method declarations
old = '''  void ProcessFallbackPacket(Ptr<Packet> pkt);   // FALLBACK mode (filtered broadcast)
  void ProcessBeacon(Ptr<Packet> pkt);           // Beacon handler'''
new = '''  void ProcessFallbackPacket(Ptr<Packet> pkt);   // FALLBACK mode (filtered broadcast)
  void ProcessBeacon(Ptr<Packet> pkt);           // Beacon handler
  /** Ide 1: a dead-end is confirmed only after W seconds of silence from a
   *  shallower forwarder. W = maxT_hold + 2*(R_max/v_sound). */
  void EnterFallback(Ptr<Packet> pkt);           // convert DATA -> FALLBACK
  void VoidConfirmTimeout(Ptr<Packet> pkt);      // no overhear within W => void'''
if s.count(old) != 1:
    raise SystemExit(f"decl anchor {s.count(old)}")
s = s.replace(old, new)

# 2. State members
old = '''  std::map<uint32_t, EventId> m_scheduledForwards;  // pktId -> scheduled forward event
'''
new = '''  std::map<uint32_t, EventId> m_scheduledForwards;  // pktId -> scheduled forward event

  // --- Ide 1: implicit-overhearing void confirmation ---
  struct VoidWatch { double depth; Time started; };
  std::map<uint32_t, VoidWatch> m_voidWatch;      // pktId -> depth of would-be void node
  std::map<uint32_t, EventId> m_voidTimers;       // pktId -> confirmation timer
  static constexpr double DASF_SOUND_SPEED = 1500.0;  // m/s
'''
if s.count(old) != 1:
    raise SystemExit(f"state anchor {s.count(old)}")
s = s.replace(old, new)
open(P, "w", encoding="utf-8").write(s)
print("header patched")
