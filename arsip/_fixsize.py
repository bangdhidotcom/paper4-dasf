#!/usr/bin/env python3
"""Perbaiki double-count ukuran paket di jalur forward DASF.

Bug: setelah RemoveHeader(ash), objek `ash` masih membawa m_size = ukuran frame
hop SEBELUMNYA. Menambahkan ash.GetSize() ke ukuran baru membuat frame tumbuh
tiap hop (100 -> 160 -> 320 -> 480), sehingga txTime membengkak, kanal sibuk
lebih lama, dan tabrakan naik. DBR tidak melakukan ini:
    ash.SetSize(p->GetSize() + dbrh.GetSerializedSize());
Referensi: aqua-sim-routing-dbr.cc:1266
"""
P = "/home/xsar/ns-3.42/src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc"
s = open(P, encoding="utf-8").read()

# 1. Verifikasi bahwa RemoveHeader terjadi sebelum perhitungan ukuran.
old1 = """    uint32_t recSize = pkt->GetSize() +
                       dbrDafHeader.GetSerializedSize() + ash.GetSize();"""
new1 = """    // Payload + DASF header only, exactly as DBR does (dbr.cc: ash.SetSize(
    // p->GetSize() + dbrh.GetSerializedSize())). `ash` here still carries the
    // PREVIOUS hop's frame size, so adding ash.GetSize() inflated the frame every
    // hop (100 -> 160 -> 320 -> 480 B) and the tx time with it.
    uint32_t recSize = pkt->GetSize() + dbrDafHeader.GetSerializedSize();"""

old2 = """  uint32_t newPktSize = pkt->GetSize() +
                        dbrDafHeader.GetSerializedSize() + ash.GetSize();"""
new2 = """  // Payload + DASF header only. See the note in the fallback entry above: `ash`
  // still holds the previous hop's m_size, so including it inflated the frame.
  uint32_t newPktSize = pkt->GetSize() + dbrDafHeader.GetSerializedSize();"""

old3 = """  uint32_t newPktSize = packet->GetSize() +
                        dbrDafHeader.GetSerializedSize() + ash.GetSize();"""
new3 = """  // Payload + DASF header only (same double-count fix as the normal-mode hops).
  uint32_t newPktSize = packet->GetSize() + dbrDafHeader.GetSerializedSize();"""

for name, old, new in (("recSize", old1, new1),
                       ("newPktSize/pkt", old2, new2),
                       ("newPktSize/packet", old3, new3)):
    n = s.count(old)
    print(f"{name}: found {n}")
    if n != 1:
        raise SystemExit(f"ABORT: expected exactly 1 match for {name}, got {n}")
    s = s.replace(old, new)

open(P, "w", encoding="utf-8").write(s)
print("patched OK")
