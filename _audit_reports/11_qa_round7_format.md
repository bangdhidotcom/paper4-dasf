# QA Putaran 7 — Perapian Format DOCX/PDF Akhir

Tanggal: 2026-11-28  
Proyek: paper-4/DASF  
Lingkup: revisi format dan kejelasan naskah tanpa eksperimen/simulasi baru dan tanpa mengubah angka final terverifikasi.

## 1. Pipeline

Pipeline dijalankan ulang secara berurutan:

1. `python rebuild_all_per_bab.py`
2. `python build_combined.py`
3. `python polish_docx.py`
4. `powershell -NoProfile -ExecutionPolicy Bypass -File finalize_word.ps1`

Log polish terakhir:

- `CAPTIONS FOUND: {'Gambar': 6, 'Tabel': 15, 'Rumus': 7}`
- `TOC styles normalized [('TOC1', 1), ..., ('TOC9', 9)]`
- `NUMBERING blocks 50 paragraphs retagged 144`
- `TABLE borders applied to 17 tables`
- `CHAPTER page breaks added 7`
- `CENTER tables 17 captions 28`
- `MATH blank paragraphs added 14`
- `CAPTION-OBJECT blank gaps removed 22`
- `TABLE widths scaled 17`
- `TABLE styled 12pt 17 runs 6211`
- `DAFTAR runs normalized 112 TOC styles 9`
- `COLON AUDIT prose colons 4` (dua potongan kode C++ `std::min`/`std::sqrt`, bukan prosa)

Log finalisasi terakhir:

- `DAFTAR_FIXED=31`
- `TABLE_FONTS_FIXED=17`
- `PAGES=106`
- `TOC=1`

`DAFTAR_FIXED=31` turun dari 108 karena entri field TOC sengaja dilewati agar indent bertingkat tidak diratakan oleh Word COM. Ini perbaikan, bukan regresi.

## 2. Hasil QA otomatis (`qa_final.py`)

| No | Pemeriksaan | Hasil |
|---|---|---|
| 1 | Judul tepat `DASF: ... UWSN`, varian koma hilang | PASS |
| 2 | `Kata Kunci:` dan `Keywords:` memakai titik dua | PASS |
| 3 | Indent TOC bertingkat: TOC1=0, TOC2=340, TOC3=680 twips | PASS |
| 4 | 81 entri TOC tanpa `w:ind` langsung yang bertentangan | PASS |
| 5 | Penomoran batasan: `decimal, decimal, bullet×3, decimal×7`, satu `numId` desimal `4` | PASS |
| 6 | Tidak ada baris kosong antara caption dan gambar/tabel/rumus | PASS |
| 7 | 17 tabel, semuanya 12 pt, center, ber-shading (6169 sel) | PASS |
| 8 | 7 `m:oMathPara` dan 7 entri Daftar Rumus | PASS |
| 9 | 16 `pageBreakBefore` untuk bab/lampiran | PASS |
| 10 | Audit titik dua prosa bersih setelah pengecualian label/kode | PASS |
| 11 | PDF 106 halaman; tidak ada fragmentasi `LARGE_VOID`/`SMALL_VOID`/`EEDBR` | PASS |
| 12 | Tidak ada mojibake dan tidak ada frase `batas kerapuhan` | PASS |

Cuplikan PDF untuk batasan mengonfirmasi urutan tampil:

`1. Simulasi ...` → `2. Topologi ...` → bullet `SPARSE / MEDIUM / DENSE` → `3. Model mobilitas ...`.

## 3. Angka final yang diverifikasi masih di PDF

- `0,3590` dan `0,3095` (agregat generalisasi DBR versus DASF)
- `+4,94` pp
- `5,956` J dan `6,953` J
- `2356` ms dan `1684` ms
- `+716` ms (SPARSE/LARGE_VOID terhadap VBF, bukan agregat)
- `p = 0,3438`
- `LARGE_VOID` 397 kemunculan, `EEDBR` 313 kemunculan — tidak terfragmentasi.

## 4. Akar masalah yang diperbaiki

1. **Penomoran batasan restart**  
   `numbering.xml` gabungan tidak memuat `numId` sumber `1003/1004/1005`, sehingga bullet dibaca desimal. `build_combined.py` sekarang menggabungkan definisi numbering sumber dan memetakan ulang `numId`. `polish_docx.py` melanjutkan satu `numId` desimal melintasi blok bullet.

2. **Indent TOC diratakan**  
   `finalize_word.ps1` menyamakan `LeftIndent=0` pada semua paragraf yang mengawali `DAFTAR GAMBAR`, termasuk entri TOC. Sekarang paragraf bergaya `TOC*` dilewati.

3. **Caption tidak menempel**  
   `remove_caption_object_gaps` berhenti setelah menemukan objek di bawah caption, sehingga gap di atas caption tidak dibersihkan. Fungsi sekarang memeriksa dua arah.

4. **Tabel 8 kolom memecah kata**  
   Pandoc menulis `tcW=0`, sehingga Word menyamakan lebar kolom. `fix_table_widths` sekarang menulis `tcW` per indeks kolom dengan alokasi khusus; kolom `Void` mendapat ≈1800 twips dan `LARGE_VOID` utuh pada 12 pt.

## 5. Anomali yang diterima

- Halaman ii hanya berisi tahun `2026`; bawaan template bagian depan dan sengaja tidak diubah.
- `CAP_TABEL` menghitung 15 caption `Tabel x.y.`; `Tabel B.1` tidak masuk hitungan dinamis tersebut tetapi hadir di DOCX/PDF.
- Empat titik dua pada audit mentah berasal dari operator cakup C++ dalam potongan kode, bukan prosa; QA final mengecualikannya.
- Jumlah halaman naik dari 92 menjadi 106 akibat semua tabel kembali ke 12 pt, alokasi kolom tabel lebar, dan penjelasan tambahan dalam tanda kurung. Tidak ada halaman kosong selain artefak halaman ii.

## 6. Status

**PASS.** DOCX dan PDF final siap untuk reviewer/manual check terakhir. Tidak ada eksperimen, simulasi, perubahan angka, atau perubahan protokol dalam putaran ini.
