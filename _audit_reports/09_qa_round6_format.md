# QA Revisi 6 — Perbaikan Format dari Masukan Visual

Tanggal: 26 November 2026

## Perbaikan yang diterapkan

1. **Kata kunci dipulihkan.** Abstrak Indonesia dan Inggris memuat daftar kata kunci lengkap.
2. **Font daftar.** Seluruh entri Daftar Isi, Daftar Gambar, Daftar Tabel, dan Daftar Rumus memakai Times New Roman 12, rata kiri, tanpa indent. Diterapkan di `finalize_word.ps1` karena Word COM menimpa normalisasi XML sebelumnya.
3. **Sistematika Penulisan dan analisis Gap.** Keduanya berupa poin bernomor dengan judul di baris tersendiri dan penjelasan di bawahnya.
4. **Tabel dan caption.** 17 tabel berborder dan rata tengah. Semua caption rata tengah, dengan satu paragraf kosong sebelum caption dan setelah tabel atau gambar.
5. **Lebar tabel.** `docDefaults` memiliki `firstLine=737` twips yang diwariskan ke sel tabel dan mendorong huruf pertama turun baris. `polish_docx.py` kini menimpa `firstLine=0` pada 6.169 paragraf sel tabel, menyetel lebar tabel ke area teks, dan mengecilkan font tabel 8 kolom menjadi 8 pt. Tabel 4.10 kini tidak lagi memotong kata seperti `EEDBR` dan `LARGE_VOID`.
6. **Lampiran.** Judul Lampiran A dan B mulai halaman baru. Lampiran B memuat Tabel B.1 berisi 18 kondisi generalisasi, dua protokol DBR dan DASF, tiga seed, 108 run. DASF unggul pada 16 dari 18 kondisi.
7. **Rumus dan notasi.** 7 rumus dalam `m:oMathPara`, caption rata tengah, jarak kosong sebelum dan sesudah rumus. 26 notasi memakai bullet, tidak ada numbering desimal.

## Hasil verifikasi akhir

| Pemeriksaan | Hasil |
|---|---|
| DOCX | 542.903 byte |
| PDF | 92 halaman |
| Tabel berborder | 17 dari 17 |
| Tabel rata tengah | 17 dari 17 |
| Rumus OMML | 7 |
| Gambar | 7 |
| Page break judul bab dan lampiran | 16 |
| Notasi rumus | 26 bullet, 0 desimal |
| Font entri daftar pada PDF | Times New Roman 12, rata kiri |
| Kata kunci Indonesia dan Inggris | hadir |
| Lampiran A dan B | mulai halaman baru |
| Lampiran B | hadir, Tabel B.1, 18 baris kondisi |
| Fragment kata terpotong pada tabel | tidak ada |
| Halaman hampir kosong | halaman ii berisi tahun, bawaan template bagian depan |
| Reviewer independen | PASS 100/100 |

## Catatan

- Angka dan klaim tidak diubah dari revisi 5. Tidak ada eksperimen atau simulasi baru.
- Pemeriksaan angka dilakukan ulang dari 108 JSON inti seed 1–3. Rata-rata DASF PDR `0,358957`, DBR `0,309517`, energi DASF `5,955477` J, DBR `6,953136` J, delay DASF `2356,004` ms, DBR `1684,223` ms. Naskah menyajikan bentuk pembulatan `0,3590`, `0,3095`, `+4,94` pp, `5,956` J, `6,953` J, `2356` ms, dan `1684` ms.
- Laporan reviewer tersimpan di `_audit_reports/10_reviewer_round6.md`.

## Status

Lulus. Dokumen siap digunakan.
