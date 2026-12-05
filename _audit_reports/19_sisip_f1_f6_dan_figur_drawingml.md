# 19. Penyisipan F1–F6 dan Empat Figur DrawingML ke DOCX Per Bab serta Dokumen Final

Tanggal: 2026-12-05

## 1. Cakupan

Lanjutan dari audit 18 (relevansi antar bab). Tidak ada eksperimen/simulasi baru, tidak ada perubahan judul, angka terverifikasi, tabel hasil, rumus, atau struktur bab. Pekerjaan yang dilakukan:

1. Peninjauan F1 (klaim aktivasi fallback) terhadap kode dan data, lalu keputusan memasukkan F1 dengan batas klaim yang dipersempit.
2. Penerapan F2–F6 pada Markdown, lalu patch setara ke 5 DOCX per bab dan DOCX final.
3. Penyisipan 4 figur baru sebagai **shape Word asli (wps:wsp)** ke `Bab 3.docx`, `Bab 4.docx`, dan DOCX final, plus penyelarasan Gambar 3.1 yang sudah ada.
4. Render ulang Word → PDF, QA visual berulang, lalu penggantian berkas utama setelah seluruh pemeriksaan lolos.

## 2. Keputusan F1 (hasil tinjauan)

**F1 dimasukkan**, tetapi sebagai metrik diagnostik, bukan bukti penekanan aktivasi.

Bukti pembacaan kode (`code/aqua-sim-ng/examples/uwsn-microbench.cc`):

- `SinkPacketRecvCallback` (baris 67–79): hanya **salinan pertama** paket unik yang sampai di sink yang dicatat (`g_sinkDelivered` di-dedup berdasarkan `tag.GetKey()`), lalu `rec.fallback = tag.IsFallback()`.
- `fallbackSharePct = 100 * fallbackDelivered / delivered` (baris 499–500); `delivered == 0` → 0.
- Tag fallback di `uwsn-app-tag.h` hanya di-OR saat true dan tidak pernah dibersihkan, sehingga menandai “pernah lewat fallback”, bukan “sedang fallback”.

Konsekuensi yang ditulis eksplisit di Bab IV: paket yang gagal tiba dan salinan berikutnya yang dibuang deduplikasi tidak terwakili; metrik ini bukan frekuensi aktivasi, bukan PDR, dan tidak membuktikan suppression/kausal.

Agregasi ulang 270 JSON lama (n = 30 per sel), rata-rata aritmetika per seed:

| Densitas | NO_VOID | SMALL_VOID | LARGE_VOID |
|---|---:|---:|---:|
| SPARSE | 0,09% (1/30: seed 30) | 0,09% (1/30: seed 30) | 0,24% (1/30: seed 1) |
| MEDIUM | 0,00% (0/30) | 0,00% (0/30) | 0,05% (2/30: seed 10, 21) |
| DENSE | 0,00% (0/30) | 0,00% (0/30) | 0,00% (0/30) |

Median kesembilan skenario = 0,00%. Identitas nilai SPARSE NO_VOID/SMALL_VOID berasal dari data mentah terpisah (`DASF_30.json` masing-masing, SHA berbeda, metadata `voidType`/`voidRadiusM` berbeda); angka dihitung ulang dari JSON, bukan ditulis tangan.

## 3. Perbaikan yang diterapkan (F1–F6 + satu temuan tambahan)

| ID | Perubahan | Lokasi |
|---|---|---|
| F1 | Definisi `fallbackSharePct` (pembilang/penyebut, mean per seed bukan pooled, dukungan 1/30 & 2/30, median, batasan first-arrival/dedup/tag persisten) + Gambar 4.2; Bab V kesimpulan 2 diturunkan menjadi temuan diagnostik tanpa klaim suppression | Bab IV 4.2–4.4, Bab V kesimpulan 2 |
| F2 | “overhead kontrol (biaya paket kendali)” → “overhead transmisi (jumlah transmisi data per paket diterima)” | Bab I tujuan penelitian |
| F3 | “aplikasi 4 kbps untuk 5 sumber” → “4 kbps per sumber, jumlah sumber mengikuti densitas yaitu 5, 10, atau 15 sumber”; frasa setara pada Bab III 3.2 dan batasan Bab V | Bab I, Bab III, Bab V |
| F4 | Jadwal tahap 4 “Filtrasi ide dan ablasi berpasangan 10 seed” → “Filtrasi ide dan ablasi awal (pra-eksperimen)” (selaras Tabel 3.1 yang menyebut ablasi awal satu seed) | Bab I Tabel 1.1, DOCX final |
| F5 | Rujukan maju “Berdasarkan hasil pengujian, DASF memenuhi…” → “…pada Bab IV Subbab 4.4…” | Bab II 2.6.3 |
| F6 | Dua keterbatasan baru di Bab V: (a) 27 uji Wilcoxon **belum** dikoreksi multiple comparisons, ambang p < 0,01 adalah gate konservatif bukan family-wise error control; (b) topologi statis/tanpa mobilitas, seed 1 tetap berada dalam ringkasan 30 seed (bukan n = 29), follow-up post-hoc membatasi generalisasi | Bab V keterbatasan |
| tambahan | “Perilaku identik dengan DBR murni. Seleksi kandidat berbasis kedalaman…” → seleksi kandidat berbasis kemajuan jarak 3D dengan margin 20 m; “Tidak ada kandidat lebih dangkal” → “Tidak ada kandidat kemajuan tiga dimensi” | Bab II 2.6.1 + DOCX final (selaras perbaikan Bab III) |

Semua perubahan teks dilakukan setara antara Markdown dan DOCX (patch run-level, bukan rebuild pipeline).

## 4. Figur baru (shape Word, bukan raster)

| Berkas | Caption | Kanvas | Sisip di |
|---|---|---|---|
| `fig3_3_dasf_flow` | Gambar 3.3 Alur Keputusan DASF | 14,0 × 10,0 cm | `Bab 3.docx` (3.3.1) + final |
| `fig4_2_fallback_share` | Gambar 4.2 Rata-rata Fallback Share per Skenario | 14,0 × 8,0 cm | `Bab 4.docx` (4.2) + final |
| `fig4_3_tradeoff_scatter` | Gambar 4.3 Pertukaran Manfaat ΔPDR terhadap ΔDelay | 14,0 × 9,2 cm | `Bab 4.docx` (4.4) + final |
| `fig4_4_generalisasi_delta` | Gambar 4.4 Selisih PDR pada 18 Kondisi Generalisasi | 14,0 × 8,5 cm | `Bab 4.docx` (4.5.2) + final |

- Pembuat: `draft/tools/fig_studio_new4.py` (verify → emit → geometry audit).
- `Gambar 3.1 Alur Penelitian` diselaraskan: label “Fase filtrasi ide / 10 seed berpasangan / signifikan?” → “Audit instrumen + ablasi awal (Tabel 3.1)”, dan “Î´” → “δ”; diperbarui di `Bab 3.docx` + final.
- Daftar gambar final memuat 10 entri (6 lama + 4 baru) dengan field `PAGEREF` yang sudah diupdate.
- Semua figur baru = `wps:wsp` asli; jumlah shape tertanam identik dengan aset `.xml` (32/72/89/82 shape), teks tertanam identik dengan aset.

## 5. Berkas yang diubah

- Markdown: `draft/content_bab1_bab2_fixed.md`, `draft/bab3_draft.md`, `draft/bab4_results.md`, `draft/bab5_draft.md`
- Per bab: `draft/per_bab/Bab 1.docx` … `Bab 5.docx` (+ `Bab 1.pdf` … `Bab 5.pdf` hasil render QA)
- Final: `draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx` (110 hal) dan `.pdf`
- Aset: `draft/gambar/fig3_3_dasf_flow.*`, `fig4_2_fallback_share.*`, `fig4_3_tradeoff_scatter.*`, `fig4_4_generalisasi_delta.*`, `fig3_1_alur_penelitian.*`
- Alat: `draft/tools/fig_studio_new4.py`, `fig_studio_bab3.py`, `fig_lib.py`, `apply_f1_f6_shapes.py`, `refresh_staged_shapes.py`, `render_f1_f6_shapes.py`

## 6. Prosedur keamanan dan hasil QA

1. Cadangan semua sumber sebelum disentuh: `draft/tools/_work/round12_f1_f6_shapes/before/` (SHA dicatat di `manifest.json`, sumber diverifikasi tidak berubah sebelum penggantian).
2. Patch dilakukan pada salinan kerja `stage/`, diverifikasi di sana, baru disalin ke berkas utama (hash dicocokkan setelah penyalinan).
3. `build_combined.py` / `polish_docx.py` **tidak** dijalankan ke dokumen final.

Hasil pemeriksaan akhir pada berkas utama:

- DOCX per bab: drawing 2/1/3/4/0, tabel & rumus asli utuh, tidak ada frasa lama tersisa.
- DOCX final: 11 drawing (1 logo + 10 figur), 92 rumus, 17 tabel dengan jumlah baris sama (7, 4, 5, 4, 8, 5×11, 28, 1081, 19), 638 paragraf, ID `docPr` unik, 14/14 frasa baru ada, 0 frasa lama.
- PDF final: 110 halaman, 0 galat field (`Error!`/`Bookmark not defined`), 4 caption baru terdeteksi, angka daftar gambar konsisten (3.3→30, 4.2→44, 4.3→47, 4.4→49 pada penomoran Word; caption jatuh di halaman 31/45/48/50 pada ekstraksi fitz, offset −1 konsisten dengan halaman muka yang tidak bernomor).
- Geometry audit keempat figur: 0 isu text-fit, 0 structural (crossing), 0 contrast.
- QA visual berulang pada render Word: Gambar 3.1, 3.3, 4.2, 4.3, 4.4 diperiksa per halaman; tidak ada node/edge bertumpuk, label terbaca pada ukuran cetak, caption menempel pada objek dan tidak terpisah halaman.

## 7. Catatan

- Angka pada Gambar 4.4 adalah ΔPDR 3 seed per kondisi; paragraf sebelumnya secara eksplisit menyebut dua kondisi negatif diperluas ke 10 seed (−3,21 pp dan −6,92 pp) pada Subbab 4.5.3. Penyajian keduanya terpisah, tidak dicampur.
- Tidak ada perubahan pada `code/` maupun `ws_results/`.
