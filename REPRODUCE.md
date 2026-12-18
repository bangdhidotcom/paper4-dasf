# REPRODUCE.md — Paket Reproduksi Eksperimen DASF

Panduan langkah-demi-langkah untuk mereproduksi seluruh hasil kuantitatif tesis
**DASF (Depth-Aware Sector-based Forwarding)** dari nol: build simulator, menjalankan
1.080 run matriks, menghasilkan statistik, hingga generator Bab 4.

## 0. Dua repo

| Repo | Isi |
|---|---|
| `https://github.com/bangdhidotcom/paper4-dasf` | Repo ini: skrip riset, 1.080 JSON hasil, naskah, statistik |
| `https://github.com/bangdhidotcom/aqua-sim-ng` | Fork Aqua-Sim-NG (ns-3.42) berisi protokol **DASF**, **EEDBR**, harness `uwsn-microbench`, dan topology generator |

## 1. Prasyarat

- Linux asli atau **WSL2 Ubuntu** (pipeline referensi berjalan di WSL2 Ubuntu, 4 core).
- `cmake` ≥ 3.16, `g++`, `python3`, `git`, `curl`, `tar`.
- Disk ± 3 GB (ns-3.42 + build) di luar lokasi repo ini.
- Python **stdlib saja** untuk statistik (tidak perlu scipy/numpy).

## 2. Setup sekali jalan

```bash
bash setup.sh
```

Yang dilakukan `setup.sh` (idempoten, boleh dijalankan berulang):
1. Cek dependensi.
2. Unduh ns-3.42 dari arsip GitLab ns-3-dev (URL resmi nsnam.org untuk 3.42
   mengembalikan 404 — sudah diverifikasi 2026-11-23), ekstrak ke `$HOME/ns-3.42`.
3. Clone fork `bangdhidotcom/aqua-sim-ng` ke `$NS3_DIR/src/aqua-sim-ng`. **Pin versi:** kampanye matriks utama memakai commit `7e0bf6be95d5804408e4134ff56b5b0bd257d2da` (2026-11-23, HEAD `master` per Desember 2026) — jalankan `git checkout 7e0bf6b` setelah clone agar build identik.
4. Configure (`Unix Makefiles`, `Debug`) + build target `uwsn-microbench`.
5. Smoke test 1 run pendek → verifikasi JSON keluaran (`generated > 0`, `pdr ∈ [0,1]`).

Setup dianggap **PASS** bila tercetak `smoke OK: ... pdr=...`.

## 3. Reproduksi data (1.080 run)

```bash
./run_matrix4.sh        # 4 protokol x 3 densitas x 3 void x 30 seed
bash monitor_matrix.sh  # pantau progress
```

- Satu run = satu file JSON: `$MATRIX_DIR/<DENSITY>/<VOID>/<PROTO>_<seed>.json`.
- `xargs -P4` → 4 worker paralel. **Resume otomatis**: run yang JSON-nya sudah ada
  dan valid dilewati, jadi skrip boleh dihentikan/dilanjutkan kapan pun.
- Konfigurasi: `simTime=100 s`, seed 1..30, area 1000×500×100 m.

**Waktu (berbasis bukti, bukan tebakan):** kampanye asli pada mesin referensi
berjalan dari 18 Nov 2026 16:15 hingga 20 Nov 2026 20:27 (mtime JSON pertama →
terakhir) = **±52 jam wall-clock dengan 4 worker, termasuk jeda antar-sesi dan
retry 60 run yang timeout**. Sediakan **1–3 hari** untuk 1.080 run penuh di mesin
serupa; run ringan (SPARSE) jauh lebih cepat daripada DENSE.

## 3b. Reproduksi uji generalisasi topologi (108 + 20 run)

```bash
./run_gen.sh              # 18 kondisi x {DASF,DBR} x 3 seed = 108 run
bash run_gen_confirm.sh   # konfirmasi C10 & C13 sampai seed 10 = 20 run
python3 summarize_gen.py  # -> summary_gen.csv + LAPORAN_GENERALIZATION.md
python3 summarize_confirm.py  # -> sign-test C10/C13 (p = 0,3438)
```

- Kondisi terdaftar di `gen_conditions.txt` (jangkauan 150/250/350 m × void
  0–200 m × SPARSE/MEDIUM/DENSE); output ke `ws_results/generalization/Cxx_*/`.
- **Syarat kode:** harness dengan opsi CLI `--transRange` dan `--voidRadius`.
  Opsi ini **belum ada di commit `7e0bf6b`** — kampanye umum memakai salinan
  kerja WSL yang dimodifikasi (satu file, belum di-commit). Diff persisnya
  diarsipkan di **`code/uwsn-microbench_generalization.patch`** (18+/6−,
  diekstrak 2026-12-17). Untuk mereproduksi:

  ```bash
  cd $NS3_DIR/src/aqua-sim-ng
  git checkout 7e0bf6b
  git apply /mnt/e/paper-4/research/code/uwsn-microbench_generalization.patch
  # lalu build ulang target uwsn-microbench, jalankan run_gen.sh
  ```

- Catatan: folder `code/` di repo ini hanya dokumentasi lihat-saja
  (lihat `code/README.md`); sumber build yang hidup ada di WSL dan fork GitHub.

## 4. Statistik

```bash
python3 matrix4_stats.py
```

Output:
- `matrix4_summary.csv` — 36 baris (9 skenario × 4 protokol): mean, **95% CI
  t(df=29)**, SD, delay, hops, energi per paket terkirim.
- `matrix4_stats.txt` — ringkasan + **Wilcoxon berpasangan** per skenario
  (koreksi varian `sqrt(var)` — versi sebelum 18 Nov 2026 INVALID, lihat Bab 3 §4).

Recheck statistik lanjutan (2026-12-17, tidak mengubah keluaran di atas):

```bash
python3 p0_recheck.py     # -> _audit_reports/20_p0_stats_recheck.txt
```

- Koreksi **Holm-Bonferroni** atas 27 uji: menyisakan 6 kombinasi pada taraf
  keluarga α=0,05 dan 3 pada α=0,01 (11 K5+ pada `matrix4_stats.txt` = gate
  nominal, bukan family-wise).
- **Sensitivitas tanpa seed 1** (n=29): ke-11 kombinasi K5+ bertahan, 0 gugur/0 masuk.
- Effect size rank-biserial (K5+: 0,58–0,99) dan MDES per kombinasi (2,7–9,0 pp).

```bash
python3 bab4_from_matrix.py   # -> draft/bab4_results.md (generator Bab 4)
```

## 5. Hasil acuan (PDR mean %, 30 seed) — kecocokan = reproduksi berhasil

| Densitas | Void | DBR | EEDBR | VBF | DASF |
|---|---|---|---|---|---|
| SPARSE | NO_VOID | 40.8 | 42.8 | 52.0 | 48.9 |
| SPARSE | SMALL_VOID | 38.1 | 38.5 | 42.0 | 47.3 |
| SPARSE | LARGE_VOID | 33.4 | 32.7 | 29.9 | **43.9** |
| MEDIUM | NO_VOID | 45.5 | 46.9 | 45.4 | 46.6 |
| MEDIUM | SMALL_VOID | 41.3 | 46.2 | 42.6 | 45.9 |
| MEDIUM | LARGE_VOID | 38.0 | 41.3 | 25.9 | 43.7 |
| DENSE | NO_VOID | 45.1 | 51.5 | 41.1 | 44.0 |
| DENSE | SMALL_VOID | 44.4 | 50.2 | 39.3 | 45.3 |
| DENSE | LARGE_VOID | 42.7 | 45.1 | 24.0 | 42.2 |

Nilai di atas diambil dari `matrix4_summary.csv` yang sudah tercakup di repo.
Reproduksi penuh diharapkan selisihnya kecil (topologi seedable, tapi versi
compiler/library bisa menggeser RNG). Selisih besar = selidiki build dulu.

## 6. Definisi metrik (dari JSON keluaran simulator)

| Kunci JSON | Arti |
|---|---|
| `generated` / `delivered` | Paket dibuat sumber / diterima sink (basis PDR) |
| `pdr` | `delivered / generated` ∈ [0,1] |
| `avgDelayMs`, `p50DelayMs`, `maxDelayMs` | Delay end-to-end (ms) |
| `avgHops` + `hopsHistogram` | Rata-rata hop + distribusi |
| `dataTx` / `ctrlTx` / `routerTx` | Transmisi data / beacon / total di level routing |
| `txPerDelivered` | `dataTx / delivered` — efisiensi transmisi data (beacon dilaporkan terpisah lewat `ctrlTx`) |
| `totalEnergyJ`, `energyPerDeliveredJ` | Energi total (J) dan per paket terkirim |
| `fallbackSharePct` | % paket yang masuk mode fallback DASF |
| `throughputKbps` | Throughput diterima |
| `nodesWithEnergyModel` | Node ber-model energi (harus = totalNodes) |

## 7. Variabel lingkungan (semua optional)

| Variabel | Default (auto-detect) | Dipakai oleh |
|---|---|---|
| `RESEARCH_DIR` | direktori skrip itu sendiri | semua skrip `.sh` |
| `NS3_DIR` | `$HOME/ns-3.42` | `setup.sh`, `run_one4.sh`, `run_experiment.py` |
| `MATRIX_DIR` | `$HOME/matrix4` jika ada, else `$RESEARCH_DIR/ws_results/experiment/matrix4` | `run_matrix4.sh`, `matrix4_stats.py`, `bab4_from_matrix.py` |
| `WSL_DISTRO` / `WSL_USER` | `Ubuntu` / `xsar` | `run_experiment.py`, `smoke_test.py` (hanya saat dipanggil dari Windows) |

Nilai default di mesin referensi menghasilkan path yang sama seperti sebelum
parameterisasi — perilaku lama terjaga.

## 8. Catatan jujur (wajib dibaca sebelum mengutip angka)

1. **VBVA dieksklusi** dari matriks kuantitatif karena **gate runtime gagal**
   (simulasi 5 s butuh >900 s), bukan karena kalah metrik. Set kuantitatif:
   DBR, EEDBR, VBF, DASF.
2. **Seed 1 adalah trap** — jangan dipakai untuk klaim (anomali terdokumentasi
   di buku sakti). Klaim memakai 30 seed + CI + Wilcoxon.
3. **Klaim keunggulan DASF terikat syarat**: margin progres 3D δ=20 m,
   gate+trigger bersamaan, 30 seed, p<0,01, ΔPDR positif, dan **delay tradeoff
   hingga +716 ms** pada SPARSE/LARGE_VOID vs VBF. Tidak ada generalisasi
   "menang di semua skenario" (lihat `buku-sakti-...md` §16).
4. **Referensi**: PDF referensi TIDAK ikut repo (hak cipta pihak ketiga).
   `MANIFEST.json` memuat **24 entri** (per 2026-12-18): 14 kanonik tesis (nomor [1]–[14])
   + 10 referensi paper (nomor 15–25; nomor 22 menunggu unduh-manual) — daftar judul +
   hash SHA-256 + DOI di MANIFEST, status verifikasi DOI di `VERIFICATION_REPORT.md`
   (tesis) dan `reference/metadata/verifikasi_referensi_baru.md` (paper).
   Isi `reference/papers/` dikecualikan `.gitignore`.
5. **`arsip/`** (jejak kerja lama, ±290 file) ikut repo untuk transparansi;
   sebagian besar skrip di sana memakai path lama dan tidak dijamin jalan.
6. **Versi compiler dan library persis dari build kampanye (18–20 Nov 2026) tidak
   tertangkap di repo** — build memakai Debug + Unix Makefiles (`setup.sh`) di WSL2
   Ubuntu. Ini keterbatasan reproduksi yang diketahui: dampaknya hanya geser digit
   akhir RNG (lihat §5), bukan perubahan metode.

## 9. Struktur repo

```
paper4-dasf/
├── setup.sh, REPRODUCE.md, run_matrix4.sh, run_one4.sh   # pipeline
├── matrix4_stats.py, matrix4_summary.csv, matrix4_stats.txt  # statistik
├── bab4_from_matrix.py                                   # generator Bab 4
├── buku-sakti-pedoman-penelitian-dasf.md                 # pedoman hidup (§16 = status final)
├── ARAH_PENELITIAN_DASF.md, VERIFICATION_REPORT.md       # arah & verifikasi sitasi
├── ws_results/experiment/matrix4/                        # 1.080 JSON = sumber angka Bab 4
├── draft/                                                # naskah per bab (.docx/.md) + gambar
├── reference/                                            # metadata sitasi (PDF dikecualikan)
├── experiment/                                           # dokumen protokol (rencana Phase 7)
├── code/                                                 # dokumentasi kode simulator (lihat-saja)
│   ├── README.md, sync.ps1, push-wsl.sh, copy_ns3.sh     # mekanisme sync (di-commit)
│   ├── ns-3.42/                                           # COPY source ns-3.42 (154 MB, di-gitignore)
│   └── aqua-sim-ng/                                       # mirror git kode (di-gitignore)
└── arsip/                                                # jejak kerja lama
```

Kode simulator yang **hidup** (untuk build) ada di dua tempat: WSL
`/home/xsar/ns-3.42` dan fork GitHub `bangdhidotcom/aqua-sim-ng`; folder `code/`
di atas hanyalah salinan dokumentasi untuk ditunjukkan dari Windows.
