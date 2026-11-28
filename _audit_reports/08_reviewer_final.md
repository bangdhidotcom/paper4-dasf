# Audit Reviewer Final, Revisi DASF

Tanggal 25 November 2026. Audit dilakukan terhadap DOCX dan PDF hasil rebuild putaran kelima. Reviewer independen tidak mengubah file naskah maupun skrip. Seluruh temuan dibuktikan dari file aktual dan data mentah.

## Temuan Kritis

Tidak ada. Seluruh persyaratan pengguna terpenuhi pada artefak final.

## Temuan Minor

1. Entri Daftar Isi yang diawali "BAB I" hingga "BAB V" tidak diberi `pageBreakBefore`. Ini benar, karena entri Daftar Isi bukan awal bab. Judul bab aktif pada BAB II, BAB III, BAB IV, dan BAB V memiliki `pageBreakBefore = True`. BAB I tidak memerlukan page break karena merupakan bab pertama setelah bagian depan.
2. Empat kemunculan `:` pada audit `polish_docx.py` berasal dari dua baris kode C++ di Tabel 3.2, yaitu `std::min` dan `std::sqrt`. Ini bukan titik dua prosa dan tidak perlu diubah.
3. Tiga karakter non-ASCII pada Bab 4.5 adalah simbol standar `×`, `≈`, dan `–`. Pemeriksaan PDF menunjukkan nol `U+FFFD`, sehingga tidak ada mojibake.
4. Kata "gagal" dan "kegagalan" yang tersisa di naskah bersifat teknis dan sah, misalnya "kegagalan node" pada latar belakang serta "transmisi greedy yang gagal" pada penjelasan mekanisme fallback. Keduanya bukan penjelasan kegagalan implementasi protokol yang dibuang.

## Bukti Pemeriksaan Angka

Verifikasi ulang dari 108 file JSON generalisasi inti, seed 1 sampai 3, menghasilkan angka sebagai berikut.

- DASF PDR agregat `0,358957`, DBR `0,309517`, selisih `+4,944` poin persentase.
- Energi per paket terkirim DASF `5,955` J, DBR `6,953` J.
- Delay rata-rata DASF `2356` ms, DBR `1684` ms, selisih `+671,8` ms.
- DASF menang pada `16 dari 18` kondisi. Dua kekalahan adalah C10 R250 V200 DENSE sebesar `-9,86` poin persentase dan C13 R350 V0 SPARSE sebesar `-13,40` poin persentase.

Seluruh angka ini sama dengan yang dilaporkan pada Bab IV Subbab 4.5. Perhitungan yang menyertakan 28 file JSON tambahan dari perpanjangan sepuluh seed menghasilkan angka berbeda, tetapi file tersebut memang tidak termasuk matriks agregat 108 run dan tidak boleh dipakai untuk klaim agregat. Hal ini menjadi gotcha penting untuk audit berikutnya.

Angka `+716` ms pada Bab IV dan Bab V adalah penalti delay pada skenario SPARSE/LARGE_VOID terhadap VBF, bukan agregat generalisasi. Keduanya berbeda ruang lingkup dan tidak bertentangan.

## Bukti Pemeriksaan Format

- 16 tabel pada DOCX gabungan, seluruhnya memiliki `w:tblBorders`.
- 19 `pageBreakBefore`, dengan judul bab aktif BAB II sampai BAB V berstatus benar.
- 14 `m:oMathPara` yang merepresentasikan tujuh rumus tampilan, seluruhnya berada di Bab III Subbab 3.8.
- Tujuh caption Rumus, enam caption Gambar, dan lima belas caption Tabel. Daftar masing-masing tidak kosong dan nomor halaman terisi.
- 39 notasi rumus berupa paragraf bernomor dengan simbol OMML utuh. Sebelum perbaikan putaran kelima, notasi ini menyatu dalam satu paragraf.
- 126 paragraf daftar, dengan nol `firstLine` indent.
- Daftar Pustaka, Daftar Gambar, Daftar Tabel, dan Daftar Rumus masing-masing muncul satu kali.
- Lampiran A memiliki 1081 baris.
- Tidak ada `VBVA`, `Fase filtrasi ide`, `Tolak ide`, `Kruskal-Wallis`, `Dunn post-hoc`, radius 50 m, klaim PDR di atas 90 persen, `§`, em dash, `**`, `U+FFFD`, atau halaman kosong pada PDF.
- PDF berisi 131 halaman dan tidak ada halaman dengan teks kurang dari 40 karakter.

## Bukti Pemeriksaan Fokus Naskah

Materi kegagalan implementasi, alasan pembuangan protokol, ide yang dicoba lalu gagal, dan catatan implementasi usang sudah dipindahkan ke `_audit_reports/07_catatan_internal_pemangkasan_naskah.md`. Naskah Bab I sampai Bab V kini berfokus pada protokol yang dipakai dan alasannya, konstruksi DASF, rumus dan implementasinya pada kode, desain topologi, lingkungan pengujian, hasil, serta kesimpulan.

## Status

PASS

## Skor

96 dari 100. Pengurangan empat poin bukan karena cacat artefak, melainkan karena enam Gambar dan enam belas tabel membuat dokumen lebih panjang dari baseline, yaitu 131 halaman dibanding 122 halaman sebelumnya. Penambahan ini disetujui karena Gambar 3.2 diperlukan untuk menjelaskan topologi dan Tabel 3.2 diperlukan untuk menjelaskan implementasi rumus pada kode.
