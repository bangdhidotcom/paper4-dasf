#!/usr/bin/env python3
"""Ganti blok CHECK 3..9 ProcessFallbackPacket dengan desain: sektor=filter,
T_hold(energi,posisi), cancel+purge."""
import io

P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

start = s.index("  // --- CHECK 3: Priority metrics (sector membership + detour), not filters ---")
endmark = "      packet, AquaSimAddress::GetBroadcast(), Seconds(0));\n}\n"
end = s.index(endmark, start) + len(endmark)

new = r'''  // --- CHECK 3: Receiver-side sectorisation = FILTER ---
  // The void node broadcast; every neighbour in range got a copy. Only the ones
  // whose position actually heads OUT of the void keep it. "Out of the void" is the
  // sink-facing cone around the sender: the void is exactly what the sender could
  // not get past, so any direction with sink progress is a way out, and a direction
  // without it falls back into the same hole.
  auto dist3 = [](const Vector &a, const Vector &b) {
    return sqrt(pow(a.x - b.x, 2) + pow(a.y - b.y, 2) + pow(a.z - b.z, 2));
  };
  const double dSenderSink = dist3(fwdPos, targetPos);
  const double dMeSink     = dist3(myPos, targetPos);
  const double dist        = dist3(myPos, fwdPos);

  Vector toSink(targetPos.x - myPos.x,
                targetPos.y - myPos.y,
                targetPos.z - myPos.z);
  Vector fromFwd(myPos.x - fwdPos.x,
                 myPos.y - fwdPos.y,
                 myPos.z - fwdPos.z);
  const double toSinkLen  = sqrt(toSink.x * toSink.x + toSink.y * toSink.y +
                                 toSink.z * toSink.z);
  const double fromFwdLen = sqrt(fromFwd.x * fromFwd.x + fromFwd.y * fromFwd.y +
                                 fromFwd.z * fromFwd.z);

  bool inSector = true;
  if (toSinkLen > 0.01 && fromFwdLen > 0.01) {
    double cosA = (toSink.x * fromFwd.x + toSink.y * fromFwd.y +
                   toSink.z * fromFwd.z) / (toSinkLen * fromFwdLen);
    cosA = std::max(-1.0, std::min(1.0, cosA));
    inSector = (cosA >= std::cos(params.halfSectorDeg * M_PI / 180.0));
  }

  if (!inSector) {
    NS_LOG_DEBUG("DASF FALLBACK: outside void-exit sector, filtered out");
    return;
  }

  // --- CHECK 4: Cancellation + purge (collision avoidance) ---
  // If this node already has a forward armed for this packet, another receiver has
  // already spoken: cancel the pending transmission and purge the packet, even
  // though the waiting time has not elapsed. Two transmitters on the same hop is
  // exactly the collision this removes.
  auto pendingIt = m_scheduledForwards.find(pktId);
  if (pendingIt != m_scheduledForwards.end()) {
    if (pendingIt->second.IsPending()) {
      pendingIt->second.Cancel();
    }
    m_scheduledForwards.erase(pendingIt);
    m_pktCache.insert(pktId);   // purge: never arm this packet again
    NS_LOG_DEBUG("DASF FALLBACK: another receiver already forwarding, cancelled");
    return;
  }

  // --- CHECK 5: Duplicate detection ---
  if (m_pktCache.count(pktId)) {
    NS_LOG_DEBUG("DASF FALLBACK: Duplicate, dropping");
    return;
  }

  // --- CHECK 6: Energy veto ---
  if (m_device && m_device->EnergyModel()) {
    double residualEnergy = m_device->EnergyModel()->GetEnergy();
    if (residualEnergy < m_minResidualEnergy) {
      NS_LOG_DEBUG("DASF FALLBACK: low energy, dropping");
      return;
    }
  }

  // Committed: remember this packet.
  m_pktCache.insert(pktId);

  // Update neighbour cache from the sender
  uint32_t srcInt = ash.GetSAddr().GetAsInt();
  uint32_t myAddrInt = AquaSimAddress::ConvertFrom(GetNetDevice()->GetAddress()).GetAsInt();
  if (srcInt != myAddrInt) {
    auto nit2 = m_neighborCache.find(srcInt);
    Time now = Simulator::Now();
    if (nit2 == m_neighborCache.end() || nit2->second.lastPktId != pktId) {
      NeighEntry entry;
      entry.pos       = dbrDafHeader.GetSrcPos();
      entry.depth     = -entry.pos.z;
      entry.lastHeard = now;
      entry.lastPktId = pktId;
      m_neighborCache[srcInt] = entry;
    } else {
      nit2->second.lastHeard = now;
    }
  }

  // Fallback flag on the end-to-end tag
  UwsnAppTag appTag;
  if (packet->PeekPacketTag(appTag)) {
    appTag.SetFallback(true);
    appTag.SetVoidDetected(true);
    packet->ReplacePacketTag(appTag);
  }

  // --- Prepare the recovery broadcast ---
  packet->RemoveHeader(ash);
  packet->RemoveHeader(dbrDafHeader);
  dbrDafHeader.SetFwdPos(myPos);
  dbrDafHeader.SetSenderDepth(myDepth);
  dbrDafHeader.SetNextHop(0);
  if (dbrDafHeader.GetRecoveryHops() > 0) {
    dbrDafHeader.SetRecoveryHops(static_cast<uint8_t>(dbrDafHeader.GetRecoveryHops() - 1));
  }

  ash.SetNumForwards(ash.GetNumForwards() + 1);
  ash.SetDirection(AquaSimHeader::DOWN);
  ash.SetNextHop(AquaSimAddress::GetBroadcast());

  uint32_t newPktSize = packet->GetSize() +
                        dbrDafHeader.GetSerializedSize() + ash.GetSize();
  ash.SetSize(newPktSize);
  if (m_device && m_device->GetPhy()) {
    ash.SetTxTime(m_device->GetPhy()->CalcTxTime(newPktSize));
  }

  packet->AddHeader(dbrDafHeader);
  packet->AddHeader(ash);

  AquaSimPtTag ptag;
  ptag.SetPacketType(AquaSimPtTag::PT_DBR);
  packet->RemovePacketTag(ptag);
  packet->AddPacketTag(ptag);

  // --- T_hold: position (outermost first) + residual energy (highest first) ---
  // Position term: how far past the sender this node already reaches toward the
  // sink. The outermost node is the one that gets out of the void, so it goes first.
  const double progress = std::max(0.0, std::min(1.0,
                             (dSenderSink - dMeSink) / DASF_MAX_RANGE));
  // Energy term: the fullest battery goes first, so the detour is paid by the node
  // best able to pay it.
  double eRatio = 1.0;
  if (m_device && m_device->EnergyModel()) {
    double e0 = m_device->EnergyModel()->GetInitialEnergy();
    if (e0 > 0.0) {
      eRatio = std::max(0.0, std::min(1.0, m_device->EnergyModel()->GetEnergy() / e0));
    }
  }

  double delay = DASF_T_HOLD_MAX * (0.5 * (1.0 - progress) + 0.5 * (1.0 - eRatio));
  delay += m_rand->GetValue(0.0, DASF_JITTER);
  delay = std::max(0.0005, delay);

  NS_LOG_INFO("DASF FALLBACK: armed T_hold=" << delay << "s (cls="
              << static_cast<uint32_t>(cls) << " progress=" << progress
              << " energy=" << eRatio << " dist=" << dist << ")");

  m_scheduledForwards[pktId] = Simulator::Schedule(Seconds(delay),
      &AquaSimRouting::SendDown, this,
      packet, AquaSimAddress::GetBroadcast(), Seconds(0));
}
'''

s = s[:start] + new + s[end:]
open(P, "w", encoding="utf-8").write(s)
print("fallback rewritten OK")
