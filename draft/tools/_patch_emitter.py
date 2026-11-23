"""Penjaga emitter: pastikan bodyPr teks memakai bentuk yang BENAR di Word.

Riwayat: patch ini sebelumnya JUGA memaksa `wrap="none"` + `<a:noWrap/>` ->
akibatnya Word membungkus/memotong teks (lihat DIAGRAM_QA_REPORT.md).
Bukti: D:\\magang\\bahan\\jump2_diagrams\\_debug_scratch\\_tes_wrap.pdf
  - legend-ASLI  (wrap="none" + <a:noWrap/>) -> teks terpotong  [SALAH]
  - legend-square/nowrap/w130                 -> satu baris utuh [BENAR]
Referensi produksi wf_drawml.py memakai `wrap="square"` tanpa <a:noWrap/>.

Script ini idempoten: memaksa bentuk benar, berhenti jika sudah benar.
"""
from pathlib import Path

p = Path(r"E:\paper-4\research\draft\tools\jump2\uml_drawml.py")
s = p.read_text(encoding="utf-8")

BAD = """                f'<wps:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" wrap="none" '
                f'anchor="{anchor}"><a:noWrap/><a:noAutofit/></wps:bodyPr></wps:wsp>')"""
GOOD = """                f'<wps:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" wrap="square" '
                f'anchor="{anchor}"><a:noAutofit/></wps:bodyPr></wps:wsp>')"""

if BAD in s:
    s = s.replace(BAD, GOOD, 1)
    p.write_text(s, encoding="utf-8", newline="")
    print("diperbaiki: wrap=none+noWrap -> wrap=square")
elif GOOD in s:
    print("sudah benar: wrap=square tanpa noWrap")
else:
    raise SystemExit("GAGAL: blok bodyPr tidak dikenal -- periksa manual")

s = p.read_text(encoding="utf-8")
print("noWrap=%d snapToGrid=%d wrap_none=%d wrap_square=%d"
      % (s.count("noWrap"), s.count("snapToGrid"),
         s.count('wrap="none"'), s.count('wrap="square"')))
assert s.count("noWrap") == 0, "noWrap masih ada"
assert s.count('wrap="none"') == 0, "wrap=none masih ada"
