# BAB IV HASIL DAN PEMBAHASAN

## 4.1 Lingkup Eksekusi

Matriks final mengeksekusi empat protokol (DBR, EEDBR, VBF, GDSF) pada tiga densitas (SPARSE, MEDIUM, DENSE), tiga tipe void (NO_VOID, SMALL_VOID, LARGE_VOID), dan 30 seed sehingga total 1080 run. Seluruh 1080 file JSON tervalidasi. Tidak ada seed hilang. DBR dan VBF adalah implementasi kode sumber asli (upstream) UConn yang dipulihkan. EEDBR adalah implementasi yang dibangun pada penelitian ini dengan koreksi tanda selisih kedalaman (depthDiff). Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri. Seed tersebut tetap tercakup dalam ringkasan dan pengujian 30 seed. Setiap nilai PDR (rasio paket berhasil diterima) disertai interval kepercayaan 95% (rentang estimasi statistik) berbasis distribusi t dengan df=29 (derajat kebebasan 29). Uji pasangan memakai Wilcoxon signed-rank (uji statistik non-parametrik untuk membandingkan dua data berpasangan) dua arah dengan koreksi ikatan (penyesuaian untuk nilai sama) dan hampiran distribusi normal $z=(W-\mu)/\sqrt{var}$ tanpa penyesuaian diskrit ke kontinu.

27 uji Wilcoxon berpasangan memakai ambang pembuka (gate) nominal $p<0,01$ yang konservatif dan **belum dikoreksi untuk perbandingan ganda (multiple comparisons)**, sehingga 11 kombinasi K5+ pada Tabel 4.10 dibaca sebagai gate nominal, bukan signifikansi tingkat keluarga (family-wise). Sebagai rujukan koreksi, koreksi Holm-Bonferroni atas seluruh 27 uji menyisakan 6 kombinasi pada taraf keluarga $\alpha=0,05$ (SPARSE/SMALL_VOID vs DBR, SPARSE/LARGE_VOID vs DBR, SPARSE/LARGE_VOID vs EEDBR, MEDIUM/LARGE_VOID vs VBF, DENSE/SMALL_VOID vs VBF, dan DENSE/LARGE_VOID vs VBF) serta 3 kombinasi pada $\alpha=0,01$ (MEDIUM/LARGE_VOID vs VBF, DENSE/LARGE_VOID vs VBF, dan SPARSE/LARGE_VOID vs EEDBR). Sensitivitas tanpa *seed* 1 ($n=29$) mempertahankan ke-11 kombinasi K5+ tanpa kombinasi baru masuk, sehingga *seed* 1 tidak menentukan klaim mana pun. Keputusan K5+ memakai p dua arah (menguji perbedaan ke arah mana pun) yang dipadukan dengan syarat arah deskriptif $\Delta$PDR > 0. Besar efek (magnitude perubahan) dilaporkan sebagai selisih PDR absolut ($\Delta$PDR) pada Tabel 4.10; korelasi rank-biserial berpasangan untuk 11 kombinasi K5+ berkisar 0,58–0,99 (median 0,64; seluruhnya kategori besar). Dengan $n=30$ berpasangan, MDES (*minimum detectable effect*) per kombinasi berkisar 2,7–9,0 pp (median 3,6 pp), sehingga selisih di bawah rentang tersebut tidak dapat dibedakan dari nol. Tabel per seed (per nomor acak) tersedia pada Lampiran A; perhitungan ulang Holm dan sensitivitas dapat direproduksi dengan `p0_recheck.py` (hasil: `_audit_reports/20_p0_stats_recheck.txt`). Interval kepercayaan 95% pada Tabel 4.1–4.9 dihitung per kombinasi secara individual, bukan simultan untuk seluruh keluarga interval.

## 4.2 Ringkasan Metrik per Skenario

### SPARSE - NO_VOID

**Tabel 4.1.** Ringkasan metrik GDSF dan pembanding pada skenario SPARSE - NO_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 40,8 | 37,26 - 44,32 | 1738 | 2,59 | 36,6 | 4,19 |
| EEDBR | 42,8 | 40,59 - 45,04 | 1780 | 2,73 | 31,1 | 4,31 |
| VBF | 52,0 | 46,51 - 57,56 | 1793 | 2,53 | 9,2 | 2,10 |
| GDSF | 48,9 | 44,42 - 53,35 | 2202 | 2,75 | 22,0 | 3,43 |

### SPARSE - SMALL_VOID

**Tabel 4.2.** Ringkasan metrik GDSF dan pembanding pada skenario SPARSE - SMALL_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 38,1 | 34,44 - 41,75 | 1910 | 2,74 | 39,2 | 4,41 |
| EEDBR | 38,5 | 36,39 - 40,69 | 1957 | 2,94 | 34,1 | 4,67 |
| VBF | 42,0 | 36,28 - 47,70 | 1909 | 2,67 | 35,1 | 7,94 |
| GDSF | 47,3 | 42,86 - 51,81 | 2371 | 2,86 | 21,7 | 3,54 |

### SPARSE - LARGE_VOID

**Tabel 4.3.** Ringkasan metrik GDSF dan pembanding pada skenario SPARSE - LARGE_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 33,4 | 28,22 - 38,49 | 1982 | 2,83 | 42,2 | 5,14 |
| EEDBR | 32,7 | 30,22 - 35,22 | 2176 | 3,18 | 38,9 | 5,26 |
| VBF | 29,9 | 21,84 - 38,01 | 1789 | 2,46 | 85,3 | 21,19 |
| GDSF | 43,9 | 39,52 - 48,29 | 2505 | 2,97 | 23,3 | 3,63 |

### MEDIUM - NO_VOID

**Tabel 4.4.** Ringkasan metrik GDSF dan pembanding pada skenario MEDIUM - NO_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 45,5 | 43,66 - 47,30 | 1619 | 2,50 | 70,3 | 5,73 |
| EEDBR | 46,9 | 44,89 - 48,83 | 1615 | 2,59 | 45,6 | 5,83 |
| VBF | 45,4 | 42,95 - 47,92 | 1681 | 2,47 | 12,6 | 3,10 |
| GDSF | 46,6 | 44,43 - 48,83 | 1878 | 2,51 | 44,7 | 5,74 |

### MEDIUM - SMALL_VOID

**Tabel 4.5.** Ringkasan metrik GDSF dan pembanding pada skenario MEDIUM - SMALL_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 41,3 | 39,34 - 43,27 | 1767 | 2,62 | 69,5 | 6,07 |
| EEDBR | 46,2 | 44,04 - 48,28 | 1732 | 2,74 | 47,0 | 5,90 |
| VBF | 42,5 | 37,84 - 47,26 | 1777 | 2,58 | 13,3 | 3,49 |
| GDSF | 45,9 | 43,84 - 47,91 | 2032 | 2,62 | 42,9 | 5,64 |

### MEDIUM - LARGE_VOID

**Tabel 4.6.** Ringkasan metrik GDSF dan pembanding pada skenario MEDIUM - LARGE_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 38,0 | 36,32 - 39,74 | 2136 | 2,94 | 70,7 | 6,38 |
| EEDBR | 41,3 | 39,25 - 43,39 | 2037 | 3,12 | 52,8 | 6,48 |
| VBF | 25,9 | 22,68 - 29,16 | 1912 | 2,65 | 20,0 | 5,27 |
| GDSF | 43,7 | 40,51 - 46,97 | 2423 | 2,91 | 40,7 | 5,63 |

### DENSE - NO_VOID

**Tabel 4.7.** Ringkasan metrik GDSF dan pembanding pada skenario DENSE - NO_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 45,1 | 43,67 - 46,59 | 1535 | 2,43 | 112,6 | 7,08 |
| EEDBR | 51,5 | 49,67 - 53,25 | 1526 | 2,52 | 57,3 | 6,22 |
| VBF | 41,1 | 38,72 - 43,40 | 1593 | 2,42 | 15,8 | 3,99 |
| GDSF | 44,0 | 41,69 - 46,36 | 1737 | 2,41 | 70,5 | 7,26 |

### DENSE - SMALL_VOID

**Tabel 4.8.** Ringkasan metrik GDSF dan pembanding pada skenario DENSE - SMALL_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 44,4 | 42,53 - 46,20 | 1686 | 2,55 | 110,5 | 7,07 |
| EEDBR | 50,2 | 48,23 - 52,15 | 1638 | 2,66 | 58,8 | 6,36 |
| VBF | 39,3 | 36,82 - 41,86 | 1696 | 2,50 | 16,2 | 4,17 |
| GDSF | 45,3 | 43,36 - 47,32 | 1860 | 2,50 | 67,0 | 6,98 |

### DENSE - LARGE_VOID

**Tabel 4.9.** Ringkasan metrik GDSF dan pembanding pada skenario DENSE - LARGE_VOID (30 *seed*, mean ± 95% CI).

| Protokol | PDR (%) | 95% CI | Delay (ms) | Hops | tx/delivered | E/delivered (J) |
|---|---:|---:|---:|---:|---:|---:|
| DBR | 42,7 | 40,96 - 44,46 | 2087 | 2,90 | 104,2 | 7,15 |
| EEDBR | 45,1 | 43,14 - 46,98 | 1991 | 3,08 | 64,9 | 6,99 |
| VBF | 24,0 | 21,16 - 26,87 | 1880 | 2,64 | 23,7 | 6,22 |
| GDSF | 42,2 | 39,77 - 44,64 | 2197 | 2,75 | 61,0 | 7,18 |

Sebagai diagnostik jalur, *fallbackSharePct* adalah persentase paket unik yang berhasil diterima *sink* dengan salinan pertama berpenanda pernah memasuki *fallback*. Pembilangnya adalah jumlah paket diterima dengan penanda tersebut, sedangkan penyebutnya seluruh paket unik diterima. Gambar 4.2 menampilkan rata-rata aritmetika persentase per *seed*, bukan rasio gabungan seluruh paket. Pada NO_VOID, rata-ratanya 0,09% untuk SPARSE (1 dari 30 *seed* bernilai positif) dan 0,00% untuk MEDIUM serta DENSE (0 dari 30). Pada skenario ber-*void*, rata-ratanya 0,09% untuk SPARSE/SMALL_VOID (1 dari 30), 0,24% untuk SPARSE/LARGE_VOID (1 dari 30), dan 0,05% untuk MEDIUM/LARGE_VOID (2 dari 30), sedangkan skenario lainnya 0,00% (0 dari 30). Median (nilai tengah) pada kesembilan skenario adalah 0,00%. Nilai positif SPARSE/LARGE_VOID hanya berasal dari *seed* 1. Angka ini tetap dilaporkan secara deskriptif bersama seluruh 30 *seed*, bukan sebagai dasar klaim efektivitas.

Metrik ini bukan frekuensi aktivasi *fallback* atau ukuran PDR. Paket yang gagal tiba dan salinan berikutnya yang diabaikan oleh deduplikasi (penghapusan salinan ganda) *sink* tidak terwakili. Penanda tetap melekat meskipun paket kembali ke mode normal. Karena itu, proporsi kecil ini tidak membuktikan penekanan aktivasi, keberhasilan pemulihan, atau hubungan sebab-akibat dengan kenaikan PDR.

## 4.3 Perbandingan Berpasangan

Nilai positif pada $\Delta$PDR berarti GDSF lebih tinggi dibanding baseline (protokol pembanding). Satuan pp (poin persentase) menunjukkan selisih PDR dalam satuan persen. Kolom p adalah p-value (probabilitas hasil kebetulan) Wilcoxon dua arah.

**Tabel 4.10.** Perbandingan berpasangan GDSF terhadap baseline (30 seed).

| Densitas | Void | Baseline | $\Delta$PDR (pp) | Menang | p | $\Delta$Delay (ms) | K5+ ($p<0,01$ & $\Delta>0$) |
|---|---|---|---:|---:|---:|---:|---|
| SPARSE | NO_VOID | DBR | +8,1 | 21/30 | 0,0044 | +463 | YA |
| SPARSE | NO_VOID | EEDBR | +6,1 | 17/30 | 0,0410 | +422 | tidak |
| SPARSE | NO_VOID | VBF | -3,1 | 11/30 | 0,2059 | +409 | tidak |
| SPARSE | SMALL_VOID | DBR | +9,2 | 23/30 | 0,0015 | +462 | YA |
| SPARSE | SMALL_VOID | EEDBR | +8,8 | 20/30 | 0,0028 | +414 | YA |
| SPARSE | SMALL_VOID | VBF | +5,3 | 19/30 | 0,1950 | +462 | tidak |
| SPARSE | LARGE_VOID | DBR | +10,6 | 20/30 | 0,0023 | +523 | YA |
| SPARSE | LARGE_VOID | EEDBR | +11,2 | 25/30 | <0,0001 | +329 | YA |
| SPARSE | LARGE_VOID | VBF | +14,0 | 21/30 | 0,0058 | +716 | YA |
| MEDIUM | NO_VOID | DBR | +1,2 | 16/30 | 0,3990 | +258 | tidak |
| MEDIUM | NO_VOID | EEDBR | -0,2 | 13/30 | 0,4908 | +263 | tidak |
| MEDIUM | NO_VOID | VBF | +1,2 | 16/30 | 0,5577 | +197 | tidak |
| MEDIUM | SMALL_VOID | DBR | +4,6 | 20/30 | 0,0044 | +265 | YA |
| MEDIUM | SMALL_VOID | EEDBR | -0,3 | 15/30 | 0,9099 | +299 | tidak |
| MEDIUM | SMALL_VOID | VBF | +3,3 | 19/30 | 0,1470 | +254 | tidak |
| MEDIUM | LARGE_VOID | DBR | +5,7 | 19/30 | 0,0033 | +287 | YA |
| MEDIUM | LARGE_VOID | EEDBR | +2,4 | 17/30 | 0,2563 | +386 | tidak |
| MEDIUM | LARGE_VOID | VBF | +17,8 | 29/30 | <0,0001 | +510 | YA |
| DENSE | NO_VOID | DBR | -1,1 | 10/30 | 0,1986 | +202 | tidak |
| DENSE | NO_VOID | EEDBR | -7,4 | 3/30 | <0,0001 | +211 | tidak |
| DENSE | NO_VOID | VBF | +3,0 | 15/30 | 0,2429 | +144 | tidak |
| DENSE | SMALL_VOID | DBR | +1,0 | 17/30 | 0,2748 | +174 | tidak |
| DENSE | SMALL_VOID | EEDBR | -4,8 | 6/30 | 0,0009 | +222 | tidak |
| DENSE | SMALL_VOID | VBF | +6,0 | 22/30 | 0,0021 | +164 | YA |
| DENSE | LARGE_VOID | DBR | -0,5 | 13/30 | 0,8936 | +111 | tidak |
| DENSE | LARGE_VOID | EEDBR | -2,9 | 9/30 | 0,0350 | +206 | tidak |
| DENSE | LARGE_VOID | VBF | +18,2 | 26/30 | <0,0001 | +317 | YA |

## 4.4 Pertukaran Manfaat dan Kedisiplinan Klaim

GDSF memenuhi syarat signifikansi $p<0,01$ dengan $\Delta$PDR positif pada kombinasi SPARSE/NO_VOID vs DBR, SPARSE/SMALL_VOID vs DBR, SPARSE/SMALL_VOID vs EEDBR, SPARSE/LARGE_VOID vs DBR, SPARSE/LARGE_VOID vs EEDBR, SPARSE/LARGE_VOID vs VBF, MEDIUM/SMALL_VOID vs DBR, MEDIUM/LARGE_VOID vs DBR, MEDIUM/LARGE_VOID vs VBF, DENSE/SMALL_VOID vs VBF, DENSE/LARGE_VOID vs VBF. Klaim keunggulan hanya dapat dinyatakan untuk kombinasi tersebut. Klaim ini bersifat spesifik skenario terutama void dan SPARSE. Pada DENSE tanpa void EEDBR tetap lebih unggul secara signifikan.

Syarat K5 (lima kriteria klaim) terpenuhi hanya dalam desain terkunci dengan margin kemajuan tiga dimensi (3D) $\delta=20$ m, gate (penentu status void) dan trigger (pemicu pemulihan) memakai tes kemajuan yang sama secara bersamaan, 30 seed, dan biaya delay dilaporkan pada Tabel 4.10. Klaim signifikansi tidak diperluas ke luar desain terkunci. Uji generalisasi topologi pada Bab IV Subbab 4.5 bersifat deskriptif dan tidak dipakai untuk memperkuat klaim K5+.

Di luar kombinasi tersebut, VBF tetap lebih tinggi pada SPARSE/NO_VOID (52,0% vs 48,9%) dan EEDBR lebih tinggi pada DENSE/NO_VOID (51,5% vs 44,0%) serta DENSE/SMALL_VOID (50,2% vs 45,3%). GDSF juga kalah secara signifikan dari EEDBR pada DENSE/NO_VOID ($\Delta=-7,4$ pp, $p<0,0001$) dan DENSE/SMALL_VOID ($\Delta=-4,8$ pp, $p=0,0009$). Temuan ini menegaskan bahwa mekanisme progress menguntungkan terutama pada skenario void, bukan pada semua kondisi.

Secara konsisten, mekanisme kemajuan tiga dimensi (3D) $\delta=20$ m mengganti sebagian transmisi serakah (greedy, memilih penerus terdekat ke sink) yang gagal dengan mode cadangan (fallback) yang lebih mahal secara delay. Penurunan tx/delivered dan energi/delivered kuat pada SPARSE, tetapi pada MEDIUM/DENSE keunggulan efisiensi tidak konsisten dan harus dibaca bersama biaya delay. Kenaikan delay mencapai +716 ms pada SPARSE/LARGE_VOID melawan VBF. Gambar 4.3 memetakan pertukaran manfaat tersebut dalam satu bidang, yaitu $\Delta$PDR terhadap $\Delta$delay untuk seluruh 27 perbandingan berpasangan.

## 4.5 Uji Generalisasi Topologi

### 4.5.1 Latar Belakang dan Desain

Uji generalisasi ini dilakukan sebagai respons atas kekhawatiran *external validity* (keberluasaan hasil di luar kondisi uji) dari matriks utama (1080 run) yang hanya mencakup satu titik jangkauan transmisi (transRange = 250 m) pada matriks utama, tiga ukuran void, dan tiga densitas. Untuk memvalidasi apakah keunggulan GDSF pada skenario void dan SPARSE serta keterbatasannya pada DENSE bersifat robust (tetap kokoh) di luar *design space* (ruang desain yang diuji) terkunci tersebut, dilakukan pengembalian penuh (*full rollback*) ke kode *baseline* terverifikasi (hash `dgsf.cc` 299e8b05..., diverifikasi 12/12 metrik bit-identik dengan matriks4 pada 3 run uji), lalu eksperimen generalisasi dijalankan pada *harness* yang sama.

*Harness* hanya menerima dua parameter CLI baru (`--transRange` dan `--voidRadius`) dengan nilai default identik dengan *baseline* (250 m, sedangkan `--voidRadius = 0` berarti mengikuti tipe *void* 0/80/150 m untuk NO_VOID/SMALL_VOID/LARGE_VOID). Logika routing GDSF dan DBR **tidak diubah**. Kode yang diuji adalah *baseline* yang persis sama dengan matriks utama (rollback terverifikasi bit-exact).

Desain eksperimen terdiri atas 18 kondisi × 2 protokol (GDSF vs DBR) × 3 *seed* = 108 run. Variasi yang diuji adalah sebagai berikut.
- Jangkauan transmisi diuji pada 150 m, 250 m sebagai baseline, dan 350 m melalui `--transRange`.
- Radius *void* diuji pada 0 m untuk NO_VOID, 60 m, 80 m sebagai baseline, 150 m, dan 200 m melalui `--voidRadius`.
- Densitas yang diuji adalah SPARSE, MEDIUM, dan DENSE.

Semua 108 file JSON valid. 0 *failure*. Model PHY (lapisan fisik) *harness* tidak menjatuhkan paket tabrakan (*collision_flag* ≈ 0), sehingga metrik variasi *link-loss* / reliabilitas tautan berbasis PHY seperti ETX (perkiraan jumlah transmisi) dan PRR (rasio penerimaan paket) tidak memiliki variasi informasi. Kualitas tautan tidak dievaluasi dalam uji ini.

### 4.5.2 Hasil Agregat

Rata-rata dihitung dari 18 kondisi dengan masing-masing kondisi dirata-ratakan dari 3 *seed* — termasuk C10 dan C13; nilai 10 *seed* pada kedua kondisi tersebut (Subbab 4.5.3) hanya dilaporkan secara deskriptif dan tidak dicampur ke dalam agregat ini.
- **PDR**

  GDSF 0,3590 vs DBR 0,3095 ($\Delta$ +4,94 pp)
- **Energi per paket terkirim**

  GDSF 5,956 J vs DBR 6,953 J
- **Delay rata-rata**

  GDSF 2356 ms vs DBR 1684 ms

GDSF menang pada **16 dari 18 kondisi**. Kemenangan terbesar adalah C17 (R350 m / *void* 200 m / SPARSE, $\Delta$ +21,70 pp), disusul C02 (R150 m / *void* 80 m / MEDIUM, $\Delta$ +15,51 pp), C04 (R150 m / *void* 0 m / DENSE, $\Delta$ +14,60 pp), dan C01 (R150 m / *void* 0 m / SPARSE, $\Delta$ +14,22 pp) — tiga kondisi terakhir berada pada jangkauan 150 m tempat DBR turun tajam hingga PDR 0,0000–0,1844 tergantung densitas. Dua kondisi R150 lainnya (C03 $\Delta$ +1,56 pp dan C05 $\Delta$ +8,98 pp) justru berselisih kecil, sehingga tidak semua kemenangan pada jangkauan 150 m merupakan yang terbesar. GDSF juga lebih efisien energi secara agregat (rata-rata 5,956 J vs 6,953 J) namun mengorbankan delay lebih tinggi (rata-rata +671,8 ms, dibulatkan +672 ms). Gambar 4.4 menampilkan selisih PDR pada 18 kondisi tersebut berdasarkan 3 *seed*, sedangkan dua kondisi yang berada di bawah garis nol kemudian diperluas menjadi 10 *seed* dengan selisih $\Delta$ −3,21 pp dan $\Delta$ −6,92 pp sebagaimana dibahas pada Subbab 4.5.3.

### 4.5.3 Dua Kondisi dengan Indikasi Penurunan

Dua kondisi di mana GDSF menunjukkan indikasi penurunan terhadap DBR (hasil 10 *seed* setelah penambahan 7 *seed* per kondisi)

1. **C10 R250 m, *void* 200 m, DENSE**

   - PDR GDSF 0,3180 berbanding DBR 0,3501, sehingga $\Delta$ −3,21 pp.
   - Median $\Delta$ −3,06 pp dengan SD (simpangan baku) 7,62 pp.
   - GDSF lebih tinggi pada 3/10 *seed* dan sign-test dua arah eksak menghasilkan $p = 0,3438$.
   - Energi GDSF 8,721 J berbanding DBR 8,265 J.

2. **C13 R350 m, NO_VOID, SPARSE**

   - PDR GDSF 0,4233 berbanding DBR 0,4924, sehingga $\Delta$ −6,92 pp.
   - Median $\Delta$ −4,39 pp dengan SD 10,51 pp.
   - GDSF lebih tinggi pada 3/10 *seed* dan sign-test dua arah eksak menghasilkan $p = 0,3438$.
   - Energi GDSF 5,658 J berbanding DBR 4,965 J.

Kedua kondisi ini dipilih *post-hoc* (pemilihan setelah melihat data) dari screening 3 *seed* karena tampak terburuk. Penambahan *seed* menurunkan *noise* (gangguan acak pada estimasi) tetapi **tidak menghilangkan bias seleksi**. Hasil ini bersifat **deskriptif**, bukan uji konfirmatori independen, dan tidak boleh dipakai untuk klaim populasi. Karena $p = 0,3438 > 0,01$, tidak ada bukti signifikansi statistik. Keduanya dilaporkan sebagai indikasi penurunan untuk mencerminkan ketidakpastian ini.

### 4.5.4 Catatan Deskriptif dan Penambahan Seed

3 *seed* pada uji generalisasi bersifat **DESKRIPTIF**. Jangan menggunakan *p-value* atau klaim signifikansi statistik untuk uji ini. Data ini bertujuan mengidentifikasi tren dan indikasi penurunan untuk merancang eksperimen confirmatory (konfirmatif) di masa depan dengan *seed* lebih banyak.

Setelah screening 3 *seed*, ada tambahan 7 *seed* per kondisi (2 kondisi × 2 protokol × 7 *seed* tambahan = 28 run) pada C10 dan C13 untuk mengurangi *noise* estimasi. Masing-masing kondisi kini memiliki 10 *seed*. Catatan metodologis tetap berlaku bahwa pemilihan *post-hoc* berarti hasil ini tetap deskriptif dan tidak menghilangkan bias seleksi.

## 4.6 Pertukaran PDR dan Energi

Pada matriks utama, pertukaran antara rasio paket berhasil diterima (PDR) dan energi per paket terkirim dapat dibaca langsung dari selisih GDSF terhadap DBR pada sembilan skenario. Tabel 4.11 menyajikan $\Delta$PDR dan $\Delta$E untuk kesembilan skenario tersebut. Nilai $\Delta$PDR diambil dari Tabel 4.10, sedangkan nilai $\Delta$E dihitung dari rata-rata energi per paket terkirim pada Tabel 4.1 sampai Tabel 4.9 sehingga subbab ini tidak menambah pengukuran baru.

**Tabel 4.11.** Selisih PDR dan energi per paket terkirim GDSF terhadap DBR pada sembilan skenario matriks utama.

| Densitas | Void | $\Delta$PDR (pp) | $\Delta$E per paket (J) |
|---|---|---:|---:|
| SPARSE | NO_VOID | +8,1 | -0,76 |
| SPARSE | SMALL_VOID | +9,2 | -0,87 |
| SPARSE | LARGE_VOID | +10,6 | -1,51 |
| MEDIUM | NO_VOID | +1,2 | +0,01 |
| MEDIUM | SMALL_VOID | +4,6 | -0,43 |
| MEDIUM | LARGE_VOID | +5,7 | -0,75 |
| DENSE | NO_VOID | -1,1 | +0,18 |
| DENSE | SMALL_VOID | +1,0 | -0,09 |
| DENSE | LARGE_VOID | -0,5 | +0,03 |

Enam dari sembilan skenario berada pada zona yang menguntungkan GDSF pada kedua metrik, yaitu SPARSE pada ketiga tipe void, MEDIUM pada SMALL_VOID dan LARGE_VOID, serta DENSE pada SMALL_VOID. Pada zona tersebut $\Delta$PDR berkisar dari +1,0 sampai +10,6 pp dengan penghematan energi dari 0,09 sampai 1,51 J per paket terkirim. Skenario MEDIUM/NO_VOID meningkat pada PDR sebesar +1,2 pp dengan energi hampir setara, yaitu +0,01 J, sedangkan dua skenario DENSE, yaitu NO_VOID dan LARGE_VOID, sedikit menurun pada PDR sekaligus sedikit meningkat pada energi.

Gambar 4.5 memetakan kesembilan titik tersebut pada satu bidang dengan garis nol pada kedua sumbu. Enam titik berada di sisi kanan garis nol $\Delta$PDR dan di bawah garis nol $\Delta$E, yang berarti GDSF sekaligus meningkatkan PDR dan menurunkan energi per paket terkirim. Selisih energi terbesar terjadi pada SPARSE/LARGE_VOID, yaitu -1,51 J bersama $\Delta$PDR +10,6 pp. Dua titik DENSE berada di sisi yang kurang menguntungkan dengan selisih kecil, yaitu -1,1 pp dengan +0,18 J pada NO_VOID dan -0,5 pp dengan +0,03 J pada LARGE_VOID.

Pola tersebut sejalan dengan pembacaan pada Subbab 4.4 bahwa keunggulan efisiensi GDSF kuat pada SPARSE dan tidak konsisten pada MEDIUM serta DENSE. Pada uji generalisasi, arah yang sama terlihat pada energi agregat 18 kondisi, yaitu 5,956 J untuk GDSF berbanding 6,953 J untuk DBR sebagaimana dibahas pada Subbab 4.5.2. Karena dihitung dari rata-rata tabel yang sama, Tabel 4.11 dan Gambar 4.5 bersifat deskriptif dan tidak menambah klaim signifikansi di luar syarat K5 pada Subbab 4.4.
