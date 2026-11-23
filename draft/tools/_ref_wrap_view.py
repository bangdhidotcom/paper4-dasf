# -*- coding: utf-8 -*-
"""Render PDF tes-wrap referensi menjadi PNG berlabel baris."""
import sys
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = Path(r"D:\magang\bahan\jump2_diagrams\_debug_scratch\_tes_wrap.pdf")
OUT = Path(r"E:\paper-4\research\draft\tools\_work\ref_wrap.png")
OUT.parent.mkdir(parents=True, exist_ok=True)

NAMES = ["legend-ASLI", "legend-w130", "legend-square", "legend-nowrap",
         "legend-autofit", "chip-ASLI", "chip-w130", "chip-square",
         "msg-ASLI", "msg-w130", "msg-square"]

doc = fitz.open(SRC)
print("halaman:", doc.page_count)
page = doc[0]
pix = page.get_pixmap(dpi=300, alpha=False)
im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
print("ukuran:", im.size)

# 1 cm pada 300 dpi = 118.11 px; margin kiri dokumen 720 twip = 1.27 cm
PXD = 300 / 2.54
MARGIN = 720 / 1440 * 2.54          # 1.27 cm
y = 1.0
crops = []
for i, nm in enumerate(NAMES):
    top = (MARGIN + y - 0.12) * PXD
    bot = (MARGIN + y + 0.92) * PXD
    c = im.crop((0, int(top), im.width, int(bot)))
    crops.append((nm, c))
    y += 1.3

pad = 26
w = max(c.width for _, c in crops) + 190
h = sum(c.height + pad for _, c in crops) + 20
sheet = Image.new("RGB", (w, h), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
yy = 10
for nm, c in crops:
    dr.text((8, yy + c.height // 2), nm, fill=(200, 0, 0))
    sheet.paste(c, (185, yy))
    dr.line((0, yy + c.height + pad // 2, w, yy + c.height + pad // 2),
            fill=(220, 220, 220))
    yy += c.height + pad
sheet.save(OUT)
print("tulis", OUT, sheet.size)
