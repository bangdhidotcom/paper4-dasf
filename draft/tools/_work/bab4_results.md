# BAB IV HASIL DAN PEMBAHASAN

## 4.1 Lingkup Eksekusi

Matriks final mengeksekusi empat protokol (DBR, EEDBR, VBF, DASF) pada tiga densitas (SPARSE, MEDIUM, DENSE), tiga tipe void (NO_VOID, SMALL_VOID, LARGE_VOID), dan 30 seed, sehingga total 1080 run. Seluruh 1080 file JSON tervalidasi; tidak ada seed hilang.
DBR dan VBF adalah implementasi upstream UConn yang dipulihkan; EEDBR adalah implementasi kami dengan koreksi tanda depthDiff. VBVA tidak dimasukkan karena gate runtime gagal sebagaimana dicatat pada Bab III. Seed 1 tidak dipakai untuk klaim karena bersifat trap pada LARGE_VOID.
Setiap nilai PDR disertai interval kepercayaan 95% berbasis t pada df=29. Uji pasangan memakai Wilcoxon signed-rank dua arah dengan koreksi ikatan dan pendekatan normal z=(W-mu)/sqrt(var), tanpa koreksi kontinuitas.

## 4.2 Ringkasan Metrik per Skenario

### SPARSE - NO_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 40,8 | 37,26 - 44,32 | 1738 | 2,59 | 36,6 | 4,19 |
| EEDBR | 42,8 | 40,59 - 45,04 | 1780 | 2,73 | 31,1 | 4,31 |
| VBF | 52,0 | 46,51 - 57,56 | 1793 | 2,53 | 9,2 | 2,10 |
| DASF | 48,9 | 44,42 - 53,35 | 2202 | 2,75 | 22,0 | 3,43 |

### SPARSE - SMALL_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 38,1 | 34,44 - 41,75 | 1910 | 2,74 | 39,2 | 4,41 |
| EEDBR | 38,5 | 36,39 - 40,69 | 1957 | 2,94 | 34,1 | 4,67 |
| VBF | 42,0 | 36,28 - 47,70 | 1909 | 2,67 | 35,1 | 7,94 |
| DASF | 47,3 | 42,86 - 51,81 | 2371 | 2,86 | 21,7 | 3,54 |

### SPARSE - LARGE_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 33,4 | 28,22 - 38,49 | 1982 | 2,83 | 42,2 | 5,14 |
| EEDBR | 32,7 | 30,22 - 35,22 | 2176 | 3,18 | 38,9 | 5,26 |
| VBF | 29,9 | 21,84 - 38,01 | 1789 | 2,46 | 85,3 | 21,19 |
| DASF | 43,9 | 39,52 - 48,29 | 2505 | 2,97 | 23,3 | 3,63 |

### MEDIUM - NO_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 45,5 | 43,66 - 47,30 | 1619 | 2,50 | 70,3 | 5,73 |
| EEDBR | 46,9 | 44,89 - 48,83 | 1615 | 2,59 | 45,6 | 5,83 |
| VBF | 45,4 | 42,95 - 47,92 | 1681 | 2,47 | 12,6 | 3,10 |
| DASF | 46,6 | 44,43 - 48,83 | 1878 | 2,51 | 44,7 | 5,74 |

### MEDIUM - SMALL_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 41,3 | 39,34 - 43,27 | 1767 | 2,62 | 69,5 | 6,07 |
| EEDBR | 46,2 | 44,04 - 48,28 | 1732 | 2,74 | 47,0 | 5,90 |
| VBF | 42,5 | 37,84 - 47,26 | 1777 | 2,58 | 13,3 | 3,49 |
| DASF | 45,9 | 43,84 - 47,91 | 2032 | 2,62 | 42,9 | 5,64 |

### MEDIUM - LARGE_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 38,0 | 36,32 - 39,74 | 2136 | 2,94 | 70,7 | 6,38 |
| EEDBR | 41,3 | 39,25 - 43,39 | 2037 | 3,12 | 52,8 | 6,48 |
| VBF | 25,9 | 22,68 - 29,16 | 1912 | 2,65 | 20,0 | 5,27 |
| DASF | 43,7 | 40,51 - 46,97 | 2423 | 2,91 | 40,7 | 5,63 |

### DENSE - NO_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 45,1 | 43,67 - 46,59 | 1535 | 2,43 | 112,6 | 7,08 |
| EEDBR | 51,5 | 49,67 - 53,25 | 1526 | 2,52 | 57,3 | 6,22 |
| VBF | 41,1 | 38,72 - 43,40 | 1593 | 2,42 | 15,8 | 3,99 |
| DASF | 44,0 | 41,69 - 46,36 | 1737 | 2,41 | 70,5 | 7,26 |

### DENSE - SMALL_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 44,4 | 42,53 - 46,20 | 1686 | 2,55 | 110,5 | 7,07 |
| EEDBR | 50,2 | 48,23 - 52,15 | 1638 | 2,66 | 58,8 | 6,36 |
| VBF | 39,3 | 36,82 - 41,86 | 1696 | 2,50 | 16,2 | 4,17 |
| DASF | 45,3 | 43,36 - 47,32 | 1860 | 2,50 | 67,0 | 6,98 |

### DENSE - LARGE_VOID

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 42,7 | 40,96 - 44,46 | 2087 | 2,90 | 104,2 | 7,15 |
| EEDBR | 45,1 | 43,14 - 46,98 | 1991 | 3,08 | 64,9 | 6,99 |
| VBF | 24,0 | 21,16 - 26,87 | 1880 | 2,64 | 23,7 | 6,22 |
| DASF | 42,2 | 39,77 - 44,64 | 2197 | 2,75 | 61,0 | 7,18 |

## 4.3 Perbandingan Berpasangan

Nilai positif pada ΔPDR berarti DASF lebih tinggi dibanding baseline. Kolom p adalah p-value Wilcoxon dua arah.

Tabel 4.3. Perbandingan berpasangan DASF terhadap baseline (30 seed).

| Densitas | Void | Baseline | ΔPDR (pp) | Menang | p | ΔDelay (ms) | K5+ (p<0,01 & Δ>0) |
|---|---|---|---:|---:|---:|---:|---|
| SPARSE | NO_VOID | DBR | +8,1 | 21/30 |   0,0044 | +463 | YA |
| SPARSE | NO_VOID | EEDBR | +6,1 | 17/30 |   0,0410 | +422 | tidak |
| SPARSE | NO_VOID | VBF | -3,1 | 11/30 |   0,2059 | +409 | tidak |
| SPARSE | SMALL_VOID | DBR | +9,2 | 23/30 |   0,0015 | +462 | YA |
| SPARSE | SMALL_VOID | EEDBR | +8,8 | 20/30 |   0,0028 | +414 | YA |
| SPARSE | SMALL_VOID | VBF | +5,3 | 19/30 |   0,1950 | +462 | tidak |
| SPARSE | LARGE_VOID | DBR | +10,6 | 20/30 |   0,0023 | +523 | YA |
| SPARSE | LARGE_VOID | EEDBR | +11,2 | 25/30 |  <0,0001 | +329 | YA |
| SPARSE | LARGE_VOID | VBF | +14,0 | 21/30 |   0,0058 | +716 | YA |
| MEDIUM | NO_VOID | DBR | +1,2 | 16/30 |   0,3990 | +258 | tidak |
| MEDIUM | NO_VOID | EEDBR | -0,2 | 13/30 |   0,4908 | +263 | tidak |
| MEDIUM | NO_VOID | VBF | +1,2 | 16/30 |   0,5577 | +197 | tidak |
| MEDIUM | SMALL_VOID | DBR | +4,6 | 20/30 |   0,0044 | +265 | YA |
| MEDIUM | SMALL_VOID | EEDBR | -0,3 | 15/30 |   0,9099 | +299 | tidak |
| MEDIUM | SMALL_VOID | VBF | +3,3 | 19/30 |   0,1470 | +254 | tidak |
| MEDIUM | LARGE_VOID | DBR | +5,7 | 19/30 |   0,0033 | +287 | YA |
| MEDIUM | LARGE_VOID | EEDBR | +2,4 | 17/30 |   0,2563 | +386 | tidak |
| MEDIUM | LARGE_VOID | VBF | +17,8 | 29/30 |  <0,0001 | +510 | YA |
| DENSE | NO_VOID | DBR | -1,1 | 10/30 |   0,1986 | +202 | tidak |
| DENSE | NO_VOID | EEDBR | -7,4 | 3/30 |  <0,0001 | +211 | tidak |
| DENSE | NO_VOID | VBF | +3,0 | 15/30 |   0,2429 | +144 | tidak |
| DENSE | SMALL_VOID | DBR | +1,0 | 17/30 |   0,2748 | +174 | tidak |
| DENSE | SMALL_VOID | EEDBR | -4,8 | 6/30 |   0,0009 | +222 | tidak |
| DENSE | SMALL_VOID | VBF | +6,0 | 22/30 |   0,0021 | +164 | YA |
| DENSE | LARGE_VOID | DBR | -0,5 | 13/30 |   0,8936 | +111 | tidak |
| DENSE | LARGE_VOID | EEDBR | -2,9 | 9/30 |   0,0350 | +206 | tidak |
| DENSE | LARGE_VOID | VBF | +18,2 | 26/30 |  <0,0001 | +317 | YA |

## 4.4 Trade-off dan Kedisiplinan Klaim

DASF memenuhi syarat signifikansi p<0,01 dengan ΔPDR positif pada kombinasi: SPARSE/NO_VOID vs DBR, SPARSE/SMALL_VOID vs DBR, SPARSE/SMALL_VOID vs EEDBR, SPARSE/LARGE_VOID vs DBR, SPARSE/LARGE_VOID vs EEDBR, SPARSE/LARGE_VOID vs VBF, MEDIUM/SMALL_VOID vs DBR, MEDIUM/LARGE_VOID vs DBR, MEDIUM/LARGE_VOID vs VBF, DENSE/SMALL_VOID vs VBF, DENSE/LARGE_VOID vs VBF. Klaim keunggulan hanya dapat dinyatakan untuk kombinasi tersebut. Klaim ini bersifat spesifik skenario, terutama void dan SPARSE; pada DENSE tanpa void EEDBR tetap lebih unggul secara signifikan.

Syarat K5 terpenuhi hanya dalam desain terkunci: margin progress 3D δ=20 m, gate dan trigger memakai tes progress yang sama secara bersamaan, 30 seed, dan biaya delay dilaporkan pada Tabel 4.3. Generalisasi ke seluruh densitas tidak dilakukan.

Di luar kombinasi tersebut, VBF tetap lebih tinggi pada SPARSE/NO_VOID (52,0% melawan 48,9%) dan EEDBR lebih tinggi pada DENSE/NO_VOID (51,5% melawan 44,0%) serta DENSE/SMALL_VOID (50,2% melawan 45,3%). DASF juga kalah secara signifikan dari EEDBR pada DENSE/NO_VOID (Δ=-7,4 pp, p<0,0001) dan DENSE/SMALL_VOID (Δ=-4,8 pp, p=0,0009). Temuan ini menegaskan bahwa mekanisme progress menguntungkan terutama pada skenario void, bukan pada semua kondisi.

Secara konsisten, mekanisme progress 3D δ=20 m mengganti sebagian transmisi greedy yang gagal dengan fallback yang lebih mahal secara delay. Penurunan tx/delivered dan energi/delivered kuat pada SPARSE, tetapi pada MEDIUM/DENSE keunggulan efisiensi tidak konsisten dan harus dibaca bersama biaya delay; kenaikan delay mencapai +716 ms pada SPARSE/LARGE_VOID melawan VBF. Tidak ada klaim unicast MAC; seluruh transmisi memakai AquaSimBroadcastMac.

