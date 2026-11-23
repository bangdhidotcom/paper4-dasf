# BAB I PENDAHULUAN

## 1.1 Latar Belakang

Perkembangan teknologi komunikasi nirkabel telah membuka peluang luas untuk penerapan Jaringan Sensor Nirkabel (Wireless Sensor Networks - WSN) di berbagai bidang. Namun, penerapan WSN di lingkungan bawah air menghadapi tantangan yang fundamental berbeda dengan lingkungan darat. Komunikasi bawah air menggunakan gelombang akustik sebagai medium propagasi, yang memiliki karakteristik unik: kecepatan propagasi rendah (sekitar 1500 m/s) [5], bandwidth sangat terbatas, attenuasi sinyal tinggi yang bergantung pada frekuensi dan jarak, serta noise lingkungan yang kompleks [2]. Karakteristik ini membuat protokol routing konvensional yang dirancang untuk WSN darat tidak dapat diterapkan secara langsung.

Jaringan Sensor Bawah Air (Underwater Wireless Sensor Networks - UWSN) terdiri dari sejumlah node sensor yang tersebar di kolom air, terhubung ke satu atau lebih sink (biasanya berbentuk buoy atau gateway di permukaan) yang meneruskan data ke jaringan darat [1]. Node sensor UWSN biasanya dilengkapi sensor tekanan (depth sensor) yang memungkinkan pengukuran kedalaman secara real-time tanpa perlu sistem positioning tambahan seperti GPS yang tidak berfungsi di bawah air [14]. Informasi kedalaman inilah yang menjadi basis utama untuk protokol berbasis kedalaman (depth-based routing).

Protokol DBR (Depth-Based Routing) menjadi protokol klasik dan paling banyak dirujuk dalam keluarga depth-based routing [14]. DBR meneruskan paket ke node tetangga yang memiliki kedalaman lebih dangkal (menuju permukaan) dengan mekanisme holding time berdasarkan perbedaan kedalaman. Meskipun sederhana dan efisien energi, DBR memiliki kelemahan fundamental: tidak memiliki mekanisme penanganan void (area tanpa node penerus). Ketika paket mencapai node yang tidak memiliki tetangga lebih dangkal dalam jangkauan transmisi, paket tersebut di-drop (void hole problem) [8].

Masalah void pada UWSN terjadi karena penyebaran node yang tidak merata, kebocoran energi node, atau kondisi lingkungan dinamis seperti arus laut. Penelitian menunjukkan bahwa void merupakan penyebab utama degradasi Packet Delivery Ratio (PDR) pada protokol depth-based [11]. Berbagai varian DBR yang terverifikasi dalam literatur antara lain EEDBR [10], EAVARP [11], VAPR [9], dan GEDAR [3]. Namun, sebagian besar solusi yang ada mengadopsi pendekatan broadcast luas (flooding) saat void terdeteksi, yang menyebabkan konsumsi energi berlebih dan kolisi paket.

Penelitian ini mengusulkan DASF (Depth-Aware Sector-based Forwarding), protokol routing hybrid yang mengadopsi paradigma DBR murni pada kondisi normal dan mengaktifkan fallback mode sektor hanya ketika void terdeteksi. DASF memperkenalkan deteksi void dual-level: (1) void edge detection di level relay berbasis cache tetangga dengan threshold dinamis, dan (2) void estimation di level source berbasis kekosongan cache penerus. Pendekatan ini meminimalkan overhead energi karena fallback hanya aktif saat benar-benar diperlukan, berbeda dengan protokol sebelumnya yang selalu mempertahankan mekanisme void handling secara aktif.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang di atas, rumusan masalah dalam penelitian ini adalah:

1. Bagaimana merancang protokol routing UWSN yang mempertahankan efisiensi energi DBR pada kondisi normal namun mampu menangani void secara efektif tanpa broadcast flooding berlebih?
2. Bagaimana mendeteksi void secara akurat pada dua level (relay dan source) menggunakan informasi lokal (kedalaman dan cache tetangga) tanpa hardware tambahan?
3. Bagaimana merancang mekanisme fallback sector-based forwarding yang adaptif terhadap ukuran void (kecil, menengah, besar) sambil mempertahankan probabilitas forwarding yang efisien energi?

## 1.3 Tujuan Penelitian

Tujuan penelitian ini meliputi:

1. Merancang arsitektur DASF dengan dual-mode forwarding: normal mode (DBR-like) dan fallback mode (sector-based) yang diaktifkan secara kondisional.
2. Mengimplementasikan deteksi void dual-level: void edge detection di relay menggunakan neighbor cache dengan dynamic threshold, dan void estimation di source menggunakan forwarder cache emptiness.
3. Mengembangkan fallback forwarding adaptif dengan parameter sektor (sudut, radius, depth margin) yang menyesuaikan ukuran void terdeteksi.
4. Mengevaluasi performa DASF dibandingkan DBR, EEDBR, dan VBF pada metrik PDR, energi per paket, end-to-end delay, dan overhead kontrol dengan validasi statistik rigor (30 seed, 95% CI, uji Wilcoxon berpasangan).

## 1.4 Batasan Penelitian

Batasan penelitian ini adalah sebagai berikut:

1. Simulasi dilakukan pada ns-3.42 dengan modul Aqua-Sim-NG [7] untuk model kanal akustik bawah air yang realistis.
2. Topologi jaringan: area 1000 m × 500 m × 100 m (kedalaman), tiga level densitas:
   - SPARSE: 5 source + 40 relay = 46 node
   - MEDIUM: 10 source + 80 relay = 91 node
   - DENSE: 15 source + 120 relay = 136 node
3. Model mobilitas: node static (ConstantPositionMobilityModel) untuk mengisolasi efek routing dari mobilitas.
4. Tiga skenario void: NO_VOID (baseline), SMALL_VOID (radius 80 m), LARGE_VOID (radius 150 m). Void berbentuk silinder vertikal penuh di antara source dan sink.
5. Protokol pembanding kuantitatif final: DBR (depth-only baseline), EEDBR (energy-aware depth-based), VBF (vector-based pipe), dan DASF (kontribusi). VBVA dikecualikan karena kegagalan gate runtime (waktu eksekusi superlinear >900 s per run), bukan karena metrik.
6. Evaluasi: 30 seed acak per kombinasi skenario, confidence interval 95% berbasis t-distribusi df=29, uji Wilcoxon signed-rank berpasangan dua arah. Seed 1 tidak dipakai untuk klaim karena bersifat outlier pada LARGE_VOID.
7. Fokus pada lapisan routing; lapisan MAC dan fisik menggunakan default Aqua-Sim-NG (AquaSimBroadcastMac, AquaSimRangePropagation deterministik).
8. Tidak mencakup implementasi hardware/real-testbed.
9. Header DASF tetap 60 B (tidak diperluas untuk visited-list setelah uji gagal). Seluruh transmisi menggunakan broadcast MAC; tidak ada klaim unicast MAC.

## 1.5 Sistematika Penulisan

Sistematika penulisan laporan tugas akhir ini disusun sebagai berikut:

**BAB I PENDAHULUAN** berisi latar belakang, rumusan masalah, tujuan, batasan, dan sistematika penulisan.

**BAB II TINJAUAN PUSTAKA** memaparkan tinjauan umum UWSN, klasifikasi protokol routing, analisis mendalam protokol berbasis kedalaman (DBR family), penanganan void, analisis gap, dan positioning DASF.

**BAB III METODOLOGI PENELITIAN** menjelaskan desain protokol DASF (arsitektur, state machine, algoritma deteksi void, fallback forwarding), setup simulasi (ns-3.42, Aqua-Sim-NG, parameter), skenario evaluasi, perbaikan bug kanonikal, evaluasi ide gagal, dan pemilihan komparator.

**BAB IV HASIL DAN PEMBAHASAN** mempresentasikan hasil eksperimen 1080 run, analisis statistik, perbandingan protokol, dan diskusi temuan dengan kedisiplinan klaim K5.

**BAB V KESIMPULAN DAN SARAN** berisi kesimpulan pencapaian tujuan, kontribusi, keterbatasan, dan saran penelitian lanjutan.

