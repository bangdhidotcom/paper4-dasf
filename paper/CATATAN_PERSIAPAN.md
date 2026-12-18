# Catatan Persiapan Paper — Status & Keputusan (2026-12-18)

Dokumen ini mengikat keputusan persiapan sebelum penyusunan naskah paper jurnal.
Sumber angka: naskah tesis (DOCX final), `paper/tabel_statistik_paper.md`,
`reference/metadata/verifikasi_referensi_baru.md`.

## 1. Keputusan akronim DASF — REKOMENDASI: PERTAHANKAN

**Fakta bentrok:** Dao, Yoon & Kim (2016), *"A Deadline-Aware Scheduling and
Forwarding Scheme in Wireless Sensor Networks"*, Sensors 16(1):59,
DOI `10.3390/s16010059` — memakai akronim **DASF** untuk domain berbeda
(scheduling/duty-cycle WSN darat, bukan routing UWSN). File PDF sudah diverifikasi
dan tersimpan sebagai referensi **[26]**.

**Keputusan: tetap memakai DASF (Depth-Aware Sector-based Forwarding)** dengan
alasan:
1. **Domain berbeda** — akronim wajar dipakai per-domain; Dao = scheduling WSN,
   kita = routing UWSN berbasis kedalaman. Tidak ada protokol routing UWSN lain
   yang memakai DASF (dicek Des 2026).
2. **Biaya penggantian sangat besar** — simbol kode `AquaSimDASF`, nama protokol
   di harness/CLI,115 halaman tesis, seluruh DOCX/PDF, dan memori proyek sudah
   konsisten dengan DASF.
3. **Mitigasi untuk paper** (wajib saat penyebutan pertama di related work):
   satu kalimat disclaimer — mis. *"…hereafter DASF (Depth-Aware Sector-based
   Forwarding), not to be confused with the deadline-aware scheduling and
   forwarding scheme of Dao et al. [26].*

**Alternatif jika penguji/dosen bersikeras mengganti** (urutan prioritas):
- `DSF` — Depth-aware Sector Forwarding (singkat; perlu cek ulang bentrok baru).
- **Tidak disarankan**: mengubah kode + tesis demi akronim → risiko inkonsistensi
  jauh lebih besar daripada manfaatnya.

**Status: KEPUTUSAN MENUNGGU KONFIRMASI DOSEN** — rekomendasi teknis = pertahankan.

## 2. Referensi — SIAP (26 entri)

| Blok | Jumlah | Status |
|---|---:|---|
| Tesis (nomor [1]–[14]) | 14 | Tervalidasi penuh (Crossref + SHA-256), file `N. Judul.pdf` |
| Paper tambahan (15–21, 23–26) | 11 | Tervalidasi 3 lapis (Crossref + %PDF + judul halaman-1), file `N. Judul.pdf`, tercatat di MANIFEST |
| EESR [22] (Elsevier) | 1 | **Menunggu unduh-manual** — lihat `reference/metadata/verifikasi_referensi_baru.md` |
| **Total** | **26** | Memenuhi syarat KINETIK (≥20) dan target 25+ |

Pemetaan nomor ↔ file ↔ DOI: `MANIFEST.json` + `paper/daftar_pustaka.md`.

## 3. Tabel statistik untuk paper — SIAP

`paper/tabel_statistik_paper.md` (27 baris, dibangkitkan dari 1080 JSON):
- ΔPDR, menang, **p mentah + p Holm**, K5+ nominal (**11**), lolos Holm
  (**6** @α=0,05; **3** @α=0,01), **rank-biserial** (K5+: 0,58–0,99 = besar),
  **MDES** (2,7–9,0 pp).
- Sensitivitas tanpa seed 1: **11/11 tetap bertahan**.
- Trade-off delay +716 ms (SPARSE/LARGE_VOID vs VBF) — tetap diungkap.

## 4. Persyaratan KINETIK (terverifikasi 2026-12-18) vs kondisi kita

| Syarat KINETIK | Status |
|---|---|
| 6–10 halaman, template resmi, Bahasa Inggris | ⏳ Belum — pekerjaan utama penyusunan |
| Minimal20 referensi journal relevan | ✅ 26 (dgn catatan [22] pending) |
| Disarankan mengutip artikel KINETIK | ⏳ Pilih 1–2 artikel KINETIK relevan saat menyusun (cek di kinetik.umm.ac.id) |
| Kontribusi jelas di abstrak/pengantar | ✅ bahan lengkap (recovery terbatas non-flooding + 11 K5+ + generalisasi) |
| Data/mendukung eksperimen | ✅ 1080 run + statistik lengkap |
| APC Rp1.500.000 (≤10 hal), submission gratis, review ≤3 bulan | ✅ sudah diketahui |

## 5. Yang masih menunggu

1. **Konsultasi dosen** — angle/klaim/venue final (gerbang utama penyusunan).
2. **Unduh manual EESR [22]** → letakkan sebagai `22. EESR - Energy efficient sector-based routing protocol....pdf` lalu laporkan agar diverifikasi + masuk MANIFEST.
3. Penyusunan naskah paper (IMRaD Inggris 6–10 hal) di folder `paper/` — **belum dimulai**.
4. (Opsional) commit & push seluruh perubahan round20 + referensi.

## 6. Pekerjaan yang sudah TUNTAS (tidak perlu disentuh lagi)

- Naskah tesis: P0/P1/P2 audit lengkap, F1–F9, "Level"→dua mode, RM3 contoh,
  daftar gambar,3 figur DrawingML baru (round20b/c), DOCX+PDF sinkron.
- Statistik: Holm, sensitivitas seed-1, effect size, MDES.
- Referensi: rename `N. Judul.pdf` + perbaikan5 DOI cacat + 11 paper baru.
- Repo: xlsx basi dihapus; harness generalisasi tersimpan & ter-push.
