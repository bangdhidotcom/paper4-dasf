# Rencana Penelitian Eksekusi — Phase 7

**Topik:** UWSN-B-01: Depth-Adjustment Fallback Rule untuk Void Recovery UWSN 3D
**Tanggal:** 2026-10-28
**Versi:** 1.0

---

## 1. RUMUSAN MASALAH

**Masalah:** Pada UWSN 3D dengan distribusi node tidak merata, protokol greedy berbasis kedalaman (DBR) gagal saat packet mencapai *void region* (tidak ada tetangga lebih dangkal dalam range). Packet terhenti (*local minimum*), menyebabkan delivery ratio rendah.

**Pentingnya:** Void region adalah *primary bottleneck* UWSN geographic routing. DBR (standar de facto) tidak punya recovery mechanism. Recovery existing (VBF, HH-VBF, GEDAR, VAPR) butuh (x,y) location, planarization, boundary traversal — overhead tinggi, kompleks, tidak praktis untuk deployment besar.

---

## 2. RESEARCH QUESTIONS

| RQ | Pertanyaan |
|---|---|
| RQ1 | Apakah *depth-adjustment fallback rule* sederhana (`depth += Δ`) dapat mengurangi void encounters signifikan vs DBR greedy murni? |
| RQ2 | Bagaimana performa dibandingkan recovery kompleks (VBF, GEDAR) dalam delivery ratio, energy, delay, overhead? |
| RQ3 | Berapa nilai optimal Δ_depth untuk berbagai densitas node dan ukuran void? |
| RQ4 | Apakah mekanisme ini introducing loop/routing instability? |
| RQ5 | Bagaimana sensitivitas terhadap model kanal (Urick vs Thorp) dan noise? |

---

## 3. HIPOTESIS YANG DAPAT DITOLAK

| H | Hipotesis | Null Hypothesis (H₀) |
|---|---|---|
| H1 | Fallback rule meningkatkan delivery ratio ≥ 20% vs DBR pada skenario void tinggi | H₀: Delivery ratio tidak berbeda signifikan (p ≥ 0.05) |
| H2 | Fallback rule mencapai delivery ratio comparable dengan VBF/GEDAR tapi dengan overhead << | H₀: Overhead tidak berbeda signifikan vs recovery kompleks |
| H3 | Δ_depth = 10-20m optimal untuk densitas tipikal (1-5 node/km³) | H₀: Tidak ada Δ_depth yang konsisten optimal |
| H4 | Tidak introducing routing loop (loop-free guarantee) | H₀: Loop terjadi > 5% paket |

---

## 4. KONTRIBUSI YANG DIHARAPKAN

1. **Mekanisme Void Recovery Paling Sederhana** — O(1) decision, stateless, depth-only
2. **Perbandingan Adil vs Recovery Kompleks** — Baseline: DBR, VBF, HH-VBF, GEDAR, VAPR
3. **Analisis Sensitivitas Δ_depth** — Guidelines praktis untuk deployment
4. **Loop-Free Proof** — Formal argument + empirical validation
5. **Open-Source Implementation** — ns-3 UAN module reproducible

---

## 5. ASUMSI & BATASAN

| Asumsi | Justifikasi |
|---|---|
| Node punya depth sensor (pressure sensor) | Standar di modem akustik komersial (WHOI, Teledyne, EvoLogics) |
| Node TAHU kedalaman sendiri, TIDAK butuh (x,y) | DBR assumption; GPS tidak bekerja underwater |
| Kanal akustik: Urick path loss + Thorp absorption | Model standar ns-3 UAN, divalidasi PAPER-064 |
| Noise: Ambient noise (shipping, wind, thermal) | ns-3 UAN default |
| Node static (tidak mobilitas) | Phase 1: static; mobilitas future work |
| Single sink di surface (depth=0) | Arsitektur UWSN standar |
| Packet generation: CBR (periodik) + event-driven | Representatif monitoring lingkungan |
| No MAC layer contention (ideal MAC) / UnetStack MAC | Phase 1: ideal MAC; Phase 2: UnetStack MAC |

**Batasan:**
- Tidak handle mobilitas node (arus air) — future work
- Tidak handle multiple sink — single sink surface
- Tidak handle energy harvesting — battery only
- Simulasi only — no sea trial

---

## 6. DEFINISI FORMAL

### Sistem Model
- **Jaringan:** G = (V, E), V = {sensor nodes} ∪ {sink}, |V| = N
- **Posisi:** Setiap node v memiliki kedalaman `depth[v] ∈ [0, MAX_DEPTH]`, horizontal position `(x,y)` unknown to protocol
- **Sink:** `depth[sink] = 0`, posisi surface
- **Transmission Range:** R (horizontal), asumsi symmetric
- **Tetangga:** `N(v) = {u ∈ V | distance(u,v) ≤ R}`

### DBR Greedy (Baseline)
```
next_hop(v) = argmin_{u ∈ N(v) ∧ depth[u] < depth[v]} depth[u]
IF no such u: DROP (void encountered)
```

### Proposed: DBR + Depth-Adjustment Fallback (DBR-DAF)
```
PARAMETER: Δ_depth > 0 (fallback depth increment)

FUNCTION select_next_hop(v, packet):
    // Greedy phase
    candidates = {u ∈ N(v) | depth[u] < depth[v]}
    IF candidates ≠ ∅:
        RETURN argmin_{u∈candidates} depth[u]
    
    // VOID DETECTED → FALLBACK
    // Cari tetangga sedikit lebih dangkal (bukan strictly shallower)
    fallback_candidates = {u ∈ N(v) | depth[u] < depth[v] + Δ_depth}
    IF fallback_candidates ≠ ∅:
        RETURN argmin_{u∈fallback_candidates} depth[u]
    
    // STUCK: tidak ada tetangga dalam depth[v] + Δ_depth
    RETURN NULL  // Drop packet
```

### Loop-Free Argument
- **Lemma:** Setiap forward step, `depth[next_hop] < depth[current] + Δ_depth`
- **Kasus Greedy:** `depth[next] < depth[current]` → strictly decreasing
- **Kasus Fallback:** `depth[next] < depth[current] + Δ_depth` → bisa naik tapi bounded
- **Potential Function:** `Φ(v) = depth[v] + k × hop_count_to_sink(v)` untuk k > Δ_depth
- **Proof Sketch:** Dalam fallback, depth naik ≤ Δ_depth, tapi hop_count berkurang (mendekati sink horizontal). Dengan k cukup besar, Φ strictly decreasing → no loop.

---

## 7. PSEUDOCODE LENGKAP

```python
# DBR-DAF Forwarding Decision
# Dipanggil di setiap node saat menerima packet untuk diforward

PARAMS:
    Δ_depth = 15.0  # meter (akan di-sweep: 5, 10, 15, 20, 30, 50)
    MAX_DEPTH = 1000.0  # meter

STATE per node:
    depth: float           # dari pressure sensor
    neighbors: List[Node]  # 1-hop neighbors (dari beacon/hello)
    # neighbor: {id, depth, last_seen, link_quality}

FUNCTION get_shallower_neighbors(node):
    RETURN [n for n in node.neighbors if n.depth < node.depth]

FUNCTION get_fallback_neighbors(node, Δ):
    RETURN [n for n in node.neighbors if n.depth < node.depth + Δ]

FUNCTION select_next_hop(node, packet, Δ_depth):
    # Phase 1: Greedy (standard DBR)
    greedy_candidates = get_shallower_neighbors(node)
    IF greedy_candidates:
        # Tie-break: pilih yang paling dangkal (atau best link quality)
        RETURN min(greedy_candidates, key=lambda n: n.depth)
    
    # Phase 2: Fallback (VOID DETECTED)
    fallback_candidates = get_fallback_neighbors(node, Δ_depth)
    IF fallback_candidates:
        # Pilih yang paling dangkal di antara fallback
        RETURN min(fallback_candidates, key=lambda n: n.depth)
    
    # Phase 3: Stuck - no neighbor within depth + Δ_depth
    RETURN None  # Packet dropped, trigger stats

# Packet header extension untuk statistik (opsional):
# packet.void_encounters += 1  # saat fallback triggered
# packet.fallback_used = True
```

---

## 8. ARSITEKTUR IMPLEMENTASI

### Simulator: **ns-3 UAN (Underwater Acoustic Network) Module**
- **Alasan:** 
  - Native UAN channel model (Urick/Thorp)
  - DBR implementation existing (`uan-routing-dbr.cc`)
  - Extensible untuk custom routing protocol
  - Reproducible, open-source, widely used
  - Paper PAPER-063 confirm ns-3 UAN best for protocol evaluation

### Alternative: **UnetStack** (jika ns-3 UAN DBR implementation tidak memadai)
- Java/Groovy based, high-fidelity PHY
- Lebih realistis tapi learning curve steeper

### Struktur Kode (ns-3):
```
src/uan/
├── model/
│   ├── uan-routing-dbr.cc/h          # Existing DBR (baseline)
│   ├── uan-routing-dbr-daf.cc/h      # **NEW: DBR-DAF implementation**
│   ├── uan-routing-vbf.cc/h          # VBF baseline
│   ├── uan-routing-hhvbf.cc/h        # HH-VBF baseline
│   └── uan-routing-gedar.cc/h        # GEDAR baseline (jika ada)
├── helper/
│   └── uan-routing-helper.cc         # Register protocols
└── examples/
    └── dbr-daf-void-scenario.cc      # **NEW: Experiment script**
```

### Integrasi dengan ns-3:
1. Extend `UanRoutingProtocol` base class
2. Implement `RouteOutput()` + `NotifyAddAddress()` + `Recv()`
3. Add `Δ_depth` attribute (Config::SetDefault)
4. Add trace sources: `VoidEncountered`, `FallbackUsed`, `PacketDroppedVoid`

---

## 9. STRUKTUR REPOSITORY

```
E:\paper-4\research\implementation\
├── README.md
├── configs/
│   ├── base_config.json              # Common simulation params
│   ├── scenario_dense_void.json      # High void probability
│   ├── scenario_sparse_void.json     # Low void probability
│   ├── scenario_variable_density.json # Density sweep
│   └── scenario_variable_delta.json  # Δ_depth sweep
├── src/
│   ├── ns3-uan-dbr-daf/              # ns-3 module (copy to ns-3 src/uan/)
│   │   ├── model/
│   │   │   ├── uan-routing-dbr-daf.cc
│   │   │   └── uan-routing-dbr-daf.h
│   │   ├── helper/
│   │   │   └── uan-routing-dbr-daf-helper.cc
│   │   └── wscript                   # ns-3 build config
│   └── analysis/
│       ├── analyze_results.py        # Statistical analysis
│       ├── plot_figures.py           # Generate figures
│       └── generate_tables.py        # Generate LaTeX tables
├── tests/
│   ├── test_dbr_daf_unit.py          # Unit tests
│   ├── test_loop_freedom.py          # Loop detection test
│   └── test_void_detection.py        # Void detection accuracy
├── scripts/
│   ├── run_experiments.sh            # Batch runner
│   ├── sweep_delta.sh                # Δ_depth sweep
│   └── sweep_density.sh              # Density sweep
└── results/
    ├── raw/                          # ns-3 trace files (.pcap, .tr)
    ├── processed/                    # CSV aggregated
    ├── tables/                       # LaTeX tables
    └── figures/                      # PDF/PNG plots
```

---

## 10. PILIHAN SIMULATOR & JUSTIFIKASI

| Kriteria | ns-3 UAN | UnetStack | Keputusan |
|---|---|---|---|
| DBR baseline existing | ✅ Ya | ✅ Ya (via fjage) | ns-3 |
| Channel model Urick/Thorp | ✅ Built-in | ✅ Built-in | Sama |
| Custom routing protocol | ✅ C++ inheritance | ✅ Java/Groovy | ns-3 (familiar) |
| Large-scale simulation | ✅ Efficient | ⚠️ Slower | ns-3 |
| Reproducibility | ✅ High | ✅ High | Sama |
| Learning curve | Medium | High | ns-3 |
| Paper PAPER-063 rekomendasi | "Best for protocol" | "Best for PHY" | ns-3 |

**Keputusan: ns-3 UAN** — Primary. UnetStack untuk validasi silang (cross-validation) jika budget waktu memungkinkan.

---

## 11. DATASET / GENERATOR SKENARIO

### Topology Generator (Python + ns-3)
```python
# Parameter sweep:
N_nodes = [50, 100, 200, 500]           # Density sweep
area_xy = 2000 x 2000 m                 # Horizontal area
depth_range = [0, 1000] m               # Vertical
void_regions = [cylinders, spheres, irregular]  # Void shapes
Δ_depth = [5, 10, 15, 20, 30, 50] m     # Parameter sweep
```

### Void Region Generation
- **Regular void:** Silinder vertikal (radius 200-500m) tanpa node
- **Irregular void:** Perlin noise untuk shape natural
- **Multiple voids:** 2-5 void regions per scenario

### Traffic Model
- **CBR:** Setiap node kirim 1 packet/menit ke sink (monitoring periodik)
- **Event-driven:** 10% node trigger event acak (burst 10 packet)
- **Packet size:** 100 bytes (typical sensor data + header)
- **Simulation time:** 3600s (1 jam simulasi)

---

## 12. SKENARIO EKSPERIMEN

### Eksperimen Utama (Main Comparison)
| Skenario | Deskripsi | Variabel |
|---|---|---|
| **S1: Baseline Comparison** | DBR vs DBR-DAF vs VBF vs HH-VBF vs GEDAR | Protocol (5 levels) |
| **S2: Δ_depth Sweep** | DBR-DAF dengan Δ = 5,10,15,20,30,50m | Δ_depth (6 levels) |
| **S3: Density Sweep** | N = 50,100,200,500 nodes (fixed area) | Density (4 levels) |
| **S4: Void Size Sweep** | Void radius 100,200,300,500m | Void size (4 levels) |
| **S5: Traffic Load Sweep** | CBR interval 10s, 30s, 60s, 300s | Load (4 levels) |

### Eksperimen Validasi (Validation)
| Skenario | Tujuan |
|---|---|
| **V1: Loop Freedom** | 10,000 runs, cek loop detection |
| **V2: Channel Model Sensitivity** | Urick vs Thorp vs Bellhop (jika tersedia) |
| **V3: MAC Layer Impact** | Ideal MAC vs UnetStack MAC (CSMA/ALOHA) |
| **V4: Cross-Validator UnetStack** | Replicate S1 di UnetStack (subset) |

---

## 13. BASELINE & ALASAN PEMILIHAN

| Baseline | Singkatan | Alasan Pemilihan | ns-3 Status |
|---|---|---|---|
| **DBR (Depth-Based Routing)** | DBR | Standar greedy depth-only, no recovery | ✅ Built-in |
| **DBR-DAF (Proposed)** | DBR-DAF | **Our proposal** | ✅ New impl |
| **VBF (Vector-Based Forwarding)** | VBF | Recovery berbasis vector, butuh location | ✅ Built-in |
| **HH-VBF (Hop-by-Hop VBF)** | HH-VBF | VBF improved, pipelined | ✅ Built-in |
| **GEDAR (Geographic Depth-Adaptive Routing)** | GEDAR | Void recovery state-of-art | ⚠️ Custom impl needed |
| **VAPR (Void-Aware Pressure Routing)** | VAPR | Pressure-based recovery | ⚠️ Custom impl needed |

**Minimum Baseline (Wajib):** DBR, DBR-DAF, VBF, HH-VBF (4 protokol)
**Extended Baseline (Jika Waktu):** GEDAR, VAPR

---

## 14. METRIK

| Kategori | Metrik | Satuan | Method |
|---|---|---|---|
| **Primary** | Packet Delivery Ratio (PDR) | % | Count received / sent |
| **Primary** | Energy per Delivered Packet | J/bit | Σ(Tx+Rx+Idle) / delivered bits |
| **Primary** | End-to-End Delay | s | Timestamp sink - timestamp source |
| **Secondary** | Void Encounter Rate | % | Void encounters / total hops |
| **Secondary** | Fallback Usage Rate | % | Fallback hops / total hops |
| **Secondary** | Control Overhead | packets/s | Routing packets / sec |
| **Secondary** | Path Stretch | ratio | Actual hops / optimal hops |
| **Secondary** | Loop Occurrence | count | Detected loops per run |

---

## 15. PROTOKOL STATISTIK

### Random Seeds & Replications
- **Seeds:** 30 seeds per konfigurasi (RNG run number: 1..30)
- **Justification:** Central Limit Theorem; 30 samples ≈ normal distribution untuk CI 95%
- **Total Runs:** 5 protocols × 6 Δ × 4 density × 4 void × 30 seeds = **14,400 runs** (main)
- **Parallelization:** ns-3 supports OpenMP; jalankan di 16-core → ~6 jam

### Statistical Analysis
| Analisis | Metode | Tools |
|---|---|---|
| Perbandingan multi-group | One-way ANOVA (normal) / Kruskal-Wallis (non-normal) | SciPy stats |
| Post-hoc pairwise | Tukey HSD (ANOVA) / Dunn-Bonferroni (KW) | statsmodels |
| Effect size | Cohen's d (pairwise) / η² (ANOVA) | custom |
| Confidence Interval | 95% CI bootstrap (10,000 resample) | SciPy bootstrap |
| Sensitivity analysis | Sobol indices (Δ_depth, density, void size) | SALib |
| Loop freedom verification | Automated loop detection per trace | custom script |

### Significance Level
- **α = 0.05** (standard)
- **Bonferroni correction** untuk multiple comparisons
- **Report:** p-value, effect size, 95% CI, power analysis

---

## 16. ANALISIS KOMPLEKSITAS

| Operasi | DBR | DBR-DAF | VBF | HH-VBF | GEDAR |
|---|---|---|---|---|---|
| **Per-hop computation** | O(deg) | O(deg) | O(deg) | O(deg) | O(deg + void_state) |
| **Memory per node** | O(deg) | O(deg) | O(deg) | O(deg) | O(deg + void_map) |
| **Control packets** | Hello only | Hello only | Hello + vector | Hello + vector | Hello + void_info |
| **Location required** | No (depth only) | No (depth only) | Yes (x,y,z) | Yes (x,y,z) | Yes (x,y,z) |

**DBR-DAF Complexity:** Identik DBR — **O(deg)** time, **O(deg)** space, **no extra control packets**

---

## 17. EKSPERIMEN SENSITIVITAS

| Parameter | Range | Steps | Metric Output |
|---|---|---|---|
| Δ_depth | 5, 10, 15, 20, 30, 50 m | 6 | PDR, Energy, Delay, Loop count |
| Node Density | 50, 100, 200, 500 | 4 | PDR, Void rate, Fallback rate |
| Void Radius | 100, 200, 300, 500 m | 4 | PDR, Path stretch |
| Transmission Range | 500, 750, 1000 m | 3 | PDR, Connectivity |
| Packet Rate | 1/10s, 1/30s, 1/60s, 1/300s | 4 | Delay, Energy, Collision |

---

## 18. ABLASI STUDI

| Variant | Deskripsi | Tujuan |
|---|---|---|
| **DBR-DAF-Full** | Greedy + Fallback (Δ_depth=15) | Full proposal |
| **DBR-DAF-GreedyOnly** | Fallback disabled (Δ_depth=0) | Baseline DBR (verifikasi impl) |
| **DBR-DAF-NoTieBreak** | Random shallower (no min-depth) | Tie-break importance |
| **DBR-DAF-LargeDelta** | Δ_depth=100 (always fallback) | Extreme case |

---

## 19. REPRODUKSI

| Item | Detail |
|---|---|
| **ns-3 Version** | ns-3.42 (LTS) atau ns-3.43 |
| **UAN Module** | Built-in ns-3.42+ |
| **Random Seeds** | Documented di CSV hasil |
| **Config Files** | JSON di `configs/` |
| **Run Scripts** | `scripts/run_experiments.sh` |
| **Analysis Scripts** | Python 3.10+, SciPy, statsmodels, SALib, matplotlib |
| **Environment** | Dockerfile provided (Ubuntu 22.04 + ns-3.42) |
| **Data Archive** | Zenodo DOI untuk raw results |

---

## 20. KRITERIA SUKSES & GAGAL

| Kriteria | Sukses | Gagal (Revisi/Gugur) |
|---|---|---|
| **H1: PDR improvement** | DBR-DAF ≥ DBR + 20% (p<0.05, effect size >0.5) | Tidak signifikan → revisi Δ_depth atau gugur |
| **H2: Competitive vs VBF** | PDR DBR-DAF ≥ 90% PDR VBF, Energy < VBF | Jauh di bawah VBF → gugur |
| **H3: Optimal Δ_depth** | Ada Δ* konsisten optimal across density | Tidak konsisten → revisi mekanisme |
| **H4: Loop-free** | 0 loops di 10,000 runs | Loop > 0 → fix mekanisme / gugur |
| **Overhead** | Control packets = DBR (hello only) | Overhead > DBR signifikan → revisi |

---

## 21. RENCANA KOMPUTASI

| Tahap | Estimasi Waktu | Resource |
|---|---|---|
| Implementasi DBR-DAF di ns-3 | 2 minggu | 1 developer |
| Unit tests & validation | 1 minggu | 1 developer |
| Baseline implementation (GEDAR/VAPR jika needed) | 2 minggu | 1 developer |
| Eksperimen utama (14,400 runs) | 3-4 minggu | 16-core server |
| Cross-validation UnetStack | 2 minggu | Optional |
| Analisis statistik & plotting | 1 minggu | 1 analyst |
| **Total** | **9-11 minggu** | |

---

## 22. TARGET JURNAL & VERIFIKASI KUARTIL

| Jurnal | Kategori (JCR 2023) | Quartile | SJR (Scimago 2023) | Quartile | Fit |
|---|---|---|---|---|---|
| **IEEE JOE** | Ocean Engineering | **Q1** | Ocean Engineering | **Q1** | **BEST FIT** — UWSN core scope |
| IEEE TVT | Transportation | **Q1** | Telecommunications | **Q1** | Good — vehicular/mobile networks |
| IEEE TWC | Engineering, Electrical | **Q1** | Computer Networks | **Q1** | Good — wireless comms |
| Ad Hoc Networks (Elsevier) | Computer Networks | **Q1** | Computer Networks | **Q1** | Good — routing protocols |
| IEEE IoT-J | Engineering, Electrical | **Q1** | Telecommunications | **Q1** | OK — IoT underwater |

**Target Utama: IEEE Journal of Oceanic Engineering (JOE)**
- Scope: "Underwater acoustic communications, networking, signal processing"
- Impact Factor (2023): 3.8
- Review time: ~3-4 bulan

---

## 23. RISIKO PENOLAKAN & MITIGASI

| Risiko | Probabilitas | Mitigasi |
|---|---|---|
| "Terlalu sederhana, kontribusi minor" | Medium | Strong framing: *simplicity as virtue*; soalannya *why complex recovery needed if simple works?* |
| "Baseline tidak lengkap (no GEDAR/VAPR)" | Low | Implement minimal GEDAR; cite PAPER-043/047 sebagai representative |
| "Tidak handle mobilitas" | Medium | Explicit limitation statement; future work section |
| "Model kanal tidak realistis" | Low | Gunakan Urick+Thorp; cite PAPER-064 calibration; sensitivity analysis |
| "Evaluasi hanya simulasi" | Medium | Standard di UWSN (PAPER-063); sea trial tidak feasible untuk PhD/grant |
| "Statistical rigor insufficient" | Low | Follow protocol: 30 seeds, ANOVA, effect size, CI, power analysis |

---

## 24. CHECKPOINT PHASE 7

**Siap ke Phase 8 (Implementasi) jika:**
- [x] Experiment protocol finalized
- [x] Simulator justified
- [x] Baseline specified
- [x] Metrics & statistics defined
- [x] Reproducibility plan ready
- [x] Repository structure defined
- [ ] **Final literature sweep** (1 minggu sebelum coding)
- [ ] **ns-3 environment setup & tested** (compile + run DBR baseline)

---

**Status:** **PHASE 7 COMPLETE — READY FOR PHASE 8 IMPLEMENTATION**