# LAPORAN STOP GATE — P1 (threshold 20) + header 52 B + beacon restored (3 seed)

Campaign 2026-11-24 11:52–16:35 WIB. Folder `ws_results/debug/seed3_thresh20/`. 2 run timeout DENSE/NO_VOID s3 berhasil diretry.

Validasi: **108/108 JSON valid**, corrupt 0, PDR>1 0, storm>100 15. `failures.txt` berisi 2 baris timeout historis (sudah diretry sukses).

## 1. Rata-rata per protokol (9 skenario × 3 seed)

| Protokol | PDR | Delay (ms) | tx/terkirim | E/terkirim (J) | ctrlTx | fallback% |
|---|---|---|---|---|---|---|
| DBR | 0.4043 | 1886.4 | 73.0 | 6.024 | 0 | 0.00 |
| EEDBR | 0.4770 | 1898.3 | 48.3 | 5.432 | 910 | 0.00 |
| VBF | 0.3502 | 1765.8 | 60.9 | 14.013 | 0 | 0.00 |
| DASF | 0.3959 | 2182.1 | 65.7 | 6.656 | 1092 | 0.00 |

## 2. Δ vs baseline matrix4 (subset seed 1–3)

| Protokol | ΔPDR (pp) | ΔDelay | Δtx/del | ΔE/del (J) | ΔctrlTx |
|---|---|---|---|---|---|
| DBR | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| EEDBR | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| VBF | +0.00 | +0.0 | +0.0 | +0.000 | +0 |
| DASF | -5.79 | +2.5 | +21.9 | +1.182 | +0 |

## 3. DASF per skenario: baseline vs thresh5 vs thresh20

| Skenario | baseline | thresh5 (beaconfix) | thresh20 (ini) | Δvs base | Δvs thresh5 | E/del (J) |
|---|---|---|---|---|---|---|
| SPARSE/NO_VOID | 0.4476 | 0.3844 | 0.4823 | +3.47 pp | +9.80 pp | 3.660 |
| SPARSE/SMALL_VOID | 0.4939 | 0.3299 | 0.4544 | -3.95 pp | +12.45 pp | 3.794 |
| SPARSE/LARGE_VOID | 0.4524 | 0.3442 | 0.4476 | -0.48 pp | +10.34 pp | 3.719 |
| MEDIUM/NO_VOID | 0.4782 | 0.3466 | 0.3633 | -11.50 pp | +1.67 pp | 7.325 |
| MEDIUM/SMALL_VOID | 0.4690 | 0.3446 | 0.3602 | -10.88 pp | +1.56 pp | 7.382 |
| MEDIUM/LARGE_VOID | 0.4259 | 0.3173 | 0.3622 | -6.36 pp | +4.49 pp | 7.317 |
| DENSE/NO_VOID | 0.4229 | 0.3596 | 0.3599 | -6.30 pp | +0.02 pp | 9.022 |
| DENSE/SMALL_VOID | 0.4302 | 0.3522 | 0.3762 | -5.40 pp | +2.40 pp | 8.719 |
| DENSE/LARGE_VOID | 0.4644 | 0.3376 | 0.3569 | -10.75 pp | +1.93 pp | 8.963 |

## 4. Fokus DENSE — DASF thresh20 vs DBR & baseline

- DENSE/NO_VOID: DASF 0.3599 vs DBR 0.4197 (Δ -5.99 pp); baseline 0.4229 (-6.30 pp); thresh5 0.3596 (+0.02 pp); delay 1712 vs 1744 ms; E/del 9.022 vs 7.412 J
- DENSE/SMALL_VOID: DASF 0.3762 vs DBR 0.4512 (Δ -7.51 pp); baseline 0.4302 (-5.40 pp); thresh5 0.3522 (+2.40 pp); delay 1902 vs 1899 ms; E/del 8.719 vs 7.209 J
- DENSE/LARGE_VOID: DASF 0.3569 vs DBR 0.4247 (Δ -6.78 pp); baseline 0.4644 (-10.75 pp); thresh5 0.3376 (+1.93 pp); delay 2151 vs 2069 ms; E/del 8.963 vs 6.451 J

## 5. Kriteria RENCANA_OPTIMASI_DASF.md §6
- §6.3 SPARSE ΔPDR vs DBR ≥ +6 pp: NO +3.54pp, SMALL +6.87pp, LARGE +18.03pp
- §6.4 delay DENSE/LARGE turun ≥50 ms: +82.5 ms
- §6.2 DENSE/LARGE DASF ≥ DBR atau turun ≤1 pp: -6.78 pp
- §6.6 ctrlTx turun ≥50%: 1092 vs baseline 1092 → TIDAK (beacon dikembalikan)