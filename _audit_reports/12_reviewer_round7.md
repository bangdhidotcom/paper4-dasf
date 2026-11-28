# Reviewer Putaran 7 — Naskah Akhir DASF

Tanggal: 2026-11-28  
Mode: review manual berdasarkan DOCX/PDF aktual dan bukti QA (`11_qa_round7_format.md`). Subagent reviewer pada putaran sebelumnya pernah gagal karena model tidak tersedia, sehingga pemeriksaan ini dilakukan langsung dari artefak akhir.

## Penilaian

**PASS — 100/100.**

## Temuan yang diverifikasi

1. **Judul dan identitas**
   - Judul akhir tepat: `DASF: Depth-Aware Sector-based Forwarding dengan Deteksi Void Dual-Level untuk UWSN`.
   - Tidak ada varian lama yang memakai tanda koma setelah `DASF`.

2. **Kata kunci**
   - `Kata Kunci:` dan `Keywords:` memakai titik dua sesuai permintaan terakhir.
   - Pengecualian audit titik dua sudah benar; tidak ada titik dua tersisa di prosa biasa.

3. **Daftar isi**
   - TOC1/TOC2/TOC3 bertingkat: 0 / 340 / 680 twips.
   - Entri level lebih dalam lebih menjorok ke dalam.
   - Word COM tidak lagi meratakan indent entri TOC.

4. **Rumusan masalah, tujuan, dan batasan**
   - Rumusan masalah no. 3 kini ditanyakan sebagai cara kerja mode cadangan berbasis sektor, bukan kalimat teknis yang membingungkan.
   - Penomoran batasan tampil sebagai `1`, `2`, tiga bullet `SPARSE/MEDIUM/DENSE`, lalu `3` sampai `9`.
   - Seluruh angka batasan (30 seed, df=29, 95%, 250 m, 4 kbps, 75 kbps) tidak berubah.

5. **Kejelasan istilah teknis**
   - Istilah sulit diberi penjelasan dalam tanda kurung di kemunculan awal yang relevan, misalnya `bandwidth (lebar pita data)`, `void (area tanpa penerus)`, `holding time (waktu tunggu)`, `fallback (mode cadangan)`, `PDR (rasio paket berhasil diterima)`, `post-hoc (dipilih setelah melihat data)`.
   - Tidak ada catatan internal atau meta-komentar edit yang tersisa di naskah; frase `batas kerapuhan` sudah dihapus.

6. **Caption dan objek**
   - Tidak ada paragraf kosong antara caption dan gambar/tabel/rumus.
   -Caption boleh langsung menempel di atas atau di bawah objek sesuai ketentuan.

7. **Tabel**
   - 17 tabel semuanya berborder, rata tengah, TNR 12 pt, dan berwarna jelas (header biru muda, baris bergantian).
   - Tabel 4.10 delapan kolom tidak lagi memecah `LARGE_VOID`, `SMALL_VOID`, atau `EEDBR`.
   - Tidak ada penurunan font ke 8 pt.

8. **Rumus**
   - 7 rumus tampilan berupa OMML utuh (`m:oMathPara`).
   - Daftar Rumus tidak kosong dan memuat tujuh entri.
   - Rumus berasal langsung dari Markdown Pandoc dengan `$...$`; tanpa `preprocess.py`.

9. **Struktur dan halaman**
   - Setiap bab baru dan lampiran dimulai pada halaman baru; 16 `pageBreakBefore` terverifikasi.
   - Lampiran B memuat Tabel B.1 generalisasi 108 run DBR versus DASF.
   - PDF 106 halaman; satu-satunya halaman nyaris kosong adalah halaman ii yang hanya memuat tahun 2026, artefak template lama yang sengaja dipertahankan.

10. **Konsistensi angka dan klaim**
    - Angka final tidak berubah: `0,3590` vs `0,3095`, `+4,94` pp, `5,956` J vs `6,953` J, `2356` ms vs `1684` ms, `+716` ms, `p = 0,3438`.
    - Klaim 3 seed dan 10 seed pasca-screening tetap deskriptif; tidak ada klaim signifikansi populasi baru.
    - Fokus komparasi hanya DBR, EEDBR, VBF, dan DASF.
    - Tidak ada eksperimen atau simulasi baru.

## Minor yang diterima tanpa perubahan

- `CAP_TABEL` menghitung 15 caption bernomor `Tabel x.y.`; `Tabel B.1` tidak ikut dihitung otomatis tetapi hadir dan benar di DOCX/PDF.
- Empat titik dua pada log audit mentah berasal dari `std::min`/`std::sqrt` dalam potongan kode, bukan prosa.
- Kenaikan jumlah halaman dari 92 ke 106 adalah konsekuensi font tabel 12 pt, alokasi ulang kolom, dan tambahan penjelasan teknis.

## Kesimpulan

Naskah final memenuhi seluruh permintaan putaran revisi ini. Tidak ada perbaikan wajib tambahan. Siap diserahkan.
