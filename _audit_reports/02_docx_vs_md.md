# AUDIT 02 — Keselarasan draft DOCX dengan naskah Markdown (READ-ONLY)

**Tanggal audit:** 2026-11-25  
**Workspace:** `E:\paper-4\research`  
**Metode:** ekstraksi ZIP + `xml.etree.ElementTree` dari `word/document.xml`, `word/header*.xml`, `word/footer*.xml`, dan `word/_rels/document.xml.rels`; perbandingan paragraf/tabel setelah normalisasi markup Markdown. **Tidak ada file docx/md yang diubah.**

## 1. Ringkasan eksekutif

| Pasangan (DOCX ← MD) | Status | Alasan utama |
|---|---|---|
| `draft/per_bab/Bab 1.docx` ← `content_bab1_bab2_fixed.md` | **FRESH** | Seluruh judul 1.1–1.5 dan 33 paragraf prosa cocok (setelah sitasi `[@Key]` → `[n]`). 2 diagram tertanam. |
| `draft/per_bab/Bab 2.docx` ← `content_bab1_bab2_fixed.md` | **FRESH** (dengan artefak rumus) | Judul 2.1–2.6 lengkap; 3 tabel cocok data; 1 diagram tertanam. Rumus masih plain text dan sudah terdegradasi (`cdot`, `operatorname`, `ge 3`). |
| `draft/per_bab/Bab 3.docx` ← `bab3_draft.md` | **FRESH** (dengan artefak visual) | Judul 3.1–3.7 lengkap; 60 paragraf prosa cocok. Teks di dalam diagram Gambar 3.1 mengalami mojibake (`Î´=20 m`, `Â§3.1`). |
| `draft/per_bab/Bab 4.docx` ← `bab4_results.md` | **STALE — KRITIS** | Berhenti di 4.4. **Tidak ada sub-bab 4.5 maupun 4.7**. Masih memuat kalimat lama “Generalisasi ke seluruh densitas tidak dilakukan.” Seluruh data 10-seed dan angka kunci generalisasi hilang. |
| `draft/per_bab/Bab 5.docx` ← `bab5_draft.md` | **STALE — KRITIS** | Poin 4 masih versi lama dengan “generalisasi ke seluruh skenario tidak dilakukan”; 5.3 hanya 5 butir (md: 8); 5.4 hanya 4 butir (md: 5); tidak ada data C10/C13/p=0,3438. |
| `draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx` | **STALE — PALING KRITIS** | Hanya berisi front matter + **Bab I dan Bab II** + Daftar Pustaka. **Bab III, IV, V tidak ada sama sekali** (hanya disebut di Sistematika Bab I). Daftar Isi, Daftar Gambar/Tabel, dan pustaka juga versi lama. |

**Timestamp pendukung:** `bab4_results.md` diubah 25/11/2026 01.40 vs `Bab 4.docx` 22/11/2026 01.16; `bab5_draft.md` 25/11/2026 01.02 vs `Bab 5.docx` 20/11/2026 23.31; file gabungan 15/11/2026 06.09. `Bab 1/2/3.docx` (22/11) lebih tua dari md (23/11), tetapi **verifikasi isi menunjukkan substansi sudah cocok** — selisih waktu hanya menyangkut konversi sitasi/matematika, bukan konten baru.

---

## 2. Temuan per pasangan

### 2.1 Bab 1.docx ← content_bab1_bab2_fixed.md — FRESH

- Judul: `BAB I PENDAHULUAN`, `1.1 Latar Belakang`, `1.2 Rumusan Masalah`, `1.3 Tujuan Penelitian`, `1.4 Batasan Penelitian`, `1.5 Sistematika Penulisan` — sesuai md.
- 33 paragraf prosa (rumusan masalah, tujuan, batasan, sistematika) semuanya ditemukan di docx. Satu-satunya perbedaan: sitasi `[@Martin2015AquaSimNG]` menjadi `[7]` (sesuai mekanisme build, bukan stale).
- Tidak ada tabel (md Bab I juga tidak ada tabel).
- Gambar: `Gambar 1.1 Arsitektur UWSN` dan `Gambar 1.2 Masalah Void pada DBR` keduanya **benar-benar tertanam** sebagai shape DrawingML editabel (`w:drawing`, `docPr name="UWSNArchitecture"` dan `"VoidProblemDBR"`, 29 `w:txbxContent`), bukan raster. Tidak ada `word/media/`.
- Rumus: 0 `m:oMath`. Teks `Wilcoxon signed-rank`, `30 seed`, `95% CI` adalah plain run.
- Tidak ada Daftar Tabel / Daftar Gambar / Daftar Pustaka di docx ini (wajar untuk per-bab); nomor halaman ada via field `PAGE` di footer.

### 2.2 Bab 2.docx ← content_bab1_bab2_fixed.md — FRESH (artefak rumus)

- Judul lengkap: 2.1, 2.1.1, 2.1.2, 2.2, 2.3, 2.3.1–2.3.6, 2.4, 2.5, 2.6, 2.6.1–2.6.9 — sesuai md.
- 79 paragraf prosa: perbedaan yang terdeteksi hanya konversi sitasi `[@Key]` → `[n]`, penghapusan `**`/`$`, dan tanda kutip tipografis. Tidak ada kalimat baru di md yang hilang dari docx.
- 3 tabel nyata. Data sel cocok dengan md; perbedaan kosmetik: `**IDBR**` → `IDBR`, `$T_h$` → `T_h`, `"3D..."` → `“3D...”`.
- Gambar: `Gambar 2.1 Taksonomi Protokol Routing UWSN` tertanam sebagai 1 `w:drawing` editabel (`docPr name="RoutingTaxonomy"`, 17 `txbxContent`), tanpa media raster.
- Rumus: 0 `m:oMath`. Semua masih **plain text**, dan beberapa sudah rusak saat konversi:
  - md: `T_{hold} = 0.2 \cdot \bigl(...\bigr) + U(0, 0.005)` → docx: `T_{hold} = 0.2 cdot bigl(0.5 cdot (1 - progress) + 0.5 cdot (1 - eRatio)bigr) + U(0, 0.005)`
  - md: `$\ge 3$` → docx: `ge 3`; md: `$\operatorname{clamp}$` → docx: `operatorname{clamp}`.
  - `δ = 20 m`, `z = (W - μ) / ...`, Wilcoxon juga plain run.

### 2.3 Bab 3.docx ← bab3_draft.md — FRESH (artefak visual)

- Judul lengkap: 3.1, 3.2, 3.2.1–3.2.3, 3.3, 3.3.1–3.3.2, 3.4, 3.5, 3.6, 3.7, 3.7.1–3.7.3 — sesuai md.
- 60 paragraf prosa cocok setelah normalisasi; perbedaan hanya notasi matematika (`\delta` → `δ`, `\in` → `in`, `$p < 0,01$` → `p < 0,01`).
- Tidak ada tabel (sesuai md).
- Gambar: `Gambar 3.1 Alur Penelitian` tertanam sebagai 1 `w:drawing` editabel (`docPr name="AlurPenelitian"`, 8 `txbxContent`). Ada **1 `w:pict` tambahan**, tetapi itu hanya garis horizontal dekoratif `<v:rect style="width:0;height:1.5pt" ... o:hr="t"/>`, **bukan gambar**.
- **Masalah visual:** teks di dalam diagram terbaca sebagai `Design Lock(Î´=20 m, gate+trigger)` dan `Â§3.1 Alur Penelitian` — mojibake dari `δ` dan `§`. Teks di paragraf tubuh sudah benar (`δ = 20 m`).
- Rumus: 0 `m:oMath`; `δ = 20 m`, Wilcoxon, `p < 0,01` semua plain run.

### 2.4 Bab 4.docx ← bab4_results.md — STALE (kritis)

- **Struktur:** judul yang ada hanya `BAB IV HASIL DAN PEMBAHASAN`, `4.1`, `4.2` (+9 sub-judul skenario), `4.3`, `4.4`. **Tidak ada `4.5 Uji Generalisasi Topologi` dan tidak pula `4.7 Uji Generalisasi Topologi`.** Dokumen berhenti tepat setelah paragraf terakhir 4.4 (para #594).
- **Kalimat lama masih ada** di paragraf #592:
  > “Syarat K5 terpenuhi hanya dalam desain terkunci: margin progress 3D δ=20 m, gate dan trigger memakai tes progress yang sama secara bersamaan, 30 seed, dan biaya delay dilaporkan pada Tabel 4.3. **Generalisasi ke seluruh densitas tidak dilakukan.**”
  
  Md terbaru menggantinya dengan: “… uji generalisasi topologi pada Bab 4.5 bersifat deskriptif dan tidak dipakai untuk memperkuat klaim K5+.”
- **Seluruh isi 4.5.1–4.5.4 hilang.** Tidak ditemukan string: `108 run`, `18 kondisi`, `--transRange`, `--voidRadius`, `299e8b05`, `0,3590`, `0,3095`, `+4,94`, `5,956`, `6,953`, `2356`, `1684`, `16 dari 18`, `16/18`, `C10`, `C13`, `−3,21`/`3,21`, `−6,92`/`6,92`, `0,3438`, `10 seed`, `7 seed`, `indikasi penurunan`, `post-hoc`, `sign-test`, `14,22`, `21,70`.
- **Angka lama −9,86 pp / −13,40 pp:** **tidak ditemukan** di docx mana pun. Ini bukan berarti sudah diperbarui — sub-bab generalisasi memang tidak dimasukkan sama sekali.
- **Bagian yang masih cocok:** 9 tabel metrik skenario (4.2) dan 1 tabel perbandingan berpasangan (4.3, 27 baris data) **exact match** dengan tabel di md; paragraf 4.1, 4.3, dan tiga paragraf pertama 4.4 juga cocok.
- Gambar: 1 `w:drawing` editabel (`docPr name="PDRSkenario"`) dengan caption `Gambar 4.1 Packet Delivery Ratio per Skenario`. Gambar ini **ada di docx tetapi tidak disebut di `bab4_results.md`** (md tidak memuat caption/`![]` sama sekali); caption disuntikkan oleh build script.
- Rumus: 0 `m:oMath`. `z=(W-mu)/sqrt(var)` dan `δ=20 m` adalah plain run di paragraf #2 dan #592.

### 2.5 Bab 5.docx ← bab5_draft.md — STALE (kritis)

- Judul 5.1–5.4 dan `DAFTAR PUSTAKA` ada; namun isi sudah tertinggal.
- **Poin 4 (paragraf #6)** masih versi lama, berakhir dengan:
  > “… kurang kompetitif pada densitas tinggi tanpa void atau dengan void kecil; **generalisasi ke seluruh skenario tidak dilakukan.**”
  
  Md terbaru memuat tambahan: uji generalisasi 108 run/3 seed, 16 dari 18 kondisi, ΔPDR +4,94 pp, C10 Δ −3,21 pp, C13 Δ −6,92 pp, masing-masing 10 seed, sign-test p = 0,3438 > 0,01, dan “ini merupakan **indikasi**, bukan batas kerapuhan yang pasti, dan pemilihan kondisi bersifat *post-hoc*.” **Semua itu tidak ada di docx.**
- Frasa **“batas kerapuhan” memang tidak muncul** di docx, tetapi penggantinya juga belum diisikan; yang tertinggal justru kalimat lama “generalisasi ke seluruh skenario tidak dilakukan”.
- **5.3 Keterbatasan:** docx hanya **5 butir**; md **8 butir**. Yang hilang:
  - `Uji Generalisasi Deskriptif` (3 seed → 10 seed pada dua kondisi, p = 0,3438, post-hoc),
  - `Indikasi Penurunan pada Kondisi Ekstrem` (C10/C13, 28 run tambahan, bias seleksi),
  - `Variasi Link-Loss` (`collision_flag` ≈ 0, tidak ada link-loss temporal).
  - Butir `Beban Lalu Lintas` di docx masih versi lama: berhenti di “… belum diuji.” Md sudah memuat `collision_flag=1 = 0 dari ~36–40 ribu CollisionCheck` dan `buku sakti §14`.
- **5.4 Saran:** docx **4 butir**, md **5 butir**. Butir md nomor 2 (pengujian C10/C13 sudah 10 seed → **pemilihan kondisi secara prespesifikasi**, bukan post-hoc) hilang. Butir 1 docx juga belum menyertakan “dan model *link-loss* nyata”. Butir 4 docx berakhir “… bukan tuning DASF saat ini”, sedangkan md memakai kalimat “arah ini lebih mendesak daripada mekanisme adaptif probabilistik penuh …”.
- **Artefak rumus:** poin 3 docx terbaca `Δtext{PDR} positif` (dari `$\Delta\text{PDR}$`). 0 `m:oMath`.
- Daftar Pustaka: **14 entri [1]–[14]**, sesuai `draft/references.json` — ini bagian yang sudah benar.
- Gambar: 0 `w:drawing`, 0 `w:pict`, 0 media.

### 2.6 Final gabungan — STALE paling kritis

- Isi `word/document.xml`: front matter (Lembar Persetujuan, Abstrak, Abstract, Kata Pengantar, Daftar Isi, Daftar Gambar, Daftar Tabel, Daftar Rumus) → **BAB I** → **BAB II** → **DAFTAR PUSTAKA**. **Tidak ada BAB III, BAB IV, BAB V** sama sekali. Kemunculan string `BAB III/IV/V` hanya di paragraf sistematika Bab I (para #144–146).
- Daftar Isi berhenti di `2.6 Positioning DASF15` dan `DAFTAR PUSTAKA18`; tidak ada entri Bab III–V. Field TOC (`TOC \o "1-3"`) dan 34 `PAGEREF` masih berbasis dokumen lama.
- Daftar Gambar hanya 3 entri (Gambar 1.1, 1.2, 2.1); Daftar Tabel hanya 2 entri (Tabel 2.1, 2.2); **Daftar Rumus kosong**. Tidak ada Gambar 3.1/4.1 dan tidak ada 10 tabel Bab IV.
- Daftar Pustaka memuat **20 entri [1]–[20]**, bukan 14 entri terverifikasi di `references.json`; sebagian DOI tampak fabrikasi/versi lama.
- Narasi lama masih ada di paragraf #425: “DASF menargetkan PDR … **di atas 90% pada skenario void**, sekaligus menjaga energi per paket sekitar **1,5 J** …” — klaim ini tidak ada di naskah md terkini.
- Tidak ada `0,3590`, `0,3095`, `16 dari 18`, `C10`, `C13`, `0,3438`, `Wilcoxon`, `δ`, `K5`, `1080`, `30 seed`, `Generalisasi`.
- Gambar: 4 `w:drawing`, semuanya raster `a:blip` → `word/media/image1.png`–`image4.png` (4 file PNG nyata). 2 tabel. 0 `m:oMath`.
- Nomor halaman: field `PAGE` ada di footer4/footer5 dan banyak `PAGEREF` di TOC; header/footer teks kosong.

---

## 3. Matriks angka kunci

| Indikator (sumber: md terbaru) | Bab 1 | Bab 2 | Bab 3 | Bab 4 | Bab 5 | Final |
|---|---|---|---|---|---|---|
| DASF 0,3590 vs DBR 0,3095 (+4,94 pp) | – | – | – | **TIDAK ADA** | **TIDAK ADA** | **TIDAK ADA** |
| DASF menang 16 dari 18 kondisi | – | – | – | **TIDAK ADA** | **TIDAK ADA** | **TIDAK ADA** |
| C10: Δ −3,21 pp, 10 seed | – | – | – | **TIDAK ADA** | **TIDAK ADA** | **TIDAK ADA** |
| C13: Δ −6,92 pp, 10 seed | – | – | – | **TIDAK ADA** | **TIDAK ADA** | **TIDAK ADA** |
| Sign-test p = 0,3438 | – | – | – | **TIDAK ADA** | **TIDAK ADA** | **TIDAK ADA** |
| Sub-bab `4.5 Uji Generalisasi Topologi` | – | – | – | **TIDAK ADA** (juga tidak `4.7`) | – | **TIDAK ADA** |
| “Generalisasi ke seluruh densitas tidak dilakukan.” | – | – | – | **MASIH ADA** (#592) | – | – |
| “generalisasi ke seluruh skenario tidak dilakukan” | – | – | – | – | **MASIH ADA** (#6) | – |
| “batas kerapuhan” | – | – | – | tidak ada | tidak ada | tidak ada |
| Angka lama −9,86 pp / −13,40 pp | tidak ada | tidak ada | tidak ada | **tidak ada** | tidak ada | tidak ada |
| Data tabel 4.1–4.3 (1080-run, 30 seed) | – | – | – | **COCOK** | sebagian (11 kombinasi, +716 ms) | **TIDAK ADA** |

---

## 4. Rumus / Equation (OMML)

| DOCX | `m:oMath` | `m:oMathPara` | Status rumus | Contoh temuan |
|---|---:|---:|---|---|
| Bab 1.docx | 0 | 0 | Plain text | `Wilcoxon signed-rank`, `30 seed`, `95% CI` |
| Bab 2.docx | 0 | 0 | Plain text (artefak LaTeX) | `T_{hold} = 0.2 cdot bigl(...)`, `operatorname{clamp}`, `ge 3`, `δ = 20 m`, `z = (W - μ) / ...` |
| Bab 3.docx | 0 | 0 | Plain text | `δ = 20 m`, `p < 0,01`; di dalam diagram: `Î´=20 m` (mojibake) |
| Bab 4.docx | 0 | 0 | Plain text | `z=(W-mu)/sqrt(var)`, `δ=20 m` |
| Bab 5.docx | 0 | 0 | Plain text (artefak) | `p < 0,01`, `δ = 20 m`, **`Δtext{PDR}`** |
| Final gabungan | 0 | 0 | Plain text / tidak ada | `Daftar Rumus` kosong; tidak ada simbol δ/Wilcoxon sama sekali |

**Kesimpulan:** tidak ada satu pun objek Office Math (`<m:oMath>`) di keenam docx. Seluruh persamaan berupa run teks biasa. Beberapa sudah kehilangan makna matematis (`cdot`, `operatorname`, `ge`, `Î´`, `Δtext{PDR}`).

---

## 5. Gambar / diagram

| DOCX | `w:drawing` | `w:pict` | `word/media` | Caption & identitas |
|---|---:|---:|---:|---|
| Bab 1.docx | 2 | 0 | 0 | `Gambar 1.1 Arsitektur UWSN` (`UWSNArchitecture`), `Gambar 1.2 Masalah Void pada DBR` (`VoidProblemDBR`) — editabel, 29 textbox |
| Bab 2.docx | 1 | 0 | 0 | `Gambar 2.1 Taksonomi Protokol Routing UWSN` (`RoutingTaxonomy`) — editabel, 17 textbox |
| Bab 3.docx | 1 | 1 | 0 | `Gambar 3.1 Alur Penelitian` (`AlurPenelitian`) — editabel, 8 textbox; `w:pict` = garis horizontal dekoratif, bukan gambar |
| Bab 4.docx | 1 | 0 | 0 | `Gambar 4.1 Packet Delivery Ratio per Skenario` (`PDRSkenario`) — editabel, 24 textbox; caption tidak ada di md |
| Bab 5.docx | 0 | 0 | 0 | Tidak ada gambar |
| Final gabungan | 4 | 0 | 4 | `image1.png`–`image4.png` (raster). Hanya Gambar 1.1/1.2/2.1 yang dicantumkan di Daftar Gambar; Gambar 3.1/4.1 tidak ada |

Catatan: folder `draft/gambar/` berisi sumber editabel `fig1_1`, `fig1_2`, `fig2_1`, `fig3_1`, `fig4_1` (JSON/XML/PNG); folder `draft/figures/` berisi PNG/SVG versi lain + logo. Kelima Gambar 1.1–4.1 **benar-benar tertanam** di docx per-bab yang bersangkutan. Shape per-bab berupa DrawingML vektor (`r:embed`/`a:blip` = 0), sedangkan file gabungan memakai raster PNG.

---

## 6. Elemen pendukung

| DOCX | Nomor halaman | Daftar Tabel | Daftar Gambar | Header/Footer | Daftar Pustaka |
|---|---|---|---|---|---|
| Bab 1.docx | Ada — field `PAGE` di footer2/4/5 | Tidak ada | Tidak ada | 3 header part (kosong), 5 footer part; `PAGE` aktif | Tidak ada |
| Bab 2.docx | Ada — `PAGE` | Tidak ada | Tidak ada | Sama seperti Bab 1 | Tidak ada |
| Bab 3.docx | Ada — `PAGE` | Tidak ada | Tidak ada | Sama seperti Bab 1 | Tidak ada |
| Bab 4.docx | Ada — `PAGE` | Tidak ada | Tidak ada | Sama seperti Bab 1 | Tidak ada |
| Bab 5.docx | Ada — `PAGE` | Tidak ada | Tidak ada | Sama seperti Bab 1 | **Ada, 14 entri [1]–[14]** (sesuai `references.json`) |
| Final gabungan | Ada — `PAGE` + 34 `PAGEREF` | Ada, tapi hanya Tabel 2.1–2.2 | Ada, tapi hanya Gambar 1.1–2.1 | Header kosong; footer ber-`PAGE`; TOC field sudah usang | **Ada, 20 entri [1]–[20]** (tidak sesuai 14 entri terverifikasi) |

`Daftar Rumus` hanya ada di file gabungan dan **kosong**.

---

## 7. Lima prioritas perbaikan tertinggi

1. **Regenerate `Bab 4.docx` dari `bab4_results.md` (25/11).** Wajib memuat 4.5.1–4.5.4 lengkap; hapus kalimat “Generalisasi ke seluruh densitas tidak dilakukan.”; verifikasi hadirnya `0,3590/0,3095/+4,94 pp`, `16 dari 18`, `5,956/6,953 J`, `2356/1684 ms`, C10 `−3,21 pp`, C13 `−6,92 pp`, `p=0,3438`, `10 seed`/`+7 seed`, `post-hoc`, dan “indikasi penurunan”. Pastikan 10 tabel lama tetap exact match.
2. **Regenerate `Bab 5.docx` dari `bab5_draft.md` (25/11).** Perbarui poin 4, lengkapi 5.3 menjadi 8 butir (tambah Uji Generalisasi Deskriptif, Indikasi Penurunan pada Kondisi Ekstrem, Variasi Link-Loss; perbarui butir Beban Lalu Lintas dengan `collision_flag=1 = 0` dan `buku sakti §14`), dan 5.4 menjadi 5 butir dengan pemilihan kondisi prespesifikasi. Perbaiki artefak `Δtext{PDR}` → ΔPDR (atau OMML).
3. **Bangun ulang file gabungan `202310370311484_Bambang Adhi Nurbiyanto.docx` dari kelima docx per-bab yang sudah diperbarui.** Saat ini Bab III–V tidak ada; TOC, Daftar Gambar (baru 3), Daftar Tabel (baru 2), dan Daftar Pustaka (20 entri) harus diregenerasi. Buang narasi usang “PDR di atas 90% / energi ≈1,5 J” dan samakan pustaka ke 14 entri.
4. **Konversi semua persamaan ke Office Math (OMML) atau bersihkan artefak konversi.** 0 `m:oMath` di semua docx. Prioritaskan `cdot`/`operatorname`/`ge 3` (Bab 2), mojibake `Î´`/`Â§` di diagram Bab 3, dan `Δtext{PDR}` (Bab 5); pastikan δ, Wilcoxon, dan `z=(W−μ)/√var` terbaca benar.
5. **Lengkapi daftar tabel/gambar serta audit caption pasca-regenerasi.** Per-bab tidak punya Daftar Tabel/Gambar; file gabungan punya tetapi usang. Setelah regenerate, cek ulang 5 `w:drawing` target (1.1/1.2/2.1/3.1/4.1), pastikan caption cocok dengan md, dan Pastikan Gambar 4.1 yang hanya ada di docx mendapat referensi di naskah md bila memang dipertahankan.

---

## 8. Catatan metode & batasan

- Audit ini **hanya membaca** berkas; tidak ada penulisan ke `draft/`, hanya laporan ini di `_audit_reports/`.
- Normalisasi perbandingan: hapus `**`, `*`, backtick, `$`, sitasi `[@Key]`, leading numbering/bullet; ubah `\delta → δ`, `\times → ×`, dll.; whitespace dan tanda baca diabaikan untuk deteksi paragraf. Perbedaan yang tersisa di Bab 1–3 bersifat konversi, bukan konten.
- Tabel dibandingkan sel-per-sel setelah membuang baris separator `|---|` dan Markdown inline; tabel Bab IV **exact match**, tabel Bab II hanya beda bold/$T_h$/kutipan.
- Hitungan `w:drawing`, `w:pict`, `m:oMath`, `w:tbl`, dan field `PAGE` dilakukan pada semua part XML di dalam ZIP, bukan hanya `document.xml`.
- Audit tidak menilai kebenaran ilmiah angka di md; md diperlakukan sebagai sumber kebenaran sesuai instruksi.
