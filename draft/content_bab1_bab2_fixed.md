# BAB I PENDAHULUAN

## 1.1 Latar Belakang

Perkembangan teknologi komunikasi nirkabel telah membuka peluang luas untuk penerapan Jaringan Sensor Nirkabel (Wireless Sensor Networks - WSN) di berbagai bidang. Namun, penerapan WSN di lingkungan bawah air menghadapi tantangan yang fundamental berbeda dengan lingkungan darat. Komunikasi bawah air menggunakan gelombang akustik sebagai medium propagasi yang memiliki karakteristik unik. Kecepatan propagasi rendah sekitar 1500 m/s [@Heidemann2011], bandwidth (lebar pita data) sangat terbatas, attenuasi sinyal (pelemahan daya sinyal) tinggi yang bergantung pada frekuensi dan jarak, serta noise lingkungan (gangguan suara latar) yang kompleks [@Akyildiz2005]. Karakteristik ini membuat protokol routing (penerusan jalur paket) konvensional yang dirancang untuk WSN darat tidak dapat diterapkan secara langsung.

Jaringan Sensor Bawah Air (Underwater Wireless Sensor Networks - UWSN) terdiri dari sejumlah node sensor yang tersebar di kolom air, terhubung ke satu atau lebih sink (biasanya berbentuk buoy atau gateway di permukaan) yang meneruskan data ke jaringan darat [@Akyildiz2002]. Node sensor UWSN biasanya dilengkapi sensor tekanan (depth sensor) yang memungkinkan pengukuran kedalaman secara real-time tanpa perlu sistem positioning tambahan seperti GPS (sistem penentuan posisi satelit) yang tidak berfungsi di bawah air [@Yan2008DBR]. Informasi kedalaman inilah yang menjadi basis utama untuk protokol berbasis kedalaman (depth-based routing).

Protokol DBR (Depth-Based Routing) menjadi protokol klasik dan paling banyak dirujuk dalam keluarga depth-based routing [@Yan2008DBR]. DBR meneruskan paket ke node tetangga yang memiliki kedalaman lebih dangkal menuju permukaan dengan mekanisme holding time (waktu tunggu sebelum transmisi) berdasarkan perbedaan kedalaman. Meskipun sederhana dan efisien energi, DBR memiliki kelemahan fundamental berupa tidak adanya mekanisme penanganan void (area tanpa node penerus). Ketika paket mencapai node yang tidak memiliki tetangga lebih dangkal dalam jangkauan transmisi, paket tersebut di-drop atau dikenal sebagai void hole problem [@Mhemed2022]. Keparahan kelemahan ini sangat bergantung pada densitas (kepadatan node) dan topologi (tata letak jaringan). Pada skenario void dengan tetangga jarang (SPARSE) mekanisme ini merugikan, sedangkan pada kondisi padat (DENSE) tetangga alternatif sering tersedia sehingga DBR tetap kompetitif (lihat Bab IV).

Gambar 1.1 mengilustrasikan arsitektur UWSN yang menjadi dasar rumusan masalah pertama mengenai efisiensi energi dengan void handling bersyarat. Gambar 1.2 menunjukkan kondisi void pada DBR yang melandasi rumusan masalah kedua dan ketiga mengenai deteksi dua level dan fallback sektor (pemulihan lokal berbasis sektor). Kedua gambar dengan demikian tidak bersifat dekoratif, melainkan ringkasan visual dari masalah yang diukur dalam Bab IV.

Masalah void pada UWSN terjadi karena penyebaran node yang tidak merata, kebocoran energi node, atau kondisi lingkungan dinamis seperti arus laut. Penelitian menunjukkan bahwa void merupakan penyebab utama degradasi Packet Delivery Ratio (PDR) pada protokol depth-based [@Mhemed2022]. Pembanding kuantitatif dalam penelitian ini dibatasi pada protokol DBR, EEDBR, VBF, dan GDSF. Varian lain dalam literatur tidak diimplementasikan karena fokus penelitian pada mekanisme hibrid (lihat Bab II Subbab 2.2). Sebagian besar solusi yang ada mengadopsi pendekatan broadcast luas atau flooding (penerusan paket ke semua tetangga) saat void terdeteksi, yang menyebabkan konsumsi energi berlebih dan kolisi paket (tabrakan antarpaket) [@Mhemed2022]. Gambar 1.3 membedakan flooding tanpa batas dengan pemulihan terbatas GDSF.

Penelitian ini mengusulkan GDSF (Depth-Aware Sector-based Forwarding), protokol routing hybrid yang mengadopsi paradigma DBR murni pada kondisi normal dan mengaktifkan mode cadangan (fallback) berbasis sektor hanya ketika void terdeteksi. GDSF memperkenalkan deteksi void dua level. Pertama, deteksi tepi void (void edge detection) di level relay (node penerus) berbasis cache tetangga (daftar tetangga tersimpan) dengan ambang batas dinamis (threshold yang menyesuaikan kondisi). Kedua, estimasi void di level source (node pengirim) berbasis evaluasi status void sekali sebelum transmisi dari cache tetangga yang masih segar. Pendekatan ini meminimalkan overhead energi (biaya energi tambahan) karena mode cadangan hanya aktif saat benar-benar diperlukan, berbeda dengan protokol sebelumnya yang selalu mempertahankan penanganan void secara aktif.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang di atas, rumusan masalah dalam penelitian ini adalah sebagai berikut.

1. Bagaimana merancang protokol routing UWSN yang mempertahankan efisiensi energi DBR pada kondisi normal namun mampu menangani void secara efektif tanpa broadcast flooding (penyebaran paket ke semua tetangga) berlebih?
2. Bagaimana mendeteksi void secara akurat pada dua level, yaitu relay (node penerus) dan source (node pengirim), menggunakan informasi lokal berupa kedalaman dan cache tetangga (daftar tetangga tersimpan) tanpa hardware tambahan?
3. Bagaimana cara kerja mode cadangan berbasis sektor (penerusan paket yang dibatasi pada arah tertentu menuju sink) ketika void terdeteksi dengan sudut sektor yang mengikuti tingkat void tanpa menambahkan parameter keputusan baru yang tidak benar-benar dipakai oleh kode implementasi (contoh seperti probabilitas penerusan `ForwardProbability` atau margin kedalaman `DepthMargin` yang tersedia pada struktur data tetapi tidak pernah dibaca oleh logika pengambilan keputusan)?

## 1.3 Tujuan Penelitian

Tujuan penelitian ini meliputi poin-poin sebagai berikut.

1. Merancang arsitektur GDSF dengan penerusan dua mode (dual-mode forwarding), yaitu mode normal yang meniru DBR dan mode cadangan berbasis sektor yang diaktifkan secara kondisional.
2. Mengimplementasikan deteksi void dua level melalui deteksi tepi void di relay (node penerus) menggunakan cache tetangga (daftar tetangga tersimpan) dengan ambang batas dinamis (threshold yang menyesuaikan kondisi), serta estimasi void di source (node pengirim) berdasarkan evaluasi status void sekali sebelum transmisi dari cache tetangga yang masih segar.
3. Mengimplementasikan mode cadangan berbasis sektor dengan sudut sektor (`halfSectorAngle`) yang mengikuti tingkat void tanpa menjadikan `ForwardProbability` dan `DepthMargin` sebagai parameter keputusan.
4. Mengevaluasi performa GDSF dibandingkan DBR, EEDBR, dan VBF pada metrik PDR (rasio paket berhasil diterima), energi per paket, delay ujung ke ujung (waktu tempuh paket), dan overhead transmisi (jumlah transmisi data per paket diterima) dengan validasi statistik yang ketat menggunakan 30 seed, interval kepercayaan 95%, dan uji Wilcoxon berpasangan (uji statistik non-parametrik untuk membandingkan dua data berpasangan).

## 1.4 Batasan Penelitian

Batasan penelitian ini adalah sebagai berikut.

1. Simulasi dilakukan pada ns-3,42 (simulator jaringan) dengan modul Aqua-Sim-NG (kit simulasi jaringan bawah air) [@Martin2015AquaSimNG] untuk model kanal akustik bawah air yang realistis.
2. Topologi jaringan mencakup area 1000 m × 500 m × 100 m (kedalaman) dengan tiga level densitas.
  - SPARSE terdiri atas 5 source dan 40 relay sehingga total 46 node.
  - MEDIUM terdiri atas 10 source dan 80 relay sehingga total 91 node.
  - DENSE terdiri atas 15 source dan 120 relay sehingga total 136 node.
3. Model mobilitas menggunakan node statis (posisi tetap, ConstantPositionMobilityModel) untuk mengisolasi efek routing dari mobilitas.
4. Tiga skenario void meliputi NO_VOID (baseline), SMALL_VOID (radius 80 m), dan LARGE_VOID (radius 150 m). Void berbentuk silinder vertikal penuh di antara source dan sink.
5. Protokol pembanding kuantitatif final adalah DBR (depth-only baseline), EEDBR (energy-aware depth-based), VBF (vector-based pipe), dan GDSF (kontribusi). Keempat protokol ini dipilih berdasarkan sumbu teknis yang diuji dalam penelitian.
6. Evaluasi menggunakan 30 seed (nomor acak simulasi) per kombinasi skenario, interval kepercayaan 95% (rentang estimasi statistik) berbasis distribusi t dengan df=29 (derajat kebebasan 29), dan uji Wilcoxon signed-rank (uji peringkat bertanda berpasangan) dua arah. Hasil tunggal seed 1 pada LARGE_VOID tidak dijadikan dasar klaim tersendiri. Seed tersebut tetap tercakup dalam ringkasan dan pengujian 30 seed.
7. Fokus pada lapisan routing dengan lapisan MAC (Media Access Control, aturan akses kanal) dan fisik menggunakan default Aqua-Sim-NG berupa AquaSimBroadcastMac (MAC broadcast bawaan) dan AquaSimRangePropagation deterministik (hasil simulasi selalu sama).
8. Tidak mencakup implementasi hardware atau real-testbed (pengujian pada perangkat fisik).
9. Seluruh transmisi menggunakan broadcast MAC (aturan kirim ke semua tetangga) tanpa klaim unicast MAC (aturan kirim ke satu penerima).

## 1.5 Sistematika Penulisan

Sistematika penulisan laporan tugas akhir ini disusun sebagai berikut.

1. **BAB I PENDAHULUAN**

   Bab ini berisi latar belakang, rumusan masalah, tujuan, batasan, dan sistematika penulisan.

2. **BAB II TINJAUAN PUSTAKA**

   Bab ini memaparkan tinjauan umum UWSN, klasifikasi protokol routing, analisis mendalam protokol berbasis kedalaman (DBR family), penanganan void, analisis gap, dan positioning GDSF.

3. **BAB III METODOLOGI PENELITIAN**

   Bab ini menjelaskan perancangan protokol GDSF, implementasi rumus ke kode, lingkungan pengujian, topologi, metrik, dan analisis statistik. Bagian ini juga merinci tahapan kanonisasi instrumen (penyeragaman cara pengukuran) dan kalibrasi lingkungan simulasi.

4. **BAB IV HASIL DAN PEMBAHASAN**

   Bab ini mempresentasikan hasil eksperimen 1080 run, analisis statistik, perbandingan protokol, dan diskusi temuan dengan kedisiplinan klaim K5.

5. **BAB V KESIMPULAN DAN SARAN**

   Bab ini berisi kesimpulan pencapaian tujuan, kontribusi, keterbatasan, dan saran penelitian lanjutan.

## 1.6 Jadwal Pengerjaan

Kegiatan dijalankan dalam enam tahap berurutan sebagai berikut.

**Tabel 1.1.** Tahapan pengerjaan penelitian.

| Tahap | Kegiatan utama | Luaran |
|---|---|---|
| 1 | Studi literatur UWSN, DBR *family*, dan penanganan *void* | Bab II dan daftar pustaka terverifikasi |
| 2 | Audit instrumen dan kanonisasi bug (ukuran paket, tanda `depthDiff` EEDBR, *oracle* (informasi tambahan di luar data lokal), statistik $z$) | Bab III Subbab 3.4 |
| 3 | Perancangan dan implementasi GDSF (*design lock* $\delta=20$ m, dua mode, header 60 B) | Bab III Subbab 3.3 |
| 4 | Filtrasi ide dan ablasi awal (pra-eksperimen) | Bab III Subbab 3.5 |
| 5 | Eksekusi matriks 1080 *run* dan analisis statistik 30 *seed* | Bab IV Subbab 4.1–4.4 |
| 6 | Uji generalisasi topologi dan finalisasi naskah | Bab IV Subbab 4.5 dan Bab V |

# BAB II TINJAUAN PUSTAKA

## 2.1 Tinjauan Umum UWSN

### 2.1.1 Arsitektur dan Karakteristik UWSN

UWSN terdiri dari node sensor bawah air, sink atau buoy di permukaan, onshore station (stasiun di darat), dan link komunikasi akustik [@Heidemann2011]. Berbeda dengan WSN darat yang menggunakan gelombang radio, UWSN bergantung pada gelombang akustik dengan karakteristik tertentu. Kecepatan propagasi sekitar 1500 m/s yang berarti lima ratus ribu kali lebih lambat dari cahaya. Bandwidth (lebar pita data) terbatas antara unit kbps hingga Mbps tergantung jarak. Attenuasi tinggi proporsional dengan frekuensi kuadrat, pemudaran multi-jalur (multi-path fading), serta noise ambien (gangguan suara latar) dari aktivitas kapal, biologis, dan turbulensi [@Akyildiz2005].

Kolom air UWSN umumnya digambarkan dalam tiga region kedalaman yaitu dangkal (shallow), menengah (mid), dan dalam (deep). Region-region tersebut memiliki karakteristik kanal yang berbeda. Pembagian ini bersifat deskriptif untuk konteks propagasi, bukan hasil klasifikasi protokol dalam penelitian ini. Node umumnya dilengkapi sensor tekanan untuk pengukuran kedalaman, modem akustik, baterai terbatas, dan unit pemrosesan.

### 2.1.2 Tantangan Routing pada UWSN

Routing pada UWSN menghadapi tantangan unik sebagai berikut.

1. Latensi propagasi (waktu tempuh sinyal) tinggi menyebabkan mekanisme jabat tangan (handshaking) berupa RTS/CTS (permintaan kirim dan izin kirim) tidak efisien.
2. Dinamika topologi (perubahan tata letak jaringan) akibat arus laut memindahkan node secara tidak terduga.
3. Keterbatasan energi (energy constraint) yang ketat karena baterai tidak bisa diganti dengan mudah di bawah air.
4. Void atau lubang rute (routing hole) karena penyebaran node yang jarang dan kegagalan node.
5. Asimetri bandwidth (lebar pita tidak sama antara arah kirim dan terima) antara uplink dan downlink.

## 2.2 Klasifikasi Protokol Routing UWSN

Klasifikasi routing UWSN mengikuti survei [@Luo2021] dan [@Haque2020]. Penelitian ini membatasi pembahasan pada dua kategori yang benar-benar diuji.

1. **Depth-Based Routing**

   Kategori ini memakai kedalaman dari sensor tekanan. Pembanding yang digunakan adalah DBR [@Yan2008DBR] dan EEDBR [@Wahid2011EEDBR], serta usulan GDSF. Kebutuhan hardware kategori ini minimal karena hanya memerlukan sensor tekanan.
2. **Vector-Based Routing**

   Kategori ini memakai pipa vektor sumber–sink. Pembanding yang digunakan adalah VBF [@Xie2006VBF].

Literatur juga melaporkan varian lain seperti HH-VBF [@Xie2010HHVBF], VAPR [@Noh2013VAPR], GEDAR [@Coutinho2016GEDAR], dan EAVARP [@Wang2018EAVARP]. Pembahasan kuantitatif dalam penelitian ini difokuskan pada empat protokol yang telah disebutkan sebelumnya. Pembatasan ini menjaga keselarasan antara tinjauan pustaka dan eksperimen yang dijalankan.

## 2.3 Protokol Berbasis Kedalaman (DBR Family)

### 2.3.1 DBR Klasik

DBR [@Yan2008DBR] adalah protokol pioneer depth-based routing. Setiap node menyiarkan paket. Penerima menghitung holding time berdasarkan perbedaan kedalaman sesuai dengan Rumus 3.1 pada Bab III. Node dengan holding time terkecil meneruskan pertama. Node lain membatalkan jika menerima duplikat. Kelebihan protokol ini adalah sederhana, tidak perlu tabel rute (routing table), dan efisien energi. Kekurangan protokol ini adalah tidak ada penanganan void dan rentan perulangan paket (loop) pada topologi tertentu.

### 2.3.2 Varian Energy-Aware

EEDBR [@Wahid2011EEDBR] memperkenalkan sisa energi (energi residual) sebagai faktor penerusan. Node dengan energi tinggi diprioritaskan untuk meneruskan paket. Varian ini memperbaiki umur pakai jaringan (lifetime) namun tetap tidak mengatasi masalah void secara fundamental.

### 2.3.3 Varian Vector-Based (L2)

VBF [@Xie2006VBF] memakai pipa virtual (koridor maya antara sumber dan sink). Sebuah node memenuhi syarat (eligibel) apabila jarak tegak lurusnya terhadap garis sumber–sink tidak melebihi setengah lebar pipa sesuai dengan Rumus 3.3 pada Bab III. Node yang memenuhi syarat lalu dijadwalkan berdasarkan kemajuan proyeksi ke arah sink.

## 2.4 Penanganan Void pada UWSN

Void atau lubang rute (routing hole) terjadi ketika node tidak memiliki tetangga penerus yang valid. Penanganan void diklasifikasikan menjadi poin-poin berikut [@Mhemed2022].

1. **Void Ignorance (Pengabaian Void)**

   Paket di-drop saat menemui void sebagaimana pada DBR klasik dan EEDBR. Hal ini menyebabkan PDR rendah.
2. **Local Recovery (Pemulihan Lokal)**

   Penerus alternatif dicari secara lokal melalui mode cadangan (fallback) sektor bersyarat seperti pada GDSF. Mekanisme ini memiliki biaya tambahan (overhead) sedang.
3. **Global atau Predictive Recovery (Pemulihan Global atau Prediktif)**

   Informasi void disebarkan atau diprediksi [@Haque2020]. Mekanisme ini memiliki biaya tambahan (overhead) tinggi dan tidak diimplementasikan pada penelitian ini.

Studi survei [@Mhemed2022] menunjukkan tidak ada solusi universal. Pertukaran manfaat (trade-off) antara PDR, energi, dan biaya tambahan harus disesuaikan dengan kondisi pengujian.

## 2.5 Analisis Gap

Berdasarkan tinjauan pustaka, diidentifikasi beberapa gap penelitian sebagai berikut.

1. **Gap 1. Dual-Mode Switching Tidak Tereksplorasi**

   Semua protokol DBR family bekerja dalam satu mode tetap. Belum terdapat protokol yang melakukan transisi bersih antara normal mode dan fallback mode berdasarkan kondisi void secara real-time.

2. **Gap 2. Deteksi Void Hanya Single-Level**

   Deteksi void yang ada umumnya dilakukan di level relay saja. Tidak ada mekanisme deteksi di level source untuk mengestimasi void sebelum transmisi yang menyebabkan paket tetap dikirim ke area void.

3. **Gap 3. Parameter Fallback Statis**

   Pendekatan sektor statis menggunakan sudut tetap yang tidak adaptif terhadap ukuran void. Parameter statis dapat menyebabkan under-coverage (cakupan kurang) atau over-coverage (cakupan berlebih) energi.

Dua sumbu lanjutan berupa supresi forwarding berbobot energi dan luasnya evaluasi statistik tidak diajukan sebagai gap terpisah. Kebutuhan evaluasi statistik yang komprehensif dipenuhi dalam penelitian ini melalui matriks 1080 run, 30 seed, interval kepercayaan 95%, dan uji Wilcoxon berpasangan (uji statistik non-parametrik untuk membandingkan dua data berpasangan) pada Bab IV.

## 2.6 Kerangka Pemikiran dan Desain Terkunci GDSF

GDSF (Depth-Aware Sector-based Forwarding) dirancang untuk mengisi gap-gap di atas dengan desain yang telah dikunci dan diverifikasi melalui implementasi serta eksperimen 1080 run. Kontribusi spesifik GDSF pada desain final adalah sebagai berikut.

### 2.6.1 Dual-Mode Forwarding dengan Transisi Kondisional

GDSF mengadopsi dua mode forwarding yang saling eksklusif sebagai berikut.

1. **Normal Mode**

   Seleksi kandidat berbasis kemajuan jarak tiga dimensi terhadap *sink* dengan margin 20 m, dilengkapi *holding time* gradien kedalaman sesuai Rumus 3.2 pada Bab III. Semua hop menggunakan broadcast fisik dan *cancellation* (pembatalan siaran) aktif penuh.
2. **Fallback Mode**

   Aktif hanya saat dead-end (jalan buntu tanpa penerus) terdeteksi di penerima. Menggunakan filter sektor 3D untuk membatasi forwarding pada node yang arahnya keluar dari void menuju sink. Holding time pada mode ini berbasis progress tiga dimensi dan rasio energi sisa sesuai Rumus 3.4 pada Bab III.

Transisi otomatis berbasis tiga kondisi bersamaan di penerima sebagai berikut.

1. Tidak ada kandidat kemajuan tiga dimensi dalam jangkauan.
2. Belum bisa mencapai sink secara langsung.
3. Memiliki cukup tetangga dalam jangkauan setidaknya tiga node.

### 2.6.2 Dual-Level Void Detection

1. **Relay-Level (Void Edge Detection)**

   Node relay memonitor cache tetangga. Jika tidak ada tetangga lebih dangkal dalam jangkauan dan cache tetangga stabil, node menandai deteksi void dan memicu fallback. Klasifikasi kelas void di level ini menggunakan jumlah tetangga dalam jangkauan.
2. **Source-Level (Void Estimation)**

   Node source mengevaluasi status void sekali sebelum transmisi dari cache tetangga yang masih segar. Jika terklasifikasi non-VOID_NONE (bukan void), paket ditandai FALLBACK sejak awal. Gambar 2.2 mengilustrasikan bagaimana beacon mengisi cache tetangga yang menjadi bahan kedua deteksi tersebut.

### 2.6.3 Margin Progress 3D Tunggal (δ = 20 m) sebagai Desain Terkunci

Desain final menggunakan satu margin progress 3D $\delta = 20$ m (`GDSF_PROGRESS_MARGIN`) yang dipakai secara bersamaan oleh gate masuk fallback, trigger deteksi void, klasifikasi void, pintu keluar fallback, dan pemilihan penerus hop berikutnya. Satu-satunya arah yang digunakan adalah arah menuju sink.

### 2.6.4 Parameter Fallback dan Peran Aktif Sudut Sektor

Parameter adaptif per kelas void diimplementasikan sebagai berikut.

**Tabel 2.1.** Parameter sudut sektor per kelas void.

| Kelas Void | `halfSectorAngle` |
|---|---|
| SMALL | 22,5° |
| MEDIUM | 22,5° |
| LARGE | 30,0° |

Hanya `halfSectorAngle` yang dipakai dalam keputusan routing. Parameter `ForwardProbability` dan `DepthMargin` masih diatur untuk kompatibilitas struktur dengan nilai default tetap, tetapi tidak dibaca dan tidak memengaruhi keputusan routing. Klaim adaptif dibatasi pada sudut sektor adaptif per kelas void. Gambar 2.3 mengilustrasikan pembentukan kerucut sektor dan aturan lolos-tolak kandidat.

### 2.6.5 Integrasi Energy-Aware pada Holding Time Fallback

Pada mode pemulihan, holding time dihitung menggunakan variabel kemajuan tiga dimensi (progress) dan rasio energi sisa (eRatio) sesuai dengan Rumus 3.4 pada Bab III. Node dengan kemajuan terbesar dan baterai paling penuh akan melakukan transmisi lebih dulu. Ambang energi minimum sebesar 1,0 J berlaku pada kedua mode.

### 2.6.6 Spesifikasi Header dan Mekanisme Anti-Loop

1. **Header**

   `GDSFHeader` memiliki ukuran tetap 60 Byte. Hal ini mencakup informasi posisi sumber, posisi target, posisi pengirim, kedalaman, dan status mode fallback.
2. **Dead-loop detection (Deteksi Perulangan Paket)**

   Pemeriksaan dilakukan untuk memastikan pengirim berikutnya tidak sama dengan node saat ini. Pemeriksaan ini cukup untuk menangani kasus pada topologi statis.

### 2.6.7 Set Pembanding Kuantitatif Final

**Tabel 2.2.** Set pembanding kuantitatif final.

| Protokol | Peran | Sumber |
|---|---|---|
| **DBR** | Baseline depth-only | Upstream Aqua-Sim-NG |
| **VBF** | Pendekatan pipa virtual | Upstream Aqua-Sim-NG |
| **EEDBR** | Protokol sadar-energi | Implementasi internal |
| **GDSF** | Kontribusi penelitian | Penulis |

Total matriks eksperimen adalah 4 protokol × 3 densitas × 3 void × 30 seed yang berjumlah 1080 run. Validasi statistik dilakukan melalui pelaporan rata-rata dengan interval kepercayaan 95% dan uji Wilcoxon signed-rank berpasangan dua arah.

### 2.6.8 Kedisiplinan Klaim Keunggulan (K5)

Klaim keunggulan GDSF dinyatakan sah jika memenuhi syarat-syarat sebagai berikut.

1. Parameter $\delta = 20$ m digunakan sebagai desain terkunci.
2. Mekanisme gate dan trigger memakai tes progress 3D yang sama secara bersamaan.
3. Minimal 30 seed dengan signifikansi statistik (kebermaknaan hasil) $p < 0,01$ menggunakan uji Wilcoxon.
4. Trade-off peningkatan delay diungkapkan secara transparan.
5. Hasil dari seed tunggal tidak digunakan sebagai basis kesimpulan umum.

Berdasarkan hasil pengujian pada Bab IV Subbab 4.4, GDSF memenuhi syarat signifikansi pada 11 kombinasi skenario terutama pada kondisi void dan SPARSE (gate nominal $p<0,01$; angka koreksi keluarga dan sensitivitas *seed* 1 dibahas di Bab IV Subbab 4.1). Mekanisme progress 3D mengganti sebagian transmisi greedy (serakah, memilih penerus terdekat) yang gagal dengan fallback yang lebih mahal secara delay. Penurunan energi per paket terkirim kuat pada SPARSE, namun pada densitas yang lebih tinggi keunggulan efisiensi tidak selalu konsisten. Seluruh transmisi memakai `AquaSimBroadcastMac`.
