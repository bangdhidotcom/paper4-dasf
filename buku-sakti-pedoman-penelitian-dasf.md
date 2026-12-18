# Buku Sakti Penelitian DASF — Pedoman Penelitian, Implementasi, dan Penulisan

**Protokol:** DASF (*Depth-Aware Sector-based Forwarding*)
**Platform:** ns-3.42 + Aqua-Sim-NG (upstream `rmartin5/aqua-sim-ng`, UConn 2016)
**Peneliti:** Bambang Adhi Nurbiyanto (202310370311484), Informatika UMM
**Versi dokumen:** 2.0 — 18 November 2026
**Status:** dokumen hidup. Setiap angka di sini diverifikasi ke kode/simulasi, bukan dari ingatan.

---

## 0. Cara Memakai Dokumen Ini

Dokumen ini punya **tiga fungsi** dan **satu batasan**:

| Fungsi | Bagian |
|---|---|
| Pedoman penelitian (apa yang diuji, kenapa, bagaimana) | §2, §5, §6, §7 |
| Pedoman implementasi (apa yang benar-benar ada di kode) | §3, §4 |
| Pedoman penulisan naskah (bagaimana ditulis, level detail) | §9 |

**Batasan yang harus dipatuhi:** dokumen ini **bukan** spesifikasi protokol baru dan **bukan** pengganti naskah. Kalau dokumen ini dan kode berbeda, **kode menang** — lalu dokumen diperbaiki. Versi 1.0 dokumen ini melanggar aturan itu dan sudah ditolak (lihat §12).

**Aturan emas:** satu klaim = satu bukti. Kalau tidak ada angka atau baris kode, klaim itu belum boleh masuk naskah.

---

## 1. Kondisi Nyata Penelitian Saat Ini (jangan dibaca sambil menutup mata)

### 1.1 Yang sudah selesai dan terverifikasi

- 8 protokol terpasang dan build bersih (`cmake_exit=0`, `errors=0`), smoke test `rc=0`.
- Harness tunggal: `src/aqua-sim-ng/examples/uwsn-microbench.cc`.
- Matriks eksperimen: 3 densitas × 3 tipe void × 30 seed.
- Infrastruktur metrik lengkap: PDR, delay (avg/p50/max), hop, `dataTx`, `ctrlTx`, energi total, energi per paket terkirim, throughput, `fallbackSharePct`.
- Oracle dihapus: `InVoidCondition` tidak lagi menjadi masukan routing (hanya metadata skenario).
- `AquaSimHelper` tidak lagi memasang `AquaSimStaticRouting` diam-diam (akar masalah pembanding yang mengirim 0 paket).

### 1.2 Catatan historis (seed 1, pra-bugfix) — BUKAN hasil final

> **Banner catatan historis:** tabel di §1.2 adalah **data historis seed-1 pra-bugfix** (DASF kalah 30,6% vs DBR 46,1%), sudah **di-replace** oleh hasil final 1080 run. Sumber kebenaran = `matrix4_summary.csv` / `matrix4_stats.txt` / Bab IV. Jangan mengutip angka di sini sebagai hasil akhir.

**Data historis (seed 1, pra-bugfix): DASF kalah dari DBR di ketiga skenario.** Ini fakta terukur pada saat itu, **bukan hasil akhir** — lihat banner di atas dan `matrix4_summary.csv`:

| Protokol | Void | PDR | Delay (ms) | Energi total (J) | Energi/paket (J) | `dataTx`/terkirim | Fallback |
|---|---|---|---|---|---|---|---|
| DBR | NO_VOID | **46.1 %** | **1284** | 726.6 | **3.2149** | **26.09** | 0 % |
| EEDBR | NO_VOID | 45.7 % | 1766 | 893.3 | 4.6226 | 33.59 | — |
| DASF | NO_VOID | 30.6 % | 2246 | 609.6 | 4.0639 | 32.87 | 0 % |
| DBR | SMALL_VOID | **43.5 %** | 2015 | 691.9 | 3.2482 | 34.29 | 0 % |
| EEDBR | SMALL_VOID | 33.3 % | 2161 | 766.4 | 4.4802 | 35.78 | — |
| DASF | SMALL_VOID | 30.4 % | 3165 | 614.7 | 4.1255 | 31.04 | 15.4 % |
| DBR | LARGE_VOID | **38.8 %** | 1844 | 676.8 | 3.5622 | 36.54 | 0 % |
| DASF | LARGE_VOID | 29.2 % | 2654 | 635.2 | 4.4416 | 38.52 | 5.6 % |

*(SPARSE, seed 1, 100 s, 490 paket. Angka ini WAJIB diperbarui setelah ada perubahan kode. EEDBR sudah memakai `depthDiff` yang diperbaiki — §1.3.)*

Bacaan yang benar:
- DASF **memang** mengonsumsi energi total lebih sedikit (609 vs 726 J) — tapi itu karena ia **mengirim lebih sedikit paket data yang sampai**, bukan karena lebih efisien. Setelah dinormalkan per paket terkirim, DASF **lebih boros** (4.06 vs 3.21 J).
- DASF lebih lambat 1.4–1.75×.
- `dataTx`/terkirim DASF (31–38) **tidak lebih buruk** dari EEDBR (34–36) dan mirip DBR pada SMALL_VOID. Jadi kelemahan DASF **bukan** di jumlah transmisi, melainkan di **paket yang berhenti** (tidak sampai). Itu mempersempit pencarian ke aturan penerimaan/forwarding, bukan ke penghematan energi.
- Jadi klaim "hemat energi" saat ini **tidak boleh** ditulis. Yang jujur: "DASF mengonsumsi energi total lebih rendah pada beban yang sama, tetapi energi per paket terkirim lebih tinggi."

### 1.3 Temuan bug pada pembanding (diverifikasi 18 Nov 2026)

`CalculateHoldingTime` pada **EEDBR**, **IDBR**, **SDBR**, dan **DBR-SA** menghitung

```cpp
double depthDiff = myDepth - hdr->m_senderDepth;   // SALAH ARAH
if (depthDiff <= 0) return 0;
```

padahal `myDepth = -pos.z` dan header menyimpan `-pos.z` — **keduanya positif**. Syarat kelayakan forwarder adalah `myDepth < m_senderDepth` (lebih dangkal), sehingga `myDepth − m_senderDepth` **selalu negatif** dan fungsi **selalu** mengembalikan 0. Akibatnya setiap node yang layak langsung mengirim: tidak ada pengurutan *holding time* sama sekali, hanya banjir.

Bukti sebelum/sesudah perbaikan `depthDiff = m_senderDepth - myDepth` (SPARSE, seed 1, 100 s):

| Protokol | Void | PDR sebelum | PDR sesudah | `dataTx`/terkirim sebelum → sesudah |
|---|---|---|---|---|
| EEDBR | NO_VOID | 41.6 % | **45.7 %** | 43.69 → 33.59 |
| EEDBR | SMALL_VOID | 38.0 % | 33.3 % | 44.61 → 35.78 |

*(EEDBR sudah diperbaiki. IDBR, SDBR, DBR-SA **belum** — dan karena ketiganya dijadwalkan dibuang dari set pembanding, tidak akan diperbaiki. Ini wajib disebut di Bab 3 kalau ada yang menanyakan angka lamanya.)*

### 1.4 Bug ukuran paket DASF — diperbaiki 18 Nov 2026

Sebelum perbaikan, jalur forward DASF menghitung:

```cpp
uint32_t newPktSize = pkt->GetSize() + dbrDafHeader.GetSerializedSize()
                    + ash.GetSize();   // SALAH
```

`ash` baru saja di-`RemoveHeader`, sehingga `ash.GetSize()` masih berisi `m_size` = **ukuran frame hop sebelumnya**. Ukuran paket bertumbuh tiap hop (100 → 160 → 320 → 480 B) dan `txTime`-nya ikut. DBR melakukan hal yang benar (`dbr.cc:1266`): `ash.SetSize(p->GetSize() + dbrh.GetSerializedSize())`.

Perbaikan diterapkan di 4 titik `dasf.cc` (source, fallback entry, normal forward, fallback forward). Efek (SPARSE, seed 1):

| | sebelum | sesudah | DBR |
|---|---|---|---|
| PDR NO_VOID | 30.6 % | **40.8 %** | 46.1 % |
| Delay | 2246 ms | **1539 ms** | 1284 ms |
| Hop | 2.37 | **2.25** | 2.24 |
| `dataTx`/terkirim | 32.87 | **27.36** | 26.09 |

Ini **bug instrumen**, bukan desain. Wajib dicatat di Bab 3 sebagai temuan, bukan sebagai keunggulan DASF.

### 1.5 Hasil validasi 10 seed berpasangan (setelah bug fix)

Seed 1 ternyata menyesatkan. Validasi dengan 10 seed, topologi identik per seed, konvensi Wilcoxon signed-rank:

| Skenario | DBR | DASF | Selisih | DASF menang | p |
|---|---|---|---|---|---|
| NO_VOID | 39.6 % | 37.9 % | −1.7 pp | 4/10 | 0.946 |
| SMALL_VOID | 39.6 % | 36.2 % | −3.4 pp | 4/10 | 0.905 |
| LARGE_VOID | 36.7 % | 30.2 % | −6.5 pp | 3/10 | 0.856 |

**Simpulan jujur:** DASF **statistik setara** dengan DBR (p > 0.85, tidak ada perbedaan signifikan), tetapi **tidak lebih unggul**. Varians antarseed besar (SD 8–14 pp), sehingga angka satu seed tidak boleh dipakai. Bab 4 wajib memakai 30 seed + CI + uji berpasangan.

Tuning parameter yang sempat memberi NO_VOID 51.4 % di seed 1 (sektor 115/60/30/20) **gagal** di validasi lintas seed → jangan dipakai. Gate `DASF_VOID_MIN_NEIGHBOURS` terbukti **berfungsi** (3 → 12 menurunkan trigger fallback NO_VOID 673 → 127), jadi bukan kode mati seperti dugaan sebelumnya.

### 1.6 Konsekuensi metodologis

Setelah desain lock Ide 1 (δ=20 m) dan gate komparator, matriks final adalah **1080 run** (4 protokol × 3 densitas × 3 void × 30 seed). VBVA gugur pada gate runtime, sehingga 1350 run tidak dijalankan. Urutan lama di bawah tetap dicatat sebagai sejarah keputusan, bukan instruksi aktif.

### 11.5 Keputusan arah yang harus diambil (setelah bug fix)

Tuning parameter sudah dibuktikan tidak bertahan lintas seed. Dua jalan yang tersisa:

**Opsi A — Terima posisi "setara DBR", jual transparansi & mekanisme.**
- Bab 4: DASF tidak menurunkan PDR secara signifikan (p > 0.85), dengan mekanisme pemulihan yang lebih terstruktur (sektor + T_hold sadar-energi) dibanding recovery broadcast buta DBR.
- Kontribusi: desain dua level + deteksi void dua titik + audit instrumen (3 bug ketemu).
- Risiko: penguji bisa tanya "jadi gunanya apa kalau hasilnya sama?" — butuh jawaban yang kuat soal biaya/energi atau skenario ekstrem.

**Opsi B — Redesign deteksi void (substansial, bukan tuning).**
- Fakta pemicu: trigger fallback menyala **673× di NO_VOID**. Deteksi dead-end 1-hop terlalu agresif — node dengan 1–2 tetangga di SPARSE dianggap void, padahal DBR di situ hanya membuang paket.
- Arah: deteksi butuh **informasi 2-hop** (tetangga tidak punyaforwarder lebih dangkal), bukan sekadar "saya tidak punya". Ini mirip DBR recovery tapi dengan bukti tetangga.
- Risiko: waktu + kompleksitas; belum ada jaminan menang.

Rekomendasi: **Opsi B**, karena Opsi A tidak memberi alasan ilmiah kenapa DASF harus dipakai. Tapi Opsi A lebih aman kalau waktu mepet.

### 11.6 Hasil Opsi B tahap awal (18 Nov 2026, 10 seed berpasangan)

Sebelum menerima ide baru, tiga ablasi sudah diukur:

| Perlakuan | NO_VOID | SMALL | LARGE | Catatan |
|---|---|---|---|---|
| Kanonik (sebelum Opsi B) | 37.9 | 36.2 | 30.2 | baseline gagal |
| Return-to-greedy (penerima punya `cands>0` → DATA) | **39.6** | 36.0 | 30.3 | NO setara DBR, Small/Large tetap kalah |
| Sektor fallback jadi prioritas (bukan filter) | 44.5¹ | 36.1¹ | 26.5¹ | Large hancur; dibatalkan |
| Cancellation OFF | 41.4¹ | 32.0¹ | **41.2¹** | Large naik, No/Small turun; dibatalkan |

¹ seed 1, bukan dasar keputusan.

**Diagnosis dari instrumentasi log (seed 1):**
- trigger fallback: NO 673×, SMALL 663×, LARGE 334×.
- 100 % trigger terjadi di relay **paling dangkal** (z ≈ −20…−27 m), jarak ke sink median 357 m. Ini dead-end topologi, bukan lubang.
- penerima fallback: **88.6 % (NO), 96.7 % (SMALL), 99.0 % (LARGE)** ternyata punya `CountShallowerCandidates() > 0`.
- artinya: nodeyang menyatakan void dan tetangganya tidak pernah sepakat. Akar masalah = **ketidaksinkronan bukti 1-hop**, bukan ambang sektor/T_hold.

### 11.7 Kajian empat ide perbaikan (diminta 18 Nov 2026)

#### Ide 1 — Implicit Overhearing sebagai pemicu fallback: **LAYAK, implementasi pertama**

Mekanisme: S broadcast Level 1, lalu "menguping" apakah tetangga lebih dangkal meneruskan paket dengan `pktId` sama. Window tunggu dinamis:

```
W = max_holding_time_tetangga_terdalam + 2 * (R_max / v_sound)
  = 0.2 s + 2 * (250 / 1500) ≈ 0.53 s
```

Jika tidak ada forward lebih dangkal terdengar sampai `W`, baru void dinyatakan valid.

**Kenapa layak:** ini mengganti bukti *cache* (yang ternyata tidak sinkron — lihat §11.6) dengan bukti *transmisi aktual*. Kanal akustik broadcast memang membuat S mendengar semua forward tetangga. Ini adalah versi operasional dari "bukti 2-hop" yang dicari Opsi B.

**Trade-off:**
- Delay naik ≈ 0.5 s per dead-end (20–30 % dari delay sekarang). Dapat ditekan kalau window dihitung dari kedalaman tetangga terdekat, bukan maksimum global.
- Butuh state lokal `pendingObservation[pktId]` + timer per paket. Bukan perubahan header.
- Risiko: S tidak bisa membedakan "tetangga lebih dangkal diam karena drop (dedup/energy/shallower-check)" vs "tetangga lebih dangkal tidak ada".需要用 W + konfirmasi cache ganda. Tanpa itu false-positive cuma bergeser, bukan hilang.
- Harus diukur dengan 10 seed berpasangan sebelum dipercaya (pelajaran seed 1).

#### Ide 2 — Density-Aware Fast-Forwarding / koridor sempit Level 1: **DITOLAK (sudah diukur)**

Kode sudah punya `inSector` di `ProcessDataPacket` (baris ~808) tetapi sengaja **priority only, bukan filter**. Komentar kode eksplisit: menjadikannya filter menghilangkan **9 pp PDR**.

Alasan fisik: `AquaSimBroadcastMac` memberi paket ke semua tetangga. Tanpa ACK/ARQ, salinan "ekstra" justru yang menyelamatkan paket saat tabrakan atau *shadow zone*. Mengurangi transmitter = mengurangi keandalan. Klaim "DBR boros karena banyak forward" tidak terbukti di hasil kita — DBR justru menang di NO_VOID.

Keputusan: koridor tetap dipakai sebagai **prioritas urutan**, bukan filter. Tidak ada implementasi baru.

#### Ide 3 — Piggybacking koordinat, hapus beacon periodik: **LAYAK, implementasi kedua**

Piggyback **sudah ada**: setiap paket data membawa `SrcPos`, `SenderDepth`, `TargetPos`; `ProcessDataPacket`/`ProcessFallbackPacket` memperbarui `m_neighborCache` dari paket yang didengar. Jadi poin "koordinat gratis" sudah terpenuhi.

Yang tersisa: beacon masih 3 awal (@0.5 s) + tiap 10 s. Dengan 40 relay × ~13 beacon ≈ 520 paket kontrol vs ~1200 transmisi data — ~30 % traffic mengganggu NO_VOID.

**Trade-off:**
- Hapus beacon periodik → cache tidak ter-update setelah t ≈ 1.5 s. Aman untuk eksperimen **static mobility**, tapi wajib dicatat sebagai batasan kalau naskah menyebut arus laut.
- 3 beacon awal **harus dipertahankan**: tanpa itu cache kosong di detik pertama dan semua node masuk fallback (kegagalan bootstrap yang sudah pernah terukur).
- Risiko rendah, ablasi murah. Layak diukur setelah Ide 1.

#### Ide 4 — Void-Memory / blacklist flag: **TUNDA**

Logikanya benar (sekali terdeteksi, paket berikutnya langsung L2 tanpa menunggu), tapi **berbahaya sekarang**: trigger palsu 673× di NO_VOID akan diunci 15–30 s → node terus mengira ada void → PDR NO_VOID hancur.

Syarat sebelum implementasi: Ide 1 harus terbukti menurunkan false-positive dulu. Setelah itu void-memory memangkas delay secara nyata.

**Urutan implementasi yang disetujui:** Ide 1 → ukur 10 seed → Ide 3 → ukur 10 seed → baru pertimbangkan Ide 4. Ide 2 tidak diimplementasikan.

**Hasil Ide 1 (18 Nov 2026, sudah diukur lalu di-revert):** implementasi ringan memakai `m_scheduledForwards` sebagai timer W = 0.53 s. Seed 1 NO_VOID 52.7 % (naik dari 40.8 %), tapi log showed `refuted=0` — overhearing **tidak pernah terjadi**. Naiknya murni efek menunda fallback, bukan bukti 2-hop. Validasi 10 seed berpasangan: NO 38.8 vs DBR 39.6 (−0.8 pp), SMALL 30.3 vs 39.6 (**−9.3 pp**), LARGE 27.4 vs 36.7 (**−9.2 pp**). Lebih buruk dari kanonik. **Revert, build bersih.** Pelajaran: jeda fallback merusak SMALL/LARGE; jangan diulang.

### 11.8 Kajian empat ide Level 2 / Void Recovery (diminta 18 Nov 2026)

#### Ide L2-1 — 3D Adaptive Detour (izinkan turun kedalaman +0.3·R_max): **SUDAH ADA, jangan diubah**

`ProcessFallbackPacket` CHECK 1 (baris ~962) secara eksplisit **tidak punya veto kedalaman**, dengan catatan hasil ukur: memasang margin keras pernah merugikan 24 pp di SMALL_VOID. Jadi pengirim lebih dalam sudah boleh dipilih — tanpa batas +0.3·R_max pun. Menambah toleransi numerik tidak mengubah apa pun.

Yang **tidak** boleh: memakai "jarak horizontal menjauh dari pusat void" sebagai kriteria. Posisi pusat void hanya ada di harness; memakainya di routing = oracle leakage, melanggar aturan oracle-free. Satu-satunya arah yang sah adalah arah ke sink (`m_targetPos`), yang sudah dipakai sektor filter.

#### Ide L2-2 — Visited-Node List (3–5 ID di header): **LAYAK, prioritas tertinggi**

Sekarang `IsDeadLoop()` hanya mengecek `fwdPos == myPos` (baris 1431), dan `DASFHeader` tidak punya daftar node. Ping-pong memang nyata: komentar kode mencatat fallback share naik 66 % → 80.6 % saat konversi greedy dibatalkan. Visited list 4–5 ID alamat node (bukan posisi) adalah anti-loop yang benar dan murah.

**Trade-off:**
- Header tumbuh 4–5 × 2 byte = 8–10 B. `DASFHeader` sekarang 60 B; menjadi ~68–70 B. `txTime` naik ~8–17 %, sudah termasuk perbaikan double-count.
- Hanya aktif saat `pktType == FALLBACK`, jadi tidak menyentuh NO_VOID.
- Perilaku saat ID ketemu: opsi "drop" lebih aman daripada "pilih sudut alternatif" — yang terakhir butuh state dan bisa menambah loop.
- Perlu uji 10 seed; metrik kunci = fallback share turun dan `dataTx/delivered` turun, bukan cuma PDR.

#### Ide L2-3 — On-Demand Micro-Probe (8–12 B saat tetangga kosong): **TIDAK RELEVAN untuk masalah sekarang**

Gate trigger mensyaratkan `CountInRangeNeighbours() >= DASF_VOID_MIN_NEIGHBOURS` (=3). Kalau tabel tetangga kosong, node **tidak masuk Level 2 sama sekali** — jadi probe tidak akan pernah menyala. Data trigger juga menunjukkan 3–14 tetangga aktif (median 8–12), bukan kosong.

`m_neighborTimeout` = 30 s, beacon tiap 10 s. Skenario "tidak ada tetangga aktif 15 s" tidak terjadi di eksperimen 100 s statis. Probe hanya masuk akal untuk mobilitas arus laut yang belum ada di harness.

**Trade-off kalau tetap dibuat:** probe kecil tetap memakan `txTime` frame + header aku-stik (jauh lebih besar dari 8–12 B payload), dan balasan koordinat dari banyak node bisa jadi badai balasan. Risiko > manfaat. **Tunda.**

#### Ide L2-4 — Expanding Sector Search (±45° → ±90° → ±135°): **LAYAK, tapi hati-hati**

Ini versi waktu-adaptif dari tuning sektor statis yang sudah diuji:
- sektor 22.5/22.5/30/30 (kanonik) → seed 1: 40.8 / 31.0 / 37.6
- sektor 180° semua → NO 45.5, SMALL 32.7, **LARGE 30.2** (hancur)
- sektor 115/60/30/20 → seed 1 NO 51.4, tapi **gagal lintas seed**

Jadi "perlebar untuk LARGE" **berlawanan dengan data**: LARGE justru butuh sektor lebih sempit, SMALL/NO yang untung kalau dilebar. Urutan yang benar secara fisik: mulai sempit untuk void besar, perlebar hanya kalau tidak ada penerus dalam jendela pendek — bukan langsung ±135°.

**Trade-off:** butuh timer + state per paket (sama seperti Ide 1 yang gagal lintas seed), menambah delay, dan potensi tabrakan saat sektor dilebar. Harus diukur 10 seed sebelum dipercaya.

**Urutan Level 2 yang disetujui:** L2-2 (visited list) → ukur 10 seed → L2-4 (expanding, hati-hati arahnya) → ukur 10 seed. L2-1 tidak diubah. L2-3 ditunda.

**Hasil implementasi (18 Nov 2026, keduanya di-revert):**

- **L2-2 visited list (5 × u16 = 10 B):** loopdrop = **0** di NO_VOID, SMALL, dan LARGE. Ping-pong yang ditakuti tidak pernah terjadi di harness ini. Biaya header +10 B menaikkan `txTime` dan mengacaukan timing: SMALL collapse 34.7 % → **24.1 %**, `dataTx`/terkirim 36.1 → 49.7. Dibatalkan. `DASFHeader` kembali 60 B. `IsDeadLoop()` tetap cek `fwdPos == myPos` — cukup untuk kasus nyata.
- **L2-4 expanding sector:** log menunjukkan **94 %** transmisi fallback terjadi di `spentHops=0` (sektor belum melebar), hanya 6 % di `spentHops=2`. Jadi mekanisme ekspansi praktis inert; angka identik dengan baseline. Varian basis sektor diubah (SMALL 60°, LARGE 20°, +20°/hop) juga lebih buruk: NO 39.0, SMALL 33.5, LARGE 34.1. Dibatalkan.

**State final build:** `prel24` dipulihkan — return-to-greedy + cancellation ON + sektor 22.5/22.5/30/30 + `DASFHeader` 60 B. `cmake_exit=0`, `errors=0`, `.so` 2026-11-18 09:43:43.

**Kesimpulan keras:** keempat ide Level 1 (overhearing) dan Level 2 (visited list, expanding sector) **gagal memperbaiki** masalah. Yang masih berfungsi adalah kombinasi return-to-greedy + bug fix ukuran paket, yang membuat DASF setara DBR di NO_VOID saja. Jangan menambah mekanisme baru tanpa ukuran 10 seed dulu.

---

## 2. Posisi Penelitian & Klaim yang Boleh Ditulis

### 2.1 Masalah yang disasar

Dua kelemahan yang sudah mapan di literatur UWSN:

1. **DBR** hanya memakai kedalaman (Z). Ringan dan efisien, tetapi **buta arah horizontal**: saat tidak ada tetangga yang lebih dangkal, paket berhenti. DBR mengatasinya dengan *recovery broadcast* berbatas 3 hop, yang tidak memakai informasi arah sama sekali.
2. **VBF/VBVA** memakai koordinat 3D penuh sejak hop pertama. Mampu memutar void, tetapi membayar **header lebih besar, komputasi vektor per hop, dan energi lebih tinggi** di kondisi jaringan yang sehat.

### 2.2 Tesis DASF

> Informasi 3D hanya perlu dibayar ketika jaringan benar-benar membutuhkannya.

Dua level:
- **Normal mode:** aturan depth murni, bentuk *holding time* sama dengan DBR.
- **Mode cadangan (fallback):** aktif hanya saat dead-end terdeteksi; memakai posisi 3D untuk memfilter kandidat ke sektor keluar-void, lalu mengurutkan dengan *holding time* berbasis posisi + sisa energi.

### 2.3 Kontribusi yang diklaim (dan yang tidak)

| # | Klaim | Status bukti |
|---|---|---|
| K1 | Deteksi void dua tingkat: penentu di penerima (dead-end), klasifikasi di pengirim | ✅ terimplementasi, terukur (`fallbackSharePct`) |
| K2 | Adaptasi sudut sektor per kelas void | ⚠️ **sebagian**: hanya `halfSectorDeg` yang berpengaruh; `pForward` & `depthMargin` **tidak diadaptasi secara adaptif di kode final** — masih di-set untuk kompatibilitas struct, tetapi tidak dibaca oleh logika forwarding (§3.6) |
| K3 | Pemfilteran sektor penerima = keluar dari void | ✅ terukur: filter menaikkan SMALL_VOID 21.6 % → 40.0 % |
| K4 | Pemilihan penerus sadar-energi | ⚠️ parsial: veto `MinResidualEnergy` + suku energi di `T_hold` fallback |
| K5 | DASF lebih unggul dari baseline tertentu | ✅ **bersyarat (Bab IV)**: p<0,01 dan ΔPDR>0 pada 11 dari 27 uji berpasangan; klaim spesifik skenario (terutama SPARSE/MEDIUM), tidak digeneralisasi. VBVA tidak masuk matriks final. |

Klaim K5 **hanya** boleh dipakai dengan batas di atas (δ=20 m, gate+trigger bersamaan, 30 seed, p<0,01, ΔPDR positif, dan trade-off delay dilaporkan). Lihat `matrix4_stats.txt` dan Bab IV.

---

## 3. Arsitektur DASF Sebagaimana Terimplementasi

File: `src/aqua-sim-ng/model/aqua-sim-routing-dasf.{h,cc}` (1530 + 355 baris), kelas `ns3::AquaSimDASF`.

### 3.1 Alur paket

```
Sumber: HandleSourcePacket()
        ├─ buat DASFHeader, set PktId unik, TargetPos = sink terdekat
        └─ kirim (broadcast)

Penerima normal: ProcessDataPacket()
        ├─ CHECK 1  shallower-than-sender (depth rule)
        ├─ CHECK 2  designated forwarder? (m_nextHop, 0 = siapa saja)
        ├─ CHECK 3  duplikat (m_pktCache)
        ├─ CHECK 4  veto energi (MinResidualEnergy)
        ├─ CHECK 5  dead-end? → pindah ke FALLBACK
        └─ kirim: broadcast + holding time gradien kedalaman

Penerima fallback: ProcessFallbackPacket()
        ├─ CHECK 0  sisa anggaran hop pemulihan (m_recoveryHops)
        ├─ CHECK 1  tidak ada veto kedalaman (pemulihan harus lebih permisif)
        ├─ CHECK 3  filter sektor (keluar-void)
        ├─ CHECK 4  batal + buang jika sudah ada penerus lain
        ├─ CHECK 5  duplikat
        ├─ CHECK 6  veto energi
        └─ kirim: broadcast + T_hold(posisi, energi)
```

Catatan penting: **CHECK 2 dihapus dari fallback secara sengaja.** Pemulihan harus lebih permisif daripada mode normal, bukan lebih ketat. Menjadikan *depth margin* sebagai veto keras terukur −24 pp PDR pada SMALL_VOID.

### 3.2 Mode normal — detail

Tujuan desain: **identik secara perilaku dengan DBR**, supaya perbandingan NO_VOID adalah perbandingan apel-ke-apel untuk biaya overhead, bukan perbandingan aturan routing yang berbeda.

- `delta_z = myPos.z - senderZ`; lolos jika `delta_z >= DASF_DEPTH_THRESH` (0.0).
- Holding time: `delay = 4·(1 − min(1, Δd/100))·0.2 + U(0, 0.005)`, minimum 1 ms. **Bentuk ini sama dengan DBR** (`DBR_MAX_DELAY 0.2`, `DBR_MAX_RANGE 100`).
- Hop = **broadcast**. Semua kandidat yang lebih dangkal mendengar; yang paling dangkal menang lewat holding time; sisanya didiamkan oleh `m_pktCache`.
- Pengiriman tunggal (unicast) **sudah dicoba dan ditolak oleh data**: NO_VOID 20.0 %, SMALL 11.6 %, LARGE 11.4 %, biaya 35.7 tx/terkirim. Sebab: dalam radius propagasi, penerimaan bersifat **deterministik** (`AquaSimRangePropagation`: `dist > TxRange` → lewati, `RXThresh = 0`), sehingga hop unicast punya tepat satu penerima dan satu kegagalan mematikan paket. Broadcast menyimpan kandidat lain sebagai redundansi gratis.

> **Konsekuensi penulisan:** DASF **tidak boleh** diklaim memakai "unicast tingkat MAC". MAC perangkat keras adalah `AquaSimBroadcastMac`. Semua hop adalah broadcast fisik. Yang membedakan protokol adalah *kapan* dan *siapa* yang mengirim.

### 3.3 Deteksi void (transisi mode normal ke mode cadangan)

Trigger memerlukan **tiga** kondisi bersamaan:

```cpp
CountShallowerCandidates() == 0                       // tidak ada kandidat lebih dangkal (fresh, in-range)
&& DistanceToSink(myPos) > m_transmissionRange        // belum bisa mencapai sink langsung
&& CountInRangeNeighbours() >= 3                      // cukup tetangga → ini void, bukan laut kosong
```

Kondisi ketiga yang paling penting: tanpa itu, trigger menyala di topologi SPARSE yang memang hanya punya 1–2 tetangga, dan DBR di situ hanya membuang paket. Terukur: 18.2 % fallback share pada NO_VOID, 40.3 `dataTx`/terkirim vs DBR 26.1.

Di penerima, klasifikasi (`ClassifyVoid`) memakai jumlah tetangga in-range:

| `CountInRangeNeighbours()` | Kelas |
|---|---|
| 0 | `VOID_LARGE` |
| 1–2 | `VOID_MEDIUM` |
| ≥ 3 | `VOID_SMALL` |
| (`cands > 0`) | `VOID_NONE` |

Ada *bootstrap guard*: tanpa entri cache yang fresh (< `NeighborTimeout` = 30 s), node tidak boleh mengaku void. Ini yang dulu membuat semua node masuk fallback di detik pertama.

### 3.4 Mode pemulihan (fallback) — detail

1. **Anggaran hop** `DASF_RECOVERY_HOPS = 3`, dibawa di header (`m_recoveryHops`), didekrementasi tiap hop. Habis → paket **dibuang**.
   *(Kembali ke greedy saat anggaran habis sudah dicoba dan salah: greedy langsung mendeteksi dead-end yang sama dan masuk fallback lagi. Terukur: porsi fallback NAIK 66 % → 80.6 % pada SMALL_VOID.)*
2. **Filter sektor** (bukan prioritas): buang penerima yang arahnya tidak keluar dari void. Uji: kosinus antara `(sink − saya)` dan `(saya − pengirim)` ≥ cos(`halfSectorDeg`).
3. **Batal + buang**: jika node ini sudah punya pengiriman terjadwal untuk `pktId` yang sama, artinya penerima lain sudah lebih dulu bersuara → batalkan timer, buang paket, jangan pernah jadwalkan lagi. Ini menekan tabrakan.
4. **`T_hold` berbasis posisi + energi**:
   ```
   progress = clamp((d_sender→sink − d_saya→sink) / 100, 0, 1)
   eRatio   = clamp(E_sisa / E_awal, 0, 1)
   delay    = 0.2 · (0.5·(1 − progress) + 0.5·(1 − eRatio)) + U(0, 0.005)
   ```
   Node terluar (paling cepat keluar void) dan baterai paling penuh bicara lebih dulu.
5. **Pintu keluar**: `SelectForwarder()` memilih tetangga **lebih dangkal** terdekat, dijadikan tujuan hop berikutnya; mode kembali ke DATA.

### 3.5 Header `DASFHeader`

`m_srcPos`, `m_targetPos`, `m_fwdPos`, `m_senderDepth`, `m_deltaDepth`, `m_fallbackMode`, `m_voidDetected`, `m_voidClass`, `m_seqNum`, `m_pktId`, `m_hopCount`, `m_pktType`, `m_recoveryHops`, `m_nextHop` (u16).

`m_nextHop` ada di header **DASF**, bukan di `AquaSimHeader::NextHop`. Alasan teknis: `AquaSimNetDevice::SendUp` menimpa `NextHop` menjadi alamat broadcast sebelum routing dipanggil — apa pun yang disimpan di sana hilang saat tiba.

### 3.6 Tabel parameter aktual (default atribut)

| Atribut | Default | Status |
|---|---|---|
| `BeaconInterval` | 10 s | dipakai |
| `NeighborTimeout` | 30 s | dipakai (kesegaran cache) |
| `TransmissionRange` | 250 m | dipakai |
| `MinResidualEnergy` | 1.0 J | dipakai (veto) |
| `TargetPos` | (0,0,0) → di-set harness per node | dipakai |
| `SectorHalfAngleSmall` | 22.5° | dipakai (filter fallback) |
| `SectorHalfAngleMedium` | 22.5° | dipakai |
| `SectorHalfAngleLarge` | 30.0° | dipakai |
| `SectorHalfAngleCritical` | 30.0° | dipakai |
| `ForwardProbabilityNormal` | 0.7 | **TIDAK dipakai keputusan** |
| `ForwardProbabilitySmall` | 0.8 | hanya di-log |
| `ForwardProbabilityMedium` | 0.6 | hanya di-log |
| `ForwardProbabilityLarge` | 0.4 | hanya di-log |
| `ForwardProbabilityCritical` | 0.4 | hanya di-log |
| `DepthMargin{Small,Medium,Large,Critical}` | 5 / 10 / 15 / 15 m | **di-set ke struct, tidak pernah dibaca** |
| `FallbackDepthWindow{...}` | 20 / 50 / 100 / 100 m | hanya dibawa di header |
| `EnableFallback` | true | dipakai (ablation ON/OFF) |
| `DeltaDepth`, `VoidRadiusThreshold`, `InVoidCondition` | 20 / 300 / false | **warisan, tidak dipakai keputusan** |

Konstanta mati di `.cc` (dideklarasikan, 0 pemakaian): `DASF_SECTOR_PENALTY`, `DASF_BACKUP_OFFSET`, `DASF_DETECT_HALFANGLE`, `DASF_PROGRESS_EPS`.

> **Ini utang teknis nomor satu.** Naskah §2.6 menjanjikan "parameter adaptif per kelas void". Kenyataannya hanya **adaptasi sudut sektor per kelas void** yang berperan. `pForward` dan `depthMargin` **tidak diadaptasi secara adaptif di kode final** — masih di-set untuk kompatibilitas struct, tetapi tidak dibaca oleh logika forwarding. Pilihan yang diambil: **(b)** turunkan klaim di naskah menjadi "sudut sektor adaptif per kelas void" saja. Jangan biarkan naskah menjanjikan yang tidak dijalankan kode.

---

## 4. Protokol Pembanding: 5 Protokol, Satu Sumbu per Protokol

Prinsip: **satu pembanding harus menguji satu sumbu yang tidak diuji pembanding lain.** Kalau dua protokol menguji sumbu yang sama, yang kedua dibuang — bukan ditambah.

### 4.1 Set final

| # | Protokol | Kelas | Sumbu yang diuji | Provenance |
|---|---|---|---|---|
| 1 | **DBR** | `AquaSimDBR` | Lantai dasar: depth-only, tanpa pemulihan arah. Aturan yang **disalin** dari mode normal DASF. | upstream UConn, 46 baris drift |
| 2 | **VBF** | `AquaSimVBF` | Harga "3D selalu aktif": pipa virtual 3D tetap sejak sumber. Overhead & energi di jaringan sehat. | upstream UConn, 93 baris drift (mayoritas `std::cerr` debug) |
| 3 | **VBVA** | `AquaSimVBVA` | Lawan langsung penanganan void: *vector-shift* (void cembung) + *back-pressure* (void cekung). | upstream UConn, **2 baris drift** — paling murni |
| 4 | **EEDBR** | `AquaSimEEDBR` | Penerusan sadar-energi: `T_h ∝ (Δd/100)·1/(eFactor+0.1)`. | implementasi kami dari paper (EEDBR, 2012); **`depthDiff` sudah diperbaiki — §1.3** |
| 5 | **DASF** | `AquaSimDASF` | Kontribusi. | kami |

Matriks: **5 protokol × 3 densitas × 3 void × 30 seed = 1350 run.**

### 4.2 Yang dibuang, dan buktinya

| Protokol | Alasan dibuang | Bukti |
|---|---|---|
| **IDBR** | Sumbunya sama dengan EEDBR: kedalaman + sisa energi di `T_h`. Hanya rumusnya beda (`priority = α·Δd + β·e`, `T_h = 1/(priority+ε)` vs EEDBR `(Δd/100)·1/(eFactor+0.1)`). Tidak menambah sumbu baru. **Tambahan: implementasinya juga memuat bug tanda `depthDiff` (§1.3).** | `aqua-sim-routing-idbr.cc:319-321` vs `eedbr.cc:333` |
| **SDBR** | `T_h = factor·(Δd/100)` — **kedalaman saja**, tanpa energi. Itu sumbu DBR, dengan pemulihan yang lebih lemah (`ShiftThreshold` berbasis pergeseran kedalaman). Duplikat DBR. **Bug tanda yang sama (§1.3) membuat `T_h` selalu 0; terukur PDR 40.4 → 12.0 % saat void masuk — perilaku banjir, bukan routing.** | `aqua-sim-routing-sdbr.cc:311` |
| **PDBR** | Mengklaim tiga sumbu (α depth + β energi + γ *link quality*). Tapi `linkQuality` **di-hardcode 1.0** di dua tempat: `m_neighborLinkQuality[senderAddr] = 1.0; // Simplified` dan `double linkQuality = 1.0; // Simplified`. Dengan γ·konstanta, bobot ketiga tidak mengukur apa pun → runtuh menjadi IDBR. | `aqua-sim-routing-pdbr.cc:215, 329-335` |
| **DBR-SA / EBER2** | Punya mekanisme sektor pemulihan (`RecoverySectorCount = 8`) yang paling dekat dengan DASF, tetapi (a) tidak ada di upstream, (b) DOI `10.1109/ACCESS.2021.3090623` **404** → tidak bisa dikutip valid. | Crossref 404 |
| **HH-VBF** | **Tidak ada di upstream** `rmartin5/aqua-sim-ng` (hanya 9 file routing: dbr, vbf, vbva, ddbr, ddos, dummy, dynamic, flooding, static). Versi lokal adalah tulisan sendiri (726 baris, 1490 baris berbeda dari VBF). Perannya (pipa dinamis per hop) sudah diisi VBVA. | GitHub tree upstream + diff |
| **VAPR, DEEP, HAO-AVP, UWF-RPL, GEDAR, QDBR** | Tidak ada implementasi stabil / tidak ada peran unik / DOI bermasalah. | inventaris karantina |

Tiga pembatalan itu **wajib ditulis di Bab 3** sebagai kalimat eksplisit. Penguji akan menerima "kami pertimbangkan lalu keluarkan, ini alasannya"; penguji tidak akan menerima "semua pembanding dari library" kalau faktanya tidak.

### 4.3 Kalimat provenance yang aman diucapkan saat sidang

> "Tiga pembanding — DBR, VBF, dan VBVA — adalah kode asli Aqua-Sim-NG dari University of Connecticut 2016. Kami hanya menghapus pernyataan `std::cerr` debugging; diff terhadap upstream adalah 46, 93, dan 2 baris, dan itu bisa saya tunjukkan sekarang. EEDBR adalah implementasi kami dari paper aslinya, karena Aqua-Sim-NG tidak menyediakannya. Protokol lain yang kami pertimbangkan — IDBR, SDBR, PDBR, HH-VBF, DBR-SA — kami keluarkan dengan alasan yang tercatat."

---

## 5. Skenario & Parameter Simulasi (nilai aktual)

### 5.1 Dimensi & topologi

| Parameter | Nilai | Catatan |
|---|---|---|
| Area | 1000 × 500 × 100 m (X × Y × Z) | kedalaman 0–100 m |
| Sink | `(500, 40, −5)` | `y = 0.08·areaY`, di tepi jauh |
| Sumber | `y ∈ [0.6·areaY, areaY−50]` = [300, 450]; `z ∈ [−100, −80]` | di sisi jauh, dalam |
| Relay | seluruh area; `z ∈ [−80, −20]` | lapisan tengah |
| Densitas SPARSE | 5 sumber + 40 relay = **46 node** | |
| Densitas MEDIUM | 10 + 80 = **91 node** | |
| Densitas DENSE | 15 + 120 = **136 node** | |
| Mobilitas | **statis** (`ConstantPositionMobilityModel`) | lihat §8.2 |

### 5.2 Geometri void

| Parameter | Nilai |
|---|---|
| Pusat void | `(500, 225)` = `(areaX/2, 0.45·areaY)` |
| `NO_VOID` | radius 0 |
| `SMALL_VOID` | radius **80 m** |
| `LARGE_VOID` | radius **150 m** |
| Eksklusi sumber | `r + 20 m` (margin, sumber tidak boleh menyentuh tepi void) |
| Eksklusi relay | `r` |
| Bentuk | silinder vertikal penuh (semua kedalaman) |

Rasional geometri: sumber di `y ≥ 300`, sink di `y = 40`, void di `y = 225` → **void berada di antara sumber dan sink**, bukan menimpa keduanya. Ini yang membuat skenario void benar-benar mengganggu jalur. Sebelumnya sink berada di dalam void, sehingga setiap relay dalam 150 m mengirim satu hop → `avgHops` macet di 2.00 dan void tidak menghalangi apa pun.

### 5.3 Fisik & MAC

| Parameter | Nilai |
|---|---|
| Propagasi | `AquaSimRangePropagation` |
| Radius transmisi | 250 m |
| Perilaku dalam radius | **deterministik**: `dist > TxRange` → dilewati; tidak ada fading |
| MAC | `AquaSimBroadcastMac` |
| Kecepatan suara | 1500 m/s |

### 5.4 Model energi

| Parameter | Nilai |
|---|---|
| Model | `AquaSimEnergyModel` |
| `TxPower` | 0.660 W |
| `RxPower` | 0.395 W |
| `IdlePower` | 0.008 W |
| `InitialEnergy` | 10000 J |

> **Koreksi terhadap dokumen v1.0:** v1.0 menulis 2.0 W / 0.75 W. Itu **salah** dan tidak sesuai kode. Nilai yang dipakai adalah default `AquaSimEnergyModel` di atas. Kalau naskah menyebut angka lain, naskah yang diperbaiki.

### 5.5 Trafik

| Parameter | Nilai |
|---|---|
| Pola | 1 paket/detik/sumber (`OnTime` 0.08 s, `OffTime` 0.92 s) |
| Ukuran paket | 100 byte |
| Data rate | 10 kbps |
| Durasi | 100 s → **490 paket** per run (5 sumber) |

`OnTime` harus sama dengan `packetSize·8/dataRate` (0.08 s). `OnTime` lebih pendek membuat generator memotong paket.

### 5.6 Konvensi tanda Z

Kode memakai **z negatif = lebih dalam** (permukaan `z = 0`). Naskah **wajib** memakai konvensi yang sama. Dokumen v1.0 memakai "z positif makin dalam" — kalau dipakai, Bab 2 dan Bab 3 akan berbeda tanda. Sudah dinormalkan di sini.

---

## 6. Metrik & Kontrak Pengukuran

### 6.1 Metrik wajib

| Metrik | Definisi operasional | Sumber di kode |
|---|---|---|
| **PDR** | paket unik `(srcId, seq)` yang tiba di PHY sink ÷ `dataGenerated` | trace `MacRx` di node sink, `g_sinkDelivered` |
| **Delay rata-rata** | `rxNs − genNs` untuk paket terkirim; dilaporkan juga p50 & max | `UwsnAppTag` |
| **Hop rata-rata** | `hops` di tag, naik tiap `SendDown` routing | `UwsnAppTag` |
| **`dataTx`** | jumlah transmisi paket data di seluruh jaringan | counter harness |
| **`ctrlTx`** | jumlah transmisi beacon/kontrol | dipisah dari data |
| **Overhead** | `dataTx` per paket terkirim (`txPerDelivered`) — **data saja** | |
| **Energi total** | Σ(`InitialEnergy − GetEnergy()`) seluruh device | `AquaSimEnergyModel` |
| **Energi/paket** | `totalEnergyJ / delivered` | |
| **`fallbackSharePct`** | % paket terkirim yang pernah masuk mode pemulihan | tag `fallback` |
| **Throughput** | `delivered · 100 · 8 / simTime / 1000` kbps | |

### 6.2 Aturan yang tidak boleh dilanggar

1. **PDR dihitung dari paket unik**, bukan penerimaan PHY mentah. Duplikat tidak menambah PDR.
2. **`ctrlTx` tidak boleh dicampur ke `dataTx`.** Beacon berbeda sifatnya antar protokol; mencampurnya membuat perbandingan tidak adil.
3. **Semua protokol dijalankan pada topologi identik** untuk seed yang sama (satu generator, satu seed).
4. **Ukuran paket = byte di bawah `AquaSimHeader`** (`ash.SetSize(p->GetSize())` pada titik strip). Konsisten di semua protokol.
5. **Tidak ada oracle.** `InVoidCondition` tidak boleh menjadi masukan keputusan.
6. **Verifikasi binary segar**: yang dieksekusi adalah `.so` (≈28 MB), bukan exe stub (≈1.6 MB). Cek `date -r` pada `build/lib/libns3.42-aqua-sim-ng-debug.so` vs sumber.

---

## 7. Metodologi Eksperimen

### 7.1 Matriks

| Faktor | Level |
|---|---|
| Protokol | 5 (DBR, VBF, VBVA, EEDBR, DASF) |
| Densitas | 3 (SPARSE, MEDIUM, DENSE) |
| Tipe void | 3 (NO_VOID, SMALL_VOID, LARGE_VOID) |
| Seed | 30 |
| **Total** | **1350 run** |

Waktu dinding perkiraan: ~10 s/run × 1350 ÷ 4 job ≈ **1 jam** (nproc = 4, build Debug).

### 7.2 Ablation yang wajib ada (bukan opsional)

| Ablation | Cara | Yang dibuktikan |
|---|---|---|
| Pemulihan ON/OFF | `--noFallback` | apakah mode cadangan layak biayanya |
| Filter sektor ON/OFF | parameter kompilasi | apakah sektor menambah PDR |
| Ambang tetangga void (3 vs 0) | ubah `DASF_VOID_MIN_NEIGHBOURS` | apakah gate bekerja (§11.2) |

### 7.3 Statistik

- Laporkan **rata-rata ± 95 % CI** dari 30 seed. Jangan hanya rata-rata.
- Uji beda: **Wilcoxon signed-rank** berpasangan per seed (bukan t-test; distribusi PDR tidak normal).
- Laporkan **effect size** (selisih persentase absolut), bukan hanya p-value.
- Sertakan **tabel per-seed** di lampiran; penguji berhak meminta.

### 7.4 Urutan eksekusi

1. Satu seed (seed 1), ketiga void, kelima protokol → **gate**: apakah angka berbeda antar protokol secara masuk akal?
2. 5 seed → cek varians. Kalau CI terlalu lebar, tambah seed sebelum kampanye penuh.
3. 30 seed, matriks penuh.
4. Analisis + tabel + grafik.

**Jangan lewati gate nomor 1.** Riwayat proyek ini: VBF, HH-VBF, VAPR, dan DBR-DAF pernah memberi angka **identik** (20.0 / 35.6 / 6.7 %) — tanda kuat keempatnya berjalan di jalur kode yang sama, bukan hasil pengukuran yang sah.

---

## 8. Batasan & Ancaman Validitas (harus ditulis di Bab 3)

### 8.1 Yang diakui jujur

| Batasan | Alasan | Cara menyampaikan |
|---|---|---|
| **Statis, tanpa arus** | Mobilitas mengubah seluruh asumsi cache/beacon/`T_hold`; memasukkannya sebelum protokol kompetitif akan memperburuk hasil | "asumsi eksplisit; mobilitas adalah pekerjaan lanjutan" |
| **Radius propagasi deterministik** | `AquaSimRangePropagation` tidak memodelkan fading | "hasil PDR adalah batas atas relatif; perbandingan antar protokol tetap sah karena semua memakai model yang sama" |
| **MAC broadcast-only** | `AquaSimBroadcastMac` | "tidak ada klaim efisiensi MAC; perbandingan pada lapisan routing" |
| **Tanpa retransmisi ARQ** | di luar cakupan | sama |
| **Satu sink** | | sebutkan, jangan disembunyikan |
| **Void silinder penuh** | bukan void parsial/asimetris | "satu kelas geometri void" |

### 8.2 Mengapa statis dipertahankan (jawaban untuk penguji)

> "Menambahkan mobilitas akan mengubah tiga mekanisme sekaligus: kesegaran cache tetangga, periode beacon, dan urutan holding time. Kalau ketiganya berubah bersamaan dengan perubahan protokol, tidak ada cara memisahkan penyebab perbedaan hasil. Karena itu mobilitas diperlakukan sebagai sumbu terpisah, bukan sebagai kondisi dasar."

---

## 9. Peta Penulisan Naskah

### 9.1 Aturan level detail Bab 2 (L1/L2/L3)

| Level | Protokol | Porsi |
|---|---|---|
| **L3** — detail penuh (aturan, `T_h`, pseudocode, parameter) | DBR, DASF | 2 subbab penuh |
| **L2** — satu paragraf + persamaan kunci | VBF, VBVA, EEDBR | 1 paragraf masing-masing |
| **L1** — satu baris tabel | sisanya (dibahas sebagai "dipertimbangkan lalu dikeluarkan") | 1 tabel + 1 paragraf alasan |

Alasan: Bab 2 yang mengulang detail 8 protokol akan mengubur kontribusi. Yang diuji penguji adalah apakah kamu paham **lawan**-mu, bukan apakah kamu bisa menyalin 8 bab.

### 9.2 Kerangka bab

| Bab | Isi | Sumber kebenaran |
|---|---|---|
| **Bab 1** | Latar belakang, rumusan masalah, tujuan, batasan | §2 dokumen ini |
| **Bab 2** | DBR (L3), VBF (L2), VBVA (L2), EEDBR (L2), tabel L1 + alasan | §4 dokumen ini |
| **Bab 3** | Desain DASF: dua level, deteksi void, sektor, `T_h`, header, metrik, batasan | §3, §6, §8 dokumen ini |
| **Bab 4** | Hasil: perbandingan 5 protokol, ablation, statistik | hasil run, **bukan** dokumen ini |
| **Bab 5** | Kesimpulan yang **hanya** berisi apa yang terukur | Bab 4 |

### 9.3 Yang harus dihapus/diperbaiki dari draft lama

| Item | Masalah | Perbaikan |
|---|---|---|
| Densitas 46/91/136 vs draft lama | draft menulis angka lain | samakan ke §5.1 |
| `SMALL_VOID` 80 m | draft lama menulis 150 m | samakan ke §5.2 |
| Energi 2.0/0.75 W | tidak sesuai kode | 0.660/0.395 W |
| `fallbackRadius` 20/50/100 m sebagai *filter keras* | bukan filter; itu anggaran detour | tulis sebagai bobot/anggaran, bukan syarat lolos |
| Sektor sebagai *filter di mode normal* | di kode: mode normal tidak memfilter | tulis: sektor hanya di mode pemulihan |
| "6 protokol pembanding" | sekarang 5 total (4 pembanding + DASF) | samakan |
| Klaim unicast | tidak ada unicast MAC | hapus |
| §2.6 menjanjikan `p` & `depthMargin` adaptif | tidak dipakai keputusan | §3.6 pilihan (a) atau (b) |

---

## 10. Pertanyaan Sidang & Jawaban Berbasis Bukti

**"Kenapa DASF tidak memakai unicast seperti VBF?"**
> "Karena dalam model propagasi ini penerimaan di dalam radius bersifat deterministik. Hop unicast hanya punya satu penerima, sehingga satu kegagalan mematikan paket; broadcast menyimpan kandidat lain sebagai redundansi tanpa biaya tambahan yang berarti. Saya sudah mengukurnya: unicast ketat memberi 20.0 / 11.6 / 11.4 % PDR, sedangkan bentuk broadcast memberi 48.0 / 21.6 / 32.9 %."

**"Kalau begitu apa bedanya DASF dengan DBR di jaringan tanpa void?"**
> "Di mode normal, aturan dan holding time-nya sengaja dibuat sama dengan DBR — itu keputusan desain supaya perbandingan NO_VOID mengukur biaya overhead, bukan perbedaan aturan. Perbedaan muncul di mode pemulihan. Dan justru karena itu, hasil NO_VOID saat ini [angka Bab 4] adalah temuan yang harus saya jelaskan, bukan disembunyikan."

**"Kenapa IDBR dan SDBR tidak dipakai?"**
> "IDBR memakai dua sinyal yang sama dengan EEDBR — kedalaman dan sisa energi — hanya rumusnya berbeda, jadi tidak menambah sumbu pembanding. SDBR holding time-nya hanya kedalaman, yang sudah diwakili DBR. Saya memilih satu pembanding per sumbu supaya setiap perbandingan punya alasan."

**"Apakah protokol pembanding Anda kredibel?"**
> "DBR, VBF, dan VBVA adalah kode asli Aqua-Sim-NG dari University of Connecticut. Diff terhadap upstream 46, 93, dan 2 baris, dan yang saya ubah hanya pernyataan debug. EEDBR saya implementasikan sendiri dari paper karena tidak tersedia di library, dan itu saya tulis apa adanya — termasuk satu bug tanda `depthDiff` yang saya temukan sendiri dan perbaiki, dengan angka sebelum/sesudahnya."

**"Bagaimana Anda tahu koordinat 3D tersedia?"**
> "Di simulasi, koordinat diambil dari `MobilityModel`. Di implementasi nyata, itu hasil fase lokalisasi ToA/TDoA yang dipimpin surface sink sebagai anchor. Saya tidak mengklaim lokalisasi sudah diselesaikan penelitian ini — itu asumsi yang dinyatakan."

**"Kenapa belum ada mobilitas?"**
> Lihat §8.2.

---

## 11. Backlog Teknis Berprioritas

### 11.1 P0 — penentu apakah penelitian ini punya hasil

1. **Balikkan §1.2.** DASF harus ≥ DBR minimal di NO_VOID dan SMALL_VOID.
   Selisih NO_VOID (30.6 vs 46.1 %) terjadi **tanpa void sama sekali**. Dua hal sudah diverifikasi **identik** dengan DBR, jadi keduanya bukan penyebab:
   - aturan kedalaman: DBR `delta = myZ − senderZ; if (delta < 0) drop` (`dbr.cc:1275-1278`), DASF `delta_z >= DASF_DEPTH_THRESH (=0)` — **sama**;
   - bentuk holding time: `4·(1 − Δd/100)·0.2` (`dbr.cc:1298-1299` vs `dasf.cc:870-871`) — **sama**.

   Petunjuk yang sudah terukur: `dataTx`/terkirim DASF **bukan** masalahnya (31–38 vs DBR 26–37). Yang hilang adalah **paket yang berhenti** — jadi kesalahannya di aturan "boleh meneruskan atau tidak", bukan di penghematan.

   Sisa kandidat yang belum diisolasi (uji satu per satu, jangan tebak):
   (a) **mekanisme dedup**: DBR memakai antrean berurut + `m_pq.purge()` sehingga satu node mengirim satu burst per waktu kirim, DASF memakai `m_pktCache` + `Simulator::Schedule` per paket — perilaku *batching* DBR tidak ditiru;
   (b) `m_pktCache` DASF tidak pernah dibersihkan, sehingga `pktId` (`(addr << 16) | seq`) bisa bertabrakan dan menolak paket baru;
   (c) `m_nextHop` designation: pastikan benar-benar 0 di setiap hop normal (kalau tidak, hanya satu penerima yang boleh meneruskan);
   (d) urutan CHECK: DASF membuang node non-shallower **sebelum** dedup, DBR sesudah — dampaknya pada hitungan tetangga/cache belum diukur;
   (e) node yang hanya menguping (**CHECK 2**) mencatat tetangga lalu `return` — pastikan ia tidak "membakar" `pktId` bagi penerima lain.

2. **Jelaskan mengapa pemulihan merugikan di LARGE_VOID** (29.2 % dengan ON vs 33.3 % saat OFF). Dugaan: pintu keluar `SelectForwarder` diblokir gate kedalaman di penerima.

3. **Putuskan §3.6 (a) atau (b).** Naskah tidak boleh menjanjikan parameter yang tidak dijalankan.

### 11.2 P1 — kebenaran instrumen

4. **Verifikasi gate `DASF_VOID_MIN_NEIGHBOURS` benar-benar dievaluasi.** Dulu output byte-identik sebelum/sesudah perubahan konstanta — indikasi kode mati. Tambahkan `NS_LOG_INFO` nilai `CountInRangeNeighbours()` di titik trigger.
5. **Bersihkan `std::cerr`** di `aqua-sim-phy-cmn.cc` (`[PHY::Recv]`, `[PHY::Prevalidate]`) dan `aqua-sim-channel.cc` (`[Channel::Receive]`, `[Channel::Schedule]`, `[Channel::Deliver]`). Ini mempercepat run dan mengecilkan log.
6. **Hapus konstanta mati** di §3.6 atau hubungkan ke keputusan.

### 11.3 P2 — pemulihan pembanding

7. **Restore VBF + VBVA** dari `_karantina_proto_20261117/model/`: kembalikan `.h/.cc`, tambah ke `CMakeLists.txt`, tambah branch `SetRouting` di harness (`VBF` butuh `TargetPos` + `Width`), pastikan `PT_UWVB`/`PT_UWVBVA` lewat MAC.
8. **Gate pembanding:** VBF dan VBVA harus memberi angka **berbeda** satu sama lain. VBF PDR lebih rendah dari VBVA; delay VBVA lebih tinggi. Kalau identik → jangan dipakai.
9. **Buang IDBR, SDBR, PDBR, DBR-SA, QDBR** dari `CMakeLists.txt`, `protocolMap`, dan `model/` (pindah ke karantina). Ini mengurangi biaya build dan menghilangkan klaim yang tidak bisa dipertahankan.

### 11.4 P3 — dokumen & referensi

10. Perbaiki `references_master.bib/.csv/.json` + tulis `VERIFICATION_REPORT.md`. DOI yang sudah terverifikasi: DBR `10.1007/978-3-540-79549-0_7`, EEDBR `10.1155/2012/307246`, SDBR `10.1109/ACCESS.2018.2805804`, PDBR `10.1371/journal.pone.0263418`, Akyildiz2002 `10.1016/S1389-1286(01)00302-4`. **Dibuang:** `10.1109/TIV.2024.3359676` (404), `10.1109/ACCESS.2021.3090623` (404), `Heidemann2011` `10.1098/rsta.2011.0220` (mengarah ke paper kuasikristal — salah).
11. Audit PDF lokal: analisis dulu, hapus hanya yang benar-benar tidak lagi dikutip.

---

## 12. Catatan Revisi terhadap Dokumen v1.0

Dokumen v1.0 (`buku-sakti-pedoman-penelitian-dasf.md` versi pertama) ditolak sebagai spesifikasi implementasi. Yang berubah:

| Isu v1.0 | Keputusan v2.0 |
|---|---|
| Protokol baru `HybridDBR`, file baru | **Pertahankan DASF.** Nama kode, naskah, judul tidak berubah. ~~Kosakata "Level 1 / Level 2" dipakai sebagai penjelasan.~~ **DICABUT 18 Des 2026:** "level" khusus untuk lapisan deteksi void (source/relay); kedua mode memakai "Normal Mode" / "Fallback Mode" agar tidak bentrok (lihat naskah §3.3.1). |
| Pembanding DBR, VBF, HH-VBF, VBVA | **DBR, VBF, VBVA, EEDBR** + DASF. HH-VBF keluar (tidak ada di upstream). |
| Area 1000×1000×1000 m, 50–250 node | 1000×500×100 m, 46/91/136 node |
| Mobilitas 0.5–3.0 m/s | Statis, dinyatakan sebagai asumsi (§8.2) |
| Ptx 2.0 W / Prx 0.75 W | 0.660 / 0.395 W (§5.4) |
| `z > 0` makin dalam | `z < 0` makin dalam (§5.6) |
| "unicast atau restricted sector-cast" tanpa kriteria | Terukur: unicast 20.0/11.6/11.4 % vs broadcast 48.0/21.6/32.9 % → broadcast + holding time |
| Tidak ada kebijakan seed/statistik | 30 seed, CI 95 %, Wilcoxon (§7.3) |
| `T_wait_void` + `N_retry = 2` | Tidak dipakai. Deteksi void berbasis dead-end di penerima, bukan timeout+retry di pengirim. Timeout+retry akan menambah ~2.3 s/paket void. |
| §3.3 langkah 4 tidak punya `T_hold` | `T_hold` fallback didefinisikan eksplisit (§3.4 butir 4) |

---

## 13. Riwayat Bug Pembanding (untuk transparansi Bab 3)

| Bug | Protokol terdampak | Status | Dampak terukur |
|---|---|---|---|
| `depthDiff = myDepth − senderDepth` (tanda terbalik, keduanya positif) → `T_h` selalu 0 | EEDBR, IDBR, SDBR, DBR-SA | EEDBR **diperbaiki**; tiga lainnya tidak (akan dibuang) | EEDBR NO_VOID 41.6 → **45.7 %**, `dataTx`/terkirim 43.69 → 33.59 |
| `USE_FLOODING_ALG` terdefinisi sebagai makro bernilai 0 → `#ifdef` tetap memilih flooding | DBR | **diperbaiki** sebelum semua pengukuran | Dulu PDR DBR naik seiring membesarnya void (55.3 → 60.0 %) — mustahil untuk skema berbasis kedalaman |
| `AquaSimHelper` memasang `AquaSimStaticRouting` diam-diam saat routing tidak di-set | semua pembanding | **diperbaiki** (`NS_ABORT_MSG_IF`) | Pembanding mengirim 0 paket dan terlihat "jalan" |

Ketiga bug ini **bukan** kesalahan protokol aslinya; semuanya ada di lapisan implementasi/integrasi. Menuliskannya di Bab 3 justru memperkuat kredibilitas: menunjukkan kamu menguji instrumenmu sendiri.

---

## 14. Kajian Ide Lanjutan (18 Nov 2026)

Tiga ide terbaru dinilai terhadap data yang sudah ada. Aturan tetap: oracle-free, broadcast MAC, 10 seed berpasangan sebelum klaim.

| Ide | Kelayakan | Alasan dari data lama | Keputusan |
|---|---|---|---|
| **1. Sink-Progress Gradient (3D jarak ke sink)** | **Layak bersyarat** | Tiga potong ide ini sudah diuji terpisah dan gagal: (a) gate 3D saja → broadcast storm, 79 `dataTx`/terkirim di 2 hop (`aqua-sim-routing-dasf.cc:627-630`); (b) seleksi tetangga terdekat sink dengan gate kedalaman → PDR SMALL 24 % vs DBR 43.5 % (`:1302-1305`); (c) trigger "tak ada tetangga lebih dekat ke sink" hampir tak pernah menyala (`:1251-1253`). Hold-time berbasis progress juga sudah gagal: progress ~250 m while `DASF_MAX_RANGE=100` → semua candidate clamp ke delay 0, jadi collision generator (`:877-880`). Gabungan gate+trigger+δ besar **belum** diuji. | Uji setelah Ide 3, hanya jika Ide 3 belum cukup. Harus pakai δ ≈ 20 m (bukan 0–2 m; di distribusi ini selalu ada tetangga ~1 m lebih dekat), gate dan trigger diubah bersamaan, hold tetap berbasis depth. Gate 10 seed. |
| **2. Dual-Phase Cooperative Wave / Soft Sector** | **Tidak layak sekarang** | Versi "sector as priority" sudah diukur dan di-revert; LARGE collapse ke 26.5–30.2 %. Mekanisme itu juga memakai timer + state, risiko sama dengan Ide 1 overhearing yang gagal (`VOID-REFUTED=0`). ΔT_wave 0.35–0.50 s lebih panjang dari `T_tx` (~0.13 s) dan propagasi ~0.115 s/hop, jadi suppression berisiko membatasi wave-2 sebelum sempat membantu. | Jangan implementasikan. Buka lagi hanya jika Ide 3 + Ide 1 masih menyisakan kematian di `spentHops=0` dan ada bukti cancellations aktif. |
| **3. Density-Scaled Jitter** | **LAYAK — implementasi pertama** | Jitter DASF sekarang hanya `DASF_JITTER=0.005 s` (`:327`). DBR normal-path juga tanpa jitter (queue deadline saja). Jendela acak adaptif `N_neighbors` belum pernah diuji. Ini menyentuh akar ceiling 39.6 % di NO_VOID tanpa mengubah header, tanpa state baru, tanpa mengubah aturan routing. | **Implementasi sekarang.** κ disetel 0.20 dan `W` di-cap 0.50 s karena `T_tx` aktual = (100 B payload + 60 B header) × 8 / 10 kbps ≈ 0.128 s, bukan 0.05–0.08 s seperti dugaan awal; κ=0.5–0.8 akan memberi jendela ~0.8–1.2 s dan merusak delay. |

**Hasil Ide 3 (10 seed berpasangan, Wilcoxon sudah dikoreksi):**

| | DBR | DASF | Diff | Menang | p |
|---|---|---|---|---|---|
| NO_VOID | 39.6 % | 43.5 % | **+3.9 pp** | 6/10 | **0.0926** |
| SMALL_VOID | 39.6 % | 41.2 % | +1.7 pp | 6/10 | 0.3077 |
| LARGE_VOID | 36.7 % | 35.3 % | −1.4 pp | 4/10 | 0.5751 |

Seed 1 delay naik: NO 1673→2263 ms, SMALL 2487→2656 ms, LARGE 1884→2722 ms; `dataTx`/terkirim turun 28.6→29.0 / 36.1→30.7 / 34.9→29.5. Belum signifikan (p>0.05), tapi NO mendekati. **Belum boleh klaim unggul.**

**Bug alat statistik:** `_pairstat.py` sebelumnya memakai `z = (w - mu) / var`, bukan `/ sqrt(var)`. Semua nilai p yang dilaporkan sebelum perbaikan ini (mis. 0.946, 0.905, 0.856, 0.971) **invalid** dan jangan dipakai sebagai bukti. Sudah diperbaiki; angka di atas memakai versi benar.

**Keputusan final 30 seed ( Wilcoxon benar):** NO 40.8→43.3 (+2.6 pp, 19/30, p=0.1386); SMALL 38.1→40.1 (+2.0, 20/30, p=0.1714); LARGE 33.4→33.6 (+0.3, 16/30, p=0.6215). **Tidak signifikan. Ide 3 di-revert** (`.predensity` dipulihkan, build `cmake_exit=0`, `.so` 14:52:51).

**Audit A–C pendukung keputusan (seed 1, NO_VOID, binary Ide 3 sebelum revert):**

- **A — Trafik/saturasi:** 5 sumber × 1 pkt/s × 100 B = 4 kbps aplikasi; karena broadcast, `dataTx` DBR 5897 dan DASF 5745 transmisi/100 s → **75.5 / 73.5 kbps** ditambah beacon DASF 2.6 kbps. Secara fisik ~7.6× kapasitas 10 kbps, tapi `AquaSimSignalCache` melaporkan **0 paket INVALID**, `[PHY::CollisionCheck] collision_flag=1` juga **0** dari 36–40 ribu pemeriksaan. Jadi model PHY di harness **tidak menjatuhkan paket yang tumpang tindih**; saturasi tidak berubah menjadi collision loss. DBR justru mengirim lebih banyak tapi PDR lebih tinggi → beban bukan penjelasan kekalahan DASF. Dry-run turunkan laju tidak dijalankan karena rebuild akan mengganti binary yang dipakai eksperimen; tidak ada gunanya sampai model PHY diperbaiki.
- **B — Sender-based next-hop:** `DASFHeader` sudah punya `m_nextHop` (2 B); konstanta `DASF_BACKUP_OFFSET=0.6` juga sudah ada tapi **tidak dipakai**. Strict unicast + backup sudah diukur dua kali dan gagal (NO 20.0 %, SMALL 11.6 %, LARGE 11.4 % vs 48.0/21.6/32.9 pada broadcast). `NeighEntry` cuma menyimpan `pos`, `depth`, `lastHeard`, `lastPktId` — **tidak ada energi tetangga**, dan beacon tidak membawa field energi; syarat "skor energi tetangga" mustahil tanpa menambah header. Drop dominan di log DASF: 18 783 × "Not shallower" + 9 352 × "duplicate pktId", bukan tabrakan. Ide B ditolak.
- **C — Beacon:** DASF mengirim 552 beacon = 46 node × 12 (3 awal + 9 periodik sampai t≈91 s); DBR 0. Beacon hanya 2.6 kbps (3.4 % dari total 76.2 kbps) dan tidak menyebabkan INVALID/collision. Topologi statis, tabel tetangga stabil setelah beacon ke-3 (~1 s, sebelum data mulai di t=1 s). Menghentikan beacon periodik menghemat sedikit airtime tetapi tidak menyentuh akar masalah; ditunda, bukan prioritas.

**Keputusan final:** Ide 1 bersyarat **dipertahankan** — ini pertama kalinya DASF unggul secara signifikan.

Implementasi (`_progress.py`, backup `.preprogress`): `DASF_PROGRESS_MARGIN=20.0`; `CountProgressCandidates()` memakai margin; CHECK 1 gate, trigger `ProcessDataPacket`, `ClassifyVoid`, guard `return-to-greedy`, dan `SelectForwarder` semuanya memakai tes 3D yang sama. Hold tetap depth-shaped, sektor/cancellation/header 60 B tidak berubah.

Seed 1 — trigger palsu NO_VOID **673 → 0**, SMALL 663 → 47, LARGE 334 → 304. PDR seed 1: NO 46.3 (DBR 46.1), SMALL **51.2** (DBR 43.5), LARGE 28.8 (DBR 38.8).

10 seed berpasangan (Wilcoxon benar): NO 39.6→50.2 (+10.6, 9/10, p=0.0125); SMALL 39.6→51.2 (+11.6, 10/10, p=0.0051); LARGE 36.7→44.8 (+8.1, 5/10, p=0.3329 — belum stabil).

**30 seed berpasangan (final):**

| | DBR | DASF | Diff | Menang | p |
|---|---|---|---|---|---|
| NO_VOID | 40.8 % | 48.9 % | **+8.1 pp** | 21/30 | **0.0044** |
| SMALL_VOID | 38.1 % | 47.3 % | **+9.2 pp** | 23/30 | **0.0015** |
| LARGE_VOID | 33.4 % | 43.9 % | **+10.6 pp** | 20/30 | **0.0023** |

Tradeoff 30 seed: delay naik ~460–520 ms (NO 1738→2202 ms, SMALL 1910→2371 ms, LARGE 1982→2505 ms), hop +0.1–0.2; tapi `txPerDelivered` turun 36.6→22.0 / 39.2→21.7 / 42.2→23.3 dan energi/terkirim 4.2→3.4 / 4.4→3.5 / 5.1→3.6 J. Lebih sedikit transmisi, lebih hemat energi, PDR lebih tinggi — bayar dengan latency.

Klaim K5 kini **boleh** dipakai dengan syarat: sebut δ=20 m, gate+trigger bersamaan, 30 seed, p<0.01 di semua void, dan sertakan tradeoff delay. Ide 2 tetap ditolak. Ide 3 tetap di-revert.

---

## 15. Berkas Rujukan

| Berkas | Fungsi |
|---|---|
| `E:\paper-4\research\ARAH_PENELITIAN_DASF.md` | arah penelitian yang disepakati |
| `E:\paper-4\research\_build.sh` | **satu-satunya** perintah build (`cmake --build cmake-cache -j 3 --target uwsn-microbench`, ~2.5 menit) + cek kesegaran `.so` |
| `E:\paper-4\research\_cmp2.sh`, `_row.py` | driver perbandingan DBR vs DASF 3 void |
| `E:\paper-4\research\_baseline.sh` | tabel baseline PDR/delay/energi (sumber tabel §1.2) |
| `E:\paper-4\research\_cmp3.sh` | perbandingan 5 protokol (DBR/EEDBR/IDBR/SDBR/DASF) |
| `E:\paper-4\research\reference\metadata\_crossref_raw.txt` | metadata DOI terverifikasi |
| `src/aqua-sim-ng/model/aqua-sim-routing-dasf.cc` | implementasi DASF |
| `src/aqua-sim-ng/examples/uwsn-microbench.cc` | harness & generator topologi |
| `C:\Users\Bambang Adhi N\.config\opencode\memory\GLOBAL.md` | memori proyek lintas sesi |

### Quirk lingkungan yang wajib diingat

- `nproc = 4`; build Debug via `cmake-cache/` (Makefiles).
- PowerShell: `R` = `Invoke-History`; `bash -lc` inline merusak `$var` dan kutip → **selalu tulis `.sh`**; `python - <<EOF` tidak bisa → tulis `.py`.
- **Jangan pakai `Set-Content`/`Out-File` untuk berkas ber-UTF-8**: PowerShell di mesin ini merusak `—`, `§`, `×`. Pakai tool `write` atau `python3` dengan `encoding="utf-8"`.
- `-Werror` aktif: variabel tak terpakai menggagalkan build; urutan inisialisasi member harus sama dengan deklarasi.
- `NS_LOG_DEBUG` butuh label `debug`; `NS_LOG_FUNCTION` butuh `function`; `NS_LOG_INFO` → `AquaSimDASF=info`.
- Cek kesegaran binary lewat `.so`, **bukan** exe.


---

## 16. Status Final Tesis (2026-11-20)

| Deliverable | Status | Bukti |
|---|---|---|
| Matriks utama 4 protokol x 3 densitas x 3 void x 30 seed | SELESAI 1080/1080 | `matrix4_summary.csv`, mirror `ws_results/experiment/matrix4` 1080 JSON valid |
| Statistik 95% CI t(df=29) + Wilcoxon berpasangan | SELESAI | `matrix4_stats.txt`, `matrix4_stats.py` |
| Bab 4 | REVIEWER PASS 100/100 | `draft/bab4_results.md`, generator `bab4_from_matrix.py` |
| Bab 1-2 (rekonsiliasi ?2.6) | REVIEWER PASS 98/100 | `draft/content_bab1_bab2_fixed.md` |
| Referensi | VALIDATOR PASS 14/14 | `draft/references.json`, `VERIFICATION_REPORT.md` |
| Bab 3 | REVIEWER PASS 95/100 | `draft/bab3_draft.md` |

Keputusan final yang mengikat:
- K5 hanya dipakai pada 11 kombinasi signifikan (p<0,01 dan ?PDR positif), dengan biaya delay hingga +716 ms pada SPARSE/LARGE_VOID melawan VBF. Tidak ada generalisasi "DASF menang di semua skenario".
- VBVA dikecualikan karena gate runtime gagal, bukan karena kalah metrik. Set kuantitatif: DBR, EEDBR, VBF, DASF.
- Desain final: margin progress 3D d=20 m; gate, trigger, ClassifyVoid, return-to-greedy, SelectForwarder memakai tes yang sama; hold depth-shaped; broadcast AquaSimBroadcastMac; cancellation ON; header 60 B; oracle-free.
- Semua DOI fabrikasi dihapus. Sitasi aktif: 14 entri terverifikasi, tidak ada kunci usang.
- Tidak ada tuning routing lanjutan. Perubahan tersisa hanya perbaikan dokumentasi sesuai temuan reviewer minor.
