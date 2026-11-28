# Audit Putaran 10 — Judul Daftar Gambar/Tabel/Rumus Rata Tengah

Tanggal: 2026-11-28

## Permintaan
Judul `DAFTAR GAMBAR`, `DAFTAR TABEL`, dan `DAFTAR RUMUS` diubah dari rata kiri menjadi rata tengah. Entri daftar tidak diubah.

## Penyebab
`finalize_word.ps1` sebelumnya memaksa `$p.Alignment = 0` untuk semua paragraf mulai `DAFTAR GAMBAR` sampai `BAB I`, sehingga menimpa alignment `Heading 1` yang sebenarnya sudah center.

## Perubahan
- `finalize_word.ps1`: tiga judul tersebut kini memakai alignment center; entri lain dan `DAFTAR ISI` tetap mengikuti perilaku semula.
- `build_combined.py`: ketiga heading diberi `WD_ALIGN_PARAGRAPH.CENTER` agar rebuild berikut tidak kembali ke kiri.
- DOCX hasil edit user dicadangkan ke `%TEMP%\opencode\before_center_daftar.docx`, lalu `finalize_word.ps1` dijalankan pada DOCX tersebut.

## Verifikasi
| Objek | Bukti | Status |
|---|---|---|
| DOCX | Gaya `Heading1` memuat `<w:jc w:val="center"/>`; tidak ada direct `jc=left` pada ketiga judul | PASS |
| PDF hlm. 9 | `DAFTAR GAMBAR` x0=258,0; x1=365,6 (tengah) | PASS |
| PDF hlm. 10 | `DAFTAR TABEL` x0=265,0; x1=358,6 (tengah) | PASS |
| PDF hlm. 11 | `DAFTAR RUMUS` x0=263,3; x1=360,2 (tengah) | PASS |
| Entri daftar | `Gambar 1.1 ...` x0=113,4 (kiri, tidak berubah) | PASS |
| QA akhir | Semua PASS, 105 halaman, angka final tidak berubah | PASS |
| PDF nama lama | Disamakan dengan PDF baru | PASS |

Catatan: karena center kini sama dengan gaya `Heading1`, Word tidak perlu menulis `w:jc` langsung pada paragraf; hasil PDF tetap tercentang.
