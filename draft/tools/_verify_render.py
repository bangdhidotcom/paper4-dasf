# -*- coding: utf-8 -*-
"""Bandingkan render Word (PDF) vs PNG referensi berdasarkan bbox piksel berwarna."""
import sys
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageStat

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
G = Path(r"E:\paper-4\research\draft\gambar")


def colored_mask(im, sat=8):
    px = im.load()
    m = Image.new("1", im.size, 0)
    mp = m.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if max(r, g, b) - min(r, g, b) > sat:
                mp[x, y] = 1
    return m


def bbox(mask, region=None):
    if region:
        m2 = mask.crop(region)
    else:
        m2 = mask
        region = (0, 0)
    bb = m2.getbbox()
    if bb is None:
        return None
    return (bb[0] + region[0], bb[1] + region[1],
            bb[2] + region[0], bb[3] + region[1])


def run(pdf_name, page_no, png_names):
    doc = fitz.open(W / pdf_name)
    pix = doc[page_no - 1].get_pixmap(dpi=200, alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    mask = colored_mask(im)
    print("\n%s page %d size=%s" % (pdf_name, page_no, im.size))

    # potong area teks di atas/bawah agar hanya blok gambar
    rows = [y for y in range(im.height)
            if sum(1 for x in range(im.width) if mask.getpixel((x, y))) > 5]
    # kelompokkan baris berdekatan
    groups, start, prev = [], None, None
    for y in rows:
        if start is None:
            start = prev = y
        elif y - prev <= 120:
            prev = y
        else:
            groups.append((start, prev))
            start = prev = y
    if start is not None:
        groups.append((start, prev))
    print("  row groups:", groups)

    fig_groups = [g for g in groups if g[1] - g[0] > 300]
    assert len(fig_groups) == len(png_names), (fig_groups, png_names)

    for (y0, y1), png in zip(fig_groups, png_names):
        wb = bbox(mask, (0, y0, im.width, y1 + 1))
        crop = im.crop(wb)
        ref = Image.open(G / png).convert("RGB")
        rb = bbox(colored_mask(ref))
        refc = ref.crop(rb)
        print("  %s  word=%s png=%s" % (png, crop.size, refc.size))
        a = crop.resize(refc.size, Image.LANCZOS)
        diff = ImageChops.difference(a, refc)
        mae = sum(ImageStat.Stat(diff).mean) / 3
        print("     MAE", round(mae, 2),
              "meanRGB", [round(v) for v in ImageStat.Stat(crop).mean])
        crop.save(W / ("word_" + png))


run("bab1.pdf", 5, ["fig1_1_arsitektur_uwsn.png",
                    "fig1_2_masalah_void.png"])
run("bab2.pdf", 10, ["fig2_1_taksonomi_routing.png"])
