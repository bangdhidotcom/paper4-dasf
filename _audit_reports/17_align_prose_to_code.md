# 17. Penyelarasan Prosa DASF dengan Kode Final

Tanggal: 2026-12-04

## Cakupan

Tidak ada perubahan judul, angka, tabel, rumus, struktur bab, atau hasil eksperimen. Hanya tiga temuan prose-code alignment:

1. Mekanisme source-level void: bukan “forwarder cache kosong setelah beberapa percobaan”, melainkan evaluasi `ClassifyVoid` sekali sebelum transmisi dari `m_neighborCache` yang masih segar.
2. Holding time fallback: bukan “berbasis bentuk kedalaman + energi”, melainkan progress 3D + rasio energi sisa (Rumus 3.4).
3. Kesimpulan Bab V poin 1: gate source-level menandai paket lebih awal; trigger relay-level aktif setelah uji dead-end tiga kondisi.

## File yang diubah

- `draft/content_bab1_bab2_fixed.md` (4 frasa: ringkasan Bab 1, tujuan Bab 1, Bab 2.6.1, Bab 2.6.2)
- `draft/bab5_draft.md` (2 frasa: kesimpulan poin 1, kontribusi fallback)
- `draft/per_bab/Bab 1.docx` (2 penggantian), `Bab 2.docx` (2 penggantian), `Bab 5.docx` (2 penggantian); `Bab 3.docx`/`Bab 4.docx` tidak terdampak
- `draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx` (6 penggantian setara)
- `draft/final/202310370311484_Bambang Adhi Nurbiyanto.pdf` (diekspor ulang dari DOCX)

## Metode

- Markdown diedit langsung dengan pencocokan string tepat.
- DOCX final **tidak** dilewatkan `build_combined.py`/`polish_docx.py`; dilakukan patch run-level pada 6 paragraf agar edit manual user, numbering, caption, TOC, dan OMML tidak tersentuh.
- DOCX per bab juga di-patch run-level (Bab 1, 2, 5); Bab 3 dan Bab 4 tidak memuat frasa target.
- Cadangan sebelum patch: `draft/tools/_work/round11_prose_align/final_pre_prose_align.{docx,pdf}` dan `draft/tools/_work/round11_prose_align/per_bab_pre/*.docx`.
- TOC dan field diperbarui lewat Word COM; PDF diekspor ulang tanpa pipeline rebuild.

## Verifikasi

- Frasa lama (`kekosongan cache penerus`, `setelah beberapa percobaan`, `berbasis bentuk kedalaman`, `transisi terjadi hanya ketika gate`) tidak ada lagi di Markdown, DOCX final, DOCX per bab, dan PDF.
- Frasa baru hadir di DOCX final, DOCX per bab, dan PDF. Pengecekan PDF memakai fragmen tahan artefak ekstraksi (caption gambar/nomor halaman dapat menyisip di tengah kalimat).
- `qa_final.py`: seluruh bagian PASS; 105 halaman; 17 tabel; 7 rumus/OMML; TOC bertingkat; near-empty pages kosong.
- Tidak ada perubahan angka final atau klaim signifikansi.
