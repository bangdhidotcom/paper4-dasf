# BAB V KESIMPULAN DAN SARAN

## 5.1 Kesimpulan

Berdasarkan hasil eksperimen terhadap 1080 eksekusi (run) simulasi yang mencakup variasi densitas (kepadatan node) jaringan dan kondisi *void* (area tanpa penerus), berikut adalah kesimpulan dari penelitian protokol GDSF.

1. GDSF berhasil mengintegrasikan penerusan dua mode (*dual-mode forwarding*) di mana gate source-level menandai paket lebih awal, sedangkan trigger relay-level baru mengaktifkan recovery (pemulihan) setelah uji dead-end tiga kondisi terpenuhi.
2. Pada skenario NO_VOID, rata-rata proporsi paket unik yang berhasil diterima *sink* dengan salinan pertama berpenanda *fallback* adalah 0,09% untuk SPARSE dan 0,00% untuk MEDIUM serta DENSE (Gambar 4.2). Temuan diagnostik ini tidak mengukur frekuensi aktivasi dan tidak membuktikan efektivitas penekanan *fallback* atau kesetaraan efisiensi dengan DBR.
3. Berdasarkan analisis statistik menggunakan uji Wilcoxon signed-rank (uji statistik non-parametrik untuk membandingkan dua data berpasangan) dua arah dengan 30 *seed* (nomor acak simulasi) dan tingkat signifikansi gate nominal $p < 0,01$, keunggulan GDSF terhadap *baseline* (pembanding, DBR, EEDBR, VBF) terbukti pada 11 kombinasi skenario spesifik, terutama pada kondisi *SPARSE* dengan *SMALL_VOID* dan *LARGE_VOID*. Pernyataan ini memenuhi syarat lengkap K5+ (kriteria klaim lengkap) dengan margin kemajuan tiga dimensi (3D) $\delta = 20$ m, gate dan trigger aktif bersamaan, 30 *seed*, $p < 0,01$, dan $\Delta\text{PDR}$ positif; gate tersebut belum dikoreksi untuk 27 perbandingan ganda (koreksi Holm-Bonferroni sebagai rujukan menyisakan 6 kombinasi pada taraf keluarga 0,05 dan 3 kombinasi pada 0,01), dan sensitivitas tanpa *seed* 1 ($n = 29$) mempertahankan ke-11 kombinasi tersebut.
4. Pada skenario dengan kepadatan tinggi (*DENSE*), protokol *baseline* seperti EEDBR tetap menunjukkan performa PDR yang lebih unggul dibandingkan GDSF, yang mengindikasikan bahwa mekanisme progress 3D $\delta = 20$ m dan *fallback* sektor kurang kompetitif pada densitas tinggi tanpa *void* atau dengan *void* kecil. Namun, uji generalisasi topologi (pengujian pada kondisi di luar matriks utama, 108 eksekusi, 3 *seed*) menunjukkan bahwa GDSF tetap robust secara agregat dengan kemenangan pada 16 dari 18 kondisi terhadap DBR ($\Delta$PDR rata-rata +4,94 pp). Setelah penambahan 7 *seed* per kondisi pada dua kondisi dengan indikasi penurunan terkuat, masing-masing kini 10 *seed*, uji tanda (sign-test) dua arah eksak $p = 0,3438 > 0,01$, sehingga tidak ada bukti signifikansi. Ini merupakan **indikasi penurunan**, bukan kesimpulan statistik, dan pemilihan kondisi bersifat *post-hoc* (dipilih setelah melihat data).
5. Peningkatan PDR pada skenario *void* memiliki pertukaran manfaat (*trade-off*) yang terukur berupa kenaikan delay ujung ke ujung (waktu tempuh paket) yang signifikan, dengan nilai tertinggi mencapai +716 ms pada skenario *SPARSE/LARGE_VOID* dibandingkan dengan VBF.

## 5.2 Kontribusi

Kontribusi utama penelitian ini meliputi poin-poin berikut.

- **Arsitektur GDSF**

  Pengembangan protokol routing hibrida yang meminimalkan biaya tambahan (*overhead*) energi dengan membatasi penanganan *void* hanya pada saat dibutuhkan.
- **Deteksi Void Dual-Level**

  Implementasi mekanisme deteksi *void edge* di level relay dan estimasi *void* di level *source* tanpa memerlukan *hardware* tambahan.
- **Algoritma Fallback Adaptif**

  Pengembangan mekanisme penerusan berbasis sektor tiga dimensi (3D) dengan parameter aktif tunggal `halfSectorAngle`. Integrasi *holding time* (waktu tunggu) berbasis progress tiga dimensi dan rasio energi sisa sesuai Rumus 3.4 untuk memprioritaskan penerus yang paling efisien.
- **Metodologi Evaluasi Rigor**

  Penggunaan matriks eksperimen besar (1080 eksekusi) dengan validasi statistik 30 *seed*, interval kepercayaan 95% (rentang estimasi statistik), dan uji Wilcoxon berpasangan untuk memastikan kedisiplinan klaim K5+.

## 5.3 Keterbatasan

Penelitian ini memiliki beberapa keterbatasan sebagai berikut.

- **Implementasi Komparator**

  Protokol EEDBR merupakan implementasi mandiri berdasarkan literatur, sedangkan DBR dan VBF menggunakan implementasi *upstream* UConn.
- **Lapisan MAC**

  Protokol tidak mengimplementasikan mekanisme unicast MAC dan sepenuhnya bergantung pada *AquaSimBroadcastMac*, sehingga klaim efisiensi terbatas pada lapisan routing.
- **Beban Lalu Lintas**

  Evaluasi terbatas pada laju muatan data (*payload*) aplikasi 0,8 kbps per sumber (1 paket per detik $\times$ 100 B), sehingga total 4 kbps pada SPARSE, 8 kbps pada MEDIUM, dan 12 kbps pada DENSE, dengan beban kanal efektif sekitar 75 kbps. Evaluasi dibatasi oleh karakteristik model PHY Aqua-Sim-NG yang tidak menjatuhkan paket tumpang tindih secara destruktif pada beban tinggi sehingga perbandingan difokuskan pada lapisan routing.
- **Trade-off Delay**

  Implementasi mekanisme kemajuan tiga dimensi (3D) $\delta = 20$ m terbukti memberikan penalti waktu tempuh (*delay*) yang cukup besar dalam proses mode cadangan (*fallback*).
- **Uji Generalisasi Deskriptif**

  Skrining generalisasi topologi dilakukan dengan 3 *seed* pada 18 kondisi, lalu diperluas menjadi 10 *seed* hanya pada dua kondisi dengan indikasi penurunan. Keduanya tetap bersifat deskriptif untuk mengamati tren dan tidak dapat digunakan untuk penarikan kesimpulan statistik populasi.
- **Indikasi Penurunan pada Kondisi Ekstrem**

  Pada screening 3 *seed*, GDSF kalah di C10 (R250 m, *void* 200 m, DENSE) dan C13 (R350 m, NO_VOID, SPARSE). Penambahan 7 *seed* per kondisi menghasilkan p = 0,3438. Hasil bersifat deskriptif, tidak signifikan, dan tidak dijadikan klaim populasi.
- **Variasi Link-Loss**

  Model PHY pada kerangka pengujian (*harness*) tidak mensimulasikan kehilangan tautan (*link-loss*) yang bervariasi secara temporal, sehingga metrik reliabilitas tautan tidak terekam dalam evaluasi.
- **Koreksi Perbandingan Ganda**

  Sebanyak 27 uji Wilcoxon berpasangan pada Bab IV belum dikoreksi untuk perbandingan ganda (*multiple comparisons*), ambang $p<0,01$ dipakai sebagai ambang pembuka (gate) yang konservatif, bukan pengendalian tingkat kesalahan untuk seluruh keluarga pengujian. Sebagai rujukan, koreksi Holm-Bonferroni menyisakan 6 kombinasi pada taraf keluarga 0,05 dan 3 kombinasi pada 0,01 (Subbab 4.1).
- **Topologi Statis dan Seleksi *Seed***

  Seluruh skenario memakai topologi statis tanpa mobilitas. Hasil tunggal *seed* 1 yang bersifat jebakan (*trap*) pada LARGE_VOID tidak dijadikan dasar klaim tersendiri. *Seed* tersebut tetap tercakup dalam ringkasan dan pengujian 30 *seed*. Pemilihan kondisi tindak lanjut secara *post-hoc* (pemilihan setelah melihat data) membatasi generalisasi.

## 5.4 Saran Penelitian Lanjutan

Berdasarkan keterbatasan tersebut, saran untuk penelitian selanjutnya adalah sebagai berikut.

1. Penambahan sumbu mobilitas dan model *link-loss* nyata untuk menguji ketahanan GDSF terhadap topologi dinamis serta kualitas tautan yang bervariasi.
2. Pengujian pada kondisi dengan indikasi penurunan disarankan menggunakan pemilihan kondisi yang ditetapkan sejak awal (prespesifikasi), bukan *post-hoc*, atau penambahan *seed* pada desain baru yang tidak dipilih *post-hoc*.
3. Eksplorasi mekanisme penanganan *void* yang tidak hanya bergantung pada 1-hop (satu lompatan) *dead-end detection*, melainkan melibatkan informasi tetangga 2-hop (dua lompatan).
4. Implementasi mekanisme *retraksi* paket atau *blacklist* node (daftar node yang diblokir) secara dinamis untuk menghindari *ping-pong* (perpindahan bolak-balik) pada jalur pemulihan yang sangat sempit.
5. Optimasi pertukaran manfaat (*trade-off*) antara PDR dan waktu tempuh (*delay*) dapat dilakukan dengan penyesuaian pada margin kemajuan tiga dimensi (3D) atau implementasi lintas lapisan (*cross-layer*) dengan lapisan MAC.
