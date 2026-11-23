#!/usr/bin/env python3
"""P2: restore VBF/VBVA, prune IDBR/SDBR/DBR-SA/PDBR/QDBR."""
import os, shutil
ROOT = "/home/xsar/ns-3.42/src/aqua-sim-ng"
Q = "/home/xsar/_karantina_proto_20261117/model"
CM = f"{ROOT}/CMakeLists.txt"
HH = f"{ROOT}/examples/uwsn-microbench.cc"
shutil.copy2(CM, CM + ".prep2")
shutil.copy2(HH, HH + ".prep2")

# 1. restore VBF/VBVA
for f in ("aqua-sim-routing-vbf.cc","aqua-sim-routing-vbf.h",
          "aqua-sim-routing-vbva.cc","aqua-sim-routing-vbva.h"):
    shutil.copy2(f"{Q}/{f}", f"{ROOT}/model/{f}")

# 2. prune 5 protocols into quarantine
prune = []
for stem in ("idbr","sdbr","dbr-sa","pdbr","qdbr"):
    for ext in ("cc","h"):
        f = f"aqua-sim-routing-{stem}.{ext}"
        prune.append(f)
for f in prune:
    src = f"{ROOT}/model/{f}"
    if os.path.exists(src):
        shutil.move(src, f"{Q}/{f}")

# 3. CMakeLists
c = open(CM, encoding="utf-8").read()
for stem in ("idbr","sdbr","dbr-sa","pdbr","qdbr"):
    for ext in ("cc","h"):
        line = f"    model/aqua-sim-routing-{stem}.{ext}\n"
        if c.count(line) != 1: raise SystemExit(f"cmake line {line!r} count={c.count(line)}")
        c = c.replace(line, "")
anchor = "    model/aqua-sim-routing-dbr.cc\n"
if c.count(anchor) != 1: raise SystemExit(f"cmake cc anchor {c.count(anchor)}")
c = c.replace(anchor, "    model/aqua-sim-routing-vbf.cc\n    model/aqua-sim-routing-vbva.cc\n" + anchor)
anchor = "    model/aqua-sim-routing-dbr.h\n"
if c.count(anchor) != 1: raise SystemExit(f"cmake h anchor {c.count(anchor)}")
c = c.replace(anchor, "    model/aqua-sim-routing-vbf.h\n    model/aqua-sim-routing-vbva.h\n" + anchor)
open(CM,"w",encoding="utf-8").write(c)

# 4. harness
s = open(HH, encoding="utf-8").read()
old = '  cmd.AddValue("protocol", "Routing protocol (DBR, EEDBR, IDBR, SDBR, DBR-SA, PDBR, QDBR, DASF)", protocol);'
new = '  cmd.AddValue("protocol", "Routing protocol (DBR, EEDBR, VBF, VBVA, DASF)", protocol);'
if s.count(old) != 1: raise SystemExit(f"cli {s.count(old)}")
s = s.replace(old, new)

old = '''    {"IDBR", "ns3::AquaSimIDBR"},
    {"SDBR", "ns3::AquaSimSDBR"},
    {"DBR-SA", "ns3::AquaSimDBRSA"},
    {"PDBR", "ns3::AquaSimPDBR"},
    {"QDBR", "ns3::AquaSimQDBR"},
'''
new = '''    {"VBF", "ns3::AquaSimVBF"},
    {"VBVA", "ns3::AquaSimVBVA"},
'''
if s.count(old) != 1: raise SystemExit(f"map {s.count(old)}")
s = s.replace(old, new)

s = s.replace('''  // The protocol set is deliberately closed: DBR, EEDBR, IDBR, SDBR, DBR-SA,
  // PDBR, QDBR (comparators) + DASF (proposed). Anything else was removed from
  // the build so the experiment cannot silently drift to a different family.''',
'''  // Final comparator set: DBR, VBF, VBVA, EEDBR (baselines) + DASF (proposed).
  // Anything else was removed from the build so the experiment cannot drift.''')

old = '''  if (protocol == "DASF") {
    asHelper.SetRouting(protocolClass, "TargetPos", VectorValue(topo.sinks[0].position),
                        "ForwardProbabilityNormal", DoubleValue(pNormal),
                        "EnableFallback", BooleanValue(!noFallback));
  } else {
    // DBR, EEDBR, IDBR, SDBR, DBR-SA, PDBR, QDBR: plain greedy/depth protocols.
    // (Previously these fell through with NO routing installed and silently ran
    // the helper default AquaSimStaticRouting, which is why they delivered 0 packets.)
    asHelper.SetRouting(protocolClass);
  }'''
new = '''  if (protocol == "DASF") {
    asHelper.SetRouting(protocolClass, "TargetPos", VectorValue(topo.sinks[0].position),
                        "ForwardProbabilityNormal", DoubleValue(pNormal),
                        "EnableFallback", BooleanValue(!noFallback));
  } else if (protocol == "VBF") {
    asHelper.SetRouting(protocolClass, "TargetPos", VectorValue(topo.sinks[0].position),
                        "Width", DoubleValue(100.0));
  } else if (protocol == "VBVA") {
    asHelper.SetRouting(protocolClass, "Width", DoubleValue(100.0));
  } else {
    // DBR / EEDBR: plain greedy/depth protocols. Previously these fell through
    // with NO routing installed and silently ran AquaSimStaticRouting (0 PDR).
    asHelper.SetRouting(protocolClass);
  }'''
if s.count(old) != 1: raise SystemExit(f"setrouting {s.count(old)}")
s = s.replace(old, new)

old = '''  if (protocol == "DASF") {
    for (int i = 0; i < numSources + numRelays; ++i) {
      Ptr<AquaSimNetDevice> dev = DynamicCast<AquaSimNetDevice>(devices.Get(i));
      if (!dev || !dev->GetRouting()) continue;
      Ptr<AquaSimDASF> r = DynamicCast<AquaSimDASF>(dev->GetRouting());
      if (!r) continue;
      Ptr<Node> node = dev->GetNode();
      Ptr<MobilityModel> mob = node->GetObject<MobilityModel>();
      if (!mob) continue;
      Vector nodePos = mob->GetPosition();
      Vector bestSink = topo.sinks[0].position;
      double bestDist = std::numeric_limits<double>::max();
      for (size_t s = 0; s < topo.sinks.size(); ++s) {
        double d = sqrt(pow(nodePos.x - topo.sinks[s].position.x, 2) +
                        pow(nodePos.y - topo.sinks[s].position.y, 2) +
                        pow(nodePos.z - topo.sinks[s].position.z, 2));
        if (d < bestDist) { bestDist = d; bestSink = topo.sinks[s].position; }
      }
      r->SetTargetPos(bestSink);
    }
  }'''
new = '''  if (protocol == "DASF" || protocol == "VBF") {
    for (int i = 0; i < numSources + numRelays; ++i) {
      Ptr<AquaSimNetDevice> dev = DynamicCast<AquaSimNetDevice>(devices.Get(i));
      if (!dev || !dev->GetRouting()) continue;
      Ptr<Node> node = dev->GetNode();
      Ptr<MobilityModel> mob = node->GetObject<MobilityModel>();
      if (!mob) continue;
      Vector nodePos = mob->GetPosition();
      Vector bestSink = topo.sinks[0].position;
      double bestDist = std::numeric_limits<double>::max();
      for (size_t si = 0; si < topo.sinks.size(); ++si) {
        double d = sqrt(pow(nodePos.x - topo.sinks[si].position.x, 2) +
                        pow(nodePos.y - topo.sinks[si].position.y, 2) +
                        pow(nodePos.z - topo.sinks[si].position.z, 2));
        if (d < bestDist) { bestDist = d; bestSink = topo.sinks[si].position; }
      }
      if (protocol == "DASF") {
        Ptr<AquaSimDASF> r = DynamicCast<AquaSimDASF>(dev->GetRouting());
        if (r) r->SetTargetPos(bestSink);
      } else {
        Ptr<AquaSimVBF> r = DynamicCast<AquaSimVBF>(dev->GetRouting());
        if (r) r->SetTargetPos(bestSink);
      }
    }
  }'''
if s.count(old) != 1: raise SystemExit(f"targetpos {s.count(old)}")
s = s.replace(old, new)

s = s.replace('''  // Start neighbour discovery for EVERY protocol, through the base-class
  // virtual. Previously only DASF was started, so EEDBR/IDBR/SDBR/DBR-SA/PDBR/
  // QDBR never exchanged beacons and had an empty neighbour table.''',
'''  // Start neighbour discovery for EVERY protocol, through the base-class
  // virtual. Previously only DASF was started, so the other protocols had an
  // empty neighbour table and silently delivered 0 packets.''')

open(HH,"w",encoding="utf-8").write(s)
print("P2 applied: VBF/VBVA restored, 5 protocols pruned")
