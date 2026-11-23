# Gate Komparator final → P2

Tanggal: 2026-11-18. Status: DASF dikunci; gate komparator selesai; matriks 4-protokol berjalan.

## 1. Perubahan build

- VBF/VBVA dipulihkan dari `/home/xsar/_karantina_proto_20261117/model/` ke `src/aqua-sim-ng/model/`.
- IDBR, SDBR, DBR-SA, PDBR, QDBR dipindah ke quarantine. HH-VBF sudah di quarantine sebelumnya.
- `CMakeLists.txt`, `protocolMap`, `SetRouting`, helper `TargetPos`, dan deskripsi CLI disesuaikan ke set final: DBR, EEDBR, VBF, VBVA, DASF.
- Build: `cmake_exit=0`, `errors=0`. `libns3.42-aqua-sim-ng-debug.so` 2026-11-18 19:48:08; executable 21:30:33.

## 2. Instrumentasi metrik VBF/VBVA (bukan logika routing)

Sebelum perbaikan, VBF melaporkan `generated=0`, `delivered=0`, PDR=0 untuk semua lebar 100/200/300/500. Penyebabnya bukan routing: VBF/VBVA tidak menambah `UwsnAppTag` dan tidak menaikkan `uwsn::GetStats().dataGenerated` pada cabang paket baru, berbeda dengan DBR/DASF.

Perbaikan: di `aqua-sim-routing-vbf.cc` dan `aqua-sim-routing-vbva.cc`, pada cabang `NumForwards==0`, ditambahkan `UwsnAppTag` + `dataGenerated++`, mengikuti pola DBR. Tag hanya dipakai oleh sink collector; tidak ada keputusan routing yang membacanya. Routing tetap upstream UConn.

## 3. Gate VBF

VBF dengan upstream default `Width=100` berjalan normal setelah instrumentasi. Seed 1, SPARSE, 100 s:

| Void | PDR | Delay | Hops | txPerDelivered | generated | delivered |
|---|---:|---:|---:|---:|---:|---:|
| NO_VOID | 49.6% | 1372 ms | 2.00 | 9.4 | 490 | 243 |
| SMALL_VOID | 43.3% | 1570 ms | 2.31 | 9.5 | 490 | 212 |
| LARGE_VOID | 59.0% | 2020 ms | 2.66 | 8.2 | 490 | 289 |

Catatan: angka LARGE seed-1 ini tidak dipakai untuk klaim. Seed 1 adalah trap; keputusan hanya dari 30 seed + CI + Wilcoxon. Tidak ada tuning VBF.

## 4. Gate VBVA → GAGAL

VBVA tidak menyelesaikan simulasi 100 s yang sepadan dengan protokol lain.

| SimTime | Wall clock |
|---:|---:|
| 5 s | 8.72 s |
| 10 s | 83.52 s |
| 20 s | >300 s (timeout) |
| 40 s | >300 s (timeout) |
| 100 s | >900 s (timeout), untuk NO_VOID / SMALL_VOID / LARGE_VOID |

Percobaan tambahan: `Width=300` dan `ControlPacketSize=60` tetap >900 s. Redirect stdout ke `/dev/null` juga tetap >900 s. Pola kubik/superlinear pada control storm VBVA; ini bukan I/O logging saja.

Keputusan: VBVA dikeluarkan dari matriks final dan tidak dipakai sebagai comparator kuantitatif. Alasan dicatat di Bab 3 sebagai gate runtime, bukan klaim bahwa VBVA lebih buruk. Total matriks turun dari 1350 menjadi 1080 run: 4 protokol → 3 densitas → 3 void → 30 seed.

## 5. Final matrix

SPARSE DBR/DASF 30-seed hasil locking (`/tmp/pair30p`) dipakai ulang karena baris perintah dan kode DBR/DASF identik; hanya cabang VBF/VBVA dan variabel CLI yang berubah. Protokol: DBR, EEDBR, VBF, DASF. Densitas: SPARSE, MEDIUM, DENSE. Void: NO_VOID, SMALL_VOID, LARGE_VOID. Seed 1..30. SimTime 100 s. Output: `/home/xsar/matrix4/<density>/<void>/<PROTO>_<seed>.json`. Analisis: `matrix4_stats.py` → `matrix4_summary.csv` + `matrix4_stats.txt`.
