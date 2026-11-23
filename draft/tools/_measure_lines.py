# -*- coding: utf-8 -*-
"""Ukur per-baris teks putih pada pil judul & node N5 di render Word."""
import sys
from pathlib import Path

import fitz
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
DPI = 400
PXD = DPI / 2.54
ORIGIN = (870, 666)          # px -> kanvas (0.30, 0.25)


def cm(v, axis):
    o = ORIGIN[axis]
    return round((v - o) / PXD + (0.30 if axis == 0 else 0.25), 3)


def rows(im, x0, x1, y0, y1, pred):
    """kembalikan daftar (y0,y1,x0,x1) cm untuk tiap kelompok baris piksel."""
    px = im.load()
    hit = []
    for y in range(int(ORIGIN[1] + (y0 - 0.25) * PXD),
                   int(ORIGIN[1] + (y1 - 0.25) * PXD)):
        xs = [x for x in range(int(ORIGIN[0] + (x0 - 0.30) * PXD),
                               int(ORIGIN[0] + (x1 - 0.30) * PXD))
              if pred(px[x, y])]
        hit.append((y, xs))
    out, start, cur = [], None, []
    for y, xs in hit:
        if xs:
            if start is None:
                start = y
            cur.extend(xs)
        else:
            if start is not None:
                out.append((start, y, min(cur), max(cur)))
                start, cur = None, []
    if start is not None:
        out.append((start, hit[-1][0], min(cur), max(cur)))
    return [(cm(a, 1), cm(b, 1), cm(c, 0), cm(d, 0)) for a, b, c, d in out]


def white(c):
    return c[0] > 235 and c[1] > 235 and c[2] > 235


def tealish(c):
    r, g, b = c
    return abs(r - 14) < 60 and abs(g - 124) < 60 and abs(b - 102) < 60


doc = fitz.open(W / "bab1.pdf")
pix = doc[4].get_pixmap(dpi=DPI, alpha=False)
im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

print("PIL JUDUL (spek teks: satu baris, x 1.02..3.58, y 0.81..1.01)")
for r in rows(im, 0.60, 4.00, 0.60, 1.30, white):
    print("   baris y=%.3f..%.3f  x=%.3f..%.3f  lebar=%.3f tengah=%.3f"
          % (r[0], r[1], r[2], r[3], r[3] - r[2], (r[2] + r[3]) / 2))

print("\nNODE N5 (spek: 2 baris, x 2.80..3.42, y 2.61..3.06)")
for r in rows(im, 2.45, 3.85, 2.45, 3.30, tealish):
    print("   baris y=%.3f..%.3f  x=%.3f..%.3f  lebar=%.3f tengah=%.3f"
          % (r[0], r[1], r[2], r[3], r[3] - r[2], (r[2] + r[3]) / 2))

print("\nKOLOM KEDALAMAN label putih (spek: x 0.54..1.80, y per baris)")
for r in rows(im, 0.60, 1.80, 2.00, 7.40, white):
    print("   baris y=%.3f..%.3f  x=%.3f..%.3f  lebar=%.3f tengah=%.3f"
          % (r[0], r[1], r[2], r[3], r[3] - r[2], (r[2] + r[3]) / 2))
