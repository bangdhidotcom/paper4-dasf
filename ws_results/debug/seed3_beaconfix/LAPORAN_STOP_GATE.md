# LAPORAN STOP GATE — P1 + header 52 B + beacon restored (3 seed)

Campaign 2026-11-24 08:03–11:22 WIB. Folder `ws_results/debug/seed3_beaconfix/`.

Validasi: **108/108 JSON valid**, corrupt 0, PDR>1 0, storm>100 17.

## 1. Rata-rata per protokol (9 skenario × 3 seed)

| Protokol | PDR | Delay (ms) | tx/terkirim | E/terkirim (J) | ctrlTx | fallback% |
|---|---|---|---|---|---|---|
| DBR | 0.4043 | 1886.4 | 73.0 | 6.024 | 0 | 0.0 |
| EEDBR | 0.4770 | 1898.3 | 48.3 | 5.432 | 910 | 0.0 |
| VBF | 0.3502 | 1765.8 | 60.9 | 14.013 | 0 | 0.0 |
| DASF | 0.3463 | 2154.3 | 68.7 | 7.014 | 1092 | 0.2 |

## 2. Δ vs baseline matrix4 (subset seed 1–3)

| Protokol | ΔPDR (pp) | ΔDelay | Δtx/del | ΔE/del (J) | ΔctrlTx |
|---|---|---|---|---|---|
| DBR | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| EEDBR | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| VBF | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| DASF | -10.76 | -25.3 | +24.9 | +1.540 | +0 |

## 3. DASF per skenario: ΔPDR vs baseline & vs regresi (beacon-off)

| Skenario | PDR baru | Δvs baseline | Δvs beacon-off | E/del baru | ΔE vs baseline |
|---|---|---|---|---|---|
| SPARSE/NO_VOID | 0.3844 | -6.33 pp | +10.20 pp | 4.087 | +0.208 |
| SPARSE/SMALL_VOID | 0.3299 | -16.39 pp | +7.01 pp | 4.606 | +0.941 |
| SPARSE/LARGE_VOID | 0.3442 | -10.82 pp | +10.27 pp | 4.863 | +1.113 |
| MEDIUM/NO_VOID | 0.3466 | -13.16 pp | +8.03 pp | 7.396 | +1.709 |
| MEDIUM/SMALL_VOID | 0.3446 | -12.45 pp | +5.92 pp | 7.378 | +1.795 |
| MEDIUM/LARGE_VOID | 0.3173 | -10.85 pp | +7.31 pp | 7.375 | +1.746 |
| DENSE/NO_VOID | 0.3596 | -6.33 pp | +6.87 pp | 9.003 | +1.591 |
| DENSE/SMALL_VOID | 0.3522 | -7.80 pp | +9.52 pp | 9.201 | +1.992 |
| DENSE/LARGE_VOID | 0.3376 | -12.68 pp | +11.66 pp | 9.218 | +2.767 |

## 4. Fokus DENSE — P1 vs DBR

- DENSE/NO_VOID: DASF 0.3596 vs DBR 0.4197 (Δ -6.01 pp); baseline DASF 0.4229 → Δ -6.33 pp; delay 1730 vs baseline 1744 ms; E/del 9.003 vs 7.412 J
- DENSE/SMALL_VOID: DASF 0.3522 vs DBR 0.4512 (Δ -9.91 pp); baseline DASF 0.4302 → Δ -7.80 pp; delay 1949 vs baseline 1899 ms; E/del 9.201 vs 7.209 J
- DENSE/LARGE_VOID: DASF 0.3376 vs DBR 0.4247 (Δ -8.71 pp); baseline DASF 0.4644 → Δ -12.68 pp; delay 2244 vs baseline 2069 ms; E/del 9.218 vs 6.451 J

## 5. Kesimpulan otomatis
- ΔPDR DASF rentang: -16.39 … -6.33 pp.
- Kriteria §6.3 (SPARSE Δ ≥ +6 pp vs DBR): NO_VOID -6.26pp, SMALL_VOID -5.58pp, LARGE_VOID +7.69pp
- Kriteria §6.4 (delay DENSE/LARGE turun ≥50 ms): +175.1 ms

## 6. Diagnosis lanjutan: threshold `DASF_DENSE_MIN_NEIGHBOURS=5` salah kalibrasi

Log `NS_LOG="AquaSimDASF=info|debug"` (simTime=8 s, seed 1) mengukur `all=` = `CountInRangeNeighbours()`:

| Density | min–max | rata-rata | % ≥5 | % ≥20 |
|---|---|---|---|---|
| SPARSE | 11–16 | 12,8 | **100 %** | **0 %** |
| MEDIUM | 15–37 | 25,7 | 100 % | 80 % |
| DENSE  | 15–45 | 30,2 | 100 % | 87 % |

Dengan threshold 5, **100 % node SPARSE terklasifikasi "dense"** → `m_depthOnlyGate=true` → gate kedalaman DBR dipakai di semua skenario, sehingga keunggulan δ=20 m hilang. Ini menjelaskan regresi PDR −6…−16 pp walau beacon sudah dikembalikan (fallbackShare turun ke 0,2 %,ctrlTx kembali 1092 = baseline).

**Rekomendasi baru:** naikkan `DASF_DENSE_MIN_NEIGHBOURS` dari **5 → 20**, lalu ulang 3 seed. Nilai 20 memisahkan SPARSE (0 % ≥20) dari MEDIUM/DENSE (80–87 % ≥20) secara empiris. Catatan: RENCANA_OPTIMASI_DASF.md baris 60 sudah mengantisipasi kalibrasi ini ("nilai awal untuk dikalibrasi"), tapi menyarankan 8 — ternyata masih terlalu rendah untuk topologi 250 m ini.

Jika threshold 20 belum memulihkan PDR SPARSE, langkah berikutnya ialah rollback penuh P1 karena δ=20 m versi baseline sudah terverifikasi +8…+10 pp di 30 seed.
