# `code/` — Dokumentasi Kode Simulator (bagian dari repo penelitian)

Direktori ini adalah **dokumentasi lengkap kode simulator** untuk dilihat/ditunjukkan
dari Windows. Semua isi di sini hanya untuk **dokumentasi dan referensi** — build dan
simulasi hanya dijalankan di WSL (lihat bagian bawah).

> Folder ini berada **di dalam repo penelitian** (`paper4-dasf`) agar dokumentasi
> penelitian lengkap dalam satu tempat. Yang di-commit ke git hanya skrip/dokumentasi
> di sini (`README.md`, `sync.ps1`, `push-wsl.sh`, `copy_ns3.sh`) — isi berat
> (`ns-3.42/`, `aqua-sim-ng/`, `.bundle`) di-`.gitignore` karena sudah tersedia di
> GitLab/GitHub sumber (lihat `REPRODUCE.md`).

| Isi | Asal | Status |
|---|---|---|
| `ns-3.42/` | Copy dari WSL `/home/xsar/ns-3.42` (**source saja**, artefak build dibuang) | Dokumentasi lihat-saja |
| `ns-3.42/src/aqua-sim-ng/` | Ikut ter-copy — berisi **kode DASF, EEDBR, uwsn-microbench** | Dokumentasi lihat-saja |
| `aqua-sim-ng/` | **Mirror git** yang bisa di-commit/sync (dari GitHub) | Sinkron dua arah |
| `aqua-sim-ng.bundle` | Snapshot git cadangan (clone tanpa jaringan: `git clone aqua-sim-ng.bundle`) | Cadangan |
| `README.md`, `sync.ps1`, `push-wsl.sh`, `copy_ns3.sh` | Mekanisme sinkronisasi | Aktif (di-commit) |

```
E:\paper-4\research\code\
├── ns-3.42\                      ← COPY lengkap untuk ditunjukkan (mirror struktur WSL)
│   ├── ns3, CMakeLists.txt       ← wrapper & konfigurasi ns-3.42
│   └── src\aqua-sim-ng\           ← modul Aqua-Sim-NG + KODE TESIS (DASF dst.)
├── aqua-sim-ng\                  ← mirror git (untuk sync, bukan dokumentasi)
├── aqua-sim-ng.bundle
├── sync.ps1, push-wsl.sh, copy_ns3.sh
└── README.md
```

> **Kenapa ns-3.42 dicopy tapi tidak bisa dipakai di Windows?** File-nya lengkap dan
> bisa dibuka/ditunjukkan, tetapi pipeline riset ini memang dijalankan di WSL2
> (build `cmake-cache/` + binary Linux hanya hidup di WSL). Copy ini 154 MB / 4.095 file
> dan **tidak perlu di-sync** — cukup jalankan ulang `copy_ns3.sh` (di WSL) bila kode
> di WSL berubah banyak.

## Arus kerja (kedua arah selalu lewat GitHub)

```
WSL (edit/build) ──push──> GitHub <──pull── Windows (mirror)
```

### Dari WSL setelah mengubah kode:
```bash
wsl -d Ubuntu -u xsar -- bash /mnt/e/paper-4/research/code/push-wsl.sh
```
(atau di dalam WSL langsung: `bash /mnt/e/paper-4/research/code/push-wsl.sh`)

Skrip ini hanya **push commit yang sudah ada** — tidak auto-commit.
Kalau ada perubahan belum di-commit, ia mengingatkan Anda untuk commit dulu.

### Dari Windows untuk memperbarui mirror:
```powershell
powershell -File E:\paper-4\research\code\sync.ps1
```

## Cek bahwa isi ketiga lokasi sama

```powershell
# Windows — commit terakhir mirror:
git -C E:\paper-4\research\code\aqua-sim-ng log --oneline -1
# GitHub:
git ls-remote https://github.com/bangdhidotcom/aqua-sim-ng.git master
```
Keduanya harus menunjuk commit yang sama.

## Catatan

- `aqua-sim-ng.bundle` = snapshot git cadangan (dibuat dari WSL saat setup awal).
  Bisa dipakai untuk clone tanpa jaringan: `git clone aqua-sim-ng.bundle`.
- Build **tidak** dilakukan di direktori Windows ini (lambat lewat filesystem
  WSL↔Windows). Build hanya di WSL: `bash $RESEARCH_DIR/_build.sh`.
