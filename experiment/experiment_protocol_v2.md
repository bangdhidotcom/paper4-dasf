# Experiment Protocol v2 (Gate 7 Compliant)

**Banner status:** dokumen ini adalah **rencana lama (2026-10-28)** untuk desain 5–11 protokol / 7.500–14.400 run; **bukan protokol final**. Protokol final = 4 protokol × 3 densitas × 3 void × 30 seed = 1080 run, lihat Bab III dan `REPRODUCE.md`. Angka contoh di dalam dokumen (mis. PDR 62,3%, 14.400 run) ilustratif/usang.

## 1. Design Overview
- **Paired design rationale:** To account for high variance inherent in underwater network topologies, we employ a paired design where each protocol (DBR, DBR-DAF, VBF, HH-VBF, VAPR) is evaluated using the exact same set of node positions (topology) and random seed for each replicate. This isolates the protocol performance from topological variations.
- **Mixed-effects model justification:** A mixed-effects model is used to account for fixed effects of experimental factors (Protocol, Density, VoidSize) while treating Topology and Seed as random effects, thus providing robust statistical power for comparing protocols.
- **Run count:** ~7,500 total (Tier 1-3: ~3,000, Ablation/Validation: ~4,500).

## 2. Factors & Levels (Table)

| Factor | Levels | Notes |
|--------|--------|-------|
| **Protocol** | DBR, VBF, HH-VBF, VAPR, DBR-DAF | 5 protocols |
| **Node Density** | 1, 2, 3, 4, 5 nodes/km³ | Tier 1 |
| **Void Size** | Small (200m), Medium (400m), Large (600m) radius | Tier 1 |
| **Δ_depth (DBR-DAF only)** | 5, 10, 15, 20, 25 m | Tier 2 |
| **Channel Model** | Urick (path loss), Thorp (absorption) | Tier 2 |
| **Traffic Load** | Low (1 pkt/10s), Med (1 pkt/5s), High (1 pkt/2s) | Tier 3 |

## 3. Paired Trial Structure
- **Topology generation:** Each trial uses a fixed random seed that determines node positions within the volume.
- **Protocol execution order:** Protocols are executed sequentially on the same topology to eliminate trial-to-trial variance in topology.
- **Output collection:** Standardized collection of ns-3 trace sources (PDR, Energy, Delay, Void Encounter, Overhead) for each protocol execution.

## 4. Run Count Breakdown
| Tier | Factor Combination | Runs | Calculation |
|------|-------------------|------|-------------|
| 1 | Density × Void × Protocol × Rep | 2,250 | 5×3×5×30 |
| 2 | Δ_depth × Channel × DBR-DAF × Rep | 300 | 5×2×1×30 |
| 3 | Traffic × Protocol × Rep | 450 | 3×5×30 |
| **Base Total** | | **3,000** | |
| Ablation/Validation | Additional runs | ~4,500 | Loop tests, energy traces, etc. |
| **Grand Total** | | **~7,500** | |

## 5. Statistical Analysis Plan
### 5.1 Mixed-Effects Model Specification
Fixed Effects: Protocol, Density, VoidSize, Protocol×Density, Protocol×VoidSize
Random Effects: Topology (intercept), Seed (intercept)
Response: PDR, Energy, Delay

### 5.2 Pairwise Comparisons
- DBR-DAF vs DBR (primary), DBR-DAF vs VBF, HH-VBF, VAPR using paired t-test or Wilcoxon signed-rank test.

### 5.3 Assumption Checks
- Residual normality (Shapiro-Wilk)
- Homoscedasticity (Levene's test)

### 5.4 Power Analysis
- 30 replicates ensure sufficient power (1-β > 0.8) for detecting medium effect sizes (d=0.5) in paired comparison.

## 6. Metrics & Collection
- PDR, Energy/pkt, Delay, Void Encounter Rate, Control Overhead.
- Per-packet CSV + aggregate JSON per trial.

## 7. Reproducibility
- Master seed management ensures topology generation consistency.
- Docker environment ensures dependency parity.
- YAML parameter configuration for experiment reproducibility.

## 8. Timeline Estimate
- ~7,500 total = ~62 hrs (parallelized across 8 cores = ~8 hrs).
