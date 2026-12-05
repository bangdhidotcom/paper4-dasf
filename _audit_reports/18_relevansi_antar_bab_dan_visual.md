# 18. Audit Relevansi Antar Bab dan Kebutuhan Visualisasi

Tanggal: 2026-12-04

Cakupan: Bab I–V (Markdown sumber) dicek silang terhadap kode final dan data hasil yang sudah ada. Tidak ada eksperimen/simulasi baru; tidak ada perubahan angka final.

## 1. Verdict

Rantai latar belakang → rumusan → tujuan → gap → metode → hasil → kesimpulan **secara umum sudah nyambung** dan angka kunci konsisten. Namun ada:

- **1 klaim kesimpulan yang belum punya bukti tabel di Bab IV** (aktivasi fallback pada NO_VOID).
- **1 tujuan yang belum dijawab metrik hasil** (overhead kontrol).
- **5 penyelarasan sedang/rendah** (batasan, jadwal, referensi maju, keterbatasan statistik, redudansi).
- **3 rekomendasi visual bernilai tinggi/sedang** yang bisa dibangun dari data yang sudah ada.

## 2. Peta relevansi antar bab

| Rantai | Status | Catatan |
|---|---|---|
| Latar belakang → RM1 (efisiensi + void tanpa flooding) | ✅ | Bab IV Tabel 4.1–4.10 menunjukkan tx/delivered & energi turun kuat pada SPARSE void, PDR naik; Bab IV 4.4 juga jujur menyebut kasus DASF kalah pada DENSE. |
| Latar belakang → RM2 (deteksi void dua level) | ⚠️ | Desain ada (Bab II 2.6.2, Bab III 3.3), tetapi Bab IV **tidak melaporkan metrik deteksi/aktivasi fallback**, sementara Bab V kesimpulan 2 mengklaim "menekan aktivasi mode pemulihan pada area tanpa void". |
| Latar belakang → RM3 (fallback sektor adaptif) | ✅ | Tabel 2.1 sudut per kelas + Tabel 3.1 ablasi; hasil agregat mendukung. Tidak ada ablasi final yang mengisolasi sudut, tetapi Tabel 3.1 sudah mencatat varian prioritas ditolak. |
| Gap 1/2/3 → kontribusi 2.6.1/2.6.2/2.6.4 | ✅ | Pemetaan langsung dan tidak ada gap yang tanpa kontribusi. |
| RM/tonjuan → Bab IV hasil → Bab V kesimpulan 1,3,4,5 | ✅ | Angka terverifikasi: 11 kombinasi K5+ (dihitung ulang dari Tabel 4.10), 16/18 kondisi, Δ +4,944 pp, delay agregat +671,8 ms, +716 ms SPARSE/LARGE_VOID vs VBF, p = 0,3438. |
| Batasan Bab I ↔ ancaman Bab III ↔ keterbatasan Bab V | ⚠️ | Sebagian besar selaras, tetapi **catatan multiple comparisons (Bab IV) dan outlier seed 1 (Bab I/IV) tidak masuk daftar keterbatasan Bab V**; topologi statis juga tidak eksplisit di Bab V. |
| Lampiran ↔ rujukan Bab IV | ✅ | Lampiran A (1080 baris data per-seed) dan Lampiran B (Tabel B.1) ada di DOCX final; rujukan "Lampiran A" pada Bab IV valid. |

## 3. Temuan yang perlu diperbaiki

| ID | Severity | Lokasi | Masalah | Rekomendasi |
|---|---|---|---|---|
| F1 | **Tinggi** | Bab V kesimpulan 2 (`bab5_draft.md:8`); Bab IV 4.2–4.5 | Klaim "deteksi void dua tingkat menekan aktivasi mode pemulihan pada NO_VOID" tidak didukung tabel/grafik mana pun di Bab IV. | Pilih salah satu: (a) tambah tabel/grafik kecil `fallbackSharePct` dari data JSON yang sudah ada, atau (b) turunkan klaim menjadi klaim desain ("secara desain, gate hanya aktif saat dead-end terbukti") tanpa klaim empiris aktivasi. |
| F2 | **Tinggi** | Bab I tujuan 4 (`content_bab1_bab2_fixed.md:32`) vs Bab IV | Tujuan menyebut **overhead kontrol (biaya paket kendali)**, tetapi Bab IV hanya melaporkan `tx/delivered`; metrik `ctrlPerDelivered` tidak pernah ditampilkan. | Ubah tujuan menjadi "overhead transmisi (tx/delivered)" **atau** tambahkan kolom `ctrlPerDelivered` dari JSON yang sudah ada. Jangan biarkan tujuan tanpa jawaban hasil. |
| F3 | Sedang | Bab III 3.2.3 (`bab3_draft.md:43`) | "laju trafik 1 paket/detik per sumber … **untuk 5 sumber**" bertentangan dengan MEDIUM/DENSE (10/15 sumber) di Bab I/Bab III. | Ganti menjadi "… per sumber (5/10/15 sumber sesuai densitas)" atau hapus frasa "untuk 5 sumber". |
| F4 | Sedang | Bab I Tabel 1.1 tahap 4 (`content_bab1_bab2_fixed.md:86`) vs Bab III Tabel 3.1 (`bab3_draft.md:98`) | Jadwal menyebut "ablasi berpasangan **10 seed**", Bab III menyebut "ablasi awal **satu seed**". Tidak dijelaskan bahwa itu fase berbeda. | Samakan salah satu, atau tulis "filtrasi ide & ablasi awal (pra-eksperimen)" di jadwal tanpa angka seed. |
| F5 | Sedang | Bab II 2.6.8 (`content_bab1_bab2_fixed.md:255`) | Bab II (tinjauan pustaka/kerangka) sudah menyatakan hasil "11 kombinasi signifikan" sebelum Bab IV memperolehnya, tanpa rujukan maju. | Tambahkan "(Bab IV Subbab 4.4)" atau pindahkan kalimat hasil ke Bab IV. |
| F6 | Sedang | Bab V 5.3 (`bab5_draft.md:31-55`) | Daftar keterbatasan belum memuat: (a) 27 uji Wilcoxon belum dikoreksi perbandingan ganda (Bab IV 4.1), (b) seed 1 dikeluarkan sebagai outlier (Bab I/IV), (c) topologi statis. | Tambahkan 1–2 bullet ringkas agar rantai batasan I–III–V utuh. |
| F7 | Rendah | Bab III 3.3.2 (`bab3_draft.md:65`) vs Bab II 2.6.1 (`content...:181`) | Pembatalan disebut "saat mode cadangan terjadi", sedangkan Bab II menyebut cancellation aktif penuh juga di mode normal. | Tulis "pada kedua mode" agar konsisten dengan kode. |
| F8 | Rendah | Bab IV 4.5.2 (`bab4_results.md:186`) | "Kemenangan terbesar pada R150 (Δ +14,22 hingga +15,51 pp)" — padahal C03 = +1,56 dan C05 = +8,98 juga di R150. | Tulis "beberapa kemenangan terbesar (C01, C02, C04)" atau sebutkan rentang penuh. |
| F9 | Rendah | Bab I 1.3 (`content...:31`) vs Bab II 2.6.4 (`content...:217`); Bab IV 4.4 vs Bab I 1.4/Bab V 5.3 | (a) `ForwardProbability`/`DepthMargin` disebut "tidak dipakai" dan "diatur untuk kompatibilitas" — tidak bertentangan tetapi bisa membingungkan; (b) "Tidak ada klaim unicast MAC" diulang tiga kali. | (a) tambah "nilai tetap yang tidak memengaruhi keputusan"; (b) sisakan penekanan di Bab I atau Bab V saja. |

## 4. Yang sudah konsisten (jangan diubah)

- 1080 run utama, 108 run generalisasi, 30 seed, CI 95%, Wilcoxon dua arah, δ = 20 m, K5 (lima syarat).
- Angka final: PDR 0,3590 vs 0,3095; energi 5,956 vs 6,953 J; delay 2356 vs 1684 ms; +716 ms (SPARSE/LARGE_VOID vs VBF); +672 ms agregat; 16/18; p = 0,3438 (deskriptif).
- Jumlah klaim K5+ = 11 kombinasi (dihitung ulang dari Tabel 4.10).
- Pembanding, topologi, densitas, tipe void, rumus 3.1–3.7, dan numbering konsisten antar bab.
- Keterbatasan DENSE/EEDBR, trade-off delay, dan saran penelitian sudah selaras dengan Bab IV.

## 5. Rekomendasi visualisasi

Gambar yang sudah ada (6): 1.1 arsitektur, 1.2 masalah void, 2.1 taksonomi, 3.1 alur penelitian, 3.2 topologi void, **4.1 ringkasan PDR per skenario**. Jangan menduplikasi ini.

| Prioritas | Usulan | Sumber data | Maksud |
|---|---|---|---|
| **Tinggi** | **Gambar 4.2 — batang ΔPDR 18 kondisi generalisasi** (garis nol, C10/C13 ditandai) | `ws_results/generalization/summary_gen.csv` / Tabel B.1 | Bab IV 4.5 kini hanya prosa; grafik langsung menunjukkan 16/18 menang dan dua kondisi turun. |
| **Tinggi (bersyarat)** | Tabel/grafik `fallbackSharePct` per skenario | JSON `ws_results/experiment/matrix4/**` | Menopang kesimpulan 2 — **hanya jika definisi metrik valid** (lihat bagian 6). |
| Sedang | **Gambar 3.3 — flowchart keputusan DASF** (normal → gate 3 kondisi → source-level premark → filter sektor + T_hold → return-to-greedy) | Bab III 3.3 + kode `aqua-sim-routing-dasf.cc` | Bab III punya alur penelitian, tetapi belum ada alur mekanisme protokol. |
| Sedang | **Gambar 4.3 — sebar ΔPDR vs ΔDelay** (kuadran manfaat–biaya) | Tabel 4.10 (27 baris) | K5 mewajibkan transparansi trade-off delay; tabel kini padat. |
| Rendah | Boxplot PDR per seed (LARGE_VOID) atau batang energi/tx per delivered | Lampiran A / Tabel 4.1–4.9 | Sudah tertutup tabel + CI; hanya jika penguji meminta visual sebaran. |

## 6. Perlu pengecekkan lebih lanjut

1. **Validasi `fallbackSharePct`.** Definisi di `code/aqua-sim-ng/examples/uwsn-microbench.cc:499-500` adalah % paket **terkirim** yang datang dalam mode fallback. Uji cepat saya: rata-rata hampir 0 bahkan pada LARGE_VOID, dan satu seed bernilai identik antara NO_VOID/SMALL_VOID. Metrik ini belum layak dikutip sebagai bukti kesimpulan 2 sebelum dipastikan menangkap aktivasi relay-level.
2. **Keputusan metrik overhead.** `ctrlPerDelivered` tersedia di JSON; perlu diputuskan apakah ditambahkan ke Bab IV atau tujuan Bab I disesuaikan.
3. **Koreksi perbandingan ganda.** Bab IV sudah jujur menyebut 27 uji belum dikoreksi. Jika penguji menuntut koreksi, itu keputusan klaim — jangan diubah tanpa instruksi.
4. **Kelengkapan Lampiran A.** Sudah terverifikasi 1,080 baris data (9 skenario × 4 protokol × 30 seed) dan hadir di DOCX final.
5. **Penomoran gambar** setelah penyisipan gambar baru harus lewat pipeline `rebuild_all_per_bab.py` → `build_combined.py` → `polish_docx.py` → `finalize_word.ps1` dengan cadangan DOCX final.
