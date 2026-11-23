# -*- coding: utf-8 -*-
"""Peta perbedaan Word-vs-PNG per blok (ASCII) untuk melihat lokasi selisih."""
import sys
from pathlib import Path

from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
G = Path(r"E:\paper-4\research\draft\gambar")
NAMES = ["fig1_1_arsitektur_uwsn", "fig1_2_masalah_void",
         "fig2_1_taksonomi_routing"]
BS = 32


def tight(im):
    px = im.load()
    m = Image.new("1", im.size, 0)
    mp = m.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if max(r, g, b) - min(r, g, b) > 8:
                mp[x, y] = 1
    return im.crop(m.getbbox())


for n in NAMES:
    word = tight(Image.open(W / ("word_" + n + ".png")).convert("RGB"))
    ref = tight(Image.open(G / (n + ".png")).convert("RGB"))
    a = word.resize(ref.size, Image.LANCZOS)
    diff = ImageChops.difference(a, ref).convert("L")
    d = diff.point(lambda v: 255 if v > 60 else 0)
    px = d.load()
    print("\n==", n, ref.size)
    for by in range(0, d.height, BS):
        row = ""
        for bx in range(0, d.width, BS):
            c = 0
            for y in range(by, min(by + BS, d.height)):
                for x in range(bx, min(bx + BS, d.width)):
                    if px[x, y]:
                        c += 1
            pct = 100.0 * c / (BS * BS)
            row += " " if pct < 5 else ("." if pct < 15 else
                                       ("+" if pct < 35 else "#"))
        print("  " + row)
