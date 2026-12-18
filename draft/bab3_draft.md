# BAB III METODOLOGI PENELITIAN

Metodologi penelitian ini mencakup perancangan, implementasi, dan evaluasi protokol *Depth-Aware Sector-based Forwarding* (DASF) menggunakan simulator ns-3,42 dengan modul Aqua-Sim-NG. Fokus utama metodologi ini adalah pada penguncian desain (desain yang tidak diubah lagi) setelah melalui serangkaian audit instrumen dan perbaikan kesalahan sistemik (bug kanonikal) untuk memastikan validitas perbandingan antarprotokol.

## 3.1 Alur Penelitian

Penelitian dilakukan melalui tahapan sistematis yang dimulai dari pemodelan arsitektur dua level DASF, pengembangan instrumen pengukuran pada kerangka pengujian (*harness*) simulasi, hingga eksekusi matriks eksperimen penuh. Tahapan kritis dalam metodologi ini adalah penguncian desain setelah audit instrumen, sehingga seluruh parameter operasional digunakan secara konsisten dan tidak diubah untuk menyesuaikan satu skenario.

## 3.2 Desain Eksperimen dan Topologi Jaringan

Simulasi dijalankan pada platform ns-3,42 dengan kode sumber asli (*upstream*) Aqua-Sim-NG. Lingkungan simulasi dikonfigurasi sebagai volume air 3D berukuran $1000 \times 500 \times 100$ m ($X \times Y \times Z$).

### 3.2.1 Konfigurasi Topologi dan Densitas

Simulasi menggunakan model mobilitas statis (*ConstantPositionMobilityModel*) untuk mengisolasi performa logika routing dari dinamika perubahan topologi. Kedalaman permukaan ditetapkan pada $z = 0$, dengan nilai $z$ negatif menunjukkan posisi yang lebih dalam.

1. **Titik Sink**

   Terletak pada koordinat $(500, 40, -5)$ yang mewakili *buoy* permukaan di tepi area.
2. **Titik Sumber**

   Terletak pada area $y \in [300, 450]$ dan $z \in [-100, -80]$ yang memastikan paket harus melewati area tengah untuk mencapai *sink*.
3. **Densitas Jaringan**

   Diuji pada tiga level untuk mewakili kondisi operasional yang berbeda, yaitu SPARSE (5 sumber + 40 *relay*, 46 node), MEDIUM (10 sumber + 80 *relay*, 91 node), dan DENSE (15 sumber + 120 *relay*, 136 node).

### 3.2.2 Skenario Void

*Void* dimodelkan sebagai silinder vertikal penuh yang memotong seluruh kolom kedalaman, terletak di antara sumber dan *sink* pada koordinat $(500, 225)$. Tipe *void* yang diuji meliputi poin-poin berikut.

1. **NO_VOID**

   Radius 0 m sebagai kondisi ideal.
2. **SMALL_VOID**

   Radius 80 m.
3. **LARGE_VOID**

   Radius 150 m.

### 3.2.3 Matriks Eksperimen Akhir

Matriks eksperimen final terdiri dari **4 protokol** (DBR, VBF, EEDBR, DASF) $\times$ **3 densitas** $\times$ **3 tipe void** $\times$ **30 seed** dengan total **1080 *run***. Setiap *run* mensimulasikan durasi 100 detik dengan laju trafik 1 paket per detik per sumber dan muatan data (payload) aplikasi 100 B per paket, sehingga laju muatan 0,8 kbps per sumber (total 4 kbps pada SPARSE, 8 kbps pada MEDIUM, dan 12 kbps pada DENSE untuk 5, 10, atau 15 sumber sesuai densitas). Beban kanal efektif termasuk retransmisi router dan header (informasi tambahan paket) bernilai sekitar 75 kbps. Perbandingan antarprotokol bersifat **berpasangan (*paired*)**: untuk setiap nomor *seed*, generator topologi dan urutan bilangan acak (RNG) dihasilkan identik untuk keempat protokol (topologi hanya fungsi *seed*, densitas, dan tipe void), sehingga selisih antarprotokol pada *seed* yang sama bebas dari variasi topologi.

### 3.2.4 Topologi Generalisasi

Selain matriks utama pada Subbab 3.2.3, penelitian ini menyiapkan satu topologi generalisasi pada *harness* yang sama untuk menguji keberluasaan hasil di luar kombinasi jangkauan transmisi dan radius *void* yang dipakai pada matriks utama. Variasi yang diuji meliputi jangkauan transmisi pada 150 m, 250 m, dan 350 m serta radius *void* pada 0 m, 60 m, 80 m, 150 m, dan 200 m, dijalankan pada ketiga tingkat densitas pada Subbab 3.2.1. Uji generalisasi terdiri atas 18 kondisi dengan 2 protokol (DASF dan DBR) serta 3 *seed* per kondisi sehingga total 108 *run*. Logika routing DASF dan DBR serta model lapisan fisik (*PHY*) tidak diubah, hanya dua parameter pada *harness* yang disesuaikan. Rancangan, hasil, dan batas klaim uji ini diuraikan pada Subbab 4.5.1.

## 3.3 Spesifikasi Protokol DASF

Desain DASF telah dikunci pada parameter operasional tertentu untuk menghindari bias (penyimpangan sistematis) akibat penyesuaian parameter (*tuning*) berlebihan pada satu skenario.

### 3.3.1 Mekanisme Dua Level

1. **Level 1 (Normal Mode)**

   Mengadopsi penerusan siaran dengan *holding time* (waktu tunggu) gradien kedalaman seperti DBR. Kelayakan kandidat memakai kemajuan jarak tiga dimensi terhadap *sink* dengan margin 20 m, bukan kedalaman saja.
2. **Level 2 (Recovery Mode)**

   Aktif secara kondisional ketika terdeteksi bujur mati (*dead-end*, kondisi tanpa penerus lanjutan). Menggunakan filter sektor tiga dimensi (3D) untuk membatasi penerusan (*forwarding*) hanya pada node yang berada dalam arah keluar dari *void* menuju *sink*.

Gambar 3.3 membedakan evaluasi satu kali *ClassifyVoid* (fungsi klasifikasi void) pada sumber dari *trigger* tiga kondisi di relay, yaitu tidak adanya kandidat kemajuan tiga dimensi, jarak ke *sink* yang melebihi jangkauan transmisi, serta jumlah tetangga dalam jangkauan yang memenuhi ambang. Kembali ke mode normal (*return-to-greedy*) mensyaratkan kandidat kemajuan dan penerus yang tersedia, bukan perpindahan otomatis setelah paket lolos. Pada gambar, C adalah jumlah kandidat kemajuan, d_sink jarak ke *sink*, R jangkauan transmisi, N jumlah tetangga dalam jangkauan, dan N_min ambang tetangga.

### 3.3.2 Parameter Kunci dan Aturan Forwarding

1. **Margin Kemajuan ($\delta$)**

   Ditetapkan secara kaku sebesar 20 m (`DASF_PROGRESS_MARGIN`, dipakai di baris 635, 1189, dan 1295 pada `aqua-sim-routing-dasf.cc`). Uji kemajuan tiga dimensi (3D) terhadap *sink* digunakan secara konsisten oleh *gate* (penentu status void), *trigger* (pemicu pemulihan), `ClassifyVoid`, `return-to-greedy`, dan `SelectForwarder`.
2. **Pembatalan Pengiriman**

   Fitur pembatalan jadwal pengiriman (*suppression*) diaktifkan secara penuh pada **kedua mode** (normal dan cadangan/fallback) untuk menekan tabrakan pada setiap hop broadcast, bukan hanya saat mode cadangan terjadi.
3. **Header**

   Menggunakan `DASFHeader` dengan ukuran tetap 60 Byte. Tidak dilakukan ekspansi header (informasi tambahan paket) untuk daftar node yang dikunjungi.
4. **Tanpa Oracle**

   Protokol tidak menerima masukan dari *oracle* (sumber informasi tambahan di luar data lokal). Keputusan routing murni berbasis data lokal dan cache tetangga (*neighbor cache*, daftar tetangga tersimpan) yang diperbarui melalui *beaconing* (pengumuman berkala, 10 s) dan *piggybacking* (penyisipan pada paket lain).

## 3.4 Kanonisasi Instrumen Pengukuran

Validitas perbandingan dipastikan melalui perbaikan kesalahan sistemik (bug) yang ditemukan selama fase pra-eksperimen sebagai berikut.

1. **Kalkulasi Ukuran Paket**

   Diperbaiki pada `dasf.cc` di mana sebelumnya `newPktSize` menggunakan ukuran bingkai (*frame*) hop sebelumnya secara salah. Perbaikan dilakukan dengan formula `newPktSize = pkt->GetSize() + dbrDafHeader.GetSerializedSize()`.
2. **Arah Kedalaman EEDBR**

   Ditemukan kesalahan tanda pada implementasi awal EEDBR di mana `depthDiff = myDepth - senderDepth` mengakibatkan nilai selalu negatif dan *holding time* selalu 0. Hal ini diperbaiki menjadi `depthDiff = senderDepth - myDepth`.
3. **Pembersihan Oracle dan Fallback Statis**

   Dihapusnya masukan *oracle* (informasi tambahan) dan mekanisme mode cadangan (*fallback*) tersembunyi `AquaSimStaticRouting` yang sebelumnya sering menutupi kegagalan routing yang sebenarnya.
4. **Koreksi Statistik**

   Koreksi pada skrip analisis di mana statistik $z$ diperbaiki dari $\frac{W-\mu}{var}$ menjadi $\frac{W-\mu}{\sqrt{var}}$.

## 3.5 Kontrol Ablasi Instrumentasi

Tiga kontrol ablasi (pengujian dengan mengubah satu komponen) disiapkan untuk menguji kontribusi masing-masing komponen sebagai berikut.

**Tabel 3.1.** Tiga kontrol ablasi wajib dan buktinya.

| Ablasi | Cara | Pertanyaan | Bukti yang tercatat |
|---|---|---|---|
| Pemulihan ON/OFF | `--noFallback` | apakah Level 2 layak biayanya | Ablasi awal satu *seed* menunjukkan variasi PDR tanpa keputusan final. Keputusan final memakai 30 *seed* (Bab IV). |
| Filter sektor ON/OFF | varian sektor sebagai prioritas, bukan filter | apakah sektor menambah PDR | Varian prioritas menurunkan PDR sehingga dibatalkan dan filter sektor dipertahankan. |
| Ambang tetangga *void* | `DASF_VOID_MIN_NEIGHBOURS` 3 versus 0/12 | apakah gate bekerja | Mengubah ambang 3 ke 12 mengubah pemicu fallback secara drastis, membuktikan gate aktif. |

Ketiga ablasi di atas berasal dari fase pra-eksperimen dan tidak dipakai untuk klaim signifikansi. Klaim final tetap mengikuti kedisiplinan K5 pada Bab IV. Selama fase itu, penyetelan parameter sektor sempat menghasilkan PDR NO_VOID 51,4% pada *seed* 1 tetapi tidak bertahan pada validasi lintas *seed*, sehingga parameter dikunci pada desain akhir tanpa penyetelan lanjutan (transparansi desain).

## 3.6 Implementasi Rumus pada Kode

Bab ini merinci bagaimana ekspresi matematika diterjemahkan secara konkret ke dalam kode sumber simulator.

**Tabel 3.2.** Parameter implementasi dan lokasi kode.

| Rumus | Ekspresi Kode | Lokasi File dan Baris | Fungsi Utama |
|---|---|---|---|
| Rumus 3.1 | `double th = k * (senderDepth - myDepth) / range;` | `aqua-sim-routing-dbr.cc` | Holding time DBR standar |
| Rumus 3.2 | `double th = 4.0 * (1.0 - std::min(1.0, delta/100.0)) * 0.2 + Uniform(0, 0.005);` | `aqua-sim-routing-dasf.cc` | Holding time normal DASF |
| Rumus 3.3 | `double d_perp = CalculatePerpendicularDistance(p, sk); if (d_perp <= W/2)` | `aqua-sim-routing-vbf.cc` | Seleksi pipa VBF |
| Rumus 3.4 | `double th = 0.2 * (0.5 * (1 - progress) + 0.5 * (1 - eRatio)) + Uniform(0, 0.005);` | `aqua-sim-routing-dasf.cc` | Holding time mode pemulihan |
| Rumus 3.5 | `double progress = Clamp((senderSinkDist - selfSinkDist) / 100.0, 0.0, 1.0);` | `aqua-sim-routing-dasf.cc` | Definisi progress 3D |
| Rumus 3.6 | `double z = (W - mu) / std::sqrt(var);` | Skrip analisis statistik | Statistik Wilcoxon berpasangan |
| Rumus 3.7 | `double deltaPdr = pdrDasf - pdrBaseline;` | Skrip analisis perbandingan | Besar efek perubahan PDR |

## 3.7 Lingkungan Pengujian dan Build

Simulasi dijalankan menggunakan ns-3,42 dan modul Aqua-Sim-NG. Target kompilasi (*build*) dibangun menggunakan CMake (sistem pembangun otomatis) dengan target `uwsn-microbench`. Pengujian dijalankan melalui kerangka pengujian (*harness*) otomatis yang menerima parameter antarmuka baris perintah (CLI) seperti `--transRange` dan `--voidRadius` dengan nilai default identik dengan baseline (250 m). Durasi per run adalah 100 detik dengan laju trafik 1 paket per detik per sumber, muatan data (payload) 100 B per paket (0,8 kbps per sumber), beban kanal efektif sekitar 75 kbps, dan variasi 30 seed acak.

## 3.8 Kumpulan Rumus Tampilan

**Rumus 3.1.** Holding time DBR.

$$
T_h = k \cdot \frac{d_{sender} - d_{receiver}}{R}
$$

- $T_h$ adalah waktu tunggu sebelum transmisi paket.
- $k$ adalah faktor skala acak atau konstanta prioritas.
- $d_{sender}$ adalah kedalaman node pengirim.
- $d_{receiver}$ adalah kedalaman node penerima.
- $R$ adalah jangkauan transmisi maksimum.

**Rumus 3.2.** Holding time normal DASF.

$$
T_h = 4 \cdot \left(1 - \min\left(1, \frac{\Delta d}{100}\right)\right) \cdot 0{,}2 + U(0, 0{,}005)
$$

- $T_h$ adalah waktu tunggu pada mode normal DASF.
- $\Delta d$ adalah selisih kedalaman antara pengirim dan penerima.
- $U(0, 0{,}005)$ adalah komponen *jitter* (variasi waktu acak) uniform untuk mencegah kolisi.

**Rumus 3.3.** Seleksi pipa VBF.

$$
d_\perp(\mathbf{p}, \overline{SK}) \le \frac{W}{2}
$$

- $\mathbf{p}$ adalah posisi node yang diuji.
- $\overline{SK}$ adalah garis vektor (garis lurus berarah) dari sumber $S$ ke sink $K$.
- $d_\perp(\mathbf{p}, \overline{SK})$ adalah jarak tegak lurus node terhadap garis vektor.
- $W$ adalah lebar pipa virtual VBF.

**Rumus 3.4.** Holding time mode pemulihan.

$$
T_{hold} = 0{,}2 \cdot \left[ 0{,}5(1 - \mathrm{progress}) + 0{,}5(1 - \mathrm{eRatio}) \right] + U(0, 0{,}005)
$$

- $T_{hold}$ adalah waktu tunggu pada mode pemulihan.
- $\mathrm{progress}$ adalah kemajuan tiga dimensi relatif terhadap sink.
- $\mathrm{eRatio}$ adalah rasio energi sisa terhadap energi awal.
- $U(0, 0{,}005)$ adalah komponen *jitter* acak uniform.

**Rumus 3.5.** Definisi progress 3D.

$$
\mathrm{progress} = \operatorname{clamp}\left(\frac{d_{sender \to sink} - d_{self \to sink}}{100}, 0, 1\right)
$$

- $\mathrm{progress}$ adalah nilai kemajuan ternormalisasi yang dijepit fungsi clamp (penjepit nilai) agar berada antara 0 dan 1.
- $d_{sender \to sink}$ adalah jarak Euclidean (jarak lurus antara dua titik) pengirim ke sink.
- $d_{self \to sink}$ adalah jarak Euclidean node saat ini ke sink.

**Rumus 3.6.** Statistik Wilcoxon.

$$
z = \frac{W - \mu}{\sqrt{\mathrm{var}}}
$$

- $z$ adalah nilai uji normal standar.
- $W$ adalah statistik jumlah peringkat Wilcoxon (uji non-parametrik untuk membandingkan dua data berpasangan).
- $\mu$ adalah ekspektasi (nilai rata-rata yang diharapkan) dari distribusi peringkat.
- $\mathrm{var}$ adalah varians (sebaran nilai sekitar rata-rata) dari statistik peringkat.

**Rumus 3.7.** Besar efek perubahan PDR.

$$
\Delta\mathrm{PDR} = \mathrm{PDR}_{DASF} - \mathrm{PDR}_{baseline}
$$

- $\Delta\mathrm{PDR}$ adalah selisih persentase PDR absolut.
- $\mathrm{PDR}_{DASF}$ adalah nilai PDR protokol DASF.
- $\mathrm{PDR}_{baseline}$ adalah nilai PDR protokol pembanding.

## 3.9 Pemilihan Komparator dan Instrumen

Protokol pembanding dipilih berdasarkan relevansi sumbu teknis yang diuji sebagai berikut.

1. **DBR**

   Berperan sebagai baseline depth-only menggunakan kode asli UConn.
2. **VBF**

   Mewakili pendekatan vector-based dengan pipa virtual menggunakan kode asli UConn.
3. **EEDBR**

   Mewakili protokol sadar-energi menggunakan implementasi internal yang telah diperbaiki.

Instrumen pengukuran tambahan berupa `UwsnAppTag` dan `dataGenerated++` ditambahkan pada VBF untuk memastikan keselarasan pencatatan metrik tanpa mengubah logika keputusan routing.

## 3.10 Metrik dan Ancaman Validitas

### 3.10.1 Metrik Pengukuran

Evaluasi dilakukan menggunakan metrik Packet Delivery Ratio (PDR), End-to-End Delay (waktu tempuh ujung ke ujung), Average Hops (rata-rata jumlah lompatan), Transmission per Delivered (jumlah transmisi per paket diterima), serta Energy Consumption (konsumsi energi) dan energi per paket terkirim.

### 3.10.2 Kedisiplinan Klaim (K5)

Klaim keunggulan DASF hanya dinyatakan sah jika memenuhi syarat penggunaan parameter $\delta = 20$ m, pengaktifan gate dan trigger secara bersamaan, minimal 30 seed dengan signifikansi $p < 0,01$ (Wilcoxon), serta pengungkapan trade-off delay (pertukaran manfaat dengan kenaikan delay) secara transparan.

### 3.10.3 Ancaman Validitas

Beberapa batasan yang diakui meliputi model kanal `AquaSimRangePropagation` yang bersifat deterministik, dominasi drop paket akibat kondisi non-shallower dan duplikasi paket, serta generalisasi hasil uji yang dibatasi pada kondisi spesifik tanpa klaim populasi umum.
