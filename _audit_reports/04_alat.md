# Audit 04 — Ketersediaan Alat (Windows + WSL)

**Tanggal audit:** 2026-11-25  
**Sifat:** READ-ONLY. Tidak ada file project yang diubah; satu-satunya file yang ditulis adalah laporan ini. Tidak ada instalasi.  
**Lingkungan Windows:** PowerShell, Python `C:\Python314\python.exe`.  
**Lingkungan WSL:** `wsl -d Ubuntu -u xsar -- <perintah>` (cwd default saat diakses dari repo: `/mnt/e/paper-4/research`; home `/home/xsar`).

---

## 1. Ringkasan eksekutif

**PAKAI (terverifikasi dengan perintah nyata):**

| Lingkungan | Alat | Versi hasil verifikasi |
|---|---|---|
| Windows | Python `C:\Python314\python.exe` | 3.14.0 (MSC v.1944, 64-bit) |
| Windows | Pandoc | 3.6 (`+server +lua`, Lua 5.4) |
| Windows | TeX Live 2026 (`pdflatex`, `xelatex`, `latexmk`) | pdfTeX 3.141592653-2.6-1.40.29; XeTeX 3.141592653-2.6-0.999998 |
| Windows | Graphviz `dot` (terpasang, tapi **tidak di PATH**) | 16.1.0 (20260904.0139) |
| Windows | Word COM Automation | Word 16.0, Build 16.0.10417 (instantiate + Quit berhasil) |
| Windows | Modul Python | docx, matplotlib, numpy, pandas, scipy, PIL, lxml, seaborn, sympy; pywin32; pypandoc |
| WSL | ImageMagick `magick` | 7.1.2-18 Q16 x86_64 (dependency SVG `rw+`) |
| WSL (lintas) | **Windows Python lewat `/mnt/c/Python314/python.exe`** | 3.14.0 + numpy 2.3.5 + python-docx 1.2.0 (jembatan paling penting) |

**TIDAK ADA / TIDAK DAPAT DIPAKAI:**

| Alat | Windows | WSL | Catatan |
|---|---|---|---|
| LibreOffice / `soffice` | TIDAK ADA | TIDAK ADA | Tidak ada di PATH maupun direktori Program Files / `/usr/lib/libreoffice`, `/snap`, `/opt` |
| Mermaid CLI `mmdc` | TIDAK ADA | TIDAK ADA | `npx` ada, tetapi `@mermaid-js/mermaid-cli` tidak terpasang global; tidak menginstal |
| ImageMagick `magick` | TIDAK ADA | **ADA** | Windows `magick`, `convert` ImageMagick tidak ditemukan |
| Graphviz `dot` | ADA (path penuh) | TIDAK ADA | Windows: `C:\Program Files\Graphviz\bin\dot.exe` |
| Pandoc | ADA | TIDAK ADA | — |
| LaTeX | ADA (TeX Live) | TIDAK ADA | MiKTeX juga tidak ditemukan |
| `cairosvg` | **import GAGAL** | modul TIDAK ADA | Windows: paket 2.9.1 terdaftar, tapi `import cairosvg` → `OSError: no library called "cairo-2" / libcairo-2.dll was found` |
| `plotly` | TIDAK ADA | TIDAK ADA | Tidak ada metadata distribusi |
| `opencv` (`cv2`) | TIDAK ADA | TIDAK ADA | Bagian opsional `docx_shape_diagram.py` tidak aktif |
| `pip` di WSL native | — | TIDAK ADA | `/usr/bin/python3: No module named pip`; `site-packages` kosong |
| Font Times New Roman di WSL | ADA (Windows) | **TIDAK ADA** | `fc-match 'Times New Roman'` → Nimbus Roman; `fc-list | grep -i 'times new'` kosong |

---

## 2. Tabel ketersediaan lintas-lingkungan (status + perintah verifikasi)

| No | Alat | Perintah verifikasi | Windows | WSL Ubuntu (xsar) |
|---|---|---|---|---|
| 1 | Python | `python --version` / `python3 --version` | **3.14.0** (`C:\Python314\python.exe`) | **3.14.4** (`/usr/bin/python3`, GCC 15.2.0) |
| 2 | Pandoc | `pandoc --version` | **pandoc.exe 3.6**, `C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe` | `NOT_FOUND` |
| 3 | pdflatex | `pdflatex --version` | **pdfTeX 3.141592653-2.6-1.40.29 (TeX Live 2026)**, `E:\texlive\2026\bin\windows\pdflatex.exe` | `NOT_FOUND` |
| 4 | xelatex | `xelatex --version` | **XeTeX 3.141592653-2.6-0.999998 (TeX Live 2026)** | `NOT_FOUND` |
| 5 | LaTeX engine lain | `latexmk --version`, `tectonic --version` | latexmk ADA; tectonic TIDAK ADA | keduanya TIDAK ADA |
| 6 | MiKTeX | cek path + `Get-Command miktex*` | TIDAK ADA (yang ada TeX Live 2026) | TIDAK ADA |
| 7 | LibreOffice | `soffice --version` | `NOT_FOUND` | `NOT_FOUND` |
| 8 | Graphviz | `dot -V` | `$env:PATH` tidak memuat; path penuh `C:\Program Files\Graphviz\bin\dot.exe` → **dot - graphviz version 16.1.0 (20260904.0139)** | `NOT_FOUND` |
| 9 | Mermaid CLI | `mmdc --version` | `NOT_FOUND` (`npm list -g`: tidak ada `mermaid-cli`) | `NOT_FOUND` (`npx` tersedia lewat `/mnt/c/Program Files/nodejs`) |
| 10 | ImageMagick | `magick -version` | `NOT_FOUND` | **Version: ImageMagick 7.1.2-18 Q16 x86_64 23822**, `/usr/bin/magick` |
| 11 | Word COM | `New-Object -ComObject Word.Application` → `Quit()` | **OK**, Version 16.0 / Build 16.0.10417; tidak ada process WINWORD tersisa | tidak relevan |
| 12 | Font TNR | `fc-match 'Times New Roman'` | `C:\Windows\Fonts\times.ttf`, `timesbd.ttf`, `timesbi.ttf`, `timesi.ttf` ADA | **NimbusRoman-Regular.otf "Nimbus Roman" "Regular"** (substitusi; TNR asli tidak ada) |
| 13 | Template dotx | `Get-ChildItem -Recurse -Filter *.dotx` | **0 file `.dotx`** | — |

Catatan verifikasi LaTeX Windows juga tercatat: `E:\texlive\2026\bin\windows\` berisi `pdflatex.exe`, `xelatex.exe`, `latexmk.exe` (bin `bibtex`/`biber`/`makeindex` tidak termasuk dalam filter pencarian yang dijalankan, jadi tidak dinyatakan di sini).

---

## 3. Hasil import modul Python (perintah nyata, bukan tebakan)

Perintah Windows (dijalankan persis, ringkas):

```powershell
$lines = @(
"import sys, importlib, importlib.metadata as md",
"print('PYTHON', sys.version.replace(chr(10),' '))",
"mods = [('docx','python-docx'),('matplotlib','matplotlib'),('numpy','numpy'),('pandas','pandas'),('scipy','scipy'),('PIL','Pillow'),('lxml','lxml'),('cairosvg','cairosvg'),('plotly','plotly'),('seaborn','seaborn'),('sympy','sympy')]",
"for n,pkg in mods:",
"    try:",
"        m = importlib.import_module(n)",
"        try: v = md.version(pkg)",
"        except Exception: v = getattr(m,'__version__','?')",
"        print(n,'OK',v)",
"    except Exception as e:",
"        print(n,'FAIL',type(e).__name__,str(e))"
)
C:/Python314/python.exe -c ([string]::Join("`n", $lines))
```

Perintah WSL (per modul, karena sistem import gagal semua):

```powershell
wsl -d Ubuntu -u xsar -- python3 -c "import importlib,importlib.metadata as md; m=importlib.import_module('numpy'); print('OK',md.version('numpy'))"
```

| Modul | Windows 3.14.0 | WSL native 3.14.4 | Keterangan |
|---|---|---|---|
| `docx` (python-docx) | **OK 1.2.0** | FAIL `ModuleNotFoundError` | — |
| `matplotlib` | **OK 3.10.7** | FAIL `ModuleNotFoundError` | — |
| `numpy` | **OK 2.3.5** | FAIL `ModuleNotFoundError` | — |
| `pandas` | **OK 2.3.3** | FAIL `ModuleNotFoundError` | — |
| `scipy` | **OK 1.18.0** | FAIL `ModuleNotFoundError` | — |
| `PIL` (Pillow) | **OK 13.0.0** | FAIL `ModuleNotFoundError` | — |
| `lxml` | **OK 6.1.1** | FAIL `ModuleNotFoundError` | — |
| `cairosvg` | **GAGAL** (paket 2.9.1 ada, `import` → `OSError`, pustaka `libcairo-2.dll` tidak ditemukan) | FAIL `ModuleNotFoundError` | Jangan dipakai untuk SVG→PNG di Windows |
| `plotly` | FAIL `ModuleNotFoundError` (metadata tidak ada) | FAIL `ModuleNotFoundError` | — |
| `seaborn` | **OK 0.13.2** | FAIL `ModuleNotFoundError` | — |
| `sympy` | **OK 1.14.0** | FAIL `ModuleNotFoundError` | — |
| `cv2` | FAIL `ModuleNotFoundError` | — | Opsional untuk `docx_shape_diagram.py analyze` |
| `win32com` (pywin32 312) | **OK** | — | Alternatif Word COM dari Python |
| `pypandoc` | **OK** (tetapi biner pandoc tidak di PATH Python; pakai `subprocess` dengan path eksplisit) | — | — |

**Jembatan WSL → Python lengkap (terverifikasi):**

```powershell
wsl -d Ubuntu -u xsar -- /mnt/c/Python314/python.exe -c "import sys;print(sys.version.split()[0]);import numpy,docx;print(numpy.__version__,docx.__version__)"
# → 3.14.0 ; 2.3.5 ; 1.2.0
```

Artinya: skrip build/docx tetap bisa dijalankan dari dalam WSL dengan memanggil Python Windows, selama path project memakai `/mnt/e/paper-4/research` (skrip existing banyak yang hardcode `E:\...`, jadi lebih aman dijalankan native Windows).

---

## 4. Word COM, font, dan template

### 4.1 Word COM (Windows)

Perintah:

```powershell
$w = New-Object -ComObject Word.Application -ErrorAction Stop
$w.Visible = $false; $w.DisplayAlerts = 0
Write-Output ("OK " + $w.Version + " / " + $w.Build)
$w.Quit()
```

Hasil: **OK 16.0 / 16.0.10417**; `Get-Process WINWORD` setelahnya = none (tidak ada orphan process). Tidak ada dokumen yang dibuat/disimpan saat audit.

Word COM dipakai existing script `draft/tools/word_to_pdf.ps1`:

```powershell
powershell -File "E:\paper-4\research\draft\tools\word_to_pdf.ps1" `
  -Doc "E:\paper-4\research\draft\per_bab\Bab 4.docx" `
  -Pdf "E:\paper-4\research\draft\per_bab\Bab 4.pdf"
```

### 4.2 Font Times New Roman

- Windows: `C:\Windows\Fonts\times.ttf`, `timesbd.ttf`, `timesbi.ttf`, `timesi.ttf` → **ADA**; Word COM akan merender TNR dengan benar.
- WSL: `wsl -d Ubuntu -u xsar -- fc-match 'Times New Roman'` → `NimbusRoman-Regular.otf: "Nimbus Roman" "Regular"`; `fc-list | grep -i 'times new'` → kosong. **Times New Roman tidak tersedia di WSL.** Konsekuensi: jangan pakai WSL/LibreOffice untuk proof layout akhir; pakai Word COM di Windows (PDF via `word_to_pdf.ps1`).

### 4.3 Template / style existing

- `Get-ChildItem E:\paper-4\research -Recurse -Filter *.dotx` → **0 hasil**.
- Template de facto (`--reference-doc`): `E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx` (dipakai `run_pandoc.py` dan `build_docx_per_bab.py`).
- Contoh format pedoman: `E:\paper-4\research\draft\pedoman-penulisan\contoh.docx`.
- Docx per bab: `draft\per_bab\Bab 1.docx` … `Bab 5.docx`.
- Docx lain: `draft\_discard\Bab 1_updated.docx`; 26 file di `draft\tools\_work\` (`Bab1.docx_orig.docx` … `Bab4.docx_orig.docx`, `bis_*.docx`, `iso_T*.docx`, `probe_*.docx`, dll — artifact eksperimen, bukan sumber produksi).

Rekomendasi: tetap pakai file `draft\final\...docx` sebagai `--reference-doc`; jangan membuat `.dotx` baru kecuali diperlukan.

---

## 5. Inventaris script relevan di `draft\tools`

Sebagian besar script **tanpa argparse**, path hardcode ke `E:\paper-4\research`, dan dijalankan langsung lewat `if __name__ == "__main__"`. Hanya `docx_shape_diagram.py` yang memiliki CLI subcommand sungguhan.

| Script | Fungsi (dari header/docstring/kode) | Cara panggil |
|---|---|---|
| `draft\tools\preprocess.py` |Membersihkan Markdown: `[@Key]` → `[1]`…`[14]`, hapus marker LaTeX, tulis `bab1.md`, `bab2.md`, `bab3_draft.md`, `bab4_results.md`, `bab5_draft.md` ke `tools\_work\`. **Peringatan:** mengubah `$...$` jadi teks Unicode, sehingga **menghilangkan input OMML untuk Pandoc**. | `C:\Python314\python.exe draft\tools\preprocess.py` (jalankan sebelum `run_pandoc.py` bila sitasi perlu dinomori) |
| `draft\tools\run_pandoc.py` |Loop 5 pasangan MD→DOCX memakai Pandoc 3.6: `-f markdown+pipe_tables -t docx --reference-doc=<file final.docx> -o draft\per_bab\Bab N.docx`. Ini jalur utama regenerate per bab. | `C:\Python314\python.exe draft\tools\run_pandoc.py` |
| `draft\tools\build_docx_per_bab.py` |Fallback python-docx: memakai template final, memecah `content_bab1_bab2_fixed.md` menjadi Bab 1/2 dan membangun Bab 3/4/5 dari MD; `build_all()` di `__main__`. | `C:\Python314\python.exe draft\tools\build_docx_per_bab.py` |
| `draft\tools\finish_docx.py` |Menambah/gaya `Caption` (TNR 10 pt, center) dan menyisipkan XML shape dari `draft\gambar\fig1_1…, fig1_2…, fig2_1…` ke Bab 1/2 (peta `CAPTIONS` / `SHAPE_FILES`). | `C:\Python314\python.exe draft\tools\finish_docx.py` |
| `draft\tools\finishing.py` |Format akhir A4: margin kiri 4 / kanan 3 / atas 4 / bawah 3 cm; footer nomor halaman field `PAGE`; TNR 12 pt; diterapkan ke semua docx di `draft\per_bab`. | `C:\Python314\python.exe draft\tools\finishing.py` |
| `draft\tools\diagram_studio_v2.py` |Bab 1/2: 3 diagram (arsitektur UWSN, void, taksonomi routing) via vendored `jump2` (`uml_core` → `uml_drawml` → `uml_png` → `uml_validate`) + `geometry_audit`; hasil `draft\gambar\fig*.xml/.png/.json`, di-inject sebagai **DrawingML `wps:wsp` editabel** ke Bab 1/2. Kanvas 14,0 × 8,0 cm. | `C:\Python314\python.exe draft\tools\diagram_studio_v2.py` |
| `draft\tools\fig_lib.py` |Library bersama (bukan CLI): `verify`, `emit`, `inject_figure`, `has_figure`, `to_pdf`, `find_page_with`, `check_strings`, `token_report`, konstanta warna; aturan kanvas 14 cm, shape Word editabel, verifikasi akhir Word COM→PDF→ekstraksi teks/PIL. | `from fig_lib import ...` (diimpor oleh fig_studio_bab3/bab4) |
| `draft\tools\fig_studio_bab3.py` |4 figur metodologi DASF (`fig3_1_alur_penelitian` … `fig3_4_dua_level_dasf`): `verify() → emit() → inject_figure() → to_pdf() → find_page_with() → check_strings() → token_report()`; output XML+PNG 200 dpi+JSON, inject ke `Bab 3.docx`. | `C:\Python314\python.exe draft\tools\fig_studio_bab3.py` |
| `draft\tools\fig_studio_bab4.py` |Figur hasil (`fig4_1_pdr_skenario`, `fig4_2_delta_pdr`) dari `fig_lib`; emit + inject ke `Bab 4.docx`. | `C:\Python314\python.exe draft\tools\fig_studio_bab4.py` |
| `draft\tools\docx_shape_diagram.py` |Satu-satunya dengan **argparse**; menganalisis gambar/raster di DOCX dan menggantinya dengan shape Word/VML editabel dari JSON spec; subcommand `analyze`, `apply`, `validate`. `cv2`/`numpy` opsional (cv2 tidak terpasang → fitur analisis terbatas). | `python docx_shape_diagram.py analyze INPUT.docx [--out-dir DIR]`; `python docx_shape_diagram.py apply INPUT.docx --spec SPEC.json --out OUT.docx [--layout auto|manual] [--engine compact-tree|graphviz|grid] [--dump-normalized-spec PATH]`; `python docx_shape_diagram.py validate INPUT.docx` |
| `draft\tools\geometry_audit.py` |Audit geometri diagram (benturan, clamp, text-fit) dipanggil `diagram_studio_v2.py`. | `from geometry_audit import audit` |
| `draft\tools\word_to_pdf.ps1` |`param([string]$Doc,[string]$Pdf)`; Word COM `ExportAsFixedFormat($Pdf, 17)`, menutup tanpa menyimpan. | `powershell -File ...\word_to_pdf.ps1 -Doc ... -Pdf ...` |
| `draft\tools\_legacy\diagram_studio.py` |Generator VML lama (satu spesifikasi → VML XML + preview PNG); **superseded** oleh `diagram_studio_v2.py`. | Referensi saja; jangan dipakai untuk build baru |
| `draft\tools\_legacy\validate_diagrams.py` |Validator VML lama (peta ASCII, benturan, batas, kontras). | Referensi saja |
| `draft\tools\_work\` |Scratch: `bab*.md` hasil preprocess, `Bab*.docx_orig.docx`, `bis_*.docx`, `iso_T*.docx`, `probe_*.docx/pdf/png`, folder `zoom\`. | Bukan sumber produksi; jangan dijadikan input final |

Aset diagram siap pakai ada di `draft\gambar\`: `fig1_1_arsitektur_uwsn`, `fig1_2_masalah_void`, `fig2_1_taksonomi_routing`, `fig3_1_alur_penelitian`, `fig4_1_pdr_skenario` (masing-masing `.xml`, `.png`, `.json`) plus `DIAGRAM_QA_REPORT.md`.

---

## 6. Rekomendasi alur kerja konkret

### (a) Diagram arsitektur / flowchart

**Pilihan utama — pipeline existing (shape Word editabel, sudah teruji):** pakai `diagram_studio_v2.py` untuk Bab 1/2, `fig_studio_bab3.py` untuk alur metodologi, `fig_studio_bab4.py` untuk figur hasil. Kanvas 14,0 cm; satu display list menghasilkan `.xml` (disisipkan ke DOCX sebagai `wps:wsp`), `.png` 200 dpi, `.json`.

```powershell
C:\Python314\python.exe E:\paper-4\research\draft\tools\diagram_studio_v2.py
C:\Python314\python.exe E:\paper-4\research\draft\tools\fig_studio_bab3.py
C:\Python314\python.exe E:\paper-4\research\draft\tools\fig_studio_bab4.py
C:\Python314\python.exe E:\paper-4\research\draft\tools\docx_shape_diagram.py validate "E:\paper-4\research\draft\per_bab\Bab 1.docx"
```

**Diagram baru cepat (non-editabel, raster) — Graphviz, path penuh karena tidak di PATH:**

```powershell
$dot = 'C:\Program Files\Graphviz\bin\dot.exe'
& $dot -Tpng -Gdpi=300 "E:\paper-4\research\draft\diagram\baru.dot" -o "E:\paper-4\research\draft\gambar\baru.png"
```

**Jangan pakai:** `mmdc` (tidak ada), `cairosvg` di Windows (libcairo hilang). Jika punya SVG dan butuh PNG 300 dpi:

```powershell
wsl -d Ubuntu -u xsar -- magick /mnt/e/paper-4/research/draft/figures/input.svg -density 300 /mnt/e/paper-4/research/draft/gambar/input.png
```

### (b) Grafik hasil eksperimen dari CSV

Pakai **Windows Python** (matplotlib 3.10.7 + pandas 2.3.3 + numpy 2.3.5). Contoh siap pakai dengan CSV riil di repo (kolom `density,void,protocol,pdr_mean,pdr_ci_lo,pdr_ci_hi`):

```powershell
C:\Python314\python.exe -c "import pandas as pd; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; d=pd.read_csv(r'E:\paper-4\research\matrix4_summary.csv'); s=d[d['void']=='NO_VOID']; fig,ax=plt.subplots(figsize=(7,4)); [ax.errorbar(g['density'],g['pdr_mean'],yerr=[g['pdr_mean']-g['pdr_ci_lo'],g['pdr_ci_hi']-g['pdr_mean']],marker='o',label=p) for p,g in s.groupby('protocol')]; ax.set_ylabel('PDR (%)'); ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(r'E:\paper-4\research\draft\gambar\fig4_3_pdr.png',dpi=300); print('OK')"
```

Lalu sisipkan PNG ke docx per bab (caption gaya `Caption` TNR 10 pt sudah disiapkan `finish_docx.py`), atau untuk shape editabel ikuti pola `fig_studio_bab4.py` + `fig_lib.emit()/inject_figure()`.

Data lain yang tersedia: `ws_results\generalization\summary_gen.csv`, `ws_results\debug\seed3\summary_seed3.csv`. Untuk grafik statistik tambahan: `scipy 1.18.0`, `seaborn 0.13.2`, `sympy 1.14.0` tersedia di Windows; interaktif `plotly` tidak ada → gunakan matplotlib statis.

### (c) Rumus sebagai Word Equation / OMML

**Jalur utama: Pandoc LaTeX math → OMML.** Ekstensi `tex_math_dollars` terverifikasi aktif (`pandoc --list-extensions` → `+tex_math_dollars`). Jalankan Pandoc **langsung pada Markdown yang masih memuat `$...$`** (jangan lewat `preprocess.py`, karena ia mengganti math dengan teks Unicode):

```powershell
& "C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe" `
  "E:\paper-4\research\draft\bab4_results.md" `
  -f "markdown+pipe_tables+tex_math_dollars" -t docx `
  --reference-doc="E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx" `
  -o "E:\paper-4\research\draft\per_bab\Bab 4.docx"
```

Verifikasi jumlah objek Office Math harus > 0 (audit 02 mencatat **0 `m:oMath`** di keenam docx saat ini):

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem
$z=[IO.Compression.ZipFile]::OpenRead("E:\paper-4\research\draft\per_bab\Bab 4.docx")
($z.Entries | Where-Object FullName -eq 'word/document.xml' | ForEach-Object { $r=New-Object IO.StreamReader($_.Open()); $x=$r.ReadToEnd(); $r.Close(); ([regex]::Matches($x,'<m:oMath[ >]')).Count })
$z.Dispose()
```

**Alternatif (Word COM, instantiate sudah terverifikasi; penyisipan `OMaths.Add(...).BuildUp()` belum diuji dalam audit ini):** buka docx, ambil `Range` berisi linear format (UnicodeMath, mis. `d=20 m` atau `z=(W-mu)/sqrt(var)`), panggil `$range.OMaths.Add($range).BuildUp()`, lalu simpan. Berguna untuk memperbaiki rumus yang sudah rusak sebagai teks (`\cdot`, `?text{PDR}`, mojibake) tanpa regenerate seluruh bab. Gunakan `win32com` dari Python jika lebih nyaman (pywin32 312 terpasang).

### (d) Regenerate docx per bab dan docx gabungan dari Markdown

**Per bab — urutan yang direkomendasikan:**

```powershell
cd E:\paper-4\research
C:\Python314\python.exe draft\tools\preprocess.py        # sitasi [@Key] → [n]; CATATAN: hapus math
C:\Python314\python.exe draft\tools\run_pandoc.py        # MD (_work) → draft\per_bab\Bab 1..5.docx
C:\Python314\python.exe draft\tools\finish_docx.py       # caption + shape Bab 1/2
C:\Python314\python.exe draft\tools\finishing.py         # margin A4 + footer PAGE + TNR
C:\Python314\python.exe draft\tools\diagram_studio_v2.py
C:\Python314\python.exe draft\tools\fig_studio_bab3.py
C:\Python314\python.exe draft\tools\fig_studio_bab4.py
C:\Python314\python.exe draft\tools\verify_report.py
```

Untuk bab dengan rumus penting, **ganti dua langkah pertama** dengan pandoc langsung per file (lihat 6c) agar OMML tidak hilang; `preprocess.py` tetap bisa dipakai hanya untuk nomor sitasi bila math sudah disimpan terpisah.

Cetak PDF verifikasi akhir (wajib di Windows karena TNR hanya ada di sini):

```powershell
powershell -File E:\paper-4\research\draft\tools\word_to_pdf.ps1 -Doc "E:\paper-4\research\draft\per_bab\Bab 4.docx" -Pdf "E:\paper-4\research\draft\per_bab\Bab 4.pdf"
```

**Docx gabungan — tidak ada script merge khusus yang ditemukan** (`InsertFile` hanya dipakai tidak langsung; `word_to_pdf.ps1` hanya ekspor PDF). Rekomendasi: pakai Word COM `InsertFile` agar field, shape, dan style dari tiap bab terbawa, lalu perbarui TOC/daftar gambar/tabel:

```powershell
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
$d = $w.Documents.Add()
foreach ($b in 1..5) {
  $r = $d.Content; $r.Collapse(0)   # wdCollapseEnd
  $r.InsertFile("E:\paper-4\research\draft\per_bab\Bab $b.docx")
}
$d.Fields.Update() | Out-Null
foreach ($toc in $d.TablesOfContents) { $toc.Update() | Out-Null }
$d.SaveAs2("E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx", 16)  # wdFormatDocumentDefault
$d.Close(0); $w.Quit(0)
```

**Caveat:** snippet merge di atas adalah rekomendasi berbasis API Word COM yang tersedia (instantiate terverifikasi), **belum dijalankan** selama audit READ-ONLY ini. Perhatikan header/footer per bab dan nomor halaman saat menggabungkan; audit 02 melaporkan file gabungan lama **stale** (TOC/daftar gambar/daftar tabel usang, 20 entri pustaka vs 14 terverifikasi, Bab III–V hilang) sehingga harus diregenerasi dari kelima docx per bab yang baru, bukan disunting inkremental.

---

## 7. Kesimpulan singkat

- Semua pekerjaan berat (Pandoc, Python sains/docx, LaTeX, Word COM, Graphviz) **ada di Windows**. WSL native hanya bisa dipakai untuk ImageMagick dan shell utilities; Python WSL tidak punya modul apa pun dan tidak ada `pip`.
- Jangan bergantung pada LibreOffice, Mermaid CLI, CairoSVG (Windows), atau Plotly.
- Untuk diagram dan tata letak akhir: pipeline DrawingML existing + Word COM/PDF, karena Times New Roman hanya ada di Windows.
- Untuk rumus: Pandoc `tex_math_dollars` → OMML, hindari `preprocess.py` yang mengubah `$...$` menjadi teks biasa.
