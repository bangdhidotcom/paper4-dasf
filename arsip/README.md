# Arsip File Kerja Sementara (2026-11-22)

289 file kerja lama (`_*.sh`, `_*.py`, `_*.txt`, `_*.log`, `_*.json`) dipindahkan dari root
`E:\paper-4\research\` ke folder ini. Total ~0,28 MB. **Tidak ada yang dihapus.**

## Alasan

- File-file ini adalah jejak debugging/eksperimen Nov 2026 (audit bug, uji ide yang sudah
  di-revert, sweep parameter, log pasangan seed). Hasil pentingnya sudah tercatat di
  `buku-sakti-pedoman-penelitian-dasf.md` dan laporan QA/verifikasi.
- Dibiarkan di root, direktori jadi sulit dibaca (~300 file sampah menutupi laporan utama).

## Yang TETAP di root (referensi hidup)

| File | Rujukan |
|---|---|
| `_build.sh` | buku sakti §alat: satu-satunya perintah build |
| `_cmp2.sh`, `_row.py` | buku sakti: driver perbandingan DBR vs DASF |
| `_cmp3.sh` | buku sakti: perbandingan 5 protokol |
| `_baseline.sh` | buku sakti: tabel baseline §1.2 |
| `_pairstat.py` | buku sakti §bug statistik + `draft/bab3_draft.md` (disebut di naskah) |
| `_pairstat30progress.py` | statistik 30-seed progres |
| `_progress.py` | implementasi Ide 1 progress (disebut di buku sakti) |

## Verifikasi

- Pemeriksaan silang: tidak ada file `.md` hidup (root + `draft/`) yang merujuk file yang
  dipindahkan — referensi rusak = 0.
- Semua file di arsip bisa dikembalikan dengan `Move-Item arsip\* .` bila diperlukan.

## Catatan

- Skrip `*.py` di arsip mungkin memakai path WSL/`/tmp` lama yang sudah tidak ada;
  jangan dijalankan ulang tanpa membaca dulu.
- `experiment/*.md` dan laporan lama juga menyebut nama skrip yang memang tidak pernah
  ada di root (rencana Phase 7) — bukan akibat pemindahan ini.
