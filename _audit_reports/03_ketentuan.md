# AUDIT 03 — Ketentuan / Standar Penulisan yang Berlaku di Workspace (READ-ONLY)

**Tanggal audit:** 2026-11-25
**Workspace:** `E:\paper-4\research`
**Metode:** membaca seluruh dokumen ketentuan/panduan yang ditemukan; mengutip kalimat asli + lokasi `file:baris`. Untuk PDF yang tidak memiliki nomor baris stabil, lokasi dicantumkan sebagai `file (hal. N)` hasil ekstraksi teks. **Tidak ada file yang diubah selain laporan ini.**

## Sumber yang dibaca

| Sumber | Peran |
|---|---|
| `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt` | Kerangka wajib UMM + aturan format docx |
| `draft/pedoman-penulisan/data.txt` | Identitas penulis/pembimbing |
| `draft/pedoman-penulisan/contoh.pdf`, `contoh.docx` | Contoh laporan UMM (ilustrasi, bukan aturan eksplisit) |
| `buku-sakti-pedoman-penelitian-dasf.md` | Pedoman hidup protokol, isi Bab I–V, statistik, klaim |
| `ARAH_PENELITIAN_DASF.md` | Arah naskah, blueprint Bab 2, daftar "masalah minor" |
| `RENCANA_OPTIMASI_DASF.md` | Rencana P1/P2 + STOP GATE (bukan hasil) |
| `experiment/experiment_protocol_v2.md`, `experiment/metrics_and_statistics.md`, `experiment/reproducibility.md`, `experiment/experiment_protocol.md` | Rencana lama Phase 7 + standar visual/tabel (berbanner usang) |
| `REPRODUCE.md`, `comparator_gate_report.md`, `VERIFICATION_REPORT.md`, `RESEARCH_LOG.md`, `CLEANUP_REPORT.md` | Reproduksi, gate komparator, integritas sitasi |
| `draft/QA_REPORT.md`, `draft/DOCX_BUILD_REPORT.md`, `draft/gambar/DIAGRAM_QA_REPORT.md`, `draft/figures/README.txt` | Standar implementasi build/caption/diagram yang sudah dipakai |
| `draft/caption_styles.py`, `draft/verify_final.py`, `draft/tools/preprocess.py`, `bab4_from_matrix.py` | Aturan yang terkodekan dalam pipeline build |
| Draft md terbaru: `draft/content_bab1_bab2_fixed.md`, `draft/bab3_draft.md`, `draft/bab4_results.md`, `draft/bab5_draft.md` | Basis penilaian SUDAH/BELUM untuk naskah |
| `_audit_reports/02_docx_vs_md.md` | Status docx vs md (audit saudara, dibaca sebagai konteks) |

**Legenda status:** `[WAJIB]` = aturan eksplisit/berkata "wajib/harus"; `[SEBAIKNYA]` = anjuran internal/blueprint, bukan keharusan formal; `[SUDAH]` = terpenuhi di draft md terbaru atau dibuktikan PASS oleh laporan build/QA; `[BELUM]` = belum terpenuhi/bertentangan/tertinggal di artefak; `[TIDAK ADA]` = tidak ditemukan ketentuan eksplisit di workspace.

---

## 1. Format docx

### 1.1 Urutan bagian laporan — `[WAJIB][BELUM] (parsial di file gabungan)`

> "Kerangka Laporan Tugas Akhir:" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:1`

> "Cover / Halaman Judul / Lembar Persetujuan / Lembar Pengesahan / Lembar Pernyataan Keaslian / Abstrak / Abstract / Lembar Persembahan / Kata Pengantar / Daftar Isi / Daftar Gambar / Daftar Tabel / Daftar Rumus" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:3-15`

> "Bab I : Pendahuluan / Latar Belakang / Rumusan Masalah / Tujuan Penelitian / Batasan Penelitian / Jadwal Pengerjaan" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:16-21`

> "Bab II : Tinjauan Pustaka / Bab III : Metodologi Penelitian / Bab IV : Hasil dan Pembahasan / Bab V : Kesimpulan / Daftar Pustaka / Lampiran" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:22-27`

Status:
- `[SUDAH]` Bab I–V tersedia sebagai md: `content_bab1_bab2_fixed.md:1,63`, `bab3_draft.md:1`, `bab4_results.md:1`, `bab5_draft.md:1`.
- `[BELUM]` **Jadwal Pengerjaan** tidak ditemukan sebagai subbab; heading Bab I hanya 1.1–1.5 (`content_bab1_bab2_fixed.md:3,15,23,32,49`).
- `[BELUM]` **Lampiran** tidak ditemukan (pencarian `**/*lampiran*` tidak menghasilkan berkas). Catatan: tabel per-seed yang dijanjikan `buku-sakti...md:562` juga tidak tersedia sebagai lampiran.
- `[BELUM]` File gabungan `draft/final/...docx` masih memuat front matter + Bab I–II + Daftar Pustaka; **Bab III–V tidak ada**, TOC usang, Daftar Gambar/Tabel/Rumus usang, pustaka masih 20 entri — `_audit_reports/02_docx_vs_md.md:84-92`.
- `[SEBAIKNYA]` Contoh UMM 2023 mengurutkan Kata Pengantar sebelum Abstrak dan **tidak memuat Daftar Rumus** (`draft/pedoman-penulisan/contoh.pdf hal. 5,7,9,11-12`); tetap ikuti `kerangka...txt:3-15` karena itu yang berbentuk ketentuan tertulis.

### 1.2 Kertas, margin, font, spasi, heading — `[WAJIB][SUDAH] di per-bab docx`

> "Kertas Ukuran A4, 80 gram." — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:32`

> "Margin Kiri x atas x kanan x bawah (4 cm x 4 cm x 3 cm x 3 cm)" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:33`

> "Font Times New Roman ukuran 12, spasi 1,5, rata kanan kiri" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:34`

> "Penulisan “Bab” Ukuran 14 Bold Uppecase" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:35`

> "Penulisan “Sub Bab” Ukuran 12 Bold, space after paragraph digunakan hanya pada paragraph akhir sebelum sub bab baru." — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:36`

Bukti terpenuhi:
> "A4, margin kiri 4 cm, kanan 3 cm, atas 4 cm, bawah 3 cm." — `draft/DOCX_BUILD_REPORT.md:22`

> "Normal: Times New Roman 12 pt, spasi 1,5, rata kanan kiri, indent awal 1,25 cm ..." — `draft/DOCX_BUILD_REPORT.md:23`

> "Heading 1: Times New Roman 14 pt bold kapital; Heading 2: 12 pt bold; Heading 3: 12 pt bold italic." — `draft/DOCX_BUILD_REPORT.md:24`

> "Layout A4 & margin 4/3/4/3 | PASS" dan "Normal TNR 12, spasi 1,5, justify | PASS" — `draft/QA_REPORT.md:10-11`

`[BELUM/TIDAK DIVERIFIKASI]` Aturan "space after paragraph hanya pada paragraf akhir sebelum subbab baru" (`kerangka...txt:36`) **tidak muncul dalam laporan build/QA**; pemeriksaancepat `Bab 3.docx` menunjukkan `Normal.space_after = None`, jadi tidak ada bukti aturan ini diterapkan eksplisit.

### 1.3 Sisi bolak-balik — `[WAJIB][BELUM/TIDAK DIVERIFIKASI]`

> "Digunakan sisi halaman bolak balik" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:37`

Tidak ditemukan verifikasi `mirrorMargins`/`gutter` di `QA_REPORT.md`, `DOCX_BUILD_REPORT.md`, atau `verify_final.py`. Status: perlu dicek manual di Word.

### 1.4 Nomor halaman dan gaya penomoran — `[WAJIB][BELUM/INKONSISTEN]`

> "Penomoran halaman terletak di bagian bawah setiap halaman dengan posisi centre (tengah)" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:38`

> "Bagian awal dari laporan (mulai halaman judul hingga daftar rumus) ditulis dengan forman huruf “I”, bagian isi dari laporan (mulai dari Bab 1 hingga akhir laporan) ditulis dengan penomoran (1, 2, 3, dst)" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:39`

Bukti sebagian:
> "Nomor halaman Arabic di tengah bawah (`w:jc=center`, field `PAGE`), mulai dari 1." — `draft/DOCX_BUILD_REPORT.md:25`

> "Nomor halaman tengah bawah, start=1 | PASS | Field `PAGE` + `w:jc=center` di footer" — `draft/QA_REPORT.md:12`

> "# cek cover tdk bernomor, hal 2 = I, dst" — `draft/verify_final.py:45`

**Konflik internal:** `verify_final.py:45` mengharapkan awal Romawi (`I`, `II`, …), sedangkan `DOCX_BUILD_REPORT.md:25` dan `QA_REPORT.md:12` mencatat Arabic mulai 1 untuk per-bab. File gabungan hanya diverifikasi memiliki field `PAGE` + `PAGEREF` usang (`_audit_reports/02_docx_vs_md.md:93`). Status `[BELUM]`: gaya Romawi/Arab sesuai `kerangka...txt:39` belum terbukti pada artefak final.

### 1.5 Daftar Isi / Gambar / Tabel / Rumus — `[WAJIB][BELUM]`

> "Daftar Isi / Daftar Gambar / Daftar Tabel / Daftar Rumus" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:12-15`

> "Daftar Gambar hanya 3 entri (Gambar 1.1, 1.2, 2.1); Daftar Tabel hanya 2 entri (Tabel 2.1, 2.2); **Daftar Rumus kosong**. Tidak ada Gambar 3.1/4.1 dan tidak ada 10 tabel Bab IV." — `_audit_reports/02_docx_vs_md.md:88`

> "TOC field sudah usang" — `_audit_reports/02_docx_vs_md.md:87`

> "`Daftar Rumus` hanya ada di file gabungan dan **kosong**." — `_audit_reports/02_docx_vs_md.md:156`

Per-bab docx memang tidak memiliki daftar ini (`_audit_reports/02_docx_vs_md.md:149-153`) — wajar untuk per-bab, tetapi file gabungan wajib memilikinya dan harus diregenerasi.

### 1.6 Format sitasi & daftar pustaka — `[WAJIB][SUDAH] di md/per-bab, `[BELUM]` di file gabungan`

> "Semua matematika `$...$` dikonversi ke teks Unicode; sitasi `[@Key]` dikonversi ke nomor `[1]`–`[14]` sesuai urutan alphabetis daftar pustaka." — `draft/DOCX_BUILD_REPORT.md:18`

> "14 entri `[1]`–`[14]`, diambil langsung dari `draft/references.json` yang sudah terverifikasi." — `draft/DOCX_BUILD_REPORT.md:42`

> "Diurutkan alphabetis berdasarkan penulis pertama." — `draft/DOCX_BUILD_REPORT.md:43`

> "=== 7) REFERENSI IEEE ===" / "check(ieee_ok == 20, 'format IEEE (vol./in Proc.)' ...)" — `draft/verify_final.py:183,192`

> "Sitasi numerik [1]–[14] | PASS" — `draft/QA_REPORT.md:16`

> "Daftar Pustaka memuat **20 entri [1]–[20]**, bukan 14 entri terverifikasi di `references.json`" — `_audit_reports/02_docx_vs_md.md:89`

Kesimpulan: **tidak ditemukan ketentuan APA**. Format yang berlaku di workspace = **numbered/IEEE**, bukan `Author (Year)`; angka 20 di `verify_final.py` adalah artefak lama, jumlah final 14 entri terverifikasi. Aturan integritas:

> "Satu klaim = satu sumber primer **yang Anda punya PDF-nya** dan sudah dibuka halaman pertamanya." — `ARAH_PENELITIAN_DASF.md:256`

> "Tidak ada DOI yang tidak lolos `api.crossref.org`." — `ARAH_PENELITIAN_DASF.md:257`

> "Entri akhir: 14 sitasi, seluruhnya diverifikasi (14/14 VALID)." — `VERIFICATION_REPORT.md:6`

> "Seluruh sitasi aktif di content_bab1_bab2_fixed.md, bab3_draft.md, dan bab4_results.md memiliki entri di references.json ... Tidak ada DOI fabrikasi yang tersisa." — `VERIFICATION_REPORT.md:44`

Status `[SUDAH]` untuk md/per-bab; `[BELUM]` untuk file gabungan.

### 1.7 Jumlah halaman — `[TIDAK ADA KETENTUAN EKSPLISIT]`

> "Struktur final Bab 2 (target 10–12 halaman)" — `ARAH_PENELITIAN_DASF.md:345`

Ini target internal untuk Bab 2, **bukan** batas seluruh laporan. Tidak ada kalimat di `kerangka-pedoman-penulisan.txt`, `data.txt`, atau laporan QA yang menetapkan jumlah halaman minimal/maksimal. Contoh UMM berjumlah 22 PDF page (`contoh.pdf hal. 1-15` + Cover, dll.) — hanya ilustrasi, bukan aturan.

---

## 2. Penulisan rumus

### 2.1 Media persamaan (Equation Editor / Word Equation / LaTeX) — `[TIDAK ADA KETENTUAN EKSPLISIT]`

Tidak ditemukan kalimat yang mewajibkan Equation Editor, MS Word equation, atau LaTeX. Yang ada adalah **praktik pipeline**:

> "Semua matematika `$...$` dikonversi ke teks Unicode" — `draft/DOCX_BUILD_REPORT.md:18`

> "text = text.replace(r\"\\sqrt{\", \"√\").replace(\"$\", \"\").replace(\"\\\\\", \"\")" — `draft/tools/preprocess.py:24`

> "tidak ada satu pun objek Office Math (`<m:oMath>`) di keenam docx. Seluruh persamaan berupa run teks biasa." — `_audit_reports/02_docx_vs_md.md:126`

> "Konversi semua persamaan ke Office Math (OMML) atau bersihkan artefak konversi." — `_audit_reports/02_docx_vs_md.md:165`

Status: `[BELUM]` untuk kualitas — bukan karena melanggar aturan media, tetapi karena artefak konversi menghilangkan makna: `cdot`, `operatorname{clamp}`, `ge 3` (`_audit_reports/02_docx_vs_md.md:40-41`), `Î´=20 m` / `Â§3.1` di diagram (`:50`), `Δtext{PDR}` (`:80`).

### 2.2 Daftar Rumus & penomoran persamaan — `[WAJIB] untuk daftar; `[TIDAK ADA] untuk format nomor`

> "Daftar Rumus" — `draft/pedoman-penulisan/kerangka-pedoman-penulisan.txt:15`

> "`Daftar Rumus` hanya ada di file gabungan dan **kosong**." — `_audit_reports/02_docx_vs_md.md:156`

**Tidak ditemukan ketentuan eksplisit** tentang penomoran `(1)`, `Persamaan 2.1`, atau gaya nomor per bab. Jangan mengarang format; yang pasti hanya: Daftar Rumus harus ada dan tidak boleh kosong.

### 2.3 Gaya simbol δ, μ, σ, Δ — `[SEBAIKNYA][SUDAH] di md, `[BELUM]` di docx`

> "text = text.replace(r\"\\delta\", \"δ\").replace(r\"\\Delta\", \"Δ\").replace(r\"\\times\", \"×\")" — `draft/tools/preprocess.py:18`

> "text = text.replace(r\"\\neq\", \"≠\").replace(r\"\\mu\", \"μ\").replace(r\"\\sigma\", \"σ\")" — `draft/tools/preprocess.py:20`

Contoh pemakaian di naskah:
> "Desain final menggunakan **satu** margin progress 3D $\delta = 20$ m (`DASF_PROGRESS_MARGIN`)" — `draft/content_bab1_bab2_fixed.md:174`

> "dengan koreksi ikatan dan pendekatan normal $z = (W - \mu) / \sqrt{var}$." — `draft/content_bab1_bab2_fixed.md:223`

> "Koreksi pada skrip analisis `_pairstat.py` di mana statistik $z$ diperbaiki dari $\frac{W-\mu}{var}$ menjadi $\frac{W-\mu}{\sqrt{var}}$." — `draft/bab3_draft.md:52`

Status `[SUDAH]` di md; `[BELUM]` di docx karena `Î´`, `Â§`, `Δtext{PDR}` (`_audit_reports/02_docx_vs_md.md:50,80`).

### 2.4 Wilcoxon `z=(W−μ)/√var` — `[WAJIB][SUDAH] (dengan catatan konsistensi)`

> "**Bug alat statistik:** `_pairstat.py` sebelumnya memakai `z = (w - mu) / var`, bukan `/ sqrt(var)`. Semua nilai p yang dilaporkan sebelum perbaikan ini (mis. 0.946, 0.905, 0.856, 0.971) **invalid** dan jangan dipakai sebagai bukti. Sudah diperbaiki; angka di atas memakai versi benar." — `buku-sakti-pedoman-penelitian-dasf.md:745`

> "dengan koreksi ikatan dan pendekatan normal $z = (W - \mu) / \sqrt{var}$." — `draft/content_bab1_bab2_fixed.md:223`

> "Uji pasangan memakai Wilcoxon signed-rank dua arah dengan koreksi ikatan dan pendekatan normal z=(W-mu)/sqrt(var), tanpa koreksi kontinuitas." — `draft/bab4_results.md:7`

Status `[SUDAH]`: rumus sudah memakai `√var`, bukan `var`. `[SEBAIKNYA]`: samakan notasi ASCII di `bab4_results.md:7` dengan Unicode di `content_bab1_bab2_fixed.md:223` dan `bab3_draft.md:52` saat build docx.

### 2.5 Konsistensi notasi dengan kode — `[WAJIB][SUDAH] sebagian, `[BELUM]` sebagian`

> "Kode memakai **z negatif = lebih dalam** (permukaan `z = 0`). Naskah **wajib** memakai konvensi yang sama." — `buku-sakti-pedoman-penelitian-dasf.md:503`

> "Implementasi (`_progress.py`, backup `.preprogress`): `DASF_PROGRESS_MARGIN=20.0`; `CountProgressCandidates()` memakai margin; CHECK 1 gate, trigger `ProcessDataPacket`, `ClassifyVoid`, guard `return-to-greedy`, dan `SelectForwarder` semuanya memakai tes 3D yang sama." — `buku-sakti-pedoman-penelitian-dasf.md:757`

> "Desain final: margin progress 3D d=20 m; gate, trigger, ClassifyVoid, return-to-greedy, SelectForwarder memakai tes yang sama; hold depth-shaped; broadcast AquaSimBroadcastMac; cancellation ON; header 60 B; oracle-free." — `buku-sakti-pedoman-penelitian-dasf.md:817`

`[SUDAH]`: `draft/bab3_draft.md:14,40,44`, `draft/content_bab1_bab2_fixed.md:174-181`, `draft/bab4_results.md:134`.

`[BELUM]` — klaim lama masih hidup di Bab I:
> "3. Mengembangkan fallback forwarding adaptif dengan parameter sektor (sudut, radius, depth margin) yang menyesuaikan ukuran void terdeteksi." — `draft/content_bab1_bab2_fixed.md:29`

Padahal:
> "Hanya `halfSectorAngle` (filter sektor fallback) yang dipakai keputusan routing. Parameter `ForwardProbability` dan `DepthMargin` masih di-set untuk kompatibilitas struct, tetapi tidak dibaca oleh logika forwarding" — `draft/content_bab1_bab2_fixed.md:193`

> "Pilihan yang diambil: **(b)** turunkan klaim di naskah menjadi \"sudut sektor adaptif per kelas void\" saja. Jangan biarkan naskah menjanjikan yang tidak dijalankan kode." — `buku-sakti-pedoman-penelitian-dasf.md:400`

Juga `[BELUM]` di Bab II:
> "Gap 4: Energy-Aware Forwarding Suppression Tidak Terintegrasi. ... void kecil → probabilitas tinggi; void besar → probabilitas lebih rendah untuk hemat energi." — `draft/content_bab1_bab2_fixed.md:146`

> "Gap 5: Evaluasi Komprehensif Kurang." — `draft/content_bab1_bab2_fixed.md:148`

ARAH sudah memerintahkan:
> "Gap 4 (energi belum terpadu) & Gap 5 (evaluasi belum menyeluruh) | **Gabung** ke G1/G3 atau hapus" — `ARAH_PENELITIAN_DASF.md:385`

---

## 3. Gambar / diagram

### 3.1 Judul & caption `Gambar X.Y ...` — `[WAJIB][SUDAH] di docx per-bab, `[BELUM]` di md`

> "Caption terverifikasi di docx: - Bab 1: `Gambar 1.1 Arsitektur UWSN`, `Gambar 1.2 Masalah Void pada DBR` - Bab 2: `Gambar 2.1 Taksonomi Protokol Routing UWSN`" — `draft/DOCX_BUILD_REPORT.md:37-39`

> "Gambar 1.1 Arsitektur UWSN / Gambar 1.2 Masalah Void pada DBR / Gambar 2.1 Taksonomi Protokol Routing UWSN" — `draft/figures/README.txt:3-6`

> "if t.startswith('Gambar '): target = 'CaptionGambar' / elif t.startswith('Tabel '): target = 'CaptionTabel'" — `draft/caption_styles.py:40-43`

> "check(runs[0][0] is True, 'caption label bold: %r' % runs[0][1])" — `draft/verify_final.py:159`

Contoh lama: "Gambar 2.1 Jenis … fitur Haar" — `draft/pedoman-penulisan/contoh.pdf hal. 11`.

`[BELUM]`: caption Gambar 4.1 hanya disuntikkan build, tidak ada di md:
> "Gambar ini **ada di docx tetapi tidak disebut di `bab4_results.md`** (md tidak memuat caption/`![]` sama sekali); caption disuntikkan oleh build script." — `_audit_reports/02_docx_vs_md.md:63`

### 3.2 Sumber gambar — `[TIDAK ADA KETENTUAN EKSPLISIT]`

**Tidak ditemukan** aturan tertulis bahwa caption gambar/tabel harus diikuti baris `Sumber: ...`. Yang ada hanya kolom `Sumber` di dalam satu tabel (`draft/content_bab1_bab2_fixed.md:212`) dan kutipan ke PDF/paper di daftar pustaka (`VERIFICATION_REPORT.md:13-28`). Jangan mengklaim "wajib Sumber:" tanpa dasar.

### 3.3 Penomoran per bab — `[WAJIB][SUDAH] di per-bab`

> "Gambar 1.1 / 1.2 / 2.1 / 3.1 / 4.1" — `draft/DOCX_BUILD_REPORT.md:38-39`, `_audit_reports/02_docx_vs_md.md:134-137`

Pola `Gambar <bab>.<urutan>` konsisten dengan contoh (`contoh.pdf hal. 11`: `Gambar 2.1`, `Gambar 3.1`, `Gambar 4.1`). File gabungan belum mengikuti karena Daftar Gambar hanya 3 entri (`_audit_reports/02_docx_vs_md.md:88`).

### 3.4 Resolusi & format file — `[TIDAK ADA ATURAN TUNGGAL]; [SEBAIKNYA]`

> "| **Line Plot** ... | PDF, 300 DPI |" (dan 5 baris sejenis) — `experiment/metrics_and_statistics.md:163-168`

> "PNG di atas adalah sumber resolusi penuh (2125x1354) dengan tampilan yang sama." — `draft/figures/README.txt:9-11`

> "fig*.png (200 dpi, 1102×630 px) → referensi cepat" — `draft/gambar/DIAGRAM_QA_REPORT.md:36`

> "3 file `fig*.png`: 1102 × 630 px @ 200 dpi" — `draft/gambar/DIAGRAM_QA_REPORT.md:90`

Catatan: `metrics_and_statistics.md:3` berbanner "**rencana lama (2026-10-28) ... bukan protokol final**", jadi 300 DPI bukan standar final. Tidak ada ketentuan eksplisit "format yang diterima" dari fakultas; praktik workspace: PNG/SVG sebagai sumber, XML `<w:drawing>`/`wps:wsp` editabel yang disisipkan ke docx, plus JSON audit (`draft/gambar/DIAGRAM_QA_REPORT.md:32-40`).

### 3.5 Diagram arsitektur / topologi / flowchart — `[SEBAIKNYA] (blueprint internal)[SUDAH] di docx, `[BELUM]` di naskah md`

> "- 2.1.1 Arsitektur & karakteristik kanal akustik (1 paragraf + Gambar 1.1 yang sudah ada)" — `ARAH_PENELITIAN_DASF.md:348`

> "2.5.2 Posisi DASF: 1 paragraf + **1 gambar arsitektur** (state machine 2 mode) yang merujuk balik ke G1–G3" — `ARAH_PENELITIAN_DASF.md:373`

> "2.6 Kerangka Pemikiran (±0,5 hal) - 1 diagram alur: masalah → mekanisme yang dipilih → parameter → metrik → eksperimen." — `ARAH_PENELITIAN_DASF.md:376-377`

> "Bab 1 = 2 `w:drawing` ... Bab 2 = 1 `w:drawing` ... Bab 3 = 1 `w:drawing` ... Bab 4 = 1 `w:drawing`" — `_audit_reports/02_docx_vs_md.md:134-137`

`[BELUM]`: teks naskah tidak mengaitkan Gambar 1.1/1.2 ke rumusan masalah — masalah minor lama masih terbuka:
> "Gambar 1.1 & 1.2 hanya caption, tidak ada penjelasan yang mengaitkan ke rumusan masalah." — `ARAH_PENELITIAN_DASF.md:222`

`[BELUM]`: Gambar 3.1 mengalami mojibake di docx:
> "teks di dalam diagram terbaca sebagai `Design Lock(Î´=20 m, gate+trigger)` dan `Â§3.1 Alur Penelitian`" — `_audit_reports/02_docx_vs_md.md:50`

---

## 4. Tabel

### 4.1 Caption & penomoran `Tabel X.Y ...` — `[WAJIB][SEBAIKNYA][SUDAH] sebagian`

> "Tabel 4.3. Perbandingan berpasangan DASF terhadap baseline (30 seed)." — `draft/bab4_results.md:98`

> "Tabel nyata | PASS | Bab 2 = 3 tabel; Bab 4 = 10 tabel" — `draft/QA_REPORT.md:14`

> "elif t.startswith('Tabel '): target = 'CaptionTabel'" — `draft/caption_styles.py:42-43`

> "Tabel 1 Penelitian terdahulu / Tabel 2 Perbandingan hasil ..." — `draft/pedoman-penulisan/contoh.pdf hal. 12`

`[BELUM]`: 9 tabel metrik di `bab4_results.md:15-92` **tanpa caption `Tabel 4.1`/`4.2`**; hanya Tabel 4.3 yang berkaption. File gabungan Daftar Tabel juga baru 2 entri (`_audit_reports/02_docx_vs_md.md:88`).

### 4.2 Header, sumber, format sel — `[TIDAK ADA KETENTUAN EKSPLISIT]`

**Tidak ditemukan** aturan tertulis tentang header tebal, baris `Sumber:` di bawah tabel, atau format angka per sel di pedoman UMM. Yang ada hanya praktik tabel nyata (`QA_REPORT.md:14`) dan standar rencana lama:

> "## TABLE STANDARDS (LaTeX)" — `experiment/metrics_and_statistics.md:179`

> "**Format:** Mean ± 95% CI (n=30)" — `experiment/metrics_and_statistics.md:190`

> "**Significance:** Letters (a,b,c) untuk grouping Tukey/Dunn" — `experiment/metrics_and_statistics.md:191`

Normatif final yang masih berlaku ada di buku sakti, bukan di dokumen LaTeX lama (lihat 4.3).

### 4.3 Tabel statistik — `[WAJIB][SUDAH] sebagian, `[BELUM]` sebagian`

> "- Laporkan **rata-rata ± 95 % CI** dari 30 seed. Jangan hanya rata-rata." — `buku-sakti-pedoman-penelitian-dasf.md:559`

> "- Uji beda: **Wilcoxon signed-rank** berpasangan per seed (bukan t-test; distribusi PDR tidak normal)." — `buku-sakti-pedoman-penelitian-dasf.md:560`

> "- Laporkan **effect size** (selisih persentase absolut), bukan hanya p-value." — `buku-sakti-pedoman-penelitian-dasf.md:561`

> "- Sertakan **tabel per-seed** di lampiran; penguji berhak meminta." — `buku-sakti-pedoman-penelitian-dasf.md:562`

`[SUDAH]`: CI 95% ada di 9 tabel skenario (`bab4_results.md:15-92`), ΔPDR ada di `bab4_results.md:100-128`, Wilcoxon di `:7,96`.
`[BELUM]`: pengakuan sendiri:
> "**Catatan batas statistik:** 27 uji Wilcoxon berpasangan belum dikoreksi untuk multiple comparisons; ambang p<0,01 dipakai sebagai gate konservatif, dan effect size belum dilaporkan pada tabel." — `draft/bab4_results.md:9`

`[BELUM]`: tabel per-seed/lampiran tidak ditemukan (lihat 1.1).

---

## 5. Bab per bab

### 5.1 Bab I — `[WAJIB][SUDAH] sebagian, `[BELUM]` sebagian`

`[SUDAH]`: Latar Belakang, Rumusan Masalah, Tujuan, Batasan, Sistematika — `content_bab1_bab2_fixed.md:3,15,23,32,49`.
`[BELUM]`: Jadwal Pengerjaan (`kerangka...txt:21`) tidak ada.
`[BELUM]`: tujuan butir 3 masih menjanjikan adaptasi radius/depth margin (`:29`), bertentangan dengan `:193` dan `buku-sakti...md:400`.

### 5.2 Bab II — `[WAJIB][SUDAH] sebagian, `[BELUM]` sebagian`

Aturan level detail:
> "| **L3** — detail penuh (aturan, `T_h`, pseudocode, parameter) | DBR, DASF | 2 subbab penuh |" — `buku-sakti-pedoman-penelitian-dasf.md:600`

> "| **L2** — satu paragraf + persamaan kunci | VBF, VBVA, EEDBR | 1 paragraf masing-masing |" — `buku-sakti-pedoman-penelitian-dasf.md:601`

> "| **L1** — satu baris tabel | sisanya (dibahas sebagai \"dipertimbangkan lalu dikeluarkan\") | 1 tabel + 1 paragraf alasan |" — `buku-sakti-pedoman-penelitian-dasf.md:602`

`[SUDAH]`: DBR L3 (`content_bab1_bab2_fixed.md:90-92`), DASF L3 (`:150-251`), EEDBR satu paragraf (`:94-96`), tabel pengeluaran komparator (`:110-123`).
`[BELUM]`: VBF/VBVA tidak memperoleh paragraf L2 + persamaan kunci; VBF hanya satu baris di `:81`, VBVA hanya di `:121,219`. VBVA sudah dikeluarkan karena gate runtime (`bab3_draft.md:69`), jadi perlakuan finalnya wajar, tetapi aturan `:601` tetap tidak terpenuhi persis.
`[BELUM]`: Gap 4/Gap 5 masih ada (`:146,148`) padahal `ARAH_PENELITIAN_DASF.md:385` memerintahkan gabung/hapus.
`[BELUM]`: subbab 2.3.5 "Hybrid Lainnya" masih ada (`:106`) padahal `ARAH_PENELITIAN_DASF.md:383` memerintahkan hapus.
`[BELUM]`: "tiga lapisan kedalaman" tanpa rujukan (`:71`) — masalah minor `ARAH_PENELITIAN_DASF.md:221` masih terbuka.

### 5.3 Bab III (metode) — `[WAJIB][SUDAH] sebagian, `[BELUM] sebagian`

Peta isi wajib:
> "| **Bab 3** | Desain DASF: dua level, deteksi void, sektor, `T_h`, header, metrik, batasan | §3, §6, §8 dokumen ini |" — `buku-sakti-pedoman-penelitian-dasf.md:612`

> "## 8. Batasan & Ancaman Validitas (harus ditulis di Bab 3)" — `buku-sakti-pedoman-penelitian-dasf.md:575`

> "Tiga pembatalan itu **wajib ditulis di Bab 3** sebagai kalimat eksplisit." — `buku-sakti-pedoman-penelitian-dasf.md:431`

> "Ini **bug instrumen**, bukan desain. Wajib dicatat di Bab 3 sebagai temuan, bukan sebagai keunggulan DASF." — `buku-sakti-pedoman-penelitian-dasf.md:103`

> "Ini wajib disebut di Bab 3 kalau ada yang menanyakan angka lamanya." — `buku-sakti-pedoman-penelitian-dasf.md:81`

`[SUDAH]`: dua level `bab3_draft.md:35-37`; δ=20 m & konsistensi tes `:40`; header 60 B `:43`; oracle-free `:44`; bug paket/EEDBR/statistik `:46-52`; ide gagal `:54-61`; komparator & VBVA gate `:63-71`; metrik `:75-81`; validitas `:91-95`.
`[BELUM]`: **rumus `T_h` fallback tidak ditulis eksplisit di Bab III**. Di Bab III hanya:
> "**Holding Time**: Tetap berbasis bentuk kedalaman (*depth-shaped*) bahkan pada mode pemulihan, namun ditambahkan suku energi sisa ..." — `draft/bab3_draft.md:41`

Padahal rumusnya tersedia dan dipakai di Bab II:
> "T_{hold} = 0.2 · (0.5 · (1 − progress) + 0.5 · (1 − eRatio)) + U(0, 0.005)" — `draft/content_bab1_bab2_fixed.md:198-201`; sumber asli `buku-sakti-pedoman-penelitian-dasf.md:360-365`.

`[BELUM]`: ablasi yang dinyatakan wajib tidak tampil sebagai tabel/subbab tersendiri:
> "## 7.2 Ablation yang wajib ada (bukan opsional)" — `buku-sakti-pedoman-penelitian-dasf.md:549`

> "| Pemulihan ON/OFF | `--noFallback` | apakah Level 2 layak biayanya |" — `buku-sakti-pedoman-penelitian-dasf.md:553`

> "| Filter sektor ON/OFF | parameter kompilasi | apakah sektor menambah PDR |" — `buku-sakti-pedoman-penelitian-dasf.md:554`

> "| Ambang tetangga void (3 vs 0) | ubah `DASF_VOID_MIN_NEIGHBOURS` | apakah gate bekerja (§11.2) |" — `buku-sakti-pedoman-penelitian-dasf.md:555`

Bab III hanya mendokumentasikan ide yang ditolak (`bab3_draft.md:54-61`), bukan ketiga ablasi di atas secara eksplisit.

`[BELUM/SEBAIKNYA]`: batasan "statis, tanpa arus" dan jawaban penguji di `buku-sakti...md:581-590` belum dinyatakan dengan kalimat "mobilitas adalah pekerjaan lanjutan" di Bab III (baru di Bab V `bab5_draft.md:37`).

### 5.4 Bab IV (hasil) — `[WAJIB][SUDAH] sebagian, `[BELUM] sebagian`

> "| **Bab 4** | Hasil: perbandingan 5 protokol, ablation, statistik | hasil run, **bukan** dokumen ini |" — `buku-sakti-pedoman-penelitian-dasf.md:613`

Final mengikat:
> "Klaim K5 **hanya** boleh dipakai dengan batas di atas (δ=20 m, gate+trigger bersamaan, 30 seed, p<0,01, ΔPDR positif, dan trade-off delay dilaporkan)." — `buku-sakti-pedoman-penelitian-dasf.md:285`

> "K5 hanya dipakai pada 11 kombinasi signifikan (p<0,01 dan ?PDR positif), dengan biaya delay hingga +716 ms pada SPARSE/LARGE_VOID melawan VBF." — `buku-sakti-pedoman-penelitian-dasf.md:815`

> "VBVA dikecualikan karena gate runtime gagal, bukan karena kalah metrik." — `buku-sakti-pedoman-penelitian-dasf.md:816`

`[SUDAH]`: 1080 run & 30 seed `bab4_results.md:5`; provenance & alasan VBVA `:6`; 95% CI/Wilcoxon `:7`; 11 kombinasi `:132`; batas klaim `:134-138`; delay +716 ms `:138`; uji generalisasi deskriptif `:140-177`.
`[BELUM]`: effect size formal & tabel per-seed (lihat 4.3); 27 uji belum dikoreksi multiple comparisons (`bab4_results.md:9`).
`[BELUM]` di artefak: `Bab 4.docx` berhenti di 4.4, tidak memuat 4.5 (`_audit_reports/02_docx_vs_md.md:53-61`).

`[BELUM/BAHAYA]` generator masih akan menimpa perbaikan md:
> "L.append('Syarat K5 terpenuhi hanya dalam desain terkunci: ... **Generalisasi ke seluruh densitas tidak dilakukan.**')" — `bab4_from_matrix.py:105`

### 5.5 Bab V — `[WAJIB][SUDAH] di md, `[BELUM]` di docx`

> "| **Bab 5** | Kesimpulan yang **hanya** berisi apa yang terukur | Bab 4 |" — `buku-sakti-pedoman-penelitian-dasf.md:614`

> "Kesimpulankeras: ... Jangan menambah mekanisme baru tanpa ukuran 10 seed dulu." — `buku-sakti-pedoman-penelitian-dasf.md:254` (konteks keputusan desain)

`[SUDAH]`: `bab5_draft.md:9-12` membatasi klaim pada 11 kombinasi, mengungkap delay +716 ms, menyatakan broadcast MAC, dan `:10,30-32` memperlakukan C10/C13 sebagai indikasi deskriptif post-hoc (bukan "batas kerapuhan").
`[BELUM]`: `Bab 5.docx` masih memuat kalimat lama "generalisasi ke seluruh skenario tidak dilakukan" dan 5.3/5.4 belum diperbarui (`_audit_reports/02_docx_vs_md.md:66-81`).

---

## 6. Instruksi dosen/pembimbing & catatan terbuka

### 6.1 Identitas pembimbing — `[TIDAK ADA INSTRUKSI]`

> "Dosen Pembimbing: Zamah Sari, S.T., M.T." — `draft/pedoman-penulisan/data.txt:8`

> "NIM: 202310370311484 / Nama: Bambang Adhi Nurbiyanto" — `draft/pedoman-penulisan/data.txt:5-6`

**Tidak ditemukan** catatan/instruksi tertulis dari dosen pembimbing di workspace selain identitas di atas. Judul TA di `data.txt:13` masih `-`.

### 6.2 "Reviewer minor" — `[BELUM] tidak dirinci`

> "Perubahan tersisa hanya perbaikan dokumentasi sesuai temuan reviewer minor." — `buku-sakti-pedoman-penelitian-dasf.md:819`

Daftar rinci "reviewer minor" **tidak ditemukan** di workspace. Satu-satunya daftar eksplisit yang sejenis:

> "### 4.5 Masalah minor" — `ARAH_PENELITIAN_DASF.md:217`

| Masalah minor (kutipan asli) | Lokasi | Status |
|---|---|---|
| "Tidak ada gaya Heading yang konsisten (semua paragraf `Normal`) → TOC/numbering rawan geser saat edit." | `ARAH_PENELITIAN_DASF.md:219` | `[SUDAH]` — Heading 1/2/3 dipakai; `QA_REPORT.md:11`; `verify_final.py:219-221` |
| "Satuan/format angka campur (koma vs titik desimal)." | `ARAH_PENELITIAN_DASF.md:220` | `[BELUM sebagian]` — Bab 3 memakai titik (`bab3_draft.md:11,29`), Bab 4/5 memakai koma (`bab4_results.md:17`, `bab5_draft.md:10`) |
| "2.1.1 menyebut \"tiga lapisan kedalaman\" tanpa rujukan." | `ARAH_PENELITIAN_DASF.md:221` | `[BELUM]` — `content_bab1_bab2_fixed.md:71` masih tanpa sitasi |
| "Gambar 1.1 & 1.2 hanya caption, tidak ada penjelasan yang mengaitkan ke rumusan masalah." | `ARAH_PENELITIAN_DASF.md:222` | `[BELUM]` — lihat 3.5 |

### 6.3 Koreksi draft lama yang sudah dan belum — `[SEBAIKNYA]/[BELUM]`

> "| Densitas 46/91/136 vs draft lama | draft menulis angka lain | samakan ke §5.1 |" — `buku-sakti-pedoman-penelitian-dasf.md:620`

> "| `SMALL_VOID` 80 m | draft lama menulis 150 m | samakan ke §5.2 |" — `buku-sakti-pedoman-penelitian-dasf.md:621`

> "| Energi 2.0/0.75 W | tidak sesuai kode | 0.660/0.395 W |" — `buku-sakti-pedoman-penelitian-dasf.md:622`

> "| Klaim unicast | tidak ada unicast MAC | hapus |" — `buku-sakti-pedoman-penelitian-dasf.md:626`

> "| §2.6 menjanjikan `p` & `depthMargin` adaptif | tidak dipakai keputusan | §3.6 pilihan (a) atau (b) |" — `buku-sakti-pedoman-penelitian-dasf.md:627`

Status `[SUDAH]` untuk 46/91/136, SMALL 80 m, dan unicast (`bab3_draft.md:18-26,95`; `bab4_results.md:138`; `bab5_draft.md:12`). Nilai 0.660/0.395 W **tidak ditemukan** di md terbaru (Bab III hanya mencatat metrik energi, `bab3_draft.md:81`), jadi `[TIDAK DIVERIFIKASI]` di naskah — perlu dicek kembali apakah akan dicantumkan. Janji adaptif `p`/`depthMargin` sudah diturunkan di `:193`, tetapi masih bertahan di Bab I `:29` (lihat 2.5).

### 6.4 Rencana optimasi P1/P2 — `[BELUM] dan dilarang jadi klaim`

> "**Status:** **RENCANA. Belum ada kode yang diubah. Belum ada simulasi yang dijalankan.**" — `RENCANA_OPTIMASI_DASF.md:4`

> "**STOP — kirim ringkasan ke user. Dilarang lanjut ke 10 seed tanpa instruksi.**" — `RENCANA_OPTIMASI_DASF.md:123`

> "Pada 3 seed, p-value **hanya deskriptif**; tidak boleh dipakai untuk klaim signifikansi." — `RENCANA_OPTIMASI_DASF.md:151`

`[WAJIB]`: jangan memasukkan hasil P1/P2 ke Bab IV/V sebelum STOP GATE dilalui; status md saat ini sudah sesuai (tidak ada angka P1/P2 di draft).

### 6.5 Built artefact vs md — `[BELUM] prioritas tertinggi`

> "Regenerate `Bab 4.docx` dari `bab4_results.md` (25/11)." — `_audit_reports/02_docx_vs_md.md:162`

> "Regenerate `Bab 5.docx` dari `bab5_draft.md` (25/11)." — `_audit_reports/02_docx_vs_md.md:163`

> "Bangun ulang file gabungan `202310370311484_Bambang Adhi Nurbiyanto.docx` dari kelima docx per-bab yang sudah diperbarui." — `_audit_reports/02_docx_vs_md.md:164`

> "Konversi semua persamaan ke Office Math (OMML) atau bersihkan artefak konversi." — `_audit_reports/02_docx_vs_md.md:165`

> "Lengkapi daftar tabel/gambar serta audit caption pasca-regenerasi." — `_audit_reports/02_docx_vs_md.md:166`

---

## 7. Ringkasan 10 item WAJIB paling krusial

| # | WAJIB (dengan sumber) | Status di md/docx |
|---|---|---|
| 1 | Bab III–V dan Daftar Pustaka 14 entri hadir di **file gabungan**, bukan hanya per-bab (`kerangka...txt:22-26`; `_audit_reports/02_docx_vs_md.md:84-92`) | `[BELUM]` — final docx baru Bab I–II, pustaka 20 entri |
| 2 | Daftar Isi/Gambar/Tabel/**Rumus** lengkap dan tidak usang (`kerangka...txt:12-15`; audit `:87-88,156`) | `[BELUM]` — Daftar Rumus kosong; Gambar/Tabel baru 3/2 entri |
| 3 | Margin 4/4/3/3, TNR 12, spasi 1,5, justify; Heading Bab 14 bold kapital, subbab 12 bold (`kerangka...txt:32-36`) | `[SUDAH]` di per-bab (`QA_REPORT.md:10-11`, `DOCX_BUILD_REPORT.md:22-24`) |
| 4 | Penomoran halaman tengah bawah + Romawi untuk depan, Arab untuk isi (`kerangka...txt:38-39`) | `[BELUM/INKONSISTEN]` — `DOCX_BUILD_REPORT.md:25` vs `verify_final.py:45` |
| 5 | Sitasi numeric `[1]`–`[14]` berurutan alphabetis, format IEEE, DOI terverifikasi (`DOCX_BUILD_REPORT.md:18,42-43`; `verify_final.py:183-192`; `VERIFICATION_REPORT.md:6,44`) | `[SUDAH]` di md/per-bab; `[BELUM]` di file gabungan |
| 6 | Wilcoxon wajib `z=(W−μ)/√var`; semua p lama dengan `/var` invalid (`buku-sakti...md:745`) | `[SUDAH]` di md (`content...:223`, `bab3:52`, `bab4:7`); `[BELUM]` kerapian notasi/artefak di docx |
| 7 | Satu klaim = satu bukti; naskah tidak boleh menjanjikan `p`/`depthMargin` adaptif (`buku-sakti...md:23,400`; `content...:193`) | `[BELUM]` — Bab I `:29` dan Gap 4 `:146` masih menjanjikan |
| 8 | Bab III wajib memuat `T_h` eksplisit, tiga ablasi ON/OFF, bug instrumen, dan batasan validitas (`buku-sakti...md:360-365,549-555,575`) | `[BELUM sebagian]` — bug & batasan ada (`bab3:46-52,91-95`), `T_h` dan tabel ablasi tidak ada |
| 9 | Bab IV wajib mean ± 95% CI + Wilcoxon + effect size + tabel per-seed (`buku-sakti...md:559-562`) | `[SUDAH sebagian]` — CI/Wilcoxon/ΔPDR ada; effect size & lampiran per-seed `[BELUM]` (`bab4:9`) |
| 10 | Caption `Gambar X.Y`/`Tabel X.Y`, kelima diagram tertanam, Daftar Gambar/Tabel sesuai (`DOCX_BUILD_REPORT.md:37-39`; `caption_styles.py:40-43`; audit `:134-139`) | `[BELUM]` — md tidak memuat caption 1.x–4.x; Gambar 3.1 mojibake; Daftar Gambar/Tabel usang |

**Catatan penutup:** tidak ditemukan ketentuan eksplisit untuk (a) jumlah halaman total, (b) pemakaian wajib Equation Editor/MS Word equation/LaTeX, (c) penomoran persamaan, (d) baris `Sumber:` wajib di caption, (e) format file gambar yang "diterima" secara formal, (f) aturan APA, dan (g) instruksi tertulis dosen pembimbing selain identitas di `data.txt:8`. Semua item tersebut sengaja dinyatakan "tidak ditemukan ketentuan eksplisit" dan tidak diarang-ang.
