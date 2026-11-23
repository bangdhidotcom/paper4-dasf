# -*- coding: utf-8 -*-
"""Ukur kesesuaian render Word vs PNG: MAE + persent beda besar + geser terbaik."""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
G = Path(r"E:\paper-4\research\draft\gambar")

NAMES = ["fig1_1_arsitektur_uwsn", "fig1_2_masalah_void",
         "fig2_1_taksonomi_routing"]


def load(p):
    return Image.open(p).convert("RGB")


def tight(im):
    px = im.load()
    m = Image.new("1", im.size, 0)
    mp = m.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if max(r, g, b) - min(r, g, b) > 8:
                mp[x, y] = 1
    bb = m.getbbox()
    return im.crop(bb)


def score(a, b):
    diff = ImageChops.difference(a, b)
    mae = sum(ImageStat.Stat(diff).mean) / 3
    px = diff.load()
    big = 0
    for y in range(diff.height):
        for x in range(diff.width):
            r, g, bl = px[x, y]
            if max(r, g, bl) > 60:
                big += 1
    return mae, 100.0 * big / (diff.width * diff.height)


for n in NAMES:
    word = tight(load(W / ("word_" + n + ".png")))
    ref = tight(load(G / (n + ".png")))
    # samakan ukuran dulu (bbox sedikit beda beberapa px)
    a = word.resize(ref.size, Image.LANCZOS)
    mae, pct = score(a, ref)
    best = (mae, pct, 0, 0)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            can = Image.new("RGB", ref.size, (255, 255, 255))
            can.paste(a, (dx, dy))
            m, p = score(can, ref)
            if m < best[0]:
                best = (m, p, dx, dy)
    print("%-30s word=%s png=%s" % (n, word.size, ref.size))
    print("   MAE=%5.2f  beda>60=%4.2f%% | terbaik MAE=%5.2f "
          "beda>60=%4.2f%% @dx=%d dy=%d"
          % (mae, pct, best[0], best[1], best[2], best[3]))
