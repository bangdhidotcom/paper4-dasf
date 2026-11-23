# BAB III METODOLOGI PENELITIAN

Metodologi penelitian ini mencakup perancangan, implementasi, dan evaluasi protokol *Depth-Aware Sector-based Forwarding* (DASF) menggunakan simulator ns-3.42 dengan modul Aqua-Sim-NG. Fokus utama metodologi ini adalah pada penguncian desain (*design lock*) setelah melalui serangkaian audit instrumen dan perbaikan bug kanonikal untuk memastikan validitas perbandingan antarprotokol.

## 3.1 Alur Penelitian

Penelitian dilakukan melalui tahapan sistematis yang dimulai dari pemodelan arsitektur dua level DASF, pengembangan instrumen pengukuran pada *harness* simulasi, hingga eksekusi matriks eksperimen penuh. Tahapan kritis dalam metodologi ini adalah fase filtrasi ide, di mana usulan mekanisme tambahan diuji secara empiris menggunakan 10 *seed* berpasangan sebelum diputuskan untuk diadopsi atau ditolak berdasarkan signifikansi statistik.

## 3.2 Desain Eksperimen dan Topologi Jaringan

Simulasi dijalankan pada platform ns-3.42 dengan *upstream* Aqua-Sim-NG. Lingkungan simulasi dikonfigurasi sebagai volume air 3D berukuran 1000 × 500 × 100 m (X × Y × Z).

### 3.2.1 Konfigurasi Topologi dan Densitas
Simulasi menggunakan model mobilitas statis (*ConstantPositionMobilityModel*) untuk mengisolasi performa logika routing dari dinamika perubahan topologi. Kedalaman permukaan ditetapkan pada z = 0, dengan nilai z negatif menunjukkan posisi yang lebih dalam.
1. **Titik Sink**: Terletak pada koordinat (500, 40, -5), mewakili *buoy* permukaan di tepi area.
2. **Titik Sumber**: Terletak pada area y in [300, 450] dan z in [-100, -80], memastikan paket harus melewati area tengah untuk mencapai *sink*.
3. **Densitas Jaringan**: Diuji pada tiga level untuk mewakili kondisi operasional yang berbeda:
    - **SPARSE**: 5 sumber + 40 *relay* (46 node).
    - **MEDIUM**: 10 sumber + 80 *relay* (91 node).
    - **DENSE**: 15 sumber + 120 *relay* (136 node).

### 3.2.2 Skenario Void
*Void* dimodelkan sebagai silinder vertikal penuh yang memotong seluruh kolom kedalaman, terletak di antara sumber dan *sink* pada koordinat (500, 225). Tipe *void* yang diuji meliputi:
- **NO_VOID**: Radius 0 m (kondisi ideal).
- **SMALL_VOID**: Radius 80 m.
- **LARGE_VOID**: Radius 150 m.

### 3.2.3 Matriks Eksperimen Akhir
Matriks eksperimen final terdiri dari **4 protokol** (DBR, VBF, EEDBR, DASF) × **3 densitas** × **3 tipe void** × **30 seed**, dengan total **1080 *run***. Protokol VBVA dikeluarkan dari matriks final karena kegagalan pada ambang batas waktu eksekusi (*runtime gate*) yang akan dijelaskan pada Bagian 3.6. Setiap *run* mensimulasikan durasi 100 detik dengan laju trafik 1 paket/detik/sumber (payload aplikasi 4 kbps untuk 5 sumber; beban kanal efektif termasuk retransmisi router dan header ≈ 75 kbps menurut audit A/B/C, bukan laju aplikasi).

## 3.3 Spesifikasi Protokol DASF (Locked Design)

Desain DASF telah dikunci (*locked*) pada parameter operasional tertentu untuk menghindari bias akibat *tuning* berlebihan pada satu skenario.

### 3.3.1 Mekanisme Dua Level
1. **Level 1 (Normal Mode)**: Mengadopsi perilaku DBR murni untuk efisiensi. Seleksi kandidat hanya berbasis kedalaman (z) dengan *holding time* gradien kedalaman yang identik dengan DBR.
2. **Level 2 (Recovery Mode)**: Aktif secara kondisional ketika terdeteksi *dead-end*. Menggunakan filter sektor 3D untuk membatasi *forwarding* hanya pada node yang berada dalam arah keluar dari *void* menuju *sink*.

### 3.3.2 Parameter Kunci dan Aturan Forwarding
- **Progress Margin (δ)**: Ditetapkan secara kaku sebesar 20 m (`DASF_PROGRESS_MARGIN`, dipakai di baris 635, 1189, dan 1295 pada `aqua-sim-routing-dasf.cc`). Uji *progress* 3D terhadap *sink* digunakan secara konsisten oleh *gate*, *trigger*, `ClassifyVoid`, `return-to-greedy`, dan `SelectForwarder`.
- **Holding Time**: Tetap berbasis bentuk kedalaman (*depth-shaped*) bahkan pada mode pemulihan, namun ditambahkan suku energi sisa untuk memprioritaskan node dengan baterai lebih penuh.
- **Cancellation**: Fitur pembatalan jadwal pengiriman (*suppression*) diaktifkan secara penuh untuk menekan tabrakan saat *fallback* terjadi.
- **Header**: Menggunakan `DASFHeader` dengan ukuran tetap 60 Byte. Tidak dilakukan ekspansi header untuk daftar node yang dikunjungi (*visited-list*) setelah hasil pengujian menunjukkan risiko kolisi yang lebih tinggi.
- **Oracle-Free**: Protokol tidak menerima masukan dari *oracle* lingkungan (`InVoidCondition`). Keputusan routing murni berbasis data lokal dan *neighbor cache* yang diperbarui melalui *beaconing* (10 s) dan *piggybacking*.

## 3.4 Perbaikan Bug Kanonikal dan Instrumen

Validitas perbandingan dipastikan melalui perbaikan bug sistemik yang ditemukan selama fase pra-eksperimen:
1. **Kalkulasi Ukuran Paket**: Diperbaiki pada `dasf.cc` di mana sebelumnya `newPktSize` menggunakan ukuran *frame* hop sebelumnya secara salah. Perbaikan dilakukan dengan formula: `newPktSize = pkt->GetSize() + dbrDafHeader.GetSerializedSize()`.
2. **Arah Kedalaman EEDBR**: Ditemukan kesalahan tanda pada implementasi awal EEDBR di mana `depthDiff = myDepth - senderDepth` mengakibatkan nilai selalu negatif dan *holding time* selalu 0 (banjir instan). Diperbaiki menjadi `depthDiff = senderDepth - myDepth`.
3. **Pembersihan Oracle dan Fallback Statis**: Dihapusnya *oracle* input dan mekanisme *fallback* diam-diam `AquaSimStaticRouting` yang sebelumnya sering menutupi kegagalan routing yang sebenarnya.
4. **Koreksi Statistik**: Koreksi pada skrip analisis `_pairstat.py` di mana statistik z diperbaiki dari frac{W-μ}{var} menjadi frac{W-μ}{√var}}. Hal ini menyebabkan seluruh nilai p-value dari pengujian sebelum 18 November 2026 menjadi tidak valid dan harus dihitung ulang.

## 3.5 Evaluasi Ide Gagal sebagai Bukti Instrumentasi

Beberapa ide desain dievaluasi dan akhirnya ditolak berdasarkan bukti kegagalan pada fase pengujian 10 *seed* berpasangan:
1. **Ide 1: Implicit Overhearing**: Mencoba menunda *fallback* hingga bukti transmisi tetangga tidak terdengar. Hasil menunjukkan `VOID-REFUTED = 0` (bukti tidak pernah terdengar) dan hanya meningkatkan *delay* tanpa menaikkan PDR secara signifikan, sehingga dikembalikan ke desain awal.
2. **Ide 2: Visited-List (L2-2)**: Penambahan daftar node yang dikunjungi pada header sebesar 10 Byte menyebabkan penurunan PDR pada skenario SMALL dari 34,7% ke 24,1% akibat peningkatan waktu transmisi dan kolisi. Header dikembalikan ke 60 Byte.
3. **Ide 3: Expanding Sector (L2-4)**: Mekanisme perluasan sudut sektor secara bertahap terbukti inert karena 94% transmisi *fallback* terjadi pada *spentHops* = 0, sehingga tidak memberikan dampak pada performa.
4. **Ide 4: Dual-Phase Cooperative Wave**: Penggunaan sektor sebagai prioritas (bukan filter) menyebabkan PDR pada skenario LARGE jatuh ke kisaran 26,5%–30,2%, sehingga ditolak.
5. **Ide 5: Density-Scaled Jitter**: Pengujian 30 *seed* menghasilkan p-value > 0,1 (tidak signifikan) dan tidak ditemukan kolisi PHY yang cukup berarti untuk menjustifikasi penambahan *jitter* adaptif.

## 3.6 Pemilihan Komparator dan Instrumentasi

Protokol pembanding dipilih berdasarkan relevansi sumbu teknis yang diuji:
- **DBR**: Sebagai basis *depth-only routing* (kode asli UConn).
- **VBF**: Mewakili pendekatan *vector-based* dengan pipa virtual (kode asli UConn).
- **EEDBR**: Mewakili protokol sadar-energi (implementasi internal yang telah diperbaiki).
- **VBVA (Eksklusi)**: Meskipun VBVA merupakan lawan langsung dalam penanganan *void*, protokol ini dikeluarkan dari matriks final karena masalah skalabilitas waktu komputasi. Pada pengujian gerbang, VBVA menunjukkan pertumbuhan waktu dinding (*wall clock*) yang superlinear: simulasi 5 s membutuhkan 8,7 s, namun simulasi 100 s melampaui 900 s per *run* meskipun *stdout* telah dialihkan ke `/dev/null`. Durasi 5 s dan 10 s hanya dipakai sebagai diagnosis gate dan tidak dianggap representatif untuk perbandingan PDR; tidak ada angka VBVA yang dilaporkan pada Bab IV. Hal ini membuat eksekusi 1080 *run* menjadi tidak layak secara komputasi.

Instrumentasi metrik sudah ada pada DBR dan DASF. Pada VBF dan VBVA ditambahkan patch pengukuran berupa `UwsnAppTag` dan `dataGenerated++` pada cabang `NumForwards==0` saat pembuatan paket, mengikuti pola DBR/DASF. Patch ini hanya memperbaiki pelaporan metrik; tidak ada keputusan routing yang membaca tag tersebut.

## 3.7 Metrik dan Ancaman Validitas

### 3.7.1 Metrik Pengukuran
Evaluasi dilakukan menggunakan metrik:
- **Packet Delivery Ratio (PDR)**: Berdasarkan paket unik yang tiba di *sink*.
- **End-to-End Delay**: Rata-rata waktu tempuh paket dari sumber ke *sink*.
- **Average Hops**: Jumlah lompatan rata-rata paket terkirim.
- **Transmission per Delivered (Overhead)**: Total transmisi data dibagi paket yang sampai.
- **Energy Consumption**: Total energi terkonsumsi dan energi per paket terkirim.

### 3.7.2 Kedisiplinan Klaim (K5)
Klaim keunggulan DASF hanya dinyatakan sah jika memenuhi syarat:
- Parameter δ = 20 m digunakan.
- Mengaktifkan mekanisme *gate* dan *trigger* secara bersamaan.
- Menggunakan minimal 30 *seed* dengan signifikansi statistik p < 0,01 (Uji Wilcoxon).
- *Trade-off* peningkatan *delay* harus diungkapkan secara transparan.
- Hasil dari *seed* tunggal yang menyesatkan (misal: DASF 28,8% vs DBR 38,8% pada LARGE) tidak digunakan sebagai basis kesimpulan umum.

### 3.7.3 Ancaman Validitas
Beberapa batasan yang diakui dalam penelitian ini meliputi:
1. **Model Kanal**: Penggunaan `AquaSimRangePropagation` bersifat deterministik dalam radius transmisi, sehingga PDR yang dihasilkan merupakan batas atas relatif.
2. **Dominasi Drop**: Analisis log menunjukkan *drop* didominasi oleh kondisi "Not shallower" (18.783 kejadian) dan duplikasi `pktId` (9.352 kejadian), bukan kolisi MAC.
3. **Generalisasi**: Hasil dari densitas SPARSE tidak dapat digeneralisasi ke densitas lain hingga seluruh matriks 1080 *run* selesai dieksekusi. Tidak ada klaim *unicast* pada tingkat MAC karena protokol tetap menggunakan `AquaSimBroadcastMac`.

---
**Catatan Implementasi:**
1. Tidak dilakukan optimasi routing lebih lanjut di luar parameter desain yang dikunci.
2. Tidak ada penggunaan *oracle* informasi atau penulisan ulang lapisan MAC menjadi *unicast*.
3. Seluruh referensi pembanding selain DBR, VBF, dan EEDBR telah dikeluarkan dari set final.
