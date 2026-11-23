# -*- coding: utf-8 -*-
"""Crop area spesifik dari render Word 400 dpi untuk inspeksi visual."""
import sys
from pathlib import Path

import fitz
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
OUT = W / "zoom"
OUT.mkdir(exist_ok=True)

DPI = 400
PXD = DPI / 2.54          # px per cm


def page(pdf, no):
    doc = fitz.open(W / pdf)
    pix = doc[no - 1].get_pixmap(dpi=DPI, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def colored_bbox(im, sat=8):
    px = im.load()
    xs, ys = [], []
    for y in range(0, im.height, 2):
        for x in range(0, im.width, 2):
            r, g, b = px[x, y]
            if max(r, g, b) - min(r, g, b) > sat:
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def crop_rel(im, org, x0, y0, x1, y1, name):
    ox, oy = org
    box = (int(ox + x0 * PXD), int(oy + y0 * PXD),
           int(ox + x1 * PXD), int(oy + y1 * PXD))
    c = im.crop(box)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c.save(OUT / name)
    print("tulis", OUT / name, c.size)


# ---- Bab 1, halaman 5: dua gambar ------------------------------------
im1 = page("bab1.pdf", 5)
bb = colored_bbox(im1)
print("bab1 p5 bbox", bb, "img", im1.size)
# gambar 1.1 berada di kelompok baris atas
org = (bb[0], bb[1])
crop_rel(im1, org, 0.0, 0.0, 7.0, 1.7, "z_title.png")        # pill + sat + onshore
crop_rel(im1, org, 0.0, 1.5, 7.0, 3.6, "z_column.png")       # kolom kedalaman + N5
crop_rel(im1, org, 1.3, 5.9, 8.2, 7.6, "z_legend.png")        # legenda
crop_rel(im1, org, 8.0, 0.0, 14.0, 3.6, "z_right.png")        # buoy + bus

# ---- Bab 2, halaman 10 ----------------------------------------------
im2 = page("bab2.pdf", 10)
bb2 = colored_bbox(im2)
print("bab2 p10 bbox", bb2, "img", im2.size)
crop_rel(im2, (bb2[0], bb2[1]), 0.0, 0.0, 7.2, 5.6, "z_tak1.png")
crop_rel(im2, (bb2[0], bb2[1]), 6.8, 0.0, 14.0, 5.6, "z_tak2.png")
