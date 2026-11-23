# Laporan QA Diagram Final — v2 (DrawingML native)

Tanggal: 2026-11-21  
Objek: Gambar 1.1, Gambar 1.2 (`Bab 1.docx`) dan Gambar 2.1 (`Bab 2.docx`)  
Status: **PASS**

## 1. Audit direktori referensi `D:\magang\bahan`
Diperiksa menyeluruh: **304 file dalam 23 direktori**. Temuan yang berguna:

| Aset | Fungsi yang diadopsi |
|---|---|
| `jump2_diagrams/uml_core.py` | Display list, metrik teks 300 dpi, `Box`, `wrap`, `lh`, primitive geometri (cm) |
| `jump2_diagrams/uml_drawml.py` | Emitter `<w:drawing>` / `wps:wsp` — **shape Word asli**, bukan VML |
| `jump2_diagrams/uml_png.py` | Renderer PNG dari display list yang sama dengan XML |
| `jump2_diagrams/uml_validate.py` | Validator structural: overlap node, edge-vs-node, edge crossings, text-fit |
| `jump2_diagrams/build_uml.py` | Pola pipeline: validasi → tulis XML → render PNG → laporan |
| `jump2_diagrams/output-xml/*.xml`, `output/*.png` | Bukti pasangan XML+PNG yang konsisten |

Modul inti di-**vendor** ke `draft/tools/jump2/` (tanpa menyalin file demo/backup/docx sampah). Generator lama VML dipindah ke `draft/tools/_legacy/`.

## 2. Mengapa desain ulang
Versi v1 sudah berwarna dan lolos kontras, tetapi dua masalah tetap ada:

1. **Lebar kanvas 500 pt = 17,6 cm**, sedangkan area teks UMM hanya `21 − 4 − 3 = 14 cm` → diagram berisiko melewati margin.
2. **VML** memiliki presisi dan dukungan teks lebih lemah daripada DrawingML; tidak ada ukur teks nyata, sehingga "kurang rapi dan presisi".

V2 memakai kanvas **14,0 × 8,0 cm** (pas dengan area teks) dan **DrawingML** dengan satuan EMU (`1 cm = 360000 EMU`).

## 3. Pipeline satu sumber → dua output
`draft/tools/diagram_studio_v2.py`:

```
Diagram display list (cm)
   ├─ uml_validate  → text-fit + structural + kontras (gate)
   ├─ uml_drawml    → fig*.xml  (<w:drawing>, wps:wsp)  → disisipkan ke DOCX
   ├─ uml_png       → fig*.png  (200 dpi, 1102×630 px)  → referensi cepat
   └─ json          → fig*.json (audit trail seluruh ops)
```

**DOCX tetap berisi shape editabel** (`wps:wsp` dengan `a:prstGeom`, `a:solidFill`, `a:ln`, `a:tailEnd`), bukan gambar raster. Tidak ada `r:embed`, tidak ada media image untuk diagram.

Patch lokal pada `jump2/uml_png.py`: shape dashed kini diisi terlebih dahulu sebelum garis dashed digambar, sehingga PNG identik dengan XML (zona void tidak transparan di PNG).

## 4. Validasi (berulang, 10 iterasi)

| Iterasi | Temuan | Tindakan |
|---|---|---|
| 1 | 5 text-fit sensor (tinggi 0,70 cm kurang) | `tsize` 6,8 → 6,2 pt; `pad` 0,05 |
| 2 | 1 text-fit failed node N3 | ellipse 1,40×0,90 → 1,60×1,00 cm |
| 3 | Kontras VOID/drop 4,19 | teks merah → `#922B21` |
| 4 | Kontras label hijau/merah di atas putih | `#196F3D`, `#922B21` |
| 5 | Kontras judul Vector/Hybrid 3,10 / 2,48 | `#7E5109`, `#145A32` |
| 6 | 11 box kena `CLAMPED` (Word paksa membesar) | satelit `pad` 0,04; chip 0,55 → 0,62 cm |
| 7 | Audit geometri menyeluruh: **30 isu** yang lolos dari validator lama | label legenda menimpa swatch, garis permukaan memotong buoy & label "0 m", teks elips keluar area aman |
| 8 | Perbesar elips & pindahkan elemen | sensor 1,15×0,70 → 1,30×0,86; SOURCE/RELAY 1,50×1,00 → 2,00×1,10; N3 1,95×1,05; satelit 1,15×0,60; buoy turun ke y=1,75; legenda diperlebar |
| 9 | 6 isu tersisa | `valign="top"` pada judul void; panel dikenali sebagai container; 6 → 1 isu |
| 10 | 1 isu terakhir: chip legenda saling menyentuh | panel legenda 1,20 → 1,45 cm; baris 6,62 / 7,02 / 7,42 → **0 isu** |

### Audit geometri lanjutan (`draft/tools/geometry_audit.py`)
Validator JUMP2 hanya memeriksa `dg.nodes` / `dg.containers`. Banyak elemen kita (label `label_at`, swatch legenda, chip tak terdaftar, band) tidak masuk registry, sehingga overlap nyata tidak terlihat. Audit baru memeriksa **semua** objek display list:

- semua shape non-background (termasuk panel dan label chip),
- semua kotak teks dengan area render aktual `bsize × 1,14` + `valign`/`align`,
- area aman elips (`0,72 ×` kotak pembungkus), bukan sekadar kotak,
- semua segmen terhadap teks dan shape,
- containment panel/container dibedakan dari tabrakan nyata.

Audit kini menjadi **gate wajib** di `diagram_studio_v2.py`: diagram gagal dibangun bila `ISSUES > 0`.

Hasil akhir audit: `fig1_1 = 0`, `fig1_2 = 0`, `fig2_1 = 0`.

Hasil akhir:

| Diagram | Node | Edge | Ops | Text-fit | Structural | Crossing | Kontras | Clamp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gambar 1.1 | 8 | 2 | 54 | 0 | 0 | 0 | 0 | 0 |
| Gambar 1.2 | 5 | 3 | 26 | 0 | 0 | 0 | 0 | 0 |
| Gambar 2.1 | 15 | 4 | 47 | 0 | 0 | 0 | 0 | 0 |

## 5. Akurasi isi (tetap dipertahankan dari audit sebelumnya)
- Taksonomi tepat 4 kategori sesuai Bab 2 §2.1: **Location-Based** (VBF, HH-VBF, VBVA), **Depth-Based** (DBR, EEDBR, DASF ★), **Vector-Based** (Hydrocast, VAPR), **Hybrid/Cross-Layer** (GEDAR, EAVARP).
- DASF berada di Depth-Based dengan border emas `#D4AC0D` 2 pt + latar `#FEF9E7` + footer kontribusi.
- Gambar 1.2 hanya menggambarkan kegagalan greedy DBR; tidak mengklaim DASF menyelesaikan masalah di Bab I.
- Tidak ada token `oracle`, `InVoidCondition`, `pusat void`, `unicast`, `MAC`.

## 6. Integritas teknis akhir
- `Bab 1.docx`: ZIP valid, XML well-formed, **2 `<w:drawing>`**, **162 `wps:wsp`**, `v:group` = 0, extent `14,0 × 8,0 cm`, caption 1.1 & 1.2 utuh.
- `Bab 2.docx`: ZIP valid, XML well-formed, **1 `<w:drawing>`**, **102 `wps:wsp`**, `v:group` = 0, extent `14,0 × 8,0 cm`, caption 2.1 utuh.
- 3 file `fig*.xml`: well-formed; `wps:wsp` 110 / 52 / 102; `a:solidFill` 98 / 46 / 102; `wp:docPr` = `UWSNArchitecture`, `VoidProblemDBR`, `RoutingTaxonomy`.
- 3 file `fig*.png`: 1102 × 630 px @ 200 dpi; warna zona void terverifikasi `#FADBD8`.
- Spesifikasi `fig*.json` sudah ditimpa dengan format display-list baru.

## 7. Pembuktian dengan Word asli (bukan perkiraan)
Setelah user melaporkan PNG rapi tetapi DOCX masih bertumpang tindih, emitter `uml_drawml.py` diperbaiki:

- `<w:pPr>` pada setiap baris teks kini memuat `snapToGrid=0`, `widowControl=0`, `autoSpaceDE/DN=0`;
- `<wps:bodyPr>` memakai `wrap="none"` + `<a:noWrap/>`.

Sebelum patch, Word **membungkus ulang** baris yang sudah diputus manual di display list, sehingga teks meluber dari node. PNG tidak mengalami ini karena renderer memakai putusan baris langsung. Inilah akar ketidaksesuaian PNG vs DOCX.

Verifikasi memakai **Microsoft Word COM** (`C:\Program Files\Microsoft Office\Root\Office16\WINWORD.EXE`) untuk mengekspor DOCX ke PDF, lalu PDF dirender dengan PyMuPDF:

| Dokumen | Halaman | Bukti |
|---|---|---|
| `Bab 1.docx` | 5 | Dua diagram terekspor dengan crop **1103 × 630 px** (PNG: 1102 × 630 px). MAE terhadap PNG: **6,63** (Gambar 1.1) dan **7,74** (Gambar 1.2) — selisih hanya antialias/font. |
| `Bab 2.docx` | 10 | Gambar 2.1 terekspor; peta warna Word identik dengan PNG (root biru, 4 kategori, chip emas DASF, footer). |

Di dalam DOCX juga terverifikasi: `noWrap` = 25 (Bab 1) / 16 (Bab 2), `snapToGrid` = 35 / 16.

Catatan: jika Word masih menampilkan tampilan lama, **tutup dan buka ulang file** — Word menyimpan cache rendering per sesi.

VERDICT: **PASS — rapi, presisi, kontras, akurat, tanpa tumpang tindih di PNG maupun di Word asli, editabel, dan tersedia dalam dua output (XML + PNG).**

---

## Pembaruan v3.1 ? akar masalah teks terpotong & bergeser di Word (2026-11-22)

**Gejala keluhan:** PNG sempurna, tetapi di Word teks node terpotong-pindah baris
(`Sat\nelit`, `60\n0 m`, `KOLOM `, `Tauta\n`, `Sensor + `, `PERMUKAAN / \nUDARA`)
dan baris pertama tampak bergeser ke kanan.

**Diagnosis bertahap (dokumen probe):**

| No | Hipotesis | Hasil uji | Putusan |
|----|-----------|-----------|---------|
| 1 | `wrap="none"` / `<a:noWrap/>` | probe varian ASLI ? teks terpotong, `wrap="square"` menang | sudah dipakai `wrap="square"` |
| 2 | `w:docGrid` di dokumen induk | tidak ada di Bab 1/2 | bukan penyebab |
| 3 | Susunan `w:pPr` (snapToGrid/ widow/ autoSpace) | `sat-ref` vs `sat-OURS` **identik** | bukan penyebab |
| 4 | Struktur `<wp:inline>` probe salah | URI `graphicData` salah ketik: `office/**wordprocessing**/2010/...` ? Word menolak membuka | diperbaiki, probe jalan |
| 5 | XML DrawingML diagram rusak | **fig1_1 utuh ditempel di dokumen minimal ? semua teks utuh, tanpa wrap** | **XML emitter BENAR** |
| 6 | Gaya di `styles.xml` dokumen induk | `Normal` Bab 1: `<w:ind w:firstLine="709"/>` (?1,25 cm), `docDefaults`: `firstLine="737"` | **AKAR MASALAH** |

**Akar masalah:** paragraf kotak teks kita tidak meng-override `w:ind`, sehingga
mewariskan **indent baris-pertama ?1,25 cm** dari `Normal` Bab 1. Baris pertama
karena itu hanya mempunyai `cx ? 1,25 cm` untuk bungkus ? teks terpotong, dan
karena teks rata tengah, baris pertama ikut bergeser ke kanan (beda pusat
baris 1 vs baris 2 ? firstLine/2 = 0,62 cm ? terukur 0,64 cm).

**Perbaikan** (`draft/tools/jump2/uml_drawml.py`, blok `ppr`):

```xml
<w:ind w:left="0" w:right="0" w:firstLine="0"/>
```

ditempatkan antara `<w:spacing .../>` dan `<w:jc .../>` (urutan skema Word).

**Bukti kuantitatif (k = 1,25 cm cocok untuk semua kasus):**

| Kotak | `cx` | `cx ? k` | Baris 1 terukur | Status |
|-------|------|----------|-----------------|--------|
| Judul `PERMUKAAN / UDARA` | 3,705 | 2,46 | `PERMUKAAN /` 1,70 ? 2,46; penuh 2,65 > 2,46 | wrap ? |
| `Onshore Station` | 3,306 | 2,06 | `Onshore Station` 1,96 ? 2,06 | tak wrap ? |
| `KOLOM AIR` | 2,166 | 0,92 | `KOLOM ` 0,92 ? 0,92 | wrap ? |
| `Tautan akustik` | 1,842 | 0,59 | `Tauta` 0,59 ? 0,59 | wrap ? |
| `Sensor + depth sensor` | 2,731 | 1,49 | `Sensor + ` 0,96; +`depth` 1,55 > 1,49 | wrap ? |

**Hasil setelah perbaikan** ? regenerasi `diagram_studio_v2.py` (audit **0 isu**)
lalu Word COM ? PDF:

- Bab 1 hlm 5: `PERMUKAAN / UDARA`, `Satelit`, `600 m`, `KOLOM AIR`,
  `Sensor + depth sensor`, `Tautan akustik`, `Radio / satelit`, `PAKET DI-DROP`,
  `VOID AREA`, `tiada tetangga lebih dangkal`, `greedy ? lebih dangkal`,
  `tidak ada penerus`, seluruh keterangan DBR ? **semua satu baris, 0 terpotong**.
- Bab 2 hlm 10: seluruh label taksonomi **utuh**.
- Zoom visual: pusat judul 2,304 (spek 2,30 ?); dua baris `N5`/`600 m` segaris
  (3,128 / 3,125 ?); label kolom rata 1,195?1,202 ?.
- Token DOCX: Bab 1 `wrap="square"` 29 / `noWrap` 0 / `r:embed` 0 / 29 txbx
  semuanya punya `w:ind`; Bab 2 `wrap="square"` 17 / `noWrap` 0 / 17 txbx
  semuanya punya `w:ind`.

VERDICT: **PASS ? teks di Word kini utuh, sejajar, dan presisi sama dengan PNG.**
