# BAB V KESIMPULAN DAN SARAN

## 5.1 Kesimpulan

Berdasarkan hasil eksperimen terhadap 1080 run simulasi yang mencakup variasi densitas jaringan dan kondisi *void*, berikut adalah kesimpulan dari penelitian protokol DASF:

1. DASF berhasil mengintegrasikan mekanisme *dual-mode forwarding* di mana transisi terjadi hanya ketika gate (klasifikasi void di source) dan trigger (dead-end di relay) aktif bersamaan dengan tes progress 3D yang sama.
2. Deteksi *void* dua tingkat yang diterapkan secara efektif menekan aktivasi mode pemulihan pada area tanpa *void*, sehingga mempertahankan karakteristik efisiensi DBR pada kondisi normal.
3. Berdasarkan analisis statistik menggunakan uji Wilcoxon signed-rank dua arah dengan 30 *seed* dan tingkat signifikansi p < 0,01, keunggulan DASF terhadap *baseline* (DBR, EEDBR, VBF) terbukti secara signifikan pada 11 kombinasi skenario spesifik, terutama pada kondisi *SPARSE* dengan *SMALL_VOID* dan *LARGE_VOID*. Pernyataan ini memenuhi syarat lengkap K5+: margin progress 3D δ = 20 m, gate+trigger aktif bersamaan, 30 *seed*, p < 0,01, dan Δtext{PDR} positif.
4. Pada skenario dengan kepadatan tinggi (*DENSE*), protokol *baseline* seperti EEDBR tetap menunjukkan performa PDR yang lebih unggul dibandingkan DASF, yang mengindikasikan bahwa mekanisme progress 3D δ = 20 m dan *fallback* sektor kurang kompetitif pada densitas tinggi tanpa *void* atau dengan *void* kecil; generalisasi ke seluruh skenario tidak dilakukan.
5. Peningkatan PDR pada skenario *void* memiliki *trade-off* yang terukur berupa kenaikan *end-to-end delay* yang signifikan, dengan nilai tertinggi mencapai +716 ms pada skenario *SPARSE/LARGE_VOID* dibandingkan dengan VBF.
6. Seluruh transmisi protokol menggunakan *AquaSimBroadcastMac*; evaluasi tidak mencakup unicast MAC sehingga klaim dibatasi pada performa lapisan routing.

## 5.2 Kontribusi

Kontribusi utama penelitian ini meliputi:
- **Arsitektur DASF**: Pengembangan protokol routing *hybrid* yang meminimalkan *overhead* energi dengan membatasi *void handling* hanya pada saat dibutuhkan.
- **Deteksi Void Dual-Level**: Implementasi mekanisme deteksi *void edge* di level relay dan estimasi *void* di level *source* tanpa memerlukan *hardware* tambahan.
- **Algoritma Fallback Adaptif**: Pengembangan mekanisme *sector-based forwarding* 3D dengan parameter aktif tunggal `halfSectorAngle`; `ForwardProbability` dan `DepthMargin` tidak dibaca routing, sehingga adaptasi penuh per kelas *void* belum tercapai. Integrasi *holding time* berbentuk kedalaman (depth-shaped) untuk memprioritaskan penerus yang paling efisien.
- **Metodologi Evaluasi Rigor**: Penggunaan matriks eksperimen besar (1080 run) dengan validasi statistik 30 *seed*, interval kepercayaan 95%, dan uji Wilcoxon berpasangan untuk memastikan kedisiplinan klaim K5+.

## 5.3 Keterbatasan

Penelitian ini memiliki beberapa keterbatasan yang harus diperhatikan:
- **Runtime VBVA**: Protokol VBVA tidak disertakan dalam matriks evaluasi final dikarenakan kegagalan *gate runtime* yang bersifat superlinear (5 s ≈ 8,7 s, 10 s ≈ 83 s, 20 s > 300 s, 100 s > 900 s per run), sehingga tidak memungkinkan dilakukan pengujian pada 30 *seed*.
- **Implementasi Komparator**: Protokol EEDBR merupakan implementasi mandiri berdasarkan literatur, sedangkan DBR dan VBF menggunakan implementasi *upstream* UConn.
- **Lapisan MAC**: Protokol tidak mengimplementasikan mekanisme unicast MAC dan sepenuhnya bergantung pada *AquaSimBroadcastMac*, sehingga klaim efisiensi terbatas pada lapisan routing.
- **Beban Lalu Lintas**: Evaluasi terbatas pada *payload* 4 kbps dengan beban kanal efektif ≈75 kbps; performa pada beban trafik lebih tinggi atau kondisi *congestion* ekstrem belum diuji.
- **Trade-off Delay**: Implementasi mekanisme progress 3D δ = 20 m terbukti memberikan penalti *delay* yang cukup besar dalam proses *fallback*, yang menjadi *trade-off* utama dari peningkatan PDR yang dihasilkan.

## 5.4 Saran Penelitian Lanjutan

Berdasarkan keterbatasan tersebut, saran untuk penelitian selanjutnya adalah:
1. Penambahan sumbu mobilitas (misalnya, *ConstantVelocityMobilityModel*) untuk menguji ketahanan DASF terhadap topologi dinamis akibat arus laut bawah air.
2. Eksplorasi mekanisme penanganan *void* yang tidak hanya bergantung pada 1-hop *dead-end detection*, melainkan melibatkan informasi tetangga 2-hop untuk meningkatkan akurasi deteksi dan mengurangi *false-positive* pada area *SPARSE*.
3. Implementasi mekanisme *retraksi* paket atau *blacklist* node secara dinamis untuk menghindari *ping-pong* pada jalur pemulihan yang sangat sempit.
4. Pada penelitian lanjutan, optimasi *trade-off* antara PDR dan *delay* dapat dilakukan dengan penyesuaian pada margin progress 3D atau implementasi *cross-layer* dengan lapisan MAC untuk mempercepat waktu transmisi saat terjadi *fallback*, bukan tuning DASF saat ini.
