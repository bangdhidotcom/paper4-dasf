# Reproducibility Plan — Phase 7

**Topik:** UWSN-B-01: Depth-Adjustment Fallback Rule untuk Void Recovery UWSN 3D
**Tanggal:** 2026-10-28

---

## TUJUAN

Memastikan **setiap hasil eksperimen dapat direproduksi sepenuhnya** oleh peneliti independen menggunakan hanya artefak yang disediakan (kode, config, data, environment).

---

## ARTEFAK REPRODUCIBILITY

### 1. Source Code Repository
- **Location:** `E:\paper-4\research\implementation\src\ns3-uan-dbr-daf\`
- **Contents:**
  - `model/uan-routing-dbr-daf.cc/h` — DBR-DAF implementation
  - `helper/uan-routing-dbr-daf-helper.cc/h` — ns-3 helper
  - `wscript` — Build configuration
  - `examples/dbr-daf-void-scenario.cc` — Main experiment script
- **License:** GPLv2 (ns-3 compatible)
- **Version Control:** Git (commit hash recorded)

### 2. Configuration Files
- **Location:** `E:\paper-4\research\implementation\configs\`
- **Files:**
  - `base_config.json` — Common parameters
  - `scenario_*.json` — Per-scenario overrides
  - `baseline_*.json` — Per-protocol parameters
- **Format:** JSON (human-readable, machine-parseable)

### 3. Experiment Runner Scripts
- **Location:** `E:\paper-4\research\implementation\scripts\`
- **Files:**
  - `run_experiments.sh` — Main batch runner
  - `sweep_delta.sh` — Δ_depth sweep
  - `sweep_density.sh` — Density sweep
  - `sweep_void.sh` — Void size sweep
- **Features:**
  - Parallel execution (GNU parallel atau Python multiprocessing)
  - Automatic seed management
  - Progress logging
  - Error handling & retry

### 4. Analysis Pipeline
- **Location:** `E:\paper-4\research\implementation\src\analysis\`
- **Files:**
  - `analyze_results.py` — Statistical analysis (ANOVA, post-hoc, effect size)
  - `plot_figures.py` — Publication-ready figures
  - `generate_tables.py` — LaTeX tables
- **Input:** Raw trace files (`.tr`, `.pcap`, FlowMonitor XML)
- **Output:** Processed CSV, figures (PDF/PNG), tables (LaTeX)

### 5. Raw & Processed Data
- **Raw:** `E:\paper-4\research\results\raw\` — ns-3 trace files per run
- **Processed:** `E:\paper-4\research\results\processed\` — Aggregated CSV per scenario
- **Archival:** Zenodo DOI (setelah eksperimen selesai)

### 6. Environment Specification
- **Dockerfile:** `E:\paper-4\research\implementation\Dockerfile`
- **Base Image:** `ubuntu:22.04`
- **Dependencies:** ns-3.42, Python 3.10, required packages
- **Build Script:** `build_ns3.sh` — Automated ns-3 build dengan UAN module

---

## RANDOM SEED MANAGEMENT

### ns-3 RNG System
```cpp
// Di experiment script:
RngSeedManager::SetSeed(12345);        // Fixed global seed
RngSeedManager::SetRun(run_number);    // Varied per replication (1..30)
```

### Seed Mapping
| Run | RngRun | Purpose |
|---|---|---|
| 1-30 | 1-30 | Main experiment replications |
| 31-60 | 31-60 | Sensitivity analysis |
| 61-90 | 61-90 | Validation (loop freedom, channel sensitivity) |

### Seed Documentation
- File: `results/raw/SEED_MAPPING.csv`
- Columns: `RunID, Scenario, Protocol, RngRun, Timestamp, Status`

---

## STEP-BY-STEP REPRODUCTION GUIDE

### Prasyarat
1. **Hardware:** Linux (Ubuntu 22.04 recommended), 16+ GB RAM, 50+ GB disk
2. **Docker:** Docker Engine 24+ (optional, untuk containerized run)
3. **Time:** ~6-8 jam untuk full experiment (16-core)

### Opsi A: Docker (Recommended — Zero Config)
```bash
# 1. Clone repository
git clone <repo-url> paper-4
cd paper-4/research/implementation

# 2. Build Docker image (~15 menit)
docker build -t uwsn-dbr-daf .

# 3. Run experiments (~6 jam, 16-core)
docker run --rm -v $(pwd)/results:/app/results \
  uwsn-dbr-daf ./scripts/run_experiments.sh --cores 16

# 4. Analyze results
docker run --rm -v $(pwd)/results:/app/results \
  uwsn-dbr-daf python3 src/analysis/analyze_results.py
```

### Opsi B: Native Ubuntu (Manual)
```bash
# 1. Install dependencies
sudo apt update && sudo apt install -y \
  g++ python3 python3-dev cmake ninja-build \
  libboost-all-dev libsqlite3-dev libxml2-dev \
  python3-pip python3-venv

# 2. Setup Python env
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt  # scipy, statsmodels, matplotlib, etc.

# 3. Build ns-3.42 with UAN
./build_ns3.sh  # Downloads, patches, builds ns-3.42 (~30 menit)

# 4. Copy DBR-DAF module
cp -r src/ns3-uan-dbr-daf/* ns-3.42/src/uan/

# 5. Rebuild ns-3
cd ns-3.42 && ./ns3 build

# 6. Run experiments
cd ../
./scripts/run_experiments.sh --cores 16

# 7. Analyze
python3 src/analysis/analyze_results.py
```

---

## VALIDASI REPRODUCIBILITY (Self-Check)

### Checklist Otomatis (Dijalankan di CI/CD)
```yaml
# .github/workflows/reproducibility.yml
checks:
  - name: "Build ns-3 + DBR-DAF"
    run: ./build_ns3.sh && ./ns3 build
  
  - name: "Unit Tests"
    run: python3 -m pytest tests/ -v
  
  - name: "Sanity Run (1 seed, 1 scenario)"
    run: ./scripts/run_experiments.sh --quick-test
  
  - name: "Output Validation"
    run: |
      python3 -c "
      import pandas as pd
      df = pd.read_csv('results/processed/sanity_check.csv')
      assert df['PDR'].between(0, 100).all()
      assert df['Delay'].gt(0).all()
      print('Sanity check passed')
      "
```

### Manual Verification (Reviewer Checklist)
- [ ] Clone repo → build → run quick test → get expected output
- [ ] Check `SEED_MAPPING.csv` matches documented seeds
- [ ] Verify config files match paper parameters
- [ ] Run analysis script → generates identical tables/figures
- [ ] Compare key numbers (PDR DBR ~62%, DAF ~85%) dengan paper

---

## DATA ARCHIVAL & SHARING

### Zenodo Deposition (Post-Experiment)
1. **Package:** `results/raw/` + `results/processed/` + `configs/` + `src/`
2. **Metadata:**
   - Title: "Reproduction Package: Depth-Adjustment Fallback Rule for UWSN Void Recovery"
   - Authors: [Author names]
   - Description: "Full experimental data for [Paper Title]"
   - License: CC BY 4.0
   - Funding: [Grant info]
3. **DOI:** Recorded di paper (Data Availability Statement)

### Long-term Access
- **GitHub/GitLab:** Source code permanen
- **Zenodo:** Data permanen (DOI)
- **Paper:** Citation ke both

---

## COMMON REPRODUCTION ISSUES & SOLUTIONS

| Issue | Cause | Solution |
|---|---|---|
| **ns-3 build fails** | Missing dependencies | Use Docker; check `build_ns3.sh` logs |
| **Different PDR values** | RNG seed mismatch | Verify `RngRun` mapping; check ns-3 version |
| **Missing trace files** | Disk space / permission | Ensure output dir writable; check disk quota |
| **Python analysis fails** | Package version mismatch | Use `requirements.txt` pinned versions; Docker |
| **Out of memory** | Large trace files (500 nodes × 3600s) | Enable `FlowMonitor` only; disable PCAP; use ASCII trace |
| **Slow simulation** | Single-threaded | Use `--cores N` untuk parallel runs |

---

## VERSION TRACKING

| Artefak | Versioning |
|---|---|
| **ns-3** | Tag `ns-3.42` (immutable) |
| **DBR-DAF Code** | Git commit hash (e.g., `a1b2c3d`) |
| **Config Files** | Git tracked |
| **Analysis Scripts** | Git tracked |
| **Raw Data** | Zenodo version (v1.0, v1.1, ...) |
| **Docker Image** | Tag `uwsn-dbr-daf:v1.0` |

---

## CONTACT FOR REPRODUCTION SUPPORT

- **Email:** [corresponding author email]
- **GitHub Issues:** For technical reproduction issues
- **Response Time:** ≤ 2 business days

---

## STATEMENT FOR PAPER

> **Reproducibility:** All source code, configuration files, raw simulation traces, processed data, and analysis scripts are publicly available at [GitHub URL] and archived at Zenodo [DOI]. The ns-3.42 simulation environment is containerized via Docker [Docker Hub URL] for zero-configuration reproduction. Experiments use 30 independent random seeds per configuration; seed mapping is provided in `SEED_MAPPING.csv`. Statistical analysis follows the protocol in `metrics_and_statistics.md` with pre-registered analysis plan.