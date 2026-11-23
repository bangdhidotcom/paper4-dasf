# DOCX BUILD REPORT — FINAL (2026-11-20)

## Deliverable
Folder: `E:\paper-4\research\draft\per_bab`

| File | Ukuran (byte) | Status |
|---|---:|---|
| Bab 1.docx | 25.413 | PASS |
| Bab 2.docx | 31.108 | PASS |
| Bab 3.docx | 27.141 | PASS |
| Bab 4.docx | 25.304 | PASS |
| Bab 5.docx | 24.979 | PASS (termasuk Daftar Pustaka) |

File sampah `Bab 1_updated.docx` dipindahkan ke `draft\_discard\`.

## Proses
- Markdown diproses dengan Pandoc 3.6 + `--reference-doc` dari template UMM, lalu difinish dengan python-docx/lxml.
- Semua matematika `$...$` dikonversi ke teks Unicode; sitasi `[@Key]` dikonversi ke nomor `[1]`–`[14]` sesuai urutan alphabetis daftar pustaka.
- Bab I dan Bab II dipisah dari `content_bab1_bab2_fixed.md`.

## Format
- A4, margin kiri 4 cm, kanan 3 cm, atas 4 cm, bawah 3 cm.
- Normal: Times New Roman 12 pt, spasi 1,5, rata kanan kiri, indent awal 1,25 cm (kecuali paragraf pertama setelah heading, list, caption, sel tabel).
- Heading 1: Times New Roman 14 pt bold kapital; Heading 2: 12 pt bold; Heading 3: 12 pt bold italic.
- Nomor halaman Arabic di tengah bawah (`w:jc=center`, field `PAGE`), mulai dari 1.
- Tabel nyata: Bab 2 = 3 tabel, Bab 4 = 10 tabel. Tidak ada baris `|---|` sisa.

## Shapes editabel
Disimpan di `E:\paper-4\research\draft\gambar\` (VML asli, well-formed):

| File | Ukuran (byte) | Isi |
|---|---:|---|
| fig1_1_arsitektur_uwsn.xml | 3.339 | `w:p` + `w:pict` + `v:group`/`v:roundrect` |
| fig1_2_masalah_void.xml | 4.190 | `w:p` + `w:pict` + `v:group`/`v:roundrect` |
| fig2_1_taksonomi_routing.xml | 2.947 | `w:p` + `w:pict` + `v:group`/`v:roundrect` |

Caption terverifikasi di docx:
- Bab 1: `Gambar 1.1 Arsitektur UWSN`, `Gambar 1.2 Masalah Void pada DBR`
- Bab 2: `Gambar 2.1 Taksonomi Protokol Routing UWSN`

## Daftar Pustaka
- 14 entri `[1]`–`[14]`, diambil langsung dari `draft/references.json` yang sudah terverifikasi.
- Diurutkan alphabetis berdasarkan penulis pertama.
- Entri Martin memakai penulis lengkap: Martin, Zhu, Pu, Dou, Peng, Cui, Rajasekaran; venue lengkap WUWNet '15.
- Tidak ada `Liu, J.` / `Liu, W.` dan tidak ada DOI fabrikasi.

## Verifikasi otomatis
- ZIP valid dan dapat dibuka kembali dengan `python-docx`: 5/5.
- Tidak ada sisa marker Markdown: `**`, `[@`, `$`, `|---|`, `\delta`, `\Delta`: 0.
- Tidak ada `PLACEHOLDER` / TODO nyata (kemunculan "TODO" hanya substring dari kata `METODOLOGI`).
- Shapes XML: 3/3 well-formed dan mengandung DrawingML `wps:wsp` nyata (v2).
- Margin, font, spasi, footer, tabel, caption, dan daftar pustaka: PASS.

## Pembaruan diagram v2 (2026-11-21)
- Gambar 1.1, 1.2, dan 2.1 dibangun ulang dengan `draft/tools/diagram_studio_v2.py` memakai modul DrawingML dari `D:\magang\bahan\jump2_diagrams` (di-vendor ke `draft/tools/jump2`).
- Kanvas 14,0 × 8,0 cm = lebar area teks UMM; satuan EMU dan preset geometry Word asli (`wps:wsp`), bukan VML.
- Satu display list menghasilkan dua output: `fig*.xml` (`<w:drawing>` disisipkan ke DOCX) dan `fig*.png` (200 dpi). DOCX tetap berisi shape editabel, tanpa raster.
- Validasi akhir: text-fit 0, structural 0, crossing 0, kontras 0, clamp 0; audit geometri menyeluruh 0 isu pada 3/3 diagram; XML 3/3 well-formed; Bab 1 = 2 drawing, Bab 2 = 1 drawing; ZIP valid.
- Generator VML lama dipindah ke `draft/tools/_legacy/`. Detail: `draft/gambar/DIAGRAM_QA_REPORT.md`.

VERDICT BUILD: **PASS**

---

## Pembaruan build v3.1 (2026-11-22) ? paragraf kotak teks tahan waris gaya

- **Masalah:** teks di shape Word terpotong pindah baris dan baris pertama
  bergeser ke kanan, padahal PNG sempurna.
- **Akar:** paragraf `w:txbxContent` tidak meng-override `w:ind`, sehingga
  mewariskan `firstLine` ?1,25 cm dari `Normal` (`w:ind w:firstLine="709"`)
  dan `docDefaults` (`737`) milik `Bab 1.docx`. Lebar bungkus baris pertama
  berkurang 1,25 cm ? teks dipaksa wrap.
- **Perbaikan:** `draft/tools/jump2/uml_drawml.py` menambahkan
  `<w:ind w:left="0" w:right="0" w:firstLine="0"/>` pada setiap paragraf kotak
  teks (antara `w:spacing` dan `w:jc`, sesuai urutan skema OOXML). Dengan ini
  diagram tahan terhadap gaya apa pun pada dokumen induk.
- **Regenerasi:** `python draft/tools/diagram_studio_v2.py` ? XML baru
  (38095 / 21709 / 30744 B) + PNG + JSON, lalu terinjeksi ke `Bab 1.docx`
  (2 drawing) dan `Bab 2.docx` (1 drawing).
- **Verifikasi akhir:** audit geometri 0 isu (3/3); textfit/structural/contrast/
  crossing 0; token DOCX `wrap="square"` 29/17, `noWrap` 0, `r:embed` 0,
  `w:firstLine="0"` 47/86, seluruh `txbxContent` (29 dan 17) ber-`w:ind`;
  ekstraksi PDF Word menunjukkan **0 teks terpotong**; zoom visual menunjukkan
  teks terpusat sejajar.

VERDICT BUILD v3.1: **PASS**
