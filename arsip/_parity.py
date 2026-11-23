#!/usr/bin/env python3
"""Uji paritas: mode normal DASF dibuat identik DBR (drop duplikat, tanpa offset)."""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

old_start = s.index("  // --- CHECK 3: Shadow-zone suppression = DEMOTE, never delete ---")
old_end = s.index("  // --- CHECK 4: Energy-aware forwarding ---", old_start)
new = '''  // --- CHECK 3: Duplicate detection (DBR's ASPktCache::AccessPacket) ---
  // A node forwards a given packet at most once. DBR reaches the same effect with a
  // sorted deadline queue plus purge: the earliest copy is sent, every later copy of
  // the same packet is dropped, so one hop has one transmitter.
  if (m_pktCache.count(pktId)) {
    NS_LOG_DEBUG("DASF NORMAL: duplicate pktId=" << pktId << ", dropping");
    return;
  }
  m_pktCache.insert(pktId);

'''
s = s[:old_start] + new + s[old_end:]

# hapus offset prioritas supaya delay = 4*(1-dz/100)*0.2 persis DBR
old_delay = '''  double normDiff = std::min(1.0, delta_z / DASF_MAX_RANGE);
  double delay = DASF_MIN_BACKOFF + 4.0 * (1.0 - normDiff) * DASF_MAX_DELAY;
  if (!inSector) {
    delay += DASF_SECTOR_PENALTY;   // outside the sink-facing sector: go later
  }
  if (!pPriority) {
    delay += DASF_BACKUP_OFFSET;    // lost the draw: defer to a luckier copy
  }
  if (demoted) {
    delay += DASF_BACKUP_OFFSET;    // a better copy is already on its way
  }
  delay += m_rand->GetValue(0.0, DASF_JITTER);'''
new_delay = '''  double normDiff = std::min(1.0, delta_z / DASF_MAX_RANGE);
  double delay = DASF_MIN_BACKOFF + 4.0 * (1.0 - normDiff) * DASF_MAX_DELAY;
  delay += m_rand->GetValue(0.0, DASF_JITTER);'''
assert old_delay in s
s = s.replace(old_delay, new_delay)

# bersihkan variabel yang kini tak terpakai (peringatan -Werror)
s = s.replace('''  const bool pPriority = (!m_rand) || (m_rand->GetValue() <= m_forwardProbNormal);
''', '')
s = s.replace('''              << " delta=" << delta_z << " sector=" << inSector
              << " priority=" << pPriority << ")");''',
              '''              << " delta=" << delta_z << ")");''')
s = s.replace('    (void)inSector;\n', '')
# inSector masih dipakai log? kalau tidak, tandai terpakai
s = s.replace('''  bool inSector = true;
  {
    Vector toSink(m_targetPos.x - myPos.x''', '''  bool inSector = true;   // computed for logging/ablation only, not used in delay
  {
    Vector toSink(m_targetPos.x - myPos.x''')
open(P, "w", encoding="utf-8").write(s)
print("parity patch applied")
