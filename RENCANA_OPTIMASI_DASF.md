# RENCANA OPTIMASI PROTOKOL DASF — P1 (Gate Progres Adaptif) + P2 (Header & Beacon)

**Tanggal:** 2026-11-23  
**Status:** **RENCANA. Belum ada kode yang diubah. Belum ada simulasi yang dijalankan.**  
**Path hasil uji:** `E:\paper-4\research\ws_results\debug\` — catatan: permintaan ditulis `ws_result/debug`, tetapi seluruh skrip dan data proyek memakai `ws_results` (plural), maka dipakai `ws_results/debug`. Data final `ws_results/experiment/matrix4/` **dilarang ditimpa**.

---

## 1. Tujuan dan batasan

Menerapkan dua perbaikan pada DASF tanpa mengubah kondisi eksperimen yang sudah menghasilkan Bab IV:

- **P1 — Gate progres topologi-adaptif:** membuat aturan progres 3D δ = 20 m bergantung pada kepadatan kandidat lokal, supaya tidak membebani DENSE dengan mekanisme yang hanya bermanfaat di SPARSE.
- **P2 — Reduksi overhead:** memangkas field header yang tidak dipakai dan mengurangi beacon periodik, karena transmisi data DASF sudah paling sedikit tetapi energi per transmisi paling mahal.

**Batasan keras:**

1. Topologi, posisi sink, jumlah sumber/relay, void radius, TX range, dan seed **tidak diubah**.
2. Trafik identik: 1 paket 100 B/detik/sumber @10 kbps, durasi 100 s, mulai t = 1 s.
3. Empat protokol pembanding tetap: DBR, EEDBR, VBF, DASF. VBVA tetap dikecualikan.
4. **Tanpa oracle:** keputusan hanya boleh memakai `m_neighborCache` yang diisi beacon. Dilarang membaca `voidType`, pusat void, atau ground truth dari harness.
5. Definisi metrik tidak diubah; PDR tetap paket unik `(srcId<<32)|seq` di sink.
6. Tidak boleh ada klaim K5 baru sebelum 30 seed dan uji statistik selesai.

---

## 2. Fakta baseline yang dipakai sebagai acuan

| Skenario | DBR PDR | DASF PDR | Δ PDR | ΔDelay | E/terkirim DASF vs DBR |
|---|---:|---:|---:|---:|---:|
| SPARSE / NO_VOID | 40,79 | 48,88 | +8,09 pp | +463 ms | 3,43 vs 4,19 J |
| SPARSE / SMALL_VOID | 38,10 | 47,33 | +9,23 pp | +462 ms | 3,54 vs 4,41 J |
| SPARSE / LARGE_VOID | 33,35 | 43,90 | +10,55 pp | +523 ms | 3,63 vs 5,14 J |
| MEDIUM / LARGE_VOID | 38,03 | 43,74 | +5,71 pp | +287 ms | 5,63 vs 6,38 J |
| DENSE / LARGE_VOID | 42,71 | 42,21 | **−0,50 pp** (p=0,8936) | +111 ms | 7,18 vs 7,15 J |

Penyebab DENSE tidak menang: hampir semua node punya tetangga lebih dekat ke sink, sehingga dead-end langka; gate δ=20 m memberi manfaat kecil tetapi biaya delay/header/beacon tetap dibayar. Di DENSE/LARGE_VOID, DASF `tx/terkirim` 60,95 vs DBR 104,15, tetapi `E/dataTx` 0,116 J vs 0,068 J.

---

## 3. Desain P1 — Gate progres topologi-adaptif

### 3.1 Aturan yang diusulkan

Perkenalkan satu helper tunggal, misalnya `HasSinkProgress(senderPos, senderDepth, myPos, myDepth)`, yang dipakai **semua** titik keputusan agar tidak terjadi perbedaan aturan (pelajaran Ide 1).

```text
neigh  = CountInRangeNeighbours()
shallow = CountShallowerCandidates()
scarce = (neigh < N_NEIGH) ATAU (shallow <= 1)      // N_NEIGH awal = 5, dikalibrasi di T2

JIKA scarce:
    shallower = (myDist < senderDist - 20.0)        // aturan δ=20 m dipertahankan
SELAMA ITU:
    shallower = (myDepth < senderDepth)             // aturan DBR: cukup lebih dangkal
```

**Larangan penting:** jangan pernah memakai `δ = 0` tanpa syarat kedalaman. Uji sebelumnya dengan δ = 0–2 m menghasilkan broadcast storm (79 transmisi per paket). Pada cabang "padat" tetap ada syarat `myDepth < senderDepth`.

`N_NEIGH = 5` adalah **nilai awal untuk dikalibrasi**, bukan konstanta final. Jika 3 seed menunjukkan regresi di SPARSE, naikkan ke 8; jika DENSE masih tidak membaik, turunkan ke 3.

### 3.2 Titik kode yang harus konsisten

| Lokasi | Baris (file `dasf.cc`) | Perlakuan |
|---|---|---|
| CHECK 1 penerimaan paket | 626–635 | pakai `HasSinkProgress()` |
| Trigger void | 713–715 | `CountProgressCandidates()` harus memakai δ efektif yang sama |
| `ClassifyVoid` | ~1280 | hitung kandidat memakai aturan yang sama |
| `SelectForwarder` / `CountForwardCandidates` | ~1196, ~1348 | pakai helper yang sama |
| Hold-time | ~880–890 | **tidak diubah**, tetap depth-shaped |

### 3.3 Mengapa aman

- Di SPARSE, `scarce = true` → perilaku identik dengan versi yang menang +8…+10 pp.
- Di DENSE, aturan kembali ke DBR-style → mengurangi filter berlebih dan berpotensi menurunkan delay/fallback tanpa mengubah jumlah transmisi secara liar.
- Semua informasi berasal dari tetangga yang terdengar via beacon; tidak ada kebocoran oracle.

**Risiko:** aturan bisa berubah di tengah rute bila jumlah tetangga berubah. Mitigasi: keputusan dihitung ulang secara deterministik per paket dari cache lokal, tanpa state tambahan.

---

## 4. Desain P2 — Reduksi header dan beacon

### 4.1 Audit header 60 B (`DASFHeader::GetSerializedSize`, `dasf.cc:122-136`)

| Field | Ukuran | Dipakai di | Keputusan |
|---|---:|---|---|
| `m_srcPos` | 12 B | `dasf.cc:1053, 1145` (update cache) | **tahan** |
| `m_targetPos` | 12 B | `dasf.cc:912` (fallback) | **tahan** |
| `m_fwdPos` | 12 B | `dasf.cc:633` (CHECK 1) | **tahan** |
| `m_senderDepth` | 4 B | hold-time | **tahan** |
| `m_deltaDepth` | 4 B | jendela fallback | **tahan** |
| `m_fallbackMode` | 1 B | tidak ada pemakaian di routing (verifikasi saat implementasi) | **hapus** |
| `m_voidDetected` | 1 B | tidak ada pemakaian di routing (verifikasi) | **hapus** |
| `m_seqNum` | 4 B | tidak ada pemakaian; duplikat memakai `m_pktId` | **hapus** |
| `m_pktId` | 4 B | deteksi duplikat | **tahan** |
| `m_hopCount` | 1 B | loop protection | **tahan** |
| `m_pktType` | 1 B | bedakan DATA/FALLBACK | **tahan** |
| `m_voidClass` | 1 B | parameter sektor | **tahan** |
| `m_recoveryHops` | 1 B | budget recovery | **tahan** |
| `m_nextHop` | 2 B | dibaca di `:653`, tetapi selalu ditulis 0 (`:579, :859, :1076`) | **hapus** + sederhanakan CHECK 2 |

Target: **60 B → 52 B** (penghematan 8 B ≈ 6,4 ms TxTime per hop @10 kbps). Ini kecil secara absolut; penghematan energi terbesar justru dari beacon.

Saat mengubah header, **wajib** menyinkronkan `GetSerializedSize()`, `Serialize()`, `Deserialize()`, `Print()`, dan getter/setter di `dasf.h`. Perhatikan gotcha lama: depth negatif ditulis sebagai U32 → gunakan bias `Z_BIAS` seperti kode sekarang.

### 4.2 Beacon (`dasf.cc:1510-1529`)

Kondisi aktif: 3 beacon awal tiap 0,5 s + periodik tiap `BeaconInterval = 10 s` → 12 beacon/node/run (552/1092/1632).

Usulan T1: **pertahankan 3 beacon awal, nonaktifkan beacon periodik** (`m_beaconInterval` tidak dijadwalkan setelah 3 awal). Alasan: topologi statis, tabel tetangga stabil ≈1 s, data mulai t = 1 s, dan model PHY tidak menghasilkan collision loss sehingga beacon ulang tidak menambah informasi.

Risiko: bila 3 seed menunjukkan PDR turun >2 pp, kembalikan satu beacon periodik tunggal pada t = 50 s sebagai varian T2.

---

## 5. Tahapan eksekusi dan STOP GATES

| Tahap | Aktivitas | Output | Gate lanjut |
|---|---|---|---|
| **T0** | Backup `dasf.cc` → `dasf.cc.preopt`, `dasf.h` → `dasf.h.preopt`; catat hash; cek `git status` bersih; verifikasi build WSL | Tidak ada perubahan hasil | Disetujui |
| **T1** | Implementasi P1 + P2; `touch` file sumber; rebuild target `uwsn-microbench` di WSL | Kode baru, build sukses | Kompilasi tanpa error |
| **T2** | Uji **3 seed** (1,2,3) × 4 protokol × 9 skenario = **108 run**; file ke `ws_results/debug/seed3/` | `summary_seed3.csv`, `bandingkan_seed3.txt` | **STOP — kirim ringkasan ke user. Dilarang lanjut ke 10 seed tanpa instruksi.** |
| **T3** | Jika diinstruksikan: **10 seed** (1..10) × 4 × 9 = **360 run** ke `ws_results/debug/seed10/` | `summary_seed10.csv`, `bandingkan_seed10.txt` | **STOP — kirim ringkasan + rekomendasi. Dilarang lanjut ke 30 seed.** |
| **T4** | Hanya jika diperintahkan eksplisit: 30 seed ke `ws_results/debug/seed30/` | statistik lengkap | — |

Opsi cadangan (tidak dijalankan tanpa instruksi): ablasi P1-only dan P2-only jika hasil T2 ambigu, untuk mengisolasi penyebab perubahan.

### 5.1 Format hasil

```text
ws_results/debug/
  seed3/
    DBR_SPARSE_NO_VOID_s1.json  ...  DASF_DENSE_LARGE_VOID_s3.json   (108 file)
    summary_seed3.csv
    bandingkan_seed3.txt
  seed10/   (360 file, dibuat hanya setelah instruksi lanjut)
  README.md
```

Kolom CSV: `density,void,protocol,seed,generated,delivered,pdr,avgDelayMs,avgHops,txPerDelivered,energyPerDeliveredJ,ctrlTx,totalEnergyJ`.  
File perbandingan memakai subset seed 1–3 dari `matrix4_summary.csv`/JSON lama sebagai referensi; **tidak menimpa** data final.

### 5.2 Isi laporan STOP GATE

1. Rata-rata PDR, delay, `tx/terkirim`, `E/terkirim`, `ctrlTx` per protokol per skenario.
2. Δ terhadap baseline (subset seed yang sama).
3. Jumlah JSON valid, seed hilang, dan anomali (PDR > 1, storm).
4. Rekomendasi: lanjut 10 seed / perbaiki parameter / rollback.

Pada 3 seed, p-value **hanya deskriptif**; tidak boleh dipakai untuk klaim signifikansi.

---

## 6. Kriteria keberhasilan

1. 108/108 (T2) atau 360/360 (T3) JSON valid, 0 seed hilang, PDR ≤ 1.
2. DASF DENSE/LARGE_VOID PDR ≥ DBR atau turun tidak lebih dari 1 pp.
3. Keunggulan SPARSE/DASF tidak hilang: Δ PDR vs DBR masih ≥ +6 pp di ketiga skenario SPARSE.
4. Delay DENSE/LARGE_VOID lebih rendah dari baseline DASF (target minimal −50 ms).
5. `E/terkirim` tidak memburuk lebih dari 0,2 J terhadap subset baseline.
6. `ctrlTx` turun minimal 50% tanpa kehilangan PDR > 2 pp.
7. `tx/terkirim` tidak naik lebih dari 20% (tidak ada storm).

---

## 7. Risiko, rollback, dan lingkungan

- Backup: `*.preopt`; restore: `cp dasf.cc.preopt dasf.cc && cp dasf.h.preopt dasf.h && touch dasf.cc dasf.h`.
- **Gotcha:** tanpa `touch`, Makefile bisa tidak mendeteksi perubahan sehingga `.so`/binary lama tetap dipakai.
- Build hanya di WSL `/home/xsar/ns-3.42`; jangan build di `/mnt/e`.
- Jangan menjalankan skrip lama di `arsip/` yang memakai path `/home/xsar/ns-3.42/results` yang sudah tidak ada.
- Jika hasil T2 regresi masif → rollback dan laporkan, jangan mencoba tuning diam-diam.

### Kesiapan lingkungan (audit 2026-11-23)

| Item | Hasil audit |
|---|---|
| Distro WSL | `Ubuntu` (user `xsar`); tersedia pula `Ubuntu-24.04`, `kali-linux`, `kali-xsar` |
| Source WSL | `/home/xsar/ns-3.42/src/aqua-sim-ng`, git HEAD `7e0bf6b`, working tree **clean** |
| Kesamaan source | SHA-256 `aqua-sim-routing-dasf.cc` WSL = Windows = `299e8b05…baae5cd09a8d6da29a52fba3160c` |
| Binary | `ns3.42-uwsn-microbench-debug` (1,6 MB, 18 Nov 21:30) dan `-default` (1,5 MB, 15 Nov 20:52) tersedia |
| Symlink data | `/home/xsar/ws_results` → `/mnt/e/paper-4/research/ws_results` |
| Data final | `/home/xsar/matrix4` berisi 1083 file (1080 JSON + 3 log/pid) |
| Proses berjalan | tidak ada proses matrix aktif |
| Disk WSL | 949 GB bebas |

---

## 8. Status akhir dokumen

Dokumen ini hanya **rencana**. Sesuai instruksi, setelah rencana ditulis, dokumen lama diluruskan, dan lingkungan WSL diaudit, proses **berhenti**. Implementasi kode dan uji 3 seed **baru dilakukan setelah instruksi lanjut dari user**.
