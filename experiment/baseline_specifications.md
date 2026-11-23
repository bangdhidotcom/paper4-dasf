# Baseline Specifications — Phase 7

**Topik:** UWSN-B-01: Depth-Adjustment Fallback Rule untuk Void Recovery UWSN 3D
**Tanggal:** 2026-10-28

---

## BASELINE PROTOCOLS (Wajib)

### 1. DBR (Depth-Based Routing) — Baseline Utama
**Sumber:** ns-3 built-in (`uan-routing-dbr.cc`)
**Deskripsi:** Greedy forwarding ke tetangga paling dangkal (`depth < current_depth`). No recovery.
**Parameter:**
- `HelloInterval` = 10s (default)
- `TxPower` = 0 dB re 1μPa (default)
- `Frequency` = 25 kHz (default)

**Pseudo-code:**
```
FUNCTION RouteOutput(packet, interface):
    candidates = neighbors WHERE depth < my_depth
    IF candidates.empty(): DROP
    next_hop = argmin(candidates.depth)
    forward(packet, next_hop)
```

### 2. DBR-DAF (Proposed) — Our Implementation
**Deskripsi:** DBR + Depth-Adjustment Fallback Rule
**Parameter Tambahan:**
- `DeltaDepth` = 15m (default, sweep: 5,10,15,20,30,50m)
- `MaxDepth` = 1000m

**Pseudo-code:**
```
FUNCTION RouteOutput(packet, interface):
    // Greedy
    candidates = neighbors WHERE depth < my_depth
    IF !candidates.empty():
        RETURN argmin(candidates.depth)
    
    // Fallback (VOID)
    fallback = neighbors WHERE depth < my_depth + DeltaDepth
    IF !fallback.empty():
        RETURN argmin(fallback.depth)
    
    // Stuck
    DROP
```

### 3. VBF (Vector-Based Forwarding) — Recovery Baseline
**Sumber:** ns-3 built-in (`uan-routing-vbf.cc`)
**Deskripsi:** Forwarding berbasis vektor dari source ke sink. Node forward jika dalam radius `R` dari vektor. Recovery via multiple paths.
**Parameter:**
- `PipelineRadius` = 100m (default)
- `HelloInterval` = 10s
- **Butuh:** Location (x,y,z) — asumsi ideal GPS/acoustic positioning

### 4. HH-VBF (Hop-by-Hop VBF) — Improved VBF
**Sumber:** ns-3 built-in (`uan-routing-hhvbf.cc`)
**Deskripsi:** VBF tapi pipeline radius per-hop, bukan end-to-end. Pipelined forwarding.
**Parameter:**
- `HopPipelineRadius` = 100m
- **Butuh:** Location (x,y,z)

---

## BASELINE PROTOCOLS (Extended - Jika Waktu Memungkinkan)

### 5. GEDAR (Geographic Depth-Adaptive Routing)
**Sumber:** Custom implementation (referensi: PAPER-043 "Void Recovery in 3D Underwater Sensor Networks", IEEE TVT 2024)
**Deskripsi:** Vector-based forwarding dengan void escape mechanism. Node mendeteksi void via neighbor depth, lalu escape via vector adjustment.
**Key Features:**
- Void detection: no neighbor shallower
- Escape: adjust forwarding vector away from void
- **Butuh:** Location (x,y,z) + void state memory

**Implementation Scope (Minimal):**
- Void detection: `neighbors_shallower.empty()`
- Escape: `forward_vector += void_escape_vector`
- State: `in_void_mode` flag per packet

### 6. VAPR (Void-Aware Pressure Routing)
**Sumber:** Custom implementation (referensi: literatur void recovery UWSN)
**Deskripsi:** Pressure-based (depth) routing dengan void awareness. Mirip DBR tapi dengan recovery berbasis tekanan.
**Key Features:**
- Pressure routing (depth)
- Void avoidance via pressure gradient
- **Butuh:** Depth only (like DBR) + neighbor pressure history

---

## PERBANDINGAN BASELINE SUMMARY

| Protokol | Recovery | Location Butuh | Control Overhead | State | Complexity |
|---|---|---|---|---|---|
| **DBR** | ❌ Tidak | Depth only | Hello only | Stateless | O(deg) |
| **DBR-DAF** | ✅ Fallback Δ_depth | Depth only | Hello only | Stateless | O(deg) |
| **VBF** | ✅ Multiple paths | (x,y,z) | Hello + vector | Stateless | O(deg) |
| **HH-VBF** | ✅ Pipelined | (x,y,z) | Hello + vector | Stateless | O(deg) |
| **GEDAR** | ✅ Vector escape | (x,y,z) | Hello + void info | Stateful | O(deg + state) |
| **VAPR** | ✅ Pressure gradient | Depth only | Hello + history | Stateful | O(deg + history) |

---

## KONFIGURASI UMUM SEMUA BASELINE

| Parameter | Nilai | Catatan |
|---|---|---|
| **Frequency** | 25 kHz | Typical UWSN modem |
| **Tx Power** | 0 dB re 1μPa | 1 Watt approx |
| **Data Rate** | 10 kbps | Typical |
| **Packet Size** | 100 bytes | Sensor data + header |
| **Hello Interval** | 10s | Neighbor discovery |
| **Channel Model** | Urick + Thorp | ns-3 default |
| **Noise Model** | Default (shipping + wind + thermal) | ns-3 default |
| **Propagation Speed** | 1500 m/s | Sound speed |

---

## VALIDASI BASELINE IMPLEMENTASI

### Unit Tests (Wajib Sebelum Eksperimen)
```python
# test_dbr_baseline.py
def test_dbr_greedy_works():
    # Setup: 3 nodes in line, depths [100, 50, 0]
    # Packet from depth 100 → should forward to 50 → 0
    assert path == [100, 50, 0]

def test_dbr_void_drops():
    # Setup: node at depth 100, no neighbors shallower
    # Packet should DROP
    assert dropped == True

# test_dbr_daf_fallback.py
def test_daf_fallback_activates():
    # Setup: node at 100, neighbor at 110 (deeper), Δ=15
    # Greedy fails, fallback should pick 110
    assert next_hop.depth == 110

def test_daf_no_loop():
    # Run 1000 random topologies, check no loops
    assert loop_count == 0

# test_vbf_works.py
def test_vbf_forwarding():
    # Nodes in pipeline radius should forward
    assert forwarded == True
```

### Verification Checklist
- [ ] DBR reproduces known results (PDR ~60-70% in void scenarios)
- [ ] VBF reproduces known results (PDR ~80-90%)
- [ ] HH-VBF > VBF in sparse networks
- [ ] DBR-DAF fallback triggers correctly at void boundary
- [ ] No regression in non-void scenarios (DBR-DAF ≈ DBR when no void)

---

## BASELINE CONFIGURATION FILES

### `configs/baseline_dbr.json`
```json
{
  "protocol": "DBR",
  "routing_params": {
    "HelloInterval": 10.0
  }
}
```

### `configs/baseline_dbr_daf.json`
```json
{
  "protocol": "DBR-DAF",
  "routing_params": {
    "HelloInterval": 10.0,
    "DeltaDepth": 15.0,
    "MaxDepth": 1000.0
  }
}
```

### `configs/baseline_vbf.json`
```json
{
  "protocol": "VBF",
  "routing_params": {
    "HelloInterval": 10.0,
    "PipelineRadius": 100.0
  }
}
```

### `configs/baseline_hhvbf.json`
```json
{
  "protocol": "HH-VBF",
  "routing_params": {
    "HelloInterval": 10.0,
    "HopPipelineRadius": 100.0
  }
}
```

---

## CATATAN IMPLEMENTASI GEDAR/VAPR (Opsional)

Jika waktu memungkinkan, implementasi minimal:

**GEDAR Minimal:**
```cpp
// Extend UanRoutingProtocol
// Add: bool m_inVoidMode; Vector m_escapeVector;
// In RouteOutput():
//   if (void_detected) { m_inVoidMode = true; compute_escape_vector(); }
//   if (m_inVoidMode) { forward along escape_vector; }
//   else { standard VBF forwarding; }
```

**VAPR Minimal:**
```cpp
// Extend DBR
// Add: map<neighbor_id, vector<depth_history>>
// In RouteOutput():
//   if (greedy_fails) {
//       // compute pressure gradient from history
//       // forward to neighbor with highest pressure gradient (toward surface)
//   }
```

**Decision Rule:** Implement GEDAR/VAPR HANYA jika Phase 8 timeline memungkinkan (target: minggu 3-4). Jika tidak, 4 baseline (DBR, DBR-DAF, VBF, HH-VBF) sudah sufficient untuk kontribusi ilmiah.