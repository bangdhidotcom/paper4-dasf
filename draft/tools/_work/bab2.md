# BAB II TINJAUAN PUSTAKA

## 2.1 Tinjauan Umum UWSN

### 2.1.1 Arsitektur dan Karakteristik UWSN

UWSN terdiri dari node sensor bawah air, sink/buoy di permukaan, onshore station, dan link komunikasi akustik [5]. Berbeda dengan WSN darat yang menggunakan gelombang radio, UWSN bergantung pada gelombang akustik dengan karakteristik: kecepatan propagasi ~1500 m/s (lima ratus ribu kali lebih lambat dari cahaya), bandwidth terbatas (kbps hingga Mbps tergantung jarak), attenuasi tinggi proporsional dengan frekuensi kuadrat, multi-path fading, dan noise ambient (shipping, biologis, turbulen) [2].

Arsitektur UWSN umumnya terbagi menjadi tiga lapisan kedalaman: lapisan dangkal (shallow, < 50 m), lapisan menengah (mid, 50-200 m), dan lapisan dalam (deep, > 200 m). Setiap lapisan memiliki karakteristik kanal dan strategi routing yang berbeda. Node umumnya dilengkapi sensor tekanan untuk pengukuran kedalaman, modem akustik, baterai terbatas, dan unit pemrosesan.

### 2.1.2 Tantangan Routing pada UWSN

Routing pada UWSN menghadapi tantangan unik: (1) latency propagasi tinggi menyebabkan mekanisme handshaking (RTS/CTS) tidak efisien; (2) topology dynamics akibat arus laut memindahkan node secara tidak terduga; (3) energy constraint ketat karena baterai tidak bisa diganti mudah di bawah air; (4) void/routing hole karena penyebaran node sparse dan kegagalan node; (5) bandwidth asymmetry antara uplink dan downlink.

## 2.2 Klasifikasi Protokol Routing UWSN

Protokol routing UWSN diklasifikasikan berdasarkan informasi yang digunakan untuk keputusan forwarding [6], [4]:

1. **Location-Based Routing**: Menggunakan koordinat geografis (x, y, z) dari lokalisasi. Contoh: VBF [12], HH-VBF [13], VBVA. Memerlukan GPS/lokalisasi tambahan yang mahal dan tidak akurat di bawah air.
2. **Depth-Based Routing**: Menggunakan informasi kedalaman (z-axis) dari sensor tekanan. Contoh: DBR [14] dan EEDBR [10]. Paling populer karena kebutuhan hardware minimal (hanya pressure sensor).
3. **Vector-Based Routing**: Menggunakan vektor arah/kecepatan. Contoh: Hydrocast, VAPR [9]. Membutuhkan estimasi arah yang kompleks.
4. **Hybrid/Cross-Layer Routing**: Menggabungkan multiple metrik (kedalaman, energi, link quality, QoS). Contoh: GEDAR [3] dan EAVARP [11].

Klasifikasi ini menunjukkan bahwa depth-based routing menjadi pendekatan paling praktis untuk implementasi nyata karena kebutuhan hardware minimal.

## 2.3 Protokol Berbasis Kedalaman (DBR Family)

### 2.3.1 DBR Klasik

DBR [14] adalah protokol pioneer depth-based routing. Setiap node menyiarkan paket; penerima menghitung holding time = k × (depth_sender - depth_receiver) / transmission_range. Node dengan holding time terkecil (paling dangkal) meneruskan pertama; node lain membatalkan jika menerima duplikat (shadow zone). Kelebihan: sederhana, tidak perlu routing table, efisien energi. Kekurangan: tidak ada penanganan void, rentan loop pada topologi tertentu.

### 2.3.2 Varian Energy-Aware

EEDBR [10] memperkenalkan energi residual sebagai faktor forwarding: node dengan energi tinggi diprioritaskan. Varian ini memperbaiki lifetime jaringan namun tetap tidak mengatasi void fundamental.

### 2.3.3 Varian Sector-Based

EAVARP [11] membatasi forwarding ke sektor kerucut ke atas (default 45°) untuk mengurangi redundansi. Kelebihan: mengurangi broadcast storm. Kekurangan: filter sektor aktif sejak awal, membuang peluang forwarding optimal di area padat.

### 2.3.4 Varian Recovery/Adaptive

Pendekatan recovery broadcast luas dan prediksi void dilaporkan dalam survei [4]; keduanya meningkatkan kompleksitas serta sensitivitas parameter. Pada penelitian ini, mekanisme tersebut tidak dipilih sebagai pembanding kuantitatif karena alasan pada Subbab 2.3.6.

### 2.3.5 Hybrid Lainnya

GEDAR [3] menggabungkan kedalaman, energi, dan kepadatan node. EAVARP [11] menggabungkan energi dan penghindaran void. Keduanya komprehensif namun overhead kontrol besar.

### 2.3.6 Protokol yang Dipertimbangkan Lalu Dikeluarkan dari Pembanding Kuantitatif

Beberapa protokol DBR family dipertimbangkan awalnya namun dikeluarkan dari set pembanding final dengan alasan terukur:

| Protokol | Alasan Pengeluaran | Bukti Teknis |
|---|---|---|
| **IDBR** | Sumbu sama dengan EEDBR (kedalaman + energi residual di T_h); hanya rumus berbeda. Implementasi mengandung bug tanda `depthDiff` yang membuat T_h selalu 0. | `aqua-sim-routing-idbr.cc:319-321` vs `eedbr.cc:333` |
| **SDBR** | Holding time hanya kedalaman (duplikat sumbu DBR); mekanisme shift threshold lebih lemah. Bug tanda `depthDiff` sama → perilaku banjir saat void. | `aqua-sim-routing-sdbr.cc:311` |
| **PDBR** | Klaim tiga sumbu (α kedalaman + β energi + γ link quality) tapi `linkQuality` di-hardcode 1.0 → runtuh jadi IDBR. | `aqua-sim-routing-pdbr.cc:215, 329-335` |
| **DBR-SA / EBER2** | DOI 10.1109/ACCESS.2021.3090623 tidak valid (404); tidak ada di upstream Aqua-Sim-NG. | Crossref 404 |
| **QDBR** | Tidak ada implementasi stabil; DOI bermasalah. | Inventaris karantina |
| **HH-VBF** | Tidak ada di upstream UConn; versi lokal 1490 baris beda dari VBF. Peran pipa dinamis sudah dicakup oleh VBF; VBVA kemudian juga dikeluarkan karena gate runtime. | GitHub tree upstream |

Protokol-protokol ini dibahas di Bab III sebagai bagian dari proses seleksi komparator, bukan sebagai pembanding kuantitatif di Bab IV.

## 2.4 Penanganan Void pada UWSN

Void (routing hole) terjadi ketika node tidak memiliki tetangga penerus yang valid (lebih dangkal dalam jangkauan). Penanganan void diklasifikasikan menjadi [8]:

1. **Void Ignorance**: Paket di-drop saat void (DBR klasik, EEDBR). Sederhana tapi PDR rendah.
2. **Local Recovery**: Node void mencari penerus alternatif secara lokal melalui filter sektor (EAVARP) atau fallback bersyarat (DASF). Overhead sedang.
3. **Global Recovery**: Informasi void disebarkan ke jaringan untuk menghindari area tersebut (GEDAR, VAPR). Overhead tinggi, latency besar.
4. **Predictive/Learning**: Pendekatan prediktif dan berbasis pembelajaran dilaporkan dalam survei [4]. Kompleks, butuh data latih.

Studi survey [8] menunjukkan bahwa tidak ada solusi universal; trade-off antara PDR, energi, dan overhead harus disesuaikan kondisi deployment.

## 2.5 Analisis Gap

Berdasarkan tinjauan pustaka, diidentifikasi beberapa gap penelitian:

**Gap 1: Dual-Mode Switching Tidak Tereksplorasi**. Semua protokol DBR family bekerja dalam satu mode tetap: baik pure DBR (tanpa void handling), sector-based selalu aktif, atau recovery selalu siap. Tidak ada protokol yang transisi bersih antara normal mode (DBR-like) dan fallback mode (sector-based) berdasarkan kondisi void real-time.

**Gap 2: Deteksi Void Hanya Single-Level**. Deteksi void existing dilakukan di level relay (node yang menerima paket) saja. Tidak ada mekanisme deteksi di level source (node pengirim) untuk menestimasi void sebelum transmisi, menyebabkan paket tetap dikirim ke area void.

**Gap 3: Parameter Fallback Statis**. Protokol sector-based (EAVARP) menggunakan parameter sektor tetap (sudut, radius) yang tidak adaptif terhadap ukuran void. Void kecil butuh sektor sempit; void besar butuh sektor lebar. Parameter statis menyebabkan under-coverage (void tidak tertutup) atau over-coverage (energi boros).

**Gap 4: Energy-Aware Forwarding Suppression Tidak Terintegrasi**. Probabilistik forwarding suppression dengan bobot energi residual (EEDBR) tidak terintegrasi dengan mekanisme void handling. Saat fallback aktif, forwarding probability harus menyesuaikan: void kecil → probabilitas tinggi; void besar → probabilitas lebih rendah untuk hemat energi.

**Gap 5: Evaluasi Komprehensif Kurang**. Banyak penelitian baru membandingkan dengan DBR klasik saja, tidak dengan protokol terbaru pada multiple void scenarios dengan analisis statistik rigor (30 seed, CI, uji berpasangan).

## 2.6 Kerangka Pemikiran (Positioning DASF) — Desain Terkunci Final

DASF (Depth-Aware Sector-based Forwarding) dirancang untuk mengisi gap-gap di atas dengan desain yang telah dikunci (*locked*) dan diverifikasi melalui implementasi serta eksperimen 1080 run. Kontribusi spesifik DASF pada desain final adalah sebagai berikut:

### 2.6.1 Dual-Mode Forwarding dengan Transisi Kondisional

DASF mengadopsi dua mode forwarding yang saling eksklusif:
- **Normal Mode (Level 1)**: Perilaku identik DBR murni — seleksi kandidat berbasis kedalaman (z) dengan *holding time* gradien kedalaman yang sama persis dengan DBR (T_h = 4 cdot (1 - min(1, Δ d/100)) cdot 0.2 + U(0, 0.005)). Semua hop menggunakan broadcast fisik (`AquaSimBroadcastMac`); *cancellation* (suppression) aktif penuh.
- **Fallback Mode (Level 2)**: Aktif **hanya** saat *dead-end* terdeteksi di penerima (relay-level). Menggunakan filter sektor 3D untuk membatasi forwarding pada node yang arahnya keluar dari void menuju sink. *Holding time* pada mode ini tetap berbasis bentuk kedalaman (*depth-shaped*) namun ditambahkan suku energi sisa untuk memprioritaskan node dengan baterai lebih penuh.

Transisi otomatis berbasis tiga kondisi **bersamaan** di penerima:
1. Tidak ada kandidat lebih dangkal *in-range* (`CountShallowerCandidates() == 0`),
2. Belum bisa mencapai sink langsung (`DistanceToSink > transmissionRange`),
3. Cukup tetangga *in-range* (ge 3, gate `DASF_VOID_MIN_NEIGHBOURS`) → ini void, bukan lautan kosong.

Tanpa kondisi ketiga, trigger menyala pada topologi SPARSE yang memang hanya punya 1–2 tetangga (di mana DBR hanya membuang paket).

### 2.6.2 Dual-Level Void Detection

- **Relay-Level (Void Edge Detection)**: Node relay memonitor cache tetangga. Jika tidak ada tetangga lebih dangkal dalam jangkauan **DAN** cache tetangga stabil (tidak berubah > threshold), node menandai `voidDetected = true` dan memicu fallback. Klasifikasi `voidClass` (SMALL/MEDIUM/LARGE) di level ini menggunakan jumlah tetangga *in-range*: 0 → LARGE, 1–2 → MEDIUM, ge 3 → SMALL.
- **Source-Level (Void Estimation)**: Node source memeriksa forwarder cache sebelum kirim. Jika cache kosong setelah multiple attempt, source mengestimasi void di downstream dan memulai fallback lebih awal (`m_fallbackMode = true`). *Bootstrap guard*: tanpa entri cache *fresh* (< `NeighborTimeout` = 30 s), node tidak boleh mengaku void.

### 2.6.3 Margin Progress 3D Tunggal (δ = 20 m) — Desain Terkunci

**Ini adalah perubahan fundamental dari draft sebelumnya.** Desain final menggunakan **satu** margin progress 3D δ = 20 m (`DASF_PROGRESS_MARGIN`) yang dipakai **secara bersamaan** oleh:
- *Gate* masuk fallback,
- *Trigger* deteksi void,
- `ClassifyVoid`,
- *Return-to-greedy* (pintu keluar fallback),
- `SelectForwarder` (pemilihan penerus hop berikutnya).

Tidak ada lagi margin bermacam-macam (5/10/15 m), tidak ada δ = 0 atau 2 m. Tes progress 3D yang sama dievaluasi di semua titik keputusan tersebut, menggunakan jarak Euclidean ke `m_targetPos` (posisi sink) dari `DASFHeader`. **Tidak ada oracle**: `InVoidCondition` dan geometri pusat void **tidak boleh** masuk keputusan routing; satu-satunya arah sah adalah arah ke sink (`m_targetPos`).

### 2.6.4 Parameter Fallback: Hanya Sudut Sektor yang Berperan Aktif

Parameter adaptif per kelas void diimplementasikan sebagai berikut:

| Kelas Void | `halfSectorAngle` |
|---|---|
| SMALL | 22.5° |
| MEDIUM | 22.5° |
| LARGE | 30.0° |

**Kebenaran implementasi**: Hanya `halfSectorAngle` (filter sektor fallback) yang dipakai keputusan routing. Parameter `ForwardProbability` dan `DepthMargin` masih di-set untuk kompatibilitas struct, tetapi tidak dibaca oleh logika forwarding; naskah tidak menjanjikannya sebagai mekanisme aktif. Klaim adaptif dibatasi pada "sudut sektor adaptif per kelas void".

### 2.6.5 Integrasi Energy-Aware pada Holding Time Fallback

Pada mode pemulihan, *holding time* dihitung sebagai:

T_{hold} = 0.2 cdot bigl(0.5 cdot (1 - progress) + 0.5 cdot (1 - eRatio)bigr) + U(0, 0.005)

di mana progress = operatorname{clamp}((d_{sender → sink} - d_{self → sink}) / 100, 0, 1) dan eRatio = operatorname{clamp}(E_{sisa} / E_{awal}, 0, 1). Node terluar (paling cepat keluar void) dan baterai paling penuh bicara lebih dulu. Veto energi minimum (`MinResidualEnergy` = 1.0 J) berlaku pada kedua mode.

### 2.6.6 Spesifikasi Header dan Mekanisme Anti-Loop

- **Header**: `DASFHeader` ukuran tetap **60 Byte**. Mencakup: `m_srcPos`, `m_targetPos` (sink), `m_fwdPos`, `m_senderDepth`, `m_deltaDepth`, `m_fallbackMode`, `m_voidDetected`, `m_voidClass`, `m_seqNum`, `m_pktId`, `m_hopCount`, `m_pktType`, `m_recoveryHops` (anggaran 3 hop), `m_nextHop` (u16).
- **Visited-list (L2-2)**: Dievaluasi (5 × u16 = 10 B) → **ditolak** karena menurunkan PDR SMALL 34.7% → 24.1% akibat peningkatan `txTime` dan kolisi. Header dikembalikan ke 60 B.
- **Expanding Sector (L2-4)**: Dievaluasi → **ditolak** karena 94% transmisi fallback terjadi pada `spentHops=0` (inert).
- **Dead-loop detection**: `IsDeadLoop()` hanya cek `fwdPos == myPos` — cukup untuk kasus nyata di harness statis.

### 2.6.7 Set Pembanding Kuantitatif Final & Validasi Statistik

| Protokol | Peran | Sumber |
|---|---|---|
| **DBR** | Baseline depth-only (kode asli UConn) | Upstream Aqua-Sim-NG |
| **VBF** | Harga "3D selalu aktif": pipa virtual (kode asli UConn) | Upstream Aqua-Sim-NG |
| **EEDBR** | Energy-aware depth-based (implementasi internal, bug `depthDiff` diperbaiki) | Paper asli [10] |
| **DASF** | Kontribusi penelitian | Penulis |

**VBVA dikeluarkan** dari matriks final karena kegagalan **gate runtime** (waktu dinding superlinear: 5 s → 8.7 s, 10 s → 83.5 s, 20 s → >300 s timeout, 100 s → >900 s), bukan karena kalah metrik. Total matriks: **4 protokol × 3 densitas × 3 void × 30 seed = 1080 run**.

**Validasi statistik**:
- Pelaporan: rata-rata ± 95% CI berbasis t-distribusi df=29 dari 30 seed.
- Uji beda: **Wilcoxon signed-rank berpasangan dua arah** per seed (bukan t-test; distribusi PDR tidak normal), dengan koreksi ikatan dan pendekatan normal z = (W - μ) / √var}.
- Effect size: selisih persentase absolut (ΔPDR), bukan hanya p-value.
- **Seed 1 tidak dipakai untuk klaim** karena bersifat trap pada LARGE_VOID.

### 2.6.8 Kedisiplinan Klaim Keunggulan (K5)

Klaim keunggulan DASF **hanya** dinyatakan sah jika **semua** syarat terpenuhi:
1. Parameter δ = 20 m digunakan (desain terkunci).
2. *Gate* dan *trigger* memakai tes progress 3D yang sama secara bersamaan.
3. Minimal 30 seed dengan signifikansi statistik p < 0,01 (Wilcoxon).
4. *Trade-off* peningkatan delay diungkapkan transparan.
5. Hasil dari seed tunggal **tidak** digunakan sebagai basis kesimpulan umum.

Berdasarkan Bab IV, DASF memenuhi syarat signifikansi p < 0,01 dengan ΔPDR positif pada **11 kombinasi** (SPARSE/NO_VOID vs DBR; SPARSE/SMALL_VOID vs DBR, EEDBR; SPARSE/LARGE_VOID vs DBR, EEDBR, VBF; MEDIUM/SMALL_VOID vs DBR; MEDIUM/LARGE_VOID vs DBR, VBF; DENSE/SMALL_VOID vs VBF; DENSE/LARGE_VOID vs VBF). **Klaim ini bersifat spesifik skenario, terutama void dan SPARSE**; pada DENSE tanpa void EEDBR tetap lebih unggul secara signifikan.

Di luar kombinasi tersebut, VBF lebih tinggi pada SPARSE/NO_VOID (52,0% vs 48,9%) dan EEDBR lebih tinggi pada DENSE/NO_VOID (51,5% vs 44,0%) serta DENSE/SMALL_VOID (50,2% vs 45,3%). DASF kalah signifikan dari EEDBR pada DENSE/NO_VOID (Δ=-7,4 pp, p<0,0001) dan DENSE/SMALL_VOID (Δ=-4,8 pp, p=0,0009).

Secara konsisten, mekanisme progress 3D δ=20 m mengganti sebagian transmisi greedy yang gagal dengan fallback yang lebih mahal secara delay. Penurunan `tx/delivered` dan energi/delivered kuat pada SPARSE, tetapi pada MEDIUM/DENSE keunggulan efisiensi tidak konsisten dan harus dibaca bersama biaya delay; **kenaikan delay mencapai +716 ms pada SPARSE/LARGE_VOID melawan VBF**. Tidak ada klaim unicast MAC; seluruh transmisi memakai `AquaSimBroadcastMac`.

### 2.6.9 Pembedaan Mekanisme yang Dicoba Lalu Gagal vs Desain Final

Bab III mendokumentasikan evaluasi empiris ide-ide desain yang **ditolak** berdasarkan bukti 10 seed berpasangan:
- **Ide 1 (Implicit Overhearing)**: Menunda fallback hingga bukti transmisi tetangga tidak terdengar → `VOID-REFUTED = 0`, hanya menambah delay tanpa naikkan PDR.
- **Ide 2 (Visited-List L2-2)**: Header +10 B → PDR SMALL turun 34,7% → 24,1%.
- **Ide 3 (Expanding Sector L2-4)**: 94% fallback di `spentHops=0` → inert.
- **Ide 4 (Dual-Phase Cooperative Wave)**: Sektor sebagai prioritas → LARGE collapse 26,5–30,2%.
- **Ide 5 (Density-Scaled Jitter)**: 30 seed → p > 0,1, tidak signifikan.

Hanya desain yang **terkunci** (§2.6.1–2.6.8) yang menjadi basis evaluasi kuantitatif di Bab IV. Deskripsi usang (sudut 30° tetap, probabilitas 0,8/0,6/0,4 sebagai keputusan, margin 5/10/15 m, δ=0/2 m, klaim unicast MAC, komparator lama IDBR/SDBR/PDBR/DBR-SA/QDBR sebagai pembanding kuantitatif) **dihapus** dari kerangka pemikiran final ini.