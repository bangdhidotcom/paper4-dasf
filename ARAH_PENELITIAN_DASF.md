# Arah Penelitian DASF — Analisis Kode, Naskah, dan Rencana

Disusun: 16 November 2026
Basis bukti: kode `~/ns-3.42/src/aqua-sim-ng` (WSL), naskah `draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx`, data `ws_results/experiment` (2.970 run), database referensi `reference/`.

---

## 0. Ringkasan Eksekutif

| # | Temuan | Dampak |
|---|---|---|
| 1 | **Kode DASF ≠ yang ditulis di §2.6 naskah.** Yang ada di kode: DBR + filter sektor 45° (bukan 180°) + fallback terbatas. Yang di naskah: sudut adaptif 22,5/22,5/30°, probabilitas 0,7/0,8/0,6/0,4, depth margin 5/10/15 m — **tidak ada di kode**. | Bab 2 & 3 harus diselaraskan dengan kode, atau kode dilengkapi |
| 2 | **Deteksi void memakai "oracle".** Harness memberi tahu protokol bahwa skenario ber-void lewat atribut `InVoidCondition` (`uwsn-microbench.cc:337`). Tanpa flag itu fallback tidak pernah aktif. | Klaim "deteksi dual-level" belum bisa dipertahankan |
| 3 | **Akar masalah PDR=0 pada 6 protokol pembanding sudah ketemu.** `Recv()` EEDBR/IDBR/SDBR/DBR-SA/PDBR/QDBR hanya memproses paket yang sudah bertanda `PT_DBR` + punya header protokol; paket dari lapisan aplikasi (sumber) jatuh ke `return SendUp(packet)` → mati. | 1.620 run (54% data) tidak valid — bukan soal beacon |
| 4 | **Metrik cacat secara definisi.** `pdrUnique` = UID unik di trace PHY sink ÷ TotalSentPkts perangkat sumber → PDR bisa 101,25%; `fallbackActivatedPct` = jumlah aktivasi ÷ total paket → 341%; `avgDelayMs` dari `TxTime` hop terakhir → 49.023 ms untuk simulasi 100 s. | Semua angka Bab 4 saat ini tidak bisa dipakai |
| 5 | **Daftar pustaka: 0 dari 20 entri valid.** 8 fabrikasi (DOI berpola urut), 12 metadata/venue salah. | Risiko akademik paling serius di naskah |
| 6 | **5 PDF di folder referensi juga salah label** (mis. `3_Akyildiz_2008` isinya Heidemann; `1_Akyildiz_2002` isinya buku 522 halaman; `21_...UWF_RPL` isinya preprint Research Square). | Sitasi bisa "terlihat benar" tapi menunjuk dokumen lain |
| 7 | **Komparator bisa dipangkas 11 → 6** tanpa kehilangan validitas, dan itu justru menaikkan kualitas (fokus, adil, bisa dipertanggungjawabkan). | Beban eksperimen & Bab 2 turun ±45% |

**Kesimpulan singkat:** arah penelitiannya masih layak, tetapi posisi/klaim harus dipertajam. Kontribusi yang bisa dipertahankan bukan "deteksi void dua level yang adaptif", melainkan **"recovery terbatas (sektor + jendela kedalaman + energi) yang menggantikan flooding"**. Itu yang belum ada di literatur keluarga DBR.

---

## 1. Cara Kerja DASF (apa adanya di kode)

### 1.1 Peta berkas

| Berkas | Peran |
|---|---|
| `model/aqua-sim-routing-dasf.h/.cc` (214 + 1.057 baris) | Implementasi protokol + header paket `DASFHeader` |
| `examples/uwsn-microbench.cc` (595 baris) | Harness: topologi, 11 protokol, 3 densitas, 3 tipe void, koleksi metrik |
| `aqua-sim-sink.cc`, `aqua-sim-net-device.cc` | Penerimaan di sink, counter `SendUpPktCount` |

### 1.2 Header paket (`DASFHeader`)

Field: `srcPos`, `targetPos`, `fwdPos` (masing-masing x,y,z), `senderDepth`, `deltaDepth`, `fallbackMode`, `voidDetected`, `seqNum`, `pktId`, `hopCount`, `pktType`.
Ukuran: `9 × uint32` untuk posisi + 6 field lain (`dasf.cc:118`). `pktId = (srcAddr << 8) | (seq & 0xFF)` — unik per node, dipakai untuk deteksi duplikat.
`pktType` = `DATA` / `FALLBACK` / `BEACON`.

### 1.3 Alur paket dari sumber (`dasf.cc:280–460`)

1. Sumber menghitung geometri ke sink: `depthToSink`, `horizDist`, `totalDist` (`:310–313`).
2. **Estimasi void tingkat sumber** (`:315–327`):
   - Kondisi 1: `myDepth > 80 && sinkDepth < 10 && totalDist > 250`
   - Kondisi 2: `totalDist > 1,5 × transmissionRange`
   - Lalu **di-AND-kan dengan `m_inVoidCondition`** — flag yang di-set harness (`:327`).
3. Kalau `likelyVoid` → paket langsung bertipe `FALLBACK` sejak hop pertama (`:349`), `deltaDepth = radius × 0,2` (4/10/20 m) (`:341–345`), counter fallback naik (`:358`).
4. Kalau tidak → tipe `DATA`, `deltaDepth = 50` (default atribut).

Konsekuensi: **pada skenario ber-void, jalur "mode normal" sering tidak pernah dipakai** karena paket sudah fallback sejak sumber. "Perpindahan mode" yang diklaim di Bab 2 sebenarnya ditentukan oleh skenario, bukan oleh kondisi jaringan.

### 1.4 Mode normal — sebenarnya bukan "DBR murni"

| # | Aksi | Bukti |
|---|---|---|
| 1 | Buang kalau tidak lebih dangkal dari pengirim (`delta_z < 0`) | `:495` |
| 2 | Buang kalau di luar jangkauan transmisi | `:506` |
| 3 | **Filter sektor 22,5° half-angle (45° total) ke arah sink** | `:521` + `:69` |
| 4 | Batalkan forward terjadwal sebelumnya / cek cache duplikat | `:531–546` |
| 5 | Catat posisi pengirim ke cache tetangga | `:548–560` |
| 6 | Cek tepi void di relay | `:566–592` |
| 7 | Jadwalkan forward dengan holding time gaya DBR | `ProcessDataPacket` |

Catatan penting: komentar kode menulis "180 derajat / 90 derajat half-angle" (`:512`, `:520`, `:727`), tetapi **konstantanya `M_PI/8` = 22,5°** (`:68–69`). Jadi yang berjalan adalah kerucut 45°, bukan 180°. Komentar kode menyesatkan; naskah mengikuti komentar, bukan konstanta.

### 1.5 Mode fallback (`ProcessFallbackPacket`, `:685–856`)

| # | Aksi | Bukti |
|---|---|---|
| 1 | Harus berada dalam jendela `deltaDepth` dari pengirim | `:711–717` |
| 2 | Boleh sampai 10 m lebih dalam (`DASF_FALLBACK_DEPTH_MARGIN`) | `:720` |
| 3 | Filter sektor 45° ke sink (dihitung 2D via `atan2`, bukan 3D) | `:727–749` |
| 4 | Tolak kalau sisa energi < 1 J (`MIN_RESIDUAL_ENERGY`) | `:778–782` |
| 5 | Lolos dengan probabilitas 0,7 (`FORWARD_PROBABILITY`) | `:788–789` |
| 6 | Kirim (tanpa holding time kompetitif — paralel) | — |

### 1.6 Deteksi tepi void (`IsAtVoidEdge`, `:901–938`)

Menghitung tetangga di `m_neighborCache` yang **lebih dangkal** dan dalam jangkauan. Kalau nol → `atVoidEdge = true`.
Cache diisi dari: (a) 3 beacon awal (`StartBeacons` → `BeaconCallback`, `:1005–1026`), (b) header paket data/fallback yang lewat (`:548–560`, `:794–804`).
Ambang cache minimum = 0 (`:569`), jadi node dengan cache kosong **selalu** dianggap di tepi void.

### 1.7 Parameter aktual (bukan yang di naskah)

| Parameter | Nilai kode | Klaim naskah §2.6 |
|---|---|---|
| Half-sector normal | 22,5° (45° total), **konstan** | 22,5° / 22,5° / 30° adaptif |
| Half-sector fallback | 22,5° (45° total), **konstan** | 30° untuk void besar |
| Fallback radius (deltaDepth) | 20 / 50 / 100 m (dipilih dari depthToSink) | 20 / 50 / 100 m ✔ |
| Depth margin | **10 m tetap** | 5 / 10 / 15 m |
| Forward probability | **0,7 tetap** | 0,7 / 0,8 / 0,6 / 0,4 |
| Min residual energy | 1,0 J tetap | ada, tanpa nilai |
| Transmission range | 250 m | 250 m ✔ |
| Beacon | 3× awal (t ≈ 0,01–1,5 s), **tidak periodik** | "overhead minimal" |

### 1.8 Pseudocode ringkas

```
SUMBER:
  d = jarak 3D ke sink
  if (d > 1.5*R  or  (depth>80 and sinkDepth<10 and d>R)) and ORACLE_VOID:
      tipe = FALLBACK; delta = radius(depthToSink) * 0.2
  else:
      tipe = DATA; delta = 50
  broadcast(paket{tipe, delta, srcPos, targetPos, fwdPos, depth, pktId})

RELAY (mode NORMAL):
  if not shallower(sender): drop
  if dist(sender) > R: drop
  if angdiff(arah_sink, arah_sender) > 22.5deg: drop
  if sudah pernah lihat pktId: (batalkan forward lama / drop)
  cache[sender] = pos, depth
  if ORACLE_VOID and tidak ada tetangga lebih dangkal: -> kirim ulang sebagai FALLBACK
  else: jadwalkan forward (holding time DBR)

RELAY (mode FALLBACK):
  if |depth - senderDepth| > delta: drop
  if depth > senderDepth + 10: drop
  if angdiff(arah_sink, arah_sender) > 22.5deg: drop
  if energi < 1J: drop
  if rand() > 0.7: drop
  kirim (tanpa holding time)
```

---

## 2. Adopsi dari Protokol Lain

| Mekanisme di DASF | Asal | Bukti | Status |
|---|---|---|---|
| Forward hanya ke node lebih dangkal | **DBR** (Yan 2008) | `:495`, `:914` | Adopsi langsung |
| Holding time berbasis selisih kedalaman | **DBR** | `ProcessDataPacket` | Adopsi langsung |
| Cache duplikat + pembatalan forward | **DBR** (shadow zone) | `:531–546` | Adopsi langsung |
| Filter kerucut/sektor ke arah sink | **SDBR** (Wang 2018) | `:521`, `:749` | Adopsi — **ini yang membuat "mode normal" bukan DBR** |
| Ambang sisa energi minimum | **EEDBR** (Wahid 2012) / **IDBR** (Farooq 2021) | `:778–782` | Adopsi |
| Forwarding probabilistik | **IDBR** | `:788` | Adopsi (nilai tetap, bukan adaptif) |
| Broadcast saat void terdeteksi | **DBR-SA / EBER2** (Wadud 2019) | `:584–680` | Modifikasi — dibatasi, bukan flooding |
| Jendela kedalaman (`deltaDepth`) saat recovery | DBR-SA / PDBR (Karimi 2022) | `:711–717` | Modifikasi |
| Target posisi sink + arah vektor | **VBF** (Xie 2006) / **VAPR** (Noh 2013) | `:203–207`, `:729` | Adopsi konsep (tanpa koordinat penuh) |

### 2.1 Verdict: mana yang benar-benar baru

| Klaim naskah | Realitas | Bisa dipertahankan? |
|---|---|---|
| Dual-mode (normal + fallback) | Ada di kode, tapi pemilihan mode ditentukan oracle + jarak, bukan kondisi jaringan | **Belum** — perlu dibuat berbasis kondisi jaringan |
| Deteksi void dua level (relay + source) | Level relay nyata (cache tetangga). Level source = heuristik jarak + oracle | **Separuh** — level source harus dirombak |
| Parameter fallback adaptif (sudut/radius/margin/probabilitas) | Radius adaptif ✔; sudut, margin, probabilitas **statis** | **Tidak** — revisi klaim atau implementasi |
| Recovery hemat energi (bukan flooding) | **Nyata**: fallback dibatasi sektor + jendela kedalaman + energi + probabilitas | **Ya — ini kontribusi inti** |
| Overhead beacon minimal | Nyata: 3 beacon awal, tanpa periodik | **Ya**, dengan catatan cache jadi tidak lengkap |

**Rekomendasi positioning (jujur & bisa diuji):**
> DASF adalah protokol depth-based yang memakai **recovery terbatas** (sector-bounded + depth-window + energy-gated + probabilistic) sebagai pengganti flooding pada DBR-SA. Kontribusinya: menekan overhead recovery tanpa mengorbankan PDR pada skenario ber-void.

Ini lebih kecil dari klaim sekarang, tapi **bisa dibuktikan dengan data**. Klaim besar (deteksi adaptif 2 level) baru boleh masuk kalau oracle dihapus dan parameter benar-benar adaptif.

---

## 3. Selisih Naskah vs Kode vs Data

| Item | Naskah | Kode / Data | Aksi |
|---|---|---|---|
| Jumlah node | 46 (5 source, 40 relay, 1 sink) | SPARSE 46, MEDIUM 91, DENSE 136 (`microbench:196–197`) | Perbaiki Batasan: 3 densitas |
| Seed | 3 seed | 30 seed (`run_experiment.py:14`) | Perbaiki jadi 30 (atau 20) |
| Radius SMALL_VOID | 50 m | **80 m** (`microbench:101`) | Perbaiki naskah |
| Radius LARGE_VOID | 150 m | 150 m ✔ | ok |
| Protokol diuji | 7 pembanding | 11 (termasuk VBF, HH-VBF, VAPR) | Putuskan: 6 total (lihat §6) |
| Half-sector normal | 180° (komentar kode) | 45° (`:69`) | Perbaiki kode/komentar + naskah |
| Probabilitas forward | 0,7/0,8/0,6/0,4 | 0,7 tetap (`:788`) | Implementasi atau revisi klaim |
| Depth margin | 5/10/15 m | 10 m tetap (`:70`) | Implementasi atau revisi klaim |
| Sudut 30° untuk void besar | ada | tidak ada konstanta terpisah | Implementasi atau revisi klaim |
| PDR skenario void > 90% (abstrak) | diklaim | data saat ini tidak valid (PDR bisa >100%) | Hapus dari abstrak sampai data bersih |
| Energi per paket lebih hemat (abstrak) | diklaim | `avgEnergyJ` konstan 0,792 pada 6 protokol rusak | Hapus/tunda |

---

## 4. Analisis Naskah Bab 1 & 2

### 4.1 Peta isi (hasil ekstraksi 233 paragraf, ±34.200 karakter)

**Bab 1 (hal. 1–6)** — 5 subbab: Latar Belakang (5 paragraf, 3.184 char), Rumusan Masalah (3 poin), Tujuan (4 poin), Batasan (8 poin), Sistematika.
**Bab 2 (hal. 7–17, ±11 halaman)** — 6 subbab:

| Subbab | Isi | Volume |
|---|---|---|
| 2.1 UWSN | arsitektur + 5 tantangan routing | ±2 hal |
| 2.2 Klasifikasi | 4 kategori (location/depth/vector/hybrid), menyebut VBF, HH-VBF, DBR, EEDBR, IDBR, Hydrocast, VAPR | ±2 hal |
| 2.3 DBR Family | DBR, EEDBR, IDBR, SDBR, ADBR, DBR-SA, PDBR, QDBR, GEDAR, AVP, UWF-RPL + Tabel 2.1 (9 baris) | ±3 hal |
| 2.4 Penanganan void | 4 kategori (ignorance/local/global/predictive) | ±2 hal |
| 2.5 Analisis gap | Tabel 2.2 (**20 baris**) + 5 gap | ±3 hal |
| 2.6 Positioning DASF | 4 mekanisme + parameter adaptif | ±2 hal |

**Diagnosis utama: Bab 2 sekarang adalah "katalog protokol", bukan "landasan teori".** Ada 14 protokol disebut, 20 baris matriks, 9 baris tabel perbandingan — tetapi hanya 6 protokol yang benar-benar dipakai. Ini yang membuat Anda merasa harus memahami semuanya. Tidak perlu.

### 4.2 Yang sudah bagus (pertahankan)

- Alur logika Bab 1 kuat: masalah (void) → solusi (recovery terbatas) → evaluasi.
- Tabel 2.1 (perbandingan keluarga DBR) adalah aset — tinggal dipangkas.
- Gap analysis 5 poin sebenarnya tajam (dual-mode, deteksi 1 level, parameter statis, energi, evaluasi sempit).
- Konsistensi istilah (depth, void, holding time) sudah baik.

### 4.3 Masalah kritis (harus dibereskan)

1. **§2.6 mendeskripsikan protokol yang tidak ada di kode.** Empat parameter (sudut adaptif, margin adaptif, probabilitas adaptif, `m_minResidualEnergy` sebagai atribut) tidak diimplementasikan. Pembimbing/penguji yang membaca kode akan menemukan ini.
2. **Deteksi void bergantung oracle.** `InVoidCondition` di-set dari nama skenario (`microbench:337`). Artinya protokol "tahu" ada void karena diberi tahu, bukan karena mendeteksi. Ini tidak boleh lolos.
3. **Daftar pustaka tidak valid** (lihat §5). 8 entri fabrikasi adalah risiko terberat — lebih berat daripada bug kode, karena menyangkut integritas akademik.
4. **Abstrak mengklaim hasil numerik yang belum ada datanya** ("PDR > 90%", "energi per paket lebih hemat"). Harus dihapus/ditunda.
5. **Tabel 2.2 (20 baris) memuat protokol yang tidak diuji** (DEEP, EBER2, FB-DBR) dengan judul/metadata yang sebagian fabrikasi.

### 4.4 Masalah mayor

- 2.3 membahas 11 protokol dalam prosa; hanya 5 yang jadi pembanding.
- 2.4 (taksonomi void) tumpang tindih dengan 2.3 (varian recovery) — materi sama dibahas dua kali dari sudut berbeda.
- Batasan penelitian menyebut 46 node & 3 seed; kode memakai 3 densitas & 30 seed.
- Tidak ada subbab "kerangka pemikiran" / alur logika penelitian → pembaca tidak tahu hubungan Bab 2 → Bab 3.
- Tidak ada tabel "mekanisme → protokol → keterbatasan" yang langsung menuju gap (Tabel 2.1 mendekati, tapi kolomnya tidak dipakai untuk argumen).

### 4.5 Masalah minor

- Tidak ada gaya Heading yang konsisten (semua paragraf `Normal`) → TOC/numbering rawan geser saat edit.
- Satuan/format angka campur (koma vs titik desimal).
- 2.1.1 menyebut "tiga lapisan kedalaman" tanpa rujukan.
- Gambar 1.1 & 1.2 hanya caption, tidak ada penjelasan yang mengaitkan ke rumusan masalah.

---

## 5. Integritas Referensi

### 5.1 Hasil verifikasi 20 sitasi (Crossref + OpenAlex + database internal)

| Status | Jumlah | Nomor |
|---|---|---|
| VALID | **0** | — |
| METADATA/DOI SALAH (paper ada) | 12 | [1], [2], [3], [4], [7], [12], [13], [14], [15], [16], [17], [18] |
| FABRIKASI (DOI tidak ada / pola urut) | 8 | [5], [6], [8], [9], [10], [11], [19], [20] |

Contoh pola fabrikasi: `10.1109/TMC.2025.3456789`, `10.1109/ACCESS.2021.3123456`, `10.1016/j.adhoc.2020.102345`, `10.1016/j.jnca.2024.103512`.
Contoh DOI "nyasar" (menunjuk paper lain yang benar-benar ada): [4] DBR → DOI INFOCOM yang tidak ada; [5] Mhemed → bukan IEEE Access; [10] EBER2 → DOI paper e-health; [11] FB-DBR → DOI paper collision avoidance; [18] GEDAR → DOI paper VLC indoor.

Koreksi lengkap (BibTeX siap pakai) sudah dibuat dan tersimpan di `reference/metadata/references_master.bib` serta hasil verifikasi di `reference/metadata/`.

### 5.2 PDF di folder referensi yang salah label

| File | Isi sebenarnya | Status |
|---|---|---|
| `1_Akyildiz_2002_WSN_Survey.pdf` | **Buku** "Wireless Sensor Networks: A Networking Perspective" (Wiley, 522 hal.) | Salah label — bukan paper Computer Networks 2002 |
| `3_Akyildiz_2008_UWSN_Challenges.pdf` | **Heidemann et al.** (sama dengan file 2) | Duplikat + salah label |
| `5_Luo_2017_UASN_Routing_Survey.pdf` | JCC 2017 "A Survey on UASN: Perspectives on Protocol Design" | Bukan COMST (naskah salah venue) |
| `20_Ali_2025_DEEP.pdf` | IJACSA 2026, "DEEP ... Internet of Nano-Things" | Domain beda (nano-things) + penulis salah |
| `21_Oliveira_2025_UWF_RPL.pdf` | **Preprint** Research Square, "Adaptive Fuzzy Routing Protocol" | Bukan paper UWF-RPL, belum peer-review |
| `23_Aqua-Sim-NG_Docs.pdf`, `25_..._Integration.pdf` | Dump halaman web/GitHub | Bukan dokumen ilmiah — jangan disitasi |

Yang **terverifikasi benar** dan layak jadi rujukan inti: DBR (7), VBF (8), EVBF/HH-VBF (9), Pressure Routing (10), VAPR (11), EEDBR (12), GEDAR (13), HAO-AVP (14, MDPI 2026), PDBR-fuzzy (15), Ye 2024 (16), SDBR (17), IDBR (18), EBER2/DBR-SA (19), Mhemed 2022 (4), Haque 2020 (6), Heidemann (2), Aqua-Sim 4G (22).

### 5.3 Aturan baru yang harus dipegang

1. Satu klaim = satu sumber primer **yang Anda punya PDF-nya** dan sudah dibuka halaman pertamanya.
2. Tidak ada DOI yang tidak lolos `api.crossref.org`. Simpan bukti di `references_master.*`.
3. Nama protokol di kode dan di naskah harus identik. Saat ini ada 3 yang tidak sinkron: `DBR-SA` = EBER2 (Wadud 2019), `QDBR` = Ye 2024 (trust model, bukan Q-learning), `PDBR` = Karimi 2022 (fuzzy + bloom filter).
4. Jangan menyitasi protokol yang tidak dipakai sebagai pembanding lebih dari satu kalimat.

---

## 6. Protokol yang Perlu Diuji sebagai Komparator

### 6.1 Kriteria seleksi (dipakai untuk menerima/menolak)

| Kriteria | Alasan |
|---|---|
| **K1. Satu keluarga (depth-based)** | Mengisolasi efek mekanisme DASF; kalau lawan beda asumsi (butuh posisi/pressure), perbandingan tidak adil |
| **K2. Tersedia & berfungsi di Aqua-Sim-NG** | Bisa dijalankan dengan MAC/kanal/model energi yang sama |
| **K3. Mewakili tepat satu mekanisme DASF** | Setiap lawan punya "alasan hidup": baseline, energi, probabilistik, sektor, recovery |
| **K4. Ada paper primer asli** | Bisa dipertanggungjawabkan di sidang |

### 6.2 Matriks mekanisme

| Protokol | Paper primer (terverifikasi) | Mekanisme yang diwakili | K1 | K2 | K3 | K4 |
|---|---|---|---|---|---|---|
| **DBR** | Yan, Shi, Cui 2008 (IFIP Networking) | Baseline: depth-gradient murni | ✔ | ✔ | ✔ (baseline) | ✔ |
| **EEDBR** | Wahid & Kim 2012 (IJDSN, CC-BY) | Sisa energi sebagai faktor pemilihan | ✔ | perlu fix | ✔ | ✔ |
| **IDBR** | Farooq et al. 2021 (IDBR, IoT-enabled) | Ambang adaptif + probabilistik | ✔ | perlu fix | ✔ | ✔ |
| **SDBR** | Wang et al. 2018 (IEEE Access) | Filter sektor (pesaing terdekat) | ✔ | perlu fix | ✔ | ✔ |
| **DBR-SA / EBER2** | Wadud et al. 2019 (IEEE Access) | Recovery: broadcast saat void | ✔ | perlu fix | ✔ (paling relevan) | ✔ |
| PDBR (fuzzy) | Karimi et al. 2022 | Prediksi/recovery cerdas | ✔ | perlu fix | sebagian | ✔ |
| Ye 2024 (QDBR di kode) | Ye & Jiang 2024 (Sensors) | Trust + void-avoided | ✔ | perlu fix | sebagian | ✔ |
| VBF | Xie et al. 2006 | Berbasis vektor/koordinat | ✘ | ✔ | ✘ | ✔ |
| HH-VBF | Xie et al. 2010 (EURASIP) | Vektor hop-by-hop | ✘ | ✔ | ✘ | ✔ |
| VAPR | Noh et al. 2013 (TMC) | Pressure + vektor | ✘ | ✔ | ✘ | ✔ |
| DEEP | Mahfoudh 2026 (IJACSA, nano-things) | Energi terdistribusi | ✘ | ✘ | ✘ | ✔ tapi domain beda |
| HAO-AVP | Hao et al. 2026 (MDPI) | RL + hierarchical repair | ✔ | ✘ | ✘ | ✔ |
| UWF-RPL | Oliveira 2025 (preprint) | Fuzzy + RPL | ✘ | ✘ | ✘ | ✘ belum peer-review |

### 6.3 Rekomendasi final

**Inti (5 pembanding) — wajib:**

| # | Protokol | Alasan (1 baris) |
|---|---|---|
| 1 | **DBR** | Patokan historis; tanpa DBR tidak ada arti "peningkatan" |
| 2 | **EEDBR** | Menguji klaim "hemat energi": apakah DASF benar-benar lebih hemat dari protokol yang memang dirancang hemat energi |
| 3 | **IDBR** | Menguji klaim probabilistik/adaptif — lawan yang paling dekat secara desain |
| 4 | **SDBR** | Menguji klaim sektor — ini pesaing terdekat karena DASF memakai sektor juga |
| 5 | **DBR-SA (EBER2)** | Menguji klaim inti: recovery terbatas vs flooding. Tanpa ini, kontribusi utama tidak terbukti |

**Opsional (pilih 0–2) — kalau waktu cukup:**

| Protokol | Alasan | Syarat |
|---|---|---|
| **PDBR (Karimi 2022)** | Recovery cerdas (fuzzy + bloom filter) — pembanding "state of the art" untuk kualitas recovery | Kode harus divalidasi dulu |
| **Ye 2024** | Pendekatan trust + void-avoided, baru (2024) | Nama di kode (`QDBR`) harus diganti agar tidak menyesatkan |

**Dibuang dari eksperimen (dengan alasan):**

| Protokol | Alasan dibuang |
|---|---|
| VBF, HH-VBF, VAPR | Beda keluarga: butuh koordinat/pressure. Menambah 3× run tanpa menguji mekanisme DASF. Satu kalimat di Bab 2 sudah cukup |
| DEEP | Paper-nya tentang Internet of Nano-Things, bukan UWSN; dan tidak ada di kode |
| HAO-AVP, UWF-RPL | Tidak ada implementasi di Aqua-Sim-NG; UWF-RPL masih preprint |
| GEDAR | Butuh depth adjustment (aktuator) — asumsi perangkat beda, tidak sebanding |

### 6.4 Implikasi jumlah run

| Skenario | Protokol | Densitas | Void | Seed | Total run |
|---|---|---|---|---|---|
| Sekarang | 11 | 3 | 3 | 30 | 2.970 |
| **Rekomendasi** | **6** | 3 | 3 | 30 | **1.620** |
| Rekomendasi hemat waktu | 6 | 3 | 3 | 20 | 1.080 |
| Minimum layak sidang | 6 | 3 | 3 | 15 | 810 |

Catatan: 30 seed tetap disarankan (CI 95% lebih sempit, dan sudah dijalankan sekali). Yang menghemat waktu sebenarnya bukan mengurangi seed, tapi **mematikan `std::cerr` debug** di `dasf.cc` (ada ±40 baris debug di jalur panas `Recv`/`IsAtVoidEdge`) — itu memperlambat simulasi dan membanjiri log.

---

## 7. Blueprint Bab 2 (yang benar dan tidak melebar)

### 7.1 Prinsip: tiga level kedalaman pengetahuan

| Level | Untuk protokol apa | Porsi di Bab 2 | Yang harus Anda kuasai |
|---|---|---|---|
| **L1 — sebut nama** | Semua protokol lain (VBF, HH-VBF, VAPR, GEDAR, AVP, DEEP, UWF-RPL, …) | 1 baris / 1 sel tabel | Nama + kategori. Tidak lebih |
| **L2 — jelaskan mekanisme** | Protokol yang mewakili satu mekanisme (EEDBR, IDBR, SDBR, DBR-SA) | 1 paragraf masing-masing | Ide inti + kekurangan (untuk gap) |
| **L3 — algoritma & parameter** | Hanya DBR (basis) + DASF (milik Anda) | 1 subbab masing-masing | Detail penuh |

Ini yang menjawab keluhan "kok harus paham segitu banyak protokol". Anda hanya perlu L3 untuk **2 protokol**, L2 untuk **4**, sisanya L1.

### 7.2 Struktur final Bab 2 (target 10–12 halaman)

**2.1 UWSN dan Permasalahan Routing** (±2 hal)
- 2.1.1 Arsitektur & karakteristik kanal akustik (1 paragraf + Gambar 1.1 yang sudah ada)
- 2.1.2 Lima tantangan routing → cukup **3** yang relevan: propagation delay, energi terbatas, area kosong (void)
- 2.1.3 **Rumusan masalah teknis**: kenapa void muncul pada routing depth-based (mekanisme kegagalan, 1 paragraf + ilustrasi void)

**2.2 Taksonomi Protokol Routing UWSN** (±1,5 hal)
- 1 paragraf pengantar + **1 tabel** (kolom: kategori | informasi yang dipakai | contoh protokol | asumsi perangkat)
- Semua protokol non-pembanding hidup di sini. Selesai. Tidak dibahas lagi di subbab berikut.

**2.3 Keluarga Depth-Based Routing** (±3 hal) — fokus **mekanisme**, bukan protokol
- 2.3.1 DBR sebagai basis: aturan forwarding, holding time, kelemahan (void → paket hilang)
- 2.3.2 Mekanisme *energy-aware*: EEDBR + IDBR (1 paragraf gabungan, bukan dua biografi)
- 2.3.3 Mekanisme *sector-based*: SDBR (1 paragraf) — sebutkan bahwa DASF memakai ide ini
- 2.3.4 Mekanisme *recovery*: DBR-SA/EBER2, PDBR, Ye 2024 (1 paragraf gabungan; titik lemahnya = flooding/kompleksitas)
- **Tabel 2.1** (versi ringkas, 6 baris: DBR, EEDBR, IDBR, SDBR, DBR-SA, DASF) dengan kolom: void handling | energi | sektor | recovery | kompleksitas

**2.4 Penanganan Void: Taksonomi dan Batasannya** (±1,5 hal)
- 4 kategori (ignorance / local / global / predictive) — 2–3 kalimat per kategori, **tanpa mengulang nama protokol yang sudah di 2.3**
- 1 paragraf sintesis: tidak ada yang menggabungkan *deteksi* + *recovery terbatas*

**2.5 Analisis Gap dan Posisi Penelitian** (±2 hal)
- **Tabel 2.2 diganti**: 6–8 baris saja (hanya penelitian yang benar-benar jadi pembanding + 2 survei), kolom: Penelitian | Mekanisme | Keterbatasan yang relevan untuk DASF
- **3 gap** (bukan 5), masing-masing 1 paragraf + alasan mengapa penting:
  - G1: recovery pada DBR-SA berupa flooding → overhead tinggi
  - G2: deteksi void hanya di relay, sumber baru tahu setelah paket pertama gagal
  - G3: parameter recovery statis (sektor/radius tidak menyesuaikan skala void)
- 2.5.2 Posisi DASF: 1 paragraf + **1 gambar arsitektur** (state machine 2 mode) yang merujuk balik ke G1–G3
- 2.5.5 Kontribusi (3 poin, masing-masing 1 kalimat, harus bisa diukur)

**2.6 Kerangka Pemikiran** (±0,5 hal)
- 1 diagram alur: masalah → mekanisme yang dipilih → parameter → metrik → eksperimen. Ini yang membuat Bab 2 tidak terasa melebar, karena semuanya bermuara ke Bab 3.

### 7.3 Yang dipindah / dibuang

| Materi sekarang | Nasib |
|---|---|
| 2.3.5 "Hybrid Lainnya" (GEDAR, AVP, UWF-RPL) | **Hapus** dari Bab 2 → 1 baris di tabel 2.2 kategori |
| Tabel 2.2 versi 20 baris | **Ganti** jadi 6–8 baris |
| Gap 4 (energi belum terpadu) & Gap 5 (evaluasi belum menyeluruh) | **Gabung** ke G1/G3 atau hapus (Gap 5 bukan gap ilmiah, itu kelemahan evaluasi peneliti lain) |
| Penjelasan detail ADBR/DBR-OP | **Hapus** — tidak diuji, tidak ada paper valid |
| 5 tantangan routing | **Pangkas** jadi 3 |
| Parameter adaptif §2.6 (sudut 30°, prob 0,8/0,6/0,4, margin 5/10/15) | **Pindah ke Bab 3** setelah benar-benar diimplementasikan; kalau tidak diimplementasikan, **hapus** |
| Daftar Pustaka 20 entri | **Ganti total** dengan entri tervalidasi (target 22–25 entri) |

### 7.4 Checklist Bab 2 selesai

- [ ] Setiap protokol yang disebut punya entri pustaka tervalidasi
- [ ] Tidak ada protokol yang dibahas >1 paragraf kecuali DBR dan DASF
- [ ] Setiap gap di 2.5 bisa dilacak ke satu baris Tabel 2.1/2.2
- [ ] Setiap mekanisme DASF di 2.5 punya rujukan ke asal idenya (DBR/SDBR/EEDBR/DBR-SA)
- [ ] Tidak ada angka hasil eksperimen di Bab 2 (hasil hanya di Bab 4)
- [ ] Semua heading memakai style Heading (bukan Normal) agar TOC stabil

---

## 8. Roadmap Teknis (setelah arah disepakati)

| # | Langkah | Output | Gate |
|---|---|---|---|
| 1 | Hapus oracle: `InVoidCondition` tidak lagi dipakai untuk keputusan protokol | `InVoidCondition` hanya jadi metadata skenario, bukan input routing | DASF tetap jalan di NO_VOID tanpa flag |
| 2 | Perbaiki deteksi sumber berbasis cache tetangga (bukan jarak + oracle) | fungsi `EstimateSourceVoid()` nyata | Fallback aktif hanya saat tetangga penerus kosong |
| 3 | Samakan parameter dengan desain: sudut adaptif per kelas void, probabilitas adaptif, margin adaptif | atribut ns-3 baru + nilai di Bab 3 | Semua parameter bisa di-set dari CLI |
| 4 | **Perbaiki 6 protokol pembanding**: tambahkan jalur paket dari aplikasi (enkapsulasi header + `SendDown`) di `Recv` | PDR > 0 untuk EEDBR/IDBR/SDBR/DBR-SA/PDBR | 1 run per protokol, PDR masuk akal |
| 5 | Perbaiki metrik: PDR = paket data unik (src, seq) di **aplikasi sink** ÷ paket yang di-*generate* sumber; delay dari timestamp generasi; energi per paket terkirim; hapus `avg_hops` dari parsing stdout | fungsi koleksi metrik baru | PDR ∈ [0,1], fallback% ∈ [0,100], delay < simTime |
| 6 | Matikan debug `std::cerr` di jalur panas (pakai `NS_LOG`) | simulasi lebih cepat, log bersih | 1 run < 60 s untuk DENSE |
| 7 | Jalankan ulang matriks 6 protokol × 3 densitas × 3 void × 30 seed | 1.620 JSON + `summary_all_runs.csv` bersih | Semua sel terisi, tidak ada PDR=0 |
| 8 | Analisis statistik (mean ± CI 95%, uji Wilcoxon/Kruskal-Wallis) + tabel & grafik Bab 4 | Bab 4 | Klaim di abstrak hanya yang signifikan |

Urutan ini penting: **jangan menjalankan eksperimen sebelum langkah 4 & 5 selesai** — kalau tidak, 1.620 run berikutnya juga akan jadi sampah.

---

## 9. Lampiran: Definisi Metrik yang Benar

| Metrik | Definisi benar | Cara mengukur |
|---|---|---|
| **PDR** | paket data unik yang tiba di aplikasi sink ÷ paket data yang di-*generate* aplikasi sumber | Tag `(srcId, seq)` saat `SendUp` di sumber; `std::set` di sink **pada layer aplikasi**, bukan trace PHY |
| **Packet overhead** | total transmisi (data + beacon + fallback) ÷ paket data terkirim | counter di MAC `TxProcess` |
| **End-to-end delay** | `t_terima − t_generate` (timestamp generasi disimpan di header) | bukan `TxTime` hop terakhir |
| **Energi per paket** | total energi terpakai ÷ paket yang berhasil tiba di sink | `Σ(initial − remaining)` ÷ delivered |
| **Fallback rate** | paket yang pernah masuk mode fallback ÷ paket data terkirim | flag di header, dihitung per paket (bukan per aktivasi) |
| **Hop count** | rata-rata `hopCount` pada paket yang tiba di sink | dari header, dibaca di sink |
| **Throughput** | byte data unik diterima ÷ durasi simulasi | hanya paket data |

Aturan umum: **pembilang dan penyebut harus berasal dari populasi yang sama.** Kalau PDR bisa >1, rumusnya salah — bukan datanya.
