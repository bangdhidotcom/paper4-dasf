# -*- coding: utf-8 -*-
"""Bandingkan posisi/ukuran kotak teks: spek (dari PNG) vs render Word."""
import sys
from pathlib import Path

import fitz
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
G = Path(r"E:\paper-4\research\draft\gambar")

WORD_DPI = 400
PNG_DPI = 200


def hexrgb(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def near(c, rgb, tol):
    return abs(c[0] - rgb[0]) <= tol and abs(c[1] - rgb[1]) <= tol and \
        abs(c[2] - rgb[2]) <= tol


def load_word():
    doc = fitz.open(W / "bab1.pdf")
    pix = doc[4].get_pixmap(dpi=WORD_DPI, alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    px = im.load()
    xs, ys = [], []
    for y in range(0, im.height, 2):
        for x in range(0, im.width, 2):
            c = px[x, y]
            if max(c) - min(c) > 8:
                xs.append(x)
                ys.append(y)
    org = (min(xs), min(ys))          # = kanvas (0.30, 0.25)
    return im, org, WORD_DPI


def load_png():
    im = Image.open(G / "fig1_1_arsitektur_uwsn.png").convert("RGB")
    px = im.load()
    xs, ys = [], []
    for y in range(0, im.height):
        for x in range(0, im.width):
            c = px[x, y]
            if max(c) - min(c) > 8:
                xs.append(x)
                ys.append(y)
    org = (min(xs), min(ys))          # = kanvas (0.30, 0.25)
    return im, org, PNG_DPI


def scan(im, org, dpi, cx0, cy0, cx1, cy1, pred):
    """kembalikan bbox (cm) dari piksel yang memenuhi pred di area kanvas."""
    ox, oy = org
    px = im.load()
    x0 = int(ox + (cx0 - 0.30) * dpi / 2.54)
    y0 = int(oy + (cy0 - 0.25) * dpi / 2.54)
    x1 = int(ox + (cx1 - 0.30) * dpi / 2.54)
    y1 = int(oy + (cy1 - 0.25) * dpi / 2.54)
    xs, ys = [], []
    for y in range(max(0, y0), min(im.height, y1)):
        for x in range(max(0, x0), min(im.width, x1)):
            if pred(px[x, y]):
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    f = 2.54 / dpi
    return (round((min(xs) - ox) * f + 0.30, 3),
            round((min(ys) - oy) * f + 0.25, 3),
            round((max(xs) + 1 - ox) * f + 0.30, 3),
            round((max(ys) + 1 - oy) * f + 0.25, 3))


def show(tag, bb):
    if bb is None:
        print("   %-22s -" % tag)
    else:
        print("   %-22s (%.3f, %.3f) - (%.3f, %.3f)  w=%.3f h=%.3f"
              % ((tag,) + bb + (bb[2] - bb[0], bb[3] - bb[1])))


TEAL_TXT = hexrgb("0E7C66")
BLUE_D = hexrgb("174EA6")
WHITE = (255, 255, 255)

for label, loader in (("WORD", load_word), ("PNG ", load_png)):
    im, org, dpi = loader()
    print("\n=== %s ===" % label)
    # 1. pil judul: teks putih di dalam biru
    show("pil judul (biru)",
         scan(im, org, dpi, 0.4, 0.4, 4.2, 1.35,
              lambda c: near(c, BLUE_D, 30)))
    show("  teks putih",
         scan(im, org, dpi, 0.55, 0.55, 4.00, 1.20,
              lambda c: near(c, WHITE, 18)))
    # 2. node N5: teks teal
    show("node N5 (border)",
         scan(im, org, dpi, 2.2, 2.2, 4.0, 3.45,
              lambda c: near(c, hexrgb("1ABC9C"), 40)))
    show("  teks teal N5",
         scan(im, org, dpi, 2.42, 2.42, 3.78, 3.23,
              lambda c: near(c, TEAL_TXT, 46)))
    # 3. kolom kedalaman: label putih
    show("kolom (biru)",
         scan(im, org, dpi, 0.4, 1.8, 1.95, 7.6,
              lambda c: near(c, BLUE_D, 30)))
    show("  label putih kolom",
         scan(im, org, dpi, 0.55, 1.95, 1.80, 7.45,
              lambda c: near(c, WHITE, 18)))
    # 4. legenda: teks teal
    show("legenda (border)",
         scan(im, org, dpi, 1.8, 6.3, 8.0, 7.8,
              lambda c: near(c, hexrgb("DADCE0"), 16)))
    show("  teks legenda teal",
         scan(im, org, dpi, 2.6, 6.4, 7.8, 7.7,
              lambda c: near(c, TEAL_TXT, 46)))
