# Tabel Statistik Ringkas untuk Paper (27 Perbandingan Berpasangan)

Sumber: `ws_results/experiment/matrix4` (1080 run, 30 seed/sel). Dibangkitkan oleh
`paper/buat_tabel_statistik.py` (implementasi identik `matrix4_stats.py`: Wilcoxon
signed-rank berpasangan, koreksi ikatan, aproksimasi normal, dua arah, tanpa
koreksi kontinuitas).

- **K5+ nominal** = p < 0,01 DAN ΔPDR > 0 (gate naskah tesis).
- **p Holm** = koreksi Holm-Bonferroni atas seluruh 27 uji (family-wise).
- **r** = korelasi rank-biserial berpasangan (|r| ≥ 0,5 besar; 0,3–0,5 sedang).
- **MDES** = minimum detectable effect (t-approksimasi 95%, pp) — selisih di
  bawah angka ini tidak dapat dibedakan dari nol pada n = 30.

| Densitas | Void | Baseline | ΔPDR (pp) | Menang | p (mentah) | p (Holm) | K5+ nominal | Holm α=0,05 | Holm α=0,01 | r | MDES (pp) |
|---|---|---|---:|---:|---:|---:|:---:|:---:|:---:|---:|---:|
| SPARSE | NO_VOID | DBR | +8,1 | 21/30 | 0,0044 | 0,0746 | ✓ | – | – | +0,60 | 5,0 |
| SPARSE | NO_VOID | VBF | -3,1 | 11/30 | 0,2059 | 1,0000 | – | – | – | -0,26 | 6,7 |
| SPARSE | NO_VOID | EEDBR | +6,1 | 17/30 | 0,0410 | 0,5331 | – | – | – | +0,43 | 5,2 |
| SPARSE | SMALL_VOID | DBR | +9,2 | 23/30 | 0,0015 | 0,0338 | ✓ | ✓ | – | +0,67 | 5,5 |
| SPARSE | SMALL_VOID | VBF | +5,3 | 19/30 | 0,1950 | 1,0000 | – | – | – | +0,27 | 7,5 |
| SPARSE | SMALL_VOID | EEDBR | +8,8 | 20/30 | 0,0028 | 0,0525 | ✓ | – | – | +0,63 | 5,0 |
| SPARSE | LARGE_VOID | DBR | +10,6 | 20/30 | 0,0023 | 0,0467 | ✓ | ✓ | – | +0,64 | 5,7 |
| SPARSE | LARGE_VOID | VBF | +14,0 | 21/30 | 0,0058 | 0,0877 | ✓ | – | – | +0,58 | 9,0 |
| SPARSE | LARGE_VOID | EEDBR | +11,2 | 25/30 | <0,0001 | 0,0009 | ✓ | ✓ | ✓ | +0,87 | 4,0 |
| MEDIUM | NO_VOID | DBR | +1,2 | 16/30 | 0,3990 | 1,0000 | – | – | – | +0,18 | 3,1 |
| MEDIUM | NO_VOID | VBF | +1,2 | 16/30 | 0,5577 | 1,0000 | – | – | – | +0,12 | 3,6 |
| MEDIUM | NO_VOID | EEDBR | -0,2 | 13/30 | 0,4908 | 1,0000 | – | – | – | -0,14 | 2,7 |
| MEDIUM | SMALL_VOID | DBR | +4,6 | 20/30 | 0,0044 | 0,0746 | ✓ | – | – | +0,60 | 2,8 |
| MEDIUM | SMALL_VOID | VBF | +3,3 | 19/30 | 0,1470 | 1,0000 | – | – | – | +0,30 | 5,4 |
| MEDIUM | SMALL_VOID | EEDBR | -0,3 | 15/30 | 0,9099 | 1,0000 | – | – | – | -0,02 | 3,1 |
| MEDIUM | LARGE_VOID | DBR | +5,7 | 19/30 | 0,0033 | 0,0588 | ✓ | – | – | +0,62 | 3,4 |
| MEDIUM | LARGE_VOID | VBF | +17,8 | 29/30 | <0,0001 | <0,0001 | ✓ | ✓ | ✓ | +0,99 | 4,4 |
| MEDIUM | LARGE_VOID | EEDBR | +2,4 | 17/30 | 0,2563 | 1,0000 | – | – | – | +0,24 | 3,5 |
| DENSE | NO_VOID | DBR | -1,1 | 10/30 | 0,1986 | 1,0000 | – | – | – | -0,27 | 2,8 |
| DENSE | NO_VOID | VBF | +3,0 | 15/30 | 0,2429 | 1,0000 | – | – | – | +0,25 | 3,6 |
| DENSE | NO_VOID | EEDBR | -7,4 | 3/30 | <0,0001 | 0,0014 | – | – | – | -0,84 | 3,1 |
| DENSE | SMALL_VOID | DBR | +1,0 | 17/30 | 0,2748 | 1,0000 | – | – | – | +0,23 | 2,7 |
| DENSE | SMALL_VOID | VBF | +6,0 | 22/30 | 0,0021 | 0,0442 | ✓ | ✓ | – | +0,64 | 3,3 |
| DENSE | SMALL_VOID | EEDBR | -4,8 | 6/30 | 0,0009 | 0,0206 | – | – | – | -0,69 | 2,8 |
| DENSE | LARGE_VOID | DBR | -0,5 | 13/30 | 0,8936 | 1,0000 | – | – | – | -0,03 | 3,0 |
| DENSE | LARGE_VOID | VBF | +18,2 | 26/30 | <0,0001 | 0,0001 | ✓ | ✓ | ✓ | +0,95 | 4,2 |
| DENSE | LARGE_VOID | EEDBR | -2,9 | 9/30 | 0,0350 | 0,4901 | – | – | – | -0,44 | 2,9 |

## Ringkasan

- **K5+ nominal: 11 dari 27** kombinasi (gate tesis).
- **Setelah Holm-Bonferroni: 6** kombinasi bertahan pada family-wise α = 0,05; **3** pada α = 0,01.
- **Sensitivitas tanpa seed 1 (n = 29):** ke-11 kombinasi K5+ nominal tetap bertahan (0 gugur, 0 masuk).
- Efek pada kombinasi K5+ seluruhnya **besar** (|r| = 0,58–0,99).
- Delay trade-off terbesar: +716 ms (SPARSE/LARGE_VOID vs VBF); klaim keunggulan dibatasi pada 11 kombinasi nominal (lihat Bab IV §4.1 naskah).

Catatan: angka delay/energi per baris ada di `matrix4_summary.csv`; tabel ini khusus
sisi signifikansi/effect size untuk kebutuhan paper.
