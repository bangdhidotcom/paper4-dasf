# Penambahan kurung penjelas istilah teknis/asing + perbaikan kata,
# diterapkan ke Markdown (sumber) dan DOCX bertahap (Bab 1-5 + final).
import sys, json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from apply_f1_f6_shapes import NS, replace, serialize  # noqa: E402

ROOT = Path(r'E:\paper-4\research\draft')
STAGE = HERE / '_work' / 'round12_f1_f6_shapes' / 'stage'
DX = [STAGE / 'per_bab' / f'Bab {n}.docx' for n in range(1, 6)]
DX += [STAGE / 'final' / '202310370311484_Bambang Adhi Nurbiyanto.docx']

# md_old/md_new opsional; bila None dianggap sama dengan dx.
EDITS = [
 # ---------- BAB I / II ----------
 dict(f='content_bab1_bab2_fixed.md', dx_old='protokol routing konvensional yang dirancang',
      dx_new='protokol routing (penerusan jalur paket) konvensional yang dirancang'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='kolisi paket.',
      dx_new='kolisi paket (tabrakan antarpaket).'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='fallback sektor.',
      dx_new='fallback sektor (pemulihan lokal berbasis sektor).'),
 dict(f='content_bab1_bab2_fixed.md',
      md_old='pada ns-3,42 dengan modul Aqua-Sim-NG [@Martin2015AquaSimNG]',
      md_new='pada ns-3,42 (simulator jaringan) dengan modul Aqua-Sim-NG (kit simulasi jaringan bawah air) [@Martin2015AquaSimNG]',
      dx_old='pada ns-3,42 dengan modul Aqua-Sim-NG',
      dx_new='pada ns-3,42 (simulator jaringan) dengan modul Aqua-Sim-NG (kit simulasi jaringan bawah air)'),
 dict(f='content_bab1_bab2_fixed.md',
      dx_old='Model mobilitas menggunakan node static (ConstantPositionMobilityModel)',
      dx_new='Model mobilitas menggunakan node statis (posisi tetap, ConstantPositionMobilityModel)'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='berupa AquaSimBroadcastMac dan AquaSimRangePropagation deterministik.',
      dx_new='berupa AquaSimBroadcastMac (MAC broadcast bawaan) dan AquaSimRangePropagation deterministik (hasil simulasi selalu sama).'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='onshore station, dan link komunikasi akustik',
      dx_new='onshore station (stasiun di darat), dan link komunikasi akustik'),
 dict(f='content_bab1_bab2_fixed.md', md_old='**Void Ignorance**', md_new='**Void Ignorance (Pengabaian Void)**',
      dx_old='Void Ignorance', dx_new='Void Ignorance (Pengabaian Void)'),
 dict(f='content_bab1_bab2_fixed.md', md_old='**Local Recovery**', md_new='**Local Recovery (Pemulihan Lokal)**',
      dx_old='Local Recovery', dx_new='Local Recovery (Pemulihan Lokal)'),
 dict(f='content_bab1_bab2_fixed.md', md_old='**Global atau Predictive Recovery**',
      md_new='**Global atau Predictive Recovery (Pemulihan Global atau Prediktif)**',
      dx_old='Global atau Predictive Recovery',
      dx_new='Global atau Predictive Recovery (Pemulihan Global atau Prediktif)'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='under-coverage atau over-coverage energi',
      dx_new='under-coverage (cakupan kurang) atau over-coverage (cakupan berlebih) energi'),
 dict(f='content_bab1_bab2_fixed.md', md_old='dan *cancellation* aktif penuh.',
      md_new='dan *cancellation* (pembatalan siaran) aktif penuh.',
      dx_old=' aktif penuh.', dx_new=' (pembatalan siaran) aktif penuh.'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='dead-end terdeteksi di penerima',
      dx_new='dead-end (jalan buntu tanpa penerus) terdeteksi di penerima'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='non-VOID_NONE, paket ditandai',
      dx_new='non-VOID_NONE (bukan void), paket ditandai'),
 dict(f='content_bab1_bab2_fixed.md', md_old='**Dead-loop detection**',
      md_new='**Dead-loop detection (Deteksi Perulangan Paket)**',
      dx_old='Dead-loop detection', dx_new='Dead-loop detection (Deteksi Perulangan Paket)'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='dengan signifikansi statistik ',
      dx_new='dengan signifikansi statistik (kebermaknaan hasil) '),
 dict(f='content_bab1_bab2_fixed.md', dx_old='sebagian transmisi greedy yang gagal',
      dx_new='sebagian transmisi greedy (serakah, memilih penerus terdekat) yang gagal'),
 dict(f='content_bab1_bab2_fixed.md', dx_old='kanonisasi instrumen dan kalibrasi',
      dx_new='kanonisasi instrumen (penyeragaman cara pengukuran) dan kalibrasi'),
 # ---------- BAB III ----------
 dict(f='bab3_draft.md', md_old='satu kali *ClassifyVoid* pada sumber',
      md_new='satu kali *ClassifyVoid* (fungsi klasifikasi void) pada sumber',
      dx_old='satu kali ClassifyVoid pada sumber',
      dx_new='satu kali ClassifyVoid (fungsi klasifikasi void) pada sumber'),
 dict(f='bab3_draft.md', md_old='*jitter* acak uniform untuk mencegah kolisi.',
      md_new='*jitter* (variasi waktu acak) uniform untuk mencegah kolisi.',
      dx_old=' acak uniform untuk mencegah kolisi.',
      dx_new=' (variasi waktu acak) uniform untuk mencegah kolisi.'),
 dict(f='bab3_draft.md',
      dx_old='End-to-End Delay, Average Hops, Transmission per Delivered, serta Energy Consumption dan energi per paket terkirim',
      dx_new='End-to-End Delay (waktu tempuh ujung ke ujung), Average Hops (rata-rata jumlah lompatan), Transmission per Delivered (jumlah transmisi per paket diterima), serta Energy Consumption (konsumsi energi) dan energi per paket terkirim'),
 # ---------- BAB IV ----------
 dict(f='bab4_results.md',
      dx_old='(protokol pembanding). Kolom p adalah',
      dx_new='(protokol pembanding). Satuan pp (poin persentase) menunjukkan selisih PDR dalam satuan persen. Kolom p adalah'),
 dict(f='bab4_results.md', dx_old='Median pada kesembilan skenario',
      dx_new='Median (nilai tengah) pada kesembilan skenario'),
 dict(f='bab4_results.md', md_old='diabaikan oleh deduplikasi *sink*',
      md_new='diabaikan oleh deduplikasi (penghapusan salinan ganda) *sink*',
      dx_old='diabaikan oleh deduplikasi ',
      dx_new='diabaikan oleh deduplikasi (penghapusan salinan ganda) '),
 dict(f='bab4_results.md', md_old='*external validity* dari matriks utama',
      md_new='*external validity* (keberluasaan hasil di luar kondisi uji) dari matriks utama',
      dx_old=' dari matriks utama (1080 run) yang hanya mencakup',
      dx_new=' (keberluasaan hasil di luar kondisi uji) dari matriks utama (1080 run) yang hanya mencakup'),
 dict(f='bab4_results.md', md_old='*design space* terkunci tersebut',
      md_new='*design space* (ruang desain yang diuji) terkunci tersebut',
      dx_old=' terkunci tersebut, kami melakukan',
      dx_new=' (ruang desain yang diuji) terkunci tersebut, kami melakukan'),
 dict(f='bab4_results.md', md_old='kami melakukan *full rollback* ke kode',
      md_new='kami melakukan pengembalian penuh (*full rollback*) ke kode',
      dx_old='kami melakukan ', dx_new='kami melakukan pengembalian penuh (', dx_seq=True),
 dict(f='bab4_results.md', dx_seq=True, dx_old=' ke kode ', dx_new=') ke kode ',
      dx_skip_md=True),
 dict(f='bab4_results.md', dx_old='bersifat robust di luar',
      dx_new='bersifat robust (tetap kokoh) di luar'),
 dict(f='bab4_results.md', md_old='Model PHY *harness* tidak',
      md_new='Model PHY (lapisan fisik) *harness* tidak',
      dx_old='Model PHY ', dx_new='Model PHY (lapisan fisik) '),
 dict(f='bab4_results.md',
      dx_old='berbasis PHY seperti ETX/PRR tidak memiliki',
      dx_new='berbasis PHY seperti ETX (perkiraan jumlah transmisi) dan PRR (rasio penerimaan paket) tidak memiliki'),
 dict(f='bab4_results.md', dx_old='dengan SD 7,62 pp', dx_new='dengan SD (simpangan baku) 7,62 pp'),
 dict(f='bab4_results.md', md_old='menurunkan *noise* tetapi',
      md_new='menurunkan *noise* (gangguan acak pada estimasi) tetapi',
      dx_old=' tetapi ', dx_new=' (gangguan acak pada estimasi) tetapi '),
 dict(f='bab4_results.md', dx_old='eksperimen confirmatory di masa depan',
      dx_new='eksperimen confirmatory (konfirmatif) di masa depan'),
 # ---------- BAB V ----------
 dict(f='bab5_draft.md', dx_old='mengaktifkan recovery setelah uji dead-end',
      dx_new='mengaktifkan recovery (pemulihan) setelah uji dead-end'),
 dict(f='bab5_draft.md', md_old='pada 1-hop *dead-end detection*',
      md_new='pada 1-hop (satu lompatan) *dead-end detection*',
      dx_old='pada 1-hop ', dx_new='pada 1-hop (satu lompatan) '),
 dict(f='bab5_draft.md', dx_old='informasi tetangga 2-hop',
      dx_new='informasi tetangga 2-hop (dua lompatan)'),
 dict(f='bab5_draft.md', md_old='*blacklist* node secara dinamis',
      md_new='*blacklist* node (daftar node yang diblokir) secara dinamis',
      dx_old=' node secara dinamis',
      dx_new=' node (daftar node yang diblokir) secara dinamis'),
 dict(f='bab5_draft.md', md_old='*ping-pong* pada jalur pemulihan yang sangat sempit',
      md_new='*ping-pong* (perpindahan bolak-balik) pada jalur pemulihan yang sangat sempit',
      dx_old=' pada jalur pemulihan yang sangat sempit',
      dx_new=' (perpindahan bolak-balik) pada jalur pemulihan yang sangat sempit'),
 dict(f='bab5_draft.md',
      md_old='menggunakan pemilihan kondisi secara prespesifikasi bukan *post-hoc*, dan atau penambahan *seed*',
      md_new='menggunakan pemilihan kondisi yang ditetapkan sejak awal (prespesifikasi), bukan *post-hoc*, atau penambahan *seed*',
      dx_old='kondisi secara prespesifikasi bukan ',
      dx_new='kondisi yang ditetapkan sejak awal (prespesifikasi), bukan '),
 dict(f='bab5_draft.md', dx_seq=True, dx_old=', dan atau penambahan ', dx_new=', atau penambahan ',
      dx_skip_md=True),
]


def apply_md(edits):
    report = []
    by_file = {}
    for e in edits:
        if e.get('dx_skip_md'):
            continue
        by_file.setdefault(e['f'], []).append(e)
    for fn, items in by_file.items():
        p = ROOT / fn
        txt = p.read_text(encoding='utf-8')
        for e in items:
            old = e.get('md_old', e['dx_old'])
            new = e.get('md_new', e['dx_new'])
            c = txt.count(old)
            if c != 1:
                report.append({'md': fn, 'old': old[:60], 'count': c, 'status': 'SKIP'})
                continue
            txt = txt.replace(old, new, 1)
            report.append({'md': fn, 'old': old[:60], 'status': 'ok'})
        p.write_text(txt, encoding='utf-8')
    return report


def apply_docx(edits):
    report = []
    for path in DX:
        with ZipFile(path) as z:
            root = E.fromstring(z.read('word/document.xml'))
            applied, skipped = [], []
            for e in edits:
                old, new = e['dx_old'], e['dx_new']
                try:
                    replace(root, old, new)
                    applied.append(old[:55])
                except ValueError as ex:
                    skipped.append({'old': old[:55], 'why': str(ex)[:80]})
            data = serialize(root)
            tmp = path.with_suffix('.gloss.docx')
            with ZipFile(tmp, 'w') as out:
                for item in z.infolist():
                    out.writestr(item, data if item.filename == 'word/document.xml' else z.read(item.filename))
        tmp.replace(path)
        report.append({'file': path.name, 'applied': len(applied), 'skipped': skipped})
    return report


if __name__ == '__main__':
    md_rep = apply_md(EDITS)
    dx_rep = apply_docx(EDITS)
    print(json.dumps({'md': md_rep, 'docx': dx_rep}, indent=2, ensure_ascii=False))
