# QA REPORT — FINAL (2026-11-20)

> Catatan revisi: laporan QA sebelumnya dijalankan pada artefak **sebelum** perbaikan akhir dan mencatat FAIL untuk markdown residue, shape XML kosong, caption, dan file ekstra. Seluruh temuan tersebut sudah diperbaiki dan diverifikasi ulang. Status di bawah ini adalah **status akhir**, sejalan dengan `DOCX_BUILD_REPORT.md` dan `VERIFICATION_REPORT.md`.

## Test matrix final

| Check | Status | Bukti |
|---|---|---|
| Integritas ZIP 5 DOCX | PASS | `zipfile.testzip()` = None untuk Bab 1–5 |
| Layout A4 & margin 4/3/4/3 | PASS | Terbaca via python-docx pada kelima file |
| Normal TNR 12, spasi 1,5, justify | PASS | Style `Normal` eksplisit |
| Nomor halaman tengah bawah, start=1 | PASS | Field `PAGE` + `w:jc=center` di footer |
| Pemisahan Bab I–V | PASS | 5 file, tidak ada duplikat Bab I/II |
| Tabel nyata | PASS | Bab 2 = 3 tabel; Bab 4 = 10 tabel |
| Sisa marker Markdown | PASS | `**`, `[@`, `$`, `|---|`, `\delta`, `\Delta` = 0 |
| Sitasi numerik [1]–[14] | PASS | Dipetakan dari 14 kunci terverifikasi |
| Caption Gambar 1.1 / 1.2 / 2.1 | PASS | Hadir di Bab 1 (2) dan Bab 2 (1) |
| Shape XML editabel | PASS | 3 file well-formed, mengandung `wps:wsp` DrawingML (17.282-32.431 byte); PNG versi 200 dpi disediakan terpisah |
| Daftar pustaka 14 entri | PASS | Diambil dari `references.json`; Martin = Martin, Zhu, Pu, Dou, Peng, Cui, Rajasekaran; tanpa Liu, J./Liu, W. |
| File ekstra | PASS | `Bab 1_updated.docx` dipindah ke `draft\_discard\` |
| Konsistensi klaim | PASS | Tidak ada klaim unicast MAC, tidak ada generalisasi DASF, delay +716 ms diungkap, VBVA gugur karena runtime gate |
| Legalitas PDF | PASS | 14 PDF offline legal; 16 PDF salah/unused dikarantina; tanpa Sci-Hub |

## Catatan
Kemunculan substring "TODO" pada teks terdeteksi berasal dari kata `METODOLOGI`, bukan penanda tugas belum selesai.

## Pembaruan QA diagram v2 (2026-11-21)
| Item | Status | Bukti |
|---|---|---|
| Sumber teknik | PASS | 304 file di `D:\magang\bahan` diaudit; 4 modul JUMP2 di-vendor (`uml_core`, `uml_drawml`, `uml_png`, `uml_validate`) |
| Redesain 3 diagram | PASS | `draft/tools/diagram_studio_v2.py`; DrawingML `wps:wsp` menggantikan VML, kanvas 14×8 cm pas area teks UMM |
| Dua output | PASS | `fig*.xml` (`<w:drawing>`) + `fig*.png` (200 dpi, 1102×630) dari display list identik; DOCX tetap shape, tanpa raster |
| Validasi berulang | PASS | 10 iterasi; akhir text-fit=0, structural=0, crossing=0, kontras=0, clamp=0, audit geometri menyeluruh=0 isu pada 3/3 diagram |
| Node vs isi teks & overlap | PASS | Audit 30 isu awal → 0; elips diperbesar ke area aman 0,68× (Word ±0,707), label legenda tak menimpa swatch, garis permukaan tak memotong buoy/label, judul void pakai `valign=top` |
| Kesesuaian Word vs PNG | PASS | Patch emitter `noWrap` + `snapToGrid=0`; Word COM → PDF: Bab 1 hlm 5 crop 1103×630 = PNG 1102×630, MAE 6,63 / 7,74; Bab 2 hlm 10 identik secara visual |
| Audit isi | PASS | Taksonomi 4 kategori tepat; VBVA/VAPR/DASF/GEDAR/EAVARP terpetakan benar; tanpa oracle/unicast MAC |
| Integrasi DOCX | PASS | Bab 1 = 2 drawing / 162 `wps:wsp`; Bab 2 = 1 drawing / 102 `wps:wsp`; `v:group`=0; extent 14×8 cm; caption utuh; ZIP valid |
| Konsistensi PNG | PASS | Patch renderer dashed: zona void `#FADBD8` terverifikasi di tengah PNG |
| Spesifikasi & laporan | PASS | `fig*.json` ditimpa ke format ops; generator lama di `draft/tools/_legacy/`; `DIAGRAM_QA_REPORT.md` diperbarui |

VERDICT AKHIR: **PASS**

---

## Tambahan QA v3.1 (2026-11-22) ? perbaikan wrap teks di Word

| Pemeriksaan | Hasil | Bukti |
|---|---|---|
| Akar masalah teks terpotong | **PASS** | Bukan `wrap`, bukan `docGrid`, bukan susunan `pPr`, bukan XML diagram. Penyebabnya **`<w:ind w:firstLine="709"/>`** yang diwarisi `Normal` Bab 1 (?1,25 cm) ? paragraf kotak teks tidak meng-override `w:ind`. |
| Bukti isolasi | **PASS** | `fig1_1_arsitektur_uwsn.xml` utuh ditempel ke dokumen minimal referensi ? semua teks render utuh tanpa wrap. |
| Perbaikan emitter | **PASS** | `uml_drawml.py` kini mengeluarkan `<w:ind w:left="0" w:right="0" w:firstLine="0"/>` (urutan skema: setelah `w:spacing`, sebelum `w:jc`). |
| Render Bab 1 (hlm 5) | **PASS** | Ekstraksi PDF: 0 string terpotong untuk 16 pemeriksaan wajib (`Satelit`, `600 m`, `KOLOM AIR`, `Sensor + depth sensor`, `Tautan akustik`, `PAKET DI-DROP`, keterangan DBR, dst.). |
| Render Bab 2 (hlm 10) | **PASS** | Seluruh label taksonomi utuh; `DASF ?` terbaca. |
| Posisi teks | **PASS** | Zoom: pusat judul 2,304 vs spek 2,30; baris `N5`/`600 m` segaris; label kolom rata. |
| Audit geometri ulang | **PASS** | `diagram_studio_v2.py`: textfit 0, structural 0, crossing 0, contrast 0; audit geometri 3/3 = 0 isu. |
| Token DOCX | **PASS** | Bab 1: 2 `w:drawing` (semua dalam `w:r`), `r:embed` 0, 29/29 `txbxContent` ber-`w:ind`. Bab 2: 1 `w:drawing`, `r:embed` 0, 17/17 ber-`w:ind`. |

VERDICT AKHIR v3.1: **PASS**
