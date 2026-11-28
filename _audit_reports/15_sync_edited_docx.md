# Audit Putaran 9 — Menyelaraskan DOCX Hasil Edit User

Tanggal: 2026-11-28

## Kronologi
- DOCX final disimpan user pukul 06:54:21 (`202310370311484_Bambang Adhi Nurbiyanto.docx`).
- Artefak sebelum diedit dicadangkan ke `%TEMP%\opencode\edited_final_backup.docx`.
- Pipeline `build_combined.py` + `polish_docx.py` dijalankan hanya untuk mendapatkan baseline pembanding; DOCX user langsung dikembalikan dari cadangan sebelum langkah akhir.
- `finalize_word.ps1` dijalankan **pada DOCX hasil edit user** untuk memperbarui field dan mengekspor PDF.

## Temuan
- Perbandingan teks DOCX user versus rebuild pipeline: **tidak ada perubahan isi/kalimat/angka**. Selisih yang terlihat hanya field daftar isi yang sudah diupdate Word (nomor halaman nyata) dan teks shape/diagram yang terdoubling saat Word menyimpan.
- Perubahan nyata bersifat format: halaman `ii` berisi tahun `2026` sudah dihapus user. QA kini melaporkan `near-empty pages []` dan PDF menjadi **105 halaman** (sebelumnya 106).
- Karena tidak ada perubahan tekstual, Markdown dan DOCX per-bab sengaja **tidak diubah**.

## Hasil akhir
| Objek | Status |
|---|---|
| DOCX final | Dipertahankan persis seperti hasil edit user, lalu disimpan ulang oleh Word saat field update |
| PDF final | Diekspor ulang dari DOCX tersebut: 105 halaman, TOC=1, DAFTAR_FIXED=31, TABLE_FONTS_FIXED=17 |
| PDF lama bernama `202310370311484-BambangAdhiNurbiyanto.pdf` | Disamakan dengan PDF baru; versi lama dicadangkan ke `draft/tools/_work/old_named_pdf_2026-11-15.pdf` |
| `old_combined.docx` | Berisi salinan DOCX hasil edit user (backup otomatis `build_combined.py`) |

## Verifikasi
`qa_final.py`: semua PASS, termasuk judul/keyword, TOC bertingkat, penomoran batasan, caption rapat, 17 tabel 12 pt, 7 OMML + 7 Daftar Rumus, 16 page break, dan angka final `0,3590 / 0,3095 / +4,94 / 5,956 / 6,953 / 2356 / 1684 / +716 / p = 0,3438`.

Catatan penting: jangan menjalankan `build_combined.py`/`polish_docx.py` langsung ke DOCX final tanpa cadangan, karena akan mengganti edit manual user dengan keluaran pipeline.
