# QA Putaran 8 — Pemisahan Label, Bullet, dan Regresi Format

Tanggal: 2026-11-28  
Objek: `draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx` dan `.pdf`

## Metode
Pemeriksaan dilakukan langsung pada Markdown sumber, `word/document.xml`, `word/numbering.xml`, dan teks PDF via PyMuPDF. Tidak ada eksperimen atau simulasi baru. Angka final tidak disunting.

## Hasil

| Pemeriksaan | Bukti | Status |
|---|---|---|
| Label tebal berdiri sendiri | `fix_list_structure.py` menambah baris kosong pada 46 lokasi; `polish_docx.py` menghapus 49 `numPr` pada paragraf lanjutan dan menambah `keepNext` pada label | PASS |
| Contoh Bab 3.4 | PDF hlm. 32: `1. Kalkulasi Ukuran Paket` diikuti `Diperbaiki pada dasf.cc ...` tanpa bullet, tidak terpisah halaman | PASS |
| Contoh Sistematika | DOCX paragraf 292/294/296/298/300 memakai satu `numId=6` desimal; paragraf 293/295/297/299/301 tidak memiliki `numPr` | PASS |
| Bab 5.2 | `Arsitektur DASF` ber-bullet, diikuti `Pengembangan protokol ...` tanpa bullet | PASS |
| Bab 4.5.2 | `- **PDR**` dipisah dari `DASF 0,3590 ...`; angka tidak diubah | PASS |
| Notasi rumus | 26 notasi memakai `•` (U+2022); tidak ada `\uf095`/`\uf0b7` di PDF | PASS |
| Batasan | Format: desimal, desimal, 3 bullet, desimal 3..9; satu `numId` desimal terus-menerus | PASS |
| Sub-bullet C10/C13 | `ilvl=1`, `numFmt=bullet`, `lvlText=•`; sengaja tidak dihapus | PASS |
| Penomoran tidak restart | Sistematika 1..5; 3.3.2 dan 3.4 masing-masing 1..4 | PASS |
| Regresi format | QA akhir: judul/keyword/TOC/caption/17 tabel 12 pt/7 OMML/7 Daftar Rumus/16 page break semua PASS | PASS |
| Angka final | `0,3590`, `0,3095`, `+4,94`, `5,956`, `6,953`, `2356`, `1684`, `+716`, `p = 0,3438` masih hadir | PASS |
| Halaman | 106 halaman; tidak ada fragmen kata, mojibake, atau frase `batas kerapuhan` | PASS |

## Catatan teknis
- `BULLET glyph normalized 540` pada `polish_docx.py` berasal dari normalisasi semua level bullet. Penyebab kotak adalah `w:rFonts` bullet yang memakai `Symbol`, menghasilkan glyph private-use `\uf095`; kini dipaksa `Times New Roman` dengan `lvlText=•`.
- Dua temuan `check_cont.py` pada C10/C13 bukan regresi: keduanya sub-bullet sah pada `ilvl=1`, bukan paragraf penjelasan.
- Urutan pipeline tetap `rebuild_all_per_bab.py` → `build_combined.py` → `polish_docx.py` → `finalize_word.ps1`.

Kesimpulan: **QA ROUND 8 PASS**.
