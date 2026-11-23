# Simulator Justification — Phase 7

**Topik:** UWSN-B-01: Depth-Adjustment Fallback Rule untuk Void Recovery UWSN 3D
**Tanggal:** 2026-10-28

---

## KEUTAMAAN: ns-3 UAN (Primary)

### Alasan Pemilihan

| Kriteria | Penilaian | Bukti |
|---|---|---|
| **DBR Baseline Existing** | ✅ Built-in | `src/uan/model/uan-routing-dbr.cc` — standard DBR implementation |
| **Channel Model** | ✅ Urick + Thorp | `UanChannel` + `UanPropModelUrick` + `UanPropModelThorp` |
| **Custom Routing Protocol** | ✅ C++ Inheritance | Extend `UanRoutingProtocol` base class |
| **Large Scale Simulation** | ✅ Efficient | Discrete-event, optimized untuk 1000+ nodes |
| **Reproducibility** | ✅ High | Deterministic dengan fixed RNG seed |
| **Literature Validation** | ✅ PAPER-063 | "ns-3 UAN best for protocol evaluation" |
| **Community & Support** | ✅ Active | ns-3 mailing list, GitLab, extensive docs |

### ns-3 Version
- **Target:** ns-3.42 (LTS, released 2024) atau ns-3.43
- **UAN Module:** Included since ns-3.30, stable di 3.42+

### Implementation Effort
- **DBR-DAF:** ~500 lines C++ (extend DBR, add fallback logic)
- **GEDAR/VAPR (optional):** ~1000 lines each (custom impl)
- **Experiment Scripts:** Python + ns-3 Python bindings

---

## ALTERNATIF: UnetStack (Cross-Validation)

### Alasan Pertimbangan
| Kriteria | Penilaian |
|---|---|
| **PHY Fidelity** | ✅ Superior — realistic modem models (WHOI, Teledyne) |
| **MAC Protocols** | ✅ Rich — CSMA, ALOHA, TDMA, T-Lohi built-in |
| **Routing** | ✅ Fjage-based, flexible |
| **Learning Curve** | ⚠️ Steep — Java/Groovy, agent-based paradigm |
| **Scale** | ⚠️ Slower untuk 500+ nodes |
| **DBR Baseline** | ⚠️ Perlu implement sendiri (tidak built-in standard) |

### Role: Cross-Validation Only
- Replicate **S1 (Baseline Comparison)** subset di UnetStack
- Validate ns-3 results dengan higher-fidelity PHY/MAC
- Jika hasil konsisten → confidence tinggi
- Jika tidak → investigasi discrepancy

---

## LAINNYA (Evaluated & Rejected)

| Simulator | Alasan Reject |
|---|---|
| **Aqua-Sim** | ns-3 based tapi older version, less maintained |
| **OMNeT++ + MiXiM** | UWAN support limited, steep learning |
| **Custom Python Simulator** | Tidak validasi kanal akustik realistis |
| **MATLAB/Simulink** | Tidak scalable untuk 500 nodes, closed source |

---

## VALIDASI MODEL KANAL

### Model yang Digunakan
1. **Urick Path Loss:** `PL = 20*log10(r) + α(f)*r + A` (spreading + absorption + anomaly)
2. **Thorp Absorption:** `α(f) = 0.11*f²/(1+f²) + 44*f²/(4100+f²) + 2.75e-4*f² + 0.003` (dB/km)
3. **Ambient Noise:** `UanNoiseModelDefault` — shipping, wind, thermal, turbulence

### Kalibrasi (dari PAPER-064)
- PAPER-064: "Urick Channel Model Calibration for Shallow Water UWSN" — calibrated parameters match measurements <3dB error
- Kita gunakan parameter default ns-3 (validated by community)
- Sensitivity analysis: variasi ±20% absorption coefficient

---

## DUKUNGAN FENOMENA FISIK YANG DIBUTUHKAN

| Fenomena | ns-3 UAN Support | Catatan |
|---|---|---|
| **Propagation Delay** (1500 m/s) | ✅ `UanPropModel` delay calculation | Critical untuk void detection timing |
| **Path Loss & Absorption** | ✅ Urick + Thorp | Critical untuk range & connectivity |
| **Multipath** | ⚠️ Limited | `UanPropModelIdeal` only; no ray tracing. *Mitigasi: sensitivity analysis* |
| **Doppler Shift** | ❌ No | Not needed untuk static scenario |
| **Time-Varying Channel** | ❌ No | Static scenario assumption |
| **Transducer Beam Pattern** | ✅ `UanTransducer` | Omnidirectional default |

**Kesimpulan:** ns-3 UAN mendukung semua fenomena kritis untuk UWSN-B-01 (static, depth-based, propagation delay, path loss). Multipath/Doppler/time-varying — bukan fokus penelitian ini.

---

## REPRODUCIBILITY GUARANTEE

| Aspek | ns-3 UAN |
|---|---|
| **Deterministic RNG** | ✅ `RngSeedManager::SetSeed()`, `SetRun()` |
| **Version Pinning** | ✅ ns-3.42 release tag |
| **Config Files** | ✅ JSON/JSON export |
| **Trace Files** | ✅ PCAP, ASCII trace, FlowMonitor |
| **Containerization** | ✅ Dockerfile provided |
| **Archive** | ✅ Zenodo DOI untuk results |

---

## KESIMPULAN

**ns-3 UAN adalah pilihan optimal** untuk UWSN-B-01 karena:
1. DBR baseline sudah ada (menghemat 2 minggu implementasi)
2. Channel model standar & tervalidasi
3. Scalable untuk eksperimen besar (14,400 runs)
4. Reproducibility tinggi
5. Direkomendasikan survei bereputasi (PAPER-063)

**UnetStack** sebagai cross-validation opsional untuk subset eksperimen.