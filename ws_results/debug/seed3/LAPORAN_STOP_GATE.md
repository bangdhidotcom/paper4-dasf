# LAPORAN STOP GATE — Optimasi P1+P2 (3 seed)

Tanggal: 2026-11-24 | Campaign: 2026-11-23 21:58 → 2026-11-24 01:08 WIB

## 1. Rata-rata per protokol (9 skenario × 3 seed)

| Protokol | PDR | Delay (ms) | tx/terkirim | E/terkirim (J) | ctrlTx |
|---|---|---|---|---|---|
| DBR | 0.4043 | 1886.4 | 73.0 | 6.024 | 0 |
| EEDBR | 0.4770 | 1898.3 | 48.3 | 5.432 | 910 |
| VBF | 0.3502 | 1765.8 | 60.9 | 14.013 | 0 |
| DASF | 0.2609 | 2171.1 | 59.1 | 8.119 | 273 |

## 2. Δ vs baseline (subset seed 1–3 yang sama)

| Protokol | ΔPDR (pp) | ΔDelay (ms) | Δtx/del | ΔE/del (J) | ΔctrlTx |
|---|---|---|---|---|---|
| DBR | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| EEDBR | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| VBF | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| DASF | -19.29 | -8.4 | +15.3 | +2.645 | -819 |

## 3. DASF per skenario (ΔPDR pp)

- **SPARSE**: NO_VOID: -16.53 | SMALL_VOID: -23.40 | LARGE_VOID: -21.09
- **MEDIUM**: NO_VOID: -21.19 | SMALL_VOID: -18.37 | LARGE_VOID: -18.16
- **DENSE**: NO_VOID: -13.20 | SMALL_VOID: -17.32 | LARGE_VOID: -24.33

## 4. Validasi

- JSON valid: **108/108**; corrupt 0; missing 0; failures.txt 0 baris.
- PDR > 1: **0**. Storm tx/delivered > 100: 10 (9 DBR DENSE + 1 VBF SPARSE/LARGE — bukan DASF regression; DASF 1 kasus tipis 100,7).
- DASF SPARSE/NO_VOID: delivered 138 vs baseline 219; fallbackShare **12,5%** vs baseline **0,0%**.
- DASF DENSE/LARGE_VOID: delivered 325 vs baseline 683; fallbackShare **13,7%** vs baseline **0,0%**.

## 5. Diagnosis & rekomendasi

**REGRESI MASIF — kriteria §6.2/6.3/6.5 gagal.** DASF turun 13–24 pp di SEMUA 9 skenario, termasuk SPARSE yang seharusnya mempertahankan +8…+10 pp.

Penyebab paling mungkin: **P2 penghapusan beacon periodik 10 s**. `m_neighborTimeout = 30 s`; tanpa beacon, cache tetangga stale setelah 30 s sehingga `CountEffectiveCandidates()`/`CountInRangeNeighbours()` menurun → `ClassifyVoid` salah mengira void → fallback palsu (12–14% vs 0% baseline). Bukti: fallbackShare melonjak dari 0,0% menjadi 12,5–13,7% dan dataTx turun ~27% (3948 vs 5442).

**Rekomendasi: ROLLBACK P2 beacon** (kembalikan beacon periodik 10 s setelah 3 beacon awal), pertahankan P1 + header 52 B, lalu ulangi 3 seed. Jangan lanjut ke 10 seed. Alternatif konservatif: rollback penuh ke `*.preopt`.