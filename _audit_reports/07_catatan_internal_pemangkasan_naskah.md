# CATATAN INTERNAL - BUKAN BAGIAN NASKAH

Dokumen ini berisi materi yang dikeluarkan dari naskah final DASF untuk menjaga fokus pada hasil yang terverifikasi dan memenuhi standar publikasi akademik. Materi di bawah ini bersifat informatif untuk keperluan audit internal dan riwayat pengembangan.

## 1. Protokol yang Dikeluarkan dari Pembanding Kuantitatif

Beberapa protokol dipertimbangkan pada fase awal namun dikeluarkan karena alasan teknis atau kegagalan implementasi.

| Protokol | Alasan Pengeluaran | Bukti Teknis |
|---|---|---|
| **IDBR** | Sumbu sama dengan EEDBR. Bug tanda `depthDiff` membuat $T_h$ selalu 0. | `aqua-sim-routing-idbr.cc:319-321` |
| **SDBR** | Holding time duplikat DBR. Bug `depthDiff` sama sehingga terjadi banjir saat void. | `aqua-sim-routing-sdbr.cc:311` |
| **VBVA** | Pipa dinamis setara VBF. Waktu eksekusi superlinear (>900 s per run). | Masalah skalabilitas waktu dinding (*wall clock*). |
| **HH-VBF** | Tidak ada di upstream UConn, versi lokal berbeda dari VBF. | GitHub tree upstream |

## 2. Evaluasi Ide Desain yang Ditolak

Ide-ide berikut telah diuji menggunakan 10 seed berpasangan namun ditolak karena tidak memberikan peningkatan performa yang signifikan atau justru menurunkan metrik utama.

- **Ide 1: Implicit Overhearing**
  Mencoba menunda *fallback* hingga bukti transmisi tetangga tidak terdengar. Hasil menunjukkan `VOID-REFUTED = 0` (bukti tidak pernah terdengar) dan hanya meningkatkan *delay* tanpa menaikkan PDR secara signifikan.
- **Ide 2: Visited-List (L2-2)**
  Penambahan daftar node yang dikunjungi pada header sebesar 10 Byte menyebabkan penurunan PDR pada skenario SMALL dari 34,7% ke 24,1% akibat peningkatan waktu transmisi dan kolisi.
- **Ide 3: Expanding Sector (L2-4)**
  Mekanisme perluasan sudut sektor secara bertahap terbukti inert karena 94% transmisi *fallback* terjadi pada *spentHops* = 0, sehingga tidak memberikan dampak pada performa.
- **Ide 4: Dual-Phase Cooperative Wave**
  Penggunaan sektor sebagai prioritas (bukan filter) menyebabkan PDR pada skenario LARGE jatuh ke kisaran 26,5%–30,2%.
- **Ide 5: Density-Scaled Jitter**
  Pengujian 30 *seed* menghasilkan p-value $> 0,1$ (tidak signifikan).

## 3. Catatan Implementasi Lama dan Riwayat Bug

- **Bug Ukuran Paket:** Diperbaiki pada `dasf.cc` di mana sebelumnya `newPktSize` menggunakan ukuran *frame* hop sebelumnya secara salah.
- **Bug Arah Kedalaman EEDBR:** Kesalahan tanda pada implementasi awal EEDBR di mana `depthDiff = myDepth - senderDepth` mengakibatkan nilai selalu negatif dan *holding time* selalu 0.
- **Koreksi Statistik:** Perbaikan rumus statistik $z$ dari $\frac{W-\mu}{var}$ menjadi $\frac{W-\mu}{\sqrt{var}}$ pada skrip `_pairstat.py`.
- **Eksklusi VBVA:** Detail kegagalan gate runtime menunjukkan pertumbuhan waktu dinding superlinear: 5 s (8,7 s), 10 s (83,5 s), 20 s (>300 s), 100 s (>900 s).
- **Rujukan Buku Sakti:** Rujukan ke "Buku Sakti Subbab 14" mengenai analisis model PHY Aqua-Sim-NG yang tidak menjatuhkan paket tabrakan secara destruktif (`collision_flag=1` = 0).

## 4. Materi Lain yang Dipangkas

- Frase "Ini adalah perubahan fundamental dari draft sebelumnya." (Bab II).
- Detail angka diagnostik ablasi satu seed (Bab III).
- Penjelasan rinci mengenai kegagalan gate runtime VBVA di berbagai bab (disingkat menjadi pernyataan netral).
- Catatan implementasi di akhir Bab III mengenai optimasi yang tidak dilakukan.
