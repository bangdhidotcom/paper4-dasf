# Laporan Analisis & Kandidat Pembersihan — `E:\paper-4\research`

**Banner status:** laporan cleanup historis 16 Nov 2026; angka "2.970 JSON / 11 protokol" sudah usang; status final = 1.080 JSON / 4 protokol.

Tanggal audit: 16 Nov 2026 · Total ukuran direktori: **740 MB** (Windows) + **~1,15 GB** (`~/` di WSL Ubuntu)

> **STATUS: CLEANUP SUDAH DIEKSEKUSI (16 Nov 2026, 18:4x).**
> - Windows: `E:\paper-4\research` 740 MB → **83,5 MB**. Karantina: `E:\paper-4\_karantina_20261116` (647 MB).
> - WSL: `~/` → hanya `_karantina_20261116` (402 MB) + `ns-3.42` (745 MB) + symlink `ws_results`.
> - Belum ada yang di-`delete` permanen. Hapus folder karantina setelah ±1 minggu kalau tidak ada masalah.
> - Duplikat sitasi #6/#12 sudah dibereskan (lihat §2 prioritas C no. 11).

---

## 0. Klarifikasi penting soal "sinkron dengan WSL"

Yang **benar-benar** sama antara Windows dan WSL hanya satu:

| Path Windows | Path WSL | Status |
|---|---|---|
| `E:\paper-4\research\ws_results` | `~/ws_results` → symlink ke `/mnt/e/paper-4/research/ws_results` | **Sama persis** (1 folder, 2 nama) |
| `E:\paper-4\research\*` (lainnya) | — | **Tidak** ada di WSL |

Sumber kebingungannya: WSL punya **salinan ns-3 sendiri** di home (`~/ns-3`, `~/ns-3.42`, `~/ns-3.42-build`) yang **terpisah total** dari folder `ns-3.*` di Windows.

**Mana yang otoritatif (source of truth)?**

| Aset | Yang dipakai | Bukti |
|---|---|---|
| Kode aqua-sim-ng (DASF dkk) | **WSL** `~/ns-3.42/src/aqua-sim-ng` | 45 file modified, `aqua-sim-routing-dasf.cc` 1057 baris (Windows: 901 baris, 13 Nov) |
| Binary simulasi | **WSL** `~/ns-3.42/build/src/aqua-sim-ng/ns3.42-uwsn-microbench-default` | build 15 Nov 20:52, dipakai `run_experiment.py` |
| Hasil eksperimen | **Windows = WSL** (`ws_results`) | 2.970 JSON + `summary_all_runs.csv` (2.970 baris) — **LENGKAP** |
| Draft skripsi | **Windows** `draft/` | docx+pdf final 15 Nov 06:09 |
| Referensi PDF | **Windows** `reference/` | 25 PDF + 7 fulltext + .bib/.csv/.json |

Kesimpulan: **kode ada di WSL**, **data & naskah ada di Windows**. Folder `ns-3.*` di Windows hanyalah salinan lama/kerja yang sudah tidak dipakai.

---

## 1. Peta fungsi tiap folder (hasil analisis)

| Item | Ukuran | Isi / Fungsi | Status |
|---|---|---|---|
| `ws_results/` | 4,5 MB | 2.970 JSON hasil (11 protokol × 3 densitas × 3 tipe void × 30 seed) + CSV ringkasan + log | **DATA FINAL — JANGAN HAPUS** |
| `reference/` | 77 MB | 25 PDF paper + 7 fulltext + `references_master.{bib,csv,json}` | **AKTIF — JANGAN HAPUS** |
| `draft/` | 5,9 MB | `final/` (docx+pdf), `figures/` (4 gambar + logo), generator gambar, `pedoman-penulisan/` | **AKTIF — JANGAN HAPUS** |
| `arsip/` | 1,2 MB | Versi docx lama + PDF transkrip nilai | Arsip (boleh disimpan, kecil) |
| `experiment/` | 56 KB | Dokumen metodologi (protocol, metrics, reproducibility) | Aktif, kecil |
| `ns-3.42-full/` | 272 MB | Clone ns-3.42 murni, **tanpa** aqua-sim-ng, tanpa build | **SAMPAH** |
| `ns-3.42/` (Windows) | 150 MB | Salinan lama + **246 file di root** (add_*_debug.py, fix_*.py, debug_vbf*.py) | **USANG** |
| `ns-3.41/` | 117 MB | Clone ns-3.41 murni, tanpa aqua-sim-ng, tanpa build | **SAMPAH** |
| `backup_draft_sebelum_cleanup_2026-11-15.zip` | 64 MB | Snapshot 573 file: puluhan varian docx uji coba (`test_*.docx`, `TA_..._sebelum_perbaikan1..13.docx`) yang sudah dihapus | Redundan (final sudah ada) |
| `ns-allinone-3.42.tar.bz2` | 40 MB | Source tarball ns-3.42 (bisa diunduh ulang) | Redundan |
| `aqua-sim-ng/` (root) | 9,8 MB | Clone upstream aqua-sim-ng, `git status` bersih, tidak ada modifikasi | Redundan |
| `src/aqua-sim-ng/` | 1,4 MB | **Hanya 1 file**: salinan binary `ns3.42-uwsn-microbench-default` | Redundan |
| 32 file `.py`/`.sh` di root | ~90 KB | Sisa iterasi debug (nama protokol lama `DBRDAF`, path `/home/xsar/ns-3.42/results` yang tak ada, `9cond_all_merged.json` yang sudah tidak ada) | Sampah |

---

## 2. Kandidat hapus — WINDOWS (`E:\paper-4\research`)

Total yang bisa dibersihkan: **≈ 656 MB dari 740 MB (89%)**

### Prioritas A — aman, tidak ada karya unik di dalamnya

| # | Target | Ukuran | Alasan |
|---|---|---|---|
| 1 | `ns-3.42-full/` | 272 MB | Clone ns-3.42 upstream murni. Tidak ada `src/aqua-sim-ng`, tidak ada `build/`. 186 MB-nya cuma pack git history ns-3. |
| 2 | `ns-3.41/` | 117 MB | Clone ns-3.41 upstream murni, tanpa modifikasi apa pun. |
| 3 | `ns-allinone-3.42.tar.bz2` | 40 MB | Arsip source resmi, bisa diunduh ulang kapan saja. |
| 4 | `aqua-sim-ng/` (root) | 9,8 MB | Clone upstream, `git status` bersih → tidak ada pekerjaan Anda di sini. |
| 5 | `src/aqua-sim-ng/ns3.42-uwsn-microbench-default` | 1,4 MB | Binary hasil compile, identik (MD5 sama) dengan yang ada di `ws_results/`. |
| 6 | `ws_results/ns3.42-uwsn-microbench-debug` | 1,4 MB | Binary debug, duplikat byte-per-byte dari #5. |
| 7 | `ws_results/debug/` | 2 file | `dbr_sparse_novoid_seed1.json`, `test_single.json` — hasil uji coba. |
| 8 | 32 skrip satu-kali-pakai di root | ~90 KB | Lihat daftar di §4. |

### Prioritas B — aman, tapi sebaiknya diarsipkan dulu (bukan langsung delete)

| # | Target | Ukuran | Catatan |
|---|---|---|---|
| 9 | `ns-3.42/` (Windows) | 150 MB | Kode di dalamnya **lebih tua** dari WSL (dasf.cc 13 Nov vs 15 Nov). **Sebelum hapus**, simpan `ns-3.42/src/aqua-sim-ng` (~3 MB) ke zip — hanya untuk jaga-jaga ada file unik (`hhvbf_test.cc`, `vapr_test.cc`, `topology_gen_test.cc`) yang tidak ada di WSL. |
| 10 | `backup_draft_sebelum_cleanup_2026-11-15.zip` | 64 MB | Isinya 573 file varian docx uji layout. Yang final sudah ada di `draft/final/`. Simpan 1–2 minggu lagi lalu hapus. |

### Prioritas C — duplikat file (kecil, tapi bikin bingung)

| # | Target | Masalah |
|---|---|---|
| 11 | `reference/papers/12_Wahid_2011_EEDBR.pdf` | **Sudah ditangani.** File ini **identik (MD5 sama)** dengan `6_Haque_2020_UWSN_Routing_Survey.pdf` → isinya paper Haque (MDPI JSAN 2020), jadi nama file "EEDBR" itu salah. File `6_Haque_...pdf` sendiri **sudah benar** (terverifikasi: Haque, Kabir, Abdelgawad — JSAN 9(2):13, 2020, DOI 10.3390/jsan9020013). Pengganti yang benar sudah diunduh: **`reference/papers/12_Wahid_2012_EEDBR.pdf`** (Wahid & Kim, IJDSN 8(4):307246, DOI 10.1155/2012/307246, open access CC BY, 11 halaman) + full text di `reference/papers_text/12_Wahid_2012_EEDBR_fulltext.txt`. |
| 12 | `arsip/TA_DASF_Bab1_Bab2.docx` | **Identik** dengan `draft/TA_DASF_Bab1_Bab2.backup_v3.docx` (15 Nov 02:13). |
| 13 | `draft/pedoman-penulisan/Logo_umm.png` | Duplikat `draft/figures/logo_umm.png`. |
| 14 | `draft/TA_DASF_Bab1_Bab2.pdf` + `.docx` | Versi 03:01, disusul `draft/final/...pdf` (06:05, 512 KB) dan `...docx` (06:09). Kalau `final/` sudah benar → yang di root `draft/` boleh masuk arsip. |

---

## 3. Kandidat hapus — WSL (`/home/xsar`)

Total yang bisa dibersihkan: **≈ 402 MB dari ~1,15 GB**

| # | Target | Ukuran | Alasan |
|---|---|---|---|
| 1 | `~/ns-3/` | 244 MB | ns-**3.49** + `scratch/wsn_profile.cc`, `smoke_lrwan.cc`, `m4_probe*.cc`. Ini eksperimen WSN/LoRa **16 Okt** — tidak berhubungan dengan thesis aqua-sim. Fungsi utamanya juga diambil alih keseluruhan oleh `~/ns-3.42`. |
| 2 | `~/ns-3.42-build/` | 112 MB | Salinan ns-3.42 + `scratch/gate3-debug1..21.cc`, `smoke-test-5-protocols.cc` (8 Nov). Sudah digantikan `~/ns-3.42`. |
| 3 | `~/ns-3.49.tar.bz2` | 46 MB | Tarball source, sudah diekstrak ke `~/ns-3`. |
| 4 | `~/hst-install-ubuntu.sh`, `~/hst-install.sh` | 97 KB | Installer HestiaCP — tidak relevan. |
| 5 | `~/mqtt-docker-lab/` | 28 KB | Lab MQTT 15 Okt, di luar topik thesis. Pindah ke arsip kalau masih ingin disimpan. |
| 6 | `~/.zcompdump*` (3 file) | ~220 KB | Cache zsh, dibuat ulang otomatis. |
| 7 | `~/ws_results` (symlink) | 0 | Biarkan — ini jembatan ke data Windows. |

**JANGAN hapus `~/ns-3.42`** (745 MB, tapi 590 MB-nya `cmake-cache/` + `build/` yang bisa di-rebuild). Ini satu-satunya environment yang bisa langsung dipakai kalau perlu re-run / revisi. Kalau suatu saat butuh ruang disk, urutan amannya: hapus `~/ns-3.42/cmake-cache` (427 MB, dibuat ulang otomatis saat build) **dulu**, baru pertimbangkan yang lain — tapi disk `/` baru terpakai 6,2 GB dari 1007 GB, jadi **tidak ada urgensi**.

---

## 4. Daftar 32 skrip root yang boleh dihapus

Satu-kali-pakai (sudah diterapkan ke source), atau **rusak/usang**:

```
build_dasy.sh          build_test.sh          check_data.sh          test_all.sh
test_dasy.sh           test_large_void.sh     test_protos.sh         check_details.py
check_more.py          check_sdt.py           check_sdt2.py          dbg_styles.py
debug_test.py          dump_target.py         fix_cmake.py           fix_cmake2.py
fix_cmake3.py          fix_cmake4.py          fix_cmake5.py          fix_dasm_bugs.py
fix_log_component.py   fix_microbench.py      fix_microbench2.py     fix_microbench_final.py
fix_microbench_v3.py   fix_protomap.py        fix_targetpos.py       monitor_experiment.py
run_10seeds.py         test_exp.py            test_orig.py           test_run.py
```

Bukti usang (contoh):
- `build_dasy.sh` / `build_test.sh` / `test_all.sh` / `monitor_experiment.py` masih memakai nama protokol lama **`DBRDAF`/`DBRDAF.cc`** dan path `/home/xsar/ns-3.42/results` yang sudah tidak ada.
- `check_data.sh` membaca `9cond_all_merged.json` yang sudah tidak ada di direktori.
- `fix_cmake1..5.py`, `fix_microbench*.py`, `fix_targetpos.py` mengedit `E:\paper-4\research\ns-3.42\...` (salinan Windows yang akan dihapus).
- `test_orig.py` menulis ke `ws_results/experiment` — **hati-hati**, ini bisa mengotori data final.

### Yang HARUS tetap di root
```
run_experiment.py        # runner eksperimen yang benar (path WSL, 11 protokol)
check_progress.py        # monitor cepat progress
extract_pdf_text.py      # generator reference/papers_text (masih relevan)
extract_all.py           # batch extractor PDF -> text
DASF_BENCHMARK_SUMMARY.md, DASF_BUG_ANALYSIS.md,
DASF_PARALLEL_FALLBACK_INSIGHT.md, THESIS_DASF_REFERENCE.md
```
`EXPERIMENT_GUIDE.md` sudah menyesatkan (menjelaskan struktur `results/`, 5 protokol, `quick_test.sh` yang tidak ada) → pindahkan ke `arsip/` atau hapus.

---

## 5. Cara eksekusi (aman, bertahap)

Saran: **jangan langsung `Remove-Item`**. Pindahkan ke satu folder karantina, pakai 1 minggu, baru hapus.

```powershell
# Windows — dari E:\paper-4\research
$q = "E:\paper-4\_karantina_20261116"

# 1) aman (prioritas A)
New-Item -ItemType Directory -Force $q | Out-Null
Move-Item ns-3.42-full, ns-3.41, ns-allinone-3.42.tar.bz2, aqua-sim-ng, src, ws_results\debug $q
Remove-Item ws_results\ns3.42-uwsn-microbench-debug

# 2) prioritas B — arsipkan dulu modul aqua-sim-ng Windows
Compress-Archive -Path ns-3.42\src\aqua-sim-ng -DestinationPath "$q\ns-3.42-win-src-aqua-sim-ng.zip"
Move-Item ns-3.42, backup_draft_sebelum_cleanup_2026-11-15.zip $q
```

```bash
# WSL — jalankan sebagai user xsar (TIDAK perlu sudo, semua file milik xsar)
mkdir -p ~/_karantina_20261116
mv ~/ns-3 ~/ns-3.42-build ~/ns-3.49.tar.bz2 ~/hst-install.sh ~/hst-install-ubuntu.sh ~/mqtt-docker-lab ~/_karantina_20261116/
rm -f ~/.zcompdump ~/.zcompdump-DESKTOP-CI1SGAM-5.9 ~/.zcompdump-DESKTOP-CI1SGAM-5.9.zwc
df -h ~        # cek ulang
```

```powershell
# Setelah seminggu tanpa masalah:
Remove-Item E:\paper-4\_karantina_20261116 -Recurse -Force
```
```bash
rm -rf ~/_karantina_20261116
```

---

## 6. Temuan sampingan yang LEBIH PENTING dari urusan cleanup

Saat memeriksa `ws_results`, ada masalah data yang harus Anda tahu sebelum menulis Bab 4:

**a) 6 dari 11 protokol menghasilkan PDR = 0 di SEMUA 270 run** (`EEDBR`, `IDBR`, `SDBR`, `DBR-SA`, `PDBR`, `QDBR`).
Contoh `EEDBR_MEDIUM_SMALL_VOID_seed1.json`: `sourceSent=80`, `totalRecvPkts=0`, `totalSendUpPkts=0`, `avgEnergyJ=0.792` (konstan). Artinya paket dikirim tapi **tidak ada satu pun yang diterima/send-up** → protokolnya tidak benar-benar berjalan (kemungkinan besar registrasi nama protokol / integrasi sink trace belum tersambung), bukan sekadar metrik kosong.

**b) Metrik DASF sendiri tidak konsisten**
`DASF_MEDIUM_SMALL_VOID_seed1.json`: `pdrUnique = 1.0125` (**> 100%**), `fallbackActivatedPct = 341.25` (**> 100%**), `avgDelayMs = 49023` (49 detik dari simTime 100 s). Ini tanda pembilang/penyebut metrik salah hitung.

Konsekuensi: hasil 2.970 run itu **belum layak dipakai sebagai data skripsi** sampai dua bug di atas diperbaiki dan eksperimen dijalankan ulang. Kabar baiknya, infrastruktur (topologi, runner 30 seed, CSV) sudah rapi — perbaikannya terpusat di `uwsn-microbench.cc` (registrasi protokol + penghitungan PDR/fallback) dan `aqua-sim-sink.cc`.
