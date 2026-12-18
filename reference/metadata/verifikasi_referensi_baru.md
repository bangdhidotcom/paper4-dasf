# Verifikasi Referensi Baru (untuk paper) — 2026-12-18

Protokol verifikasi BERKALI-KALI per file:
1. **Crossref**: DOI resolve, judul/penulis/tahun/venue cocok (bukti tersimpan di `crossref_baru/*.bib`).
2. **Magic bytes** `%PDF-` + ukuran wajar.
3. **Konten**: teks halaman 1–2 PDF memuat judul (fingerprint alfanumerik, ligatur dinormalkan).
4. **Integritas**: SHA-256 dicatat di `MANIFEST.json`.

| No | Key | Judul | DOI | Sumber unduh | Status | SHA-256 (16) |
|---:|---|---|---|---|---|---|
| 15 | Alqahtani2023 | Routing protocols based on node selection for freely floatin… | 10.1186/s13638-023-02324-6 | https://link.springer.com/content/pdf/10.1186/s1 | **TERVERIFIKASI** | 91d47560b398071b |
| 16 | Bouk2017EDOVE | EDOVE: Energy and Depth Variance-Based Opportunistic Void Av… | 10.3390/s17102212 | https://www.mdpi.com/1424-8220/17/10/2212/pdf | **TERVERIFIKASI** | 38faa06096cd40a4 |
| 17 | Islam2019 | A Comprehensive Survey of Recent Routing Protocols for Under… | 10.3390/s19194256 | https://www.mdpi.com/1424-8220/19/19/4256/pdf | **TERVERIFIKASI** | 8868ceb71310f972 |
| 18 | Jouhari2019 | Underwater Wireless Sensor Networks: A Survey on Enabling Te… | 10.1109/ACCESS.2019.2928876 | https://ieeexplore.ieee.org/ielx7/6287639/860070 | **TERVERIFIKASI** | d9179f8ebcba316c |
| 19 | Khan2018Taxonomy | Routing Protocols for Underwater Wireless Sensor Networks: T… | 10.3390/s18051619 | https://www.mdpi.com/1424-8220/18/5/1619/pdf | **TERVERIFIKASI** | 7523dd480c02413c |
| 20 | Khan2024REOVA | Reliable, Energy-Optimized, and Void-Aware (REOVA), Routing … | 10.3390/jmse12122215 | https://www.mdpi.com/2077-1312/12/12/2215/pdf | **TERVERIFIKASI** | 188d4c48a79e35d6 |
| 21 | Khan2025VEER | VEER: a void-aware energy efficient routing algorithm for un… | 10.1038/s41598-025-29682-z | https://www.nature.com/articles/s41598-025-29682 | **TERVERIFIKASI** | 801976ccea25644e |
| 22 | Kumar2022EESR | EESR: Energy efficient sector-based routing protocol for rel… | 10.1016/j.comcom.2022.06.011 | - | **MENUNGGU UNDUH-MANUAL** | - |
| 23 | Lu2020EDORQ | Energy-Efficient Depth-Based Opportunistic Routing with Q-Le… | 10.3390/s20041025 | https://www.mdpi.com/1424-8220/20/4/1025/pdf | **TERVERIFIKASI** | 29bde8a13c7985ab |
| 24 | Sun2025FLRAF | A Three-Dimensional Routing Protocol for Underwater Acoustic… | 10.3390/jmse13040692 | https://www.mdpi.com/2077-1312/13/4/692/pdf | **TERVERIFIKASI** | 1a4f7b13d172d1c9 |
| 25 | Wadud2019 | An Energy Balanced Efficient and Reliable Routing Protocol f… | 10.1109/ACCESS.2019.2955208 | https://ieeexplore.ieee.org/ielx7/6287639/860070 | **TERVERIFIKASI** | caf89077deee76c2 |
| 26 | Dao2016DASF | A Deadline-Aware Scheduling and Forwarding Scheme in Wireles… | 10.3390/s16010059 | https://www.mdpi.com/1424-8220/16/1/59/pdf | **TERVERIFIKASI** | fef349dcf2a3efe5 |

## Menunggu unduh-manual (1 file)

- **EESR: Energy efficient sector-based routing protocol for reliable data communication in UWSNs**
  - DOI: `10.1016/j.comcom.2022.06.011`
  - Jurnal: Computer Communications Vol. 192 (Elsevier, 2022, hlm. 268–278) — **berbayar**, nol jalur OA (Unpaywall/OpenAlex/Semantic Scholar: tidak ada), semua mirror Sci-Hub tidak terjangkau dari jaringan ini.
  - Cara: unduh dari ScienceDirect (akses institusi/kampus), atau Sci-Hub manual dari perangkat Anda, lalu simpan sebagai:
    `reference/papers/22. EESR - Energy efficient sector-based routing protocol for reliable data communication in UWSNs.pdf`
  - Setelah file masuk: jalankan ulang `python reference/metadata/final3_refs.py` (validasi) atau laporkan ke orkestrator untuk diverifikasi & dimasukkan ke MANIFEST.

## Jumlah akhir
- Tesis (kanonik): **14** — nomor [1]–[14].
- Paper (baru): **11 terverifikasi + 1 menunggu manual** — nomor 15–26 (nomor 22 = EESR pending).
- Nomor 26 = Dao et al. 2016 (akronim DASF lain) — dipakai sebagai disclaimer pemilihan nama di paper.
- Total: **26 referensi** (target user: 20+ / 25+).
