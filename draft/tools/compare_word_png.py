import sys
from pathlib import Path
import fitz
from PIL import Image, ImageChops, ImageStat

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
G = Path(r"E:\paper-4\research\draft\gambar")


def bands(mask, axis, thresh):
    n = mask.width if axis == 0 else mask.height
    counts = []
    for i in range(n):
        if axis == 0:
            counts.append(sum(1 for y in range(mask.height) if mask.getpixel((i, y))))
        else:
            counts.append(sum(1 for x in range(mask.width) if mask.getpixel((x, i))))
    out, start = [], None
    for i, c in enumerate(counts):
        if c > thresh and start is None:
            start = i
        elif c <= thresh and start is not None:
            out.append((start, i))
            start = None
    if start is not None:
        out.append((start, n))
    return [b for b in out if b[1] - b[0] > 40]


def colored_mask(im):
    px = im.load()
    m = Image.new("1", im.size, 0)
    mp = m.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if max(r, g, b) - min(r, g, b) > 8:
                mp[x, y] = 1
    return m


def compare(pdf_name, page_no, png_names):
    doc = fitz.open(W / pdf_name)
    pix = doc[page_no - 1].get_pixmap(dpi=200, alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    mask = colored_mask(im)
    rb = bands(mask, 1, 5)
    rb = sorted(rb, key=lambda b: b[1] - b[0], reverse=True)[:len(png_names)]
    rb = sorted(rb)
    print("\n", pdf_name, "page", page_no, "row bands", rb)
    assert len(rb) == len(png_names), (len(rb), len(png_names))
    for (y0, y1), png in zip(rb, png_names):
        cb = bands(mask.crop((0, y0, im.width, y1)), 0, 20)
        x0, x1 = cb[0][0], cb[-1][1]
        crop = im.crop((x0, y0, x1, y1))
        ref = Image.open(G / png).convert("RGB")
        a = crop.resize(ref.size, Image.LANCZOS)
        diff = ImageChops.difference(a, ref)
        stat = ImageStat.Stat(diff)
        mae = sum(stat.mean) / 3
        print("  ", png, "word_crop", crop.size, "MAE", round(mae, 2),
              "meanRGB", [round(v) for v in ImageStat.Stat(crop).mean])
        crop.save(W / ("word_" + png))


compare("bab1.pdf", 5, ["fig1_1_arsitektur_uwsn.png",
                        "fig1_2_masalah_void.png"])
compare("bab2.pdf", 10, ["fig2_1_taksonomi_routing.png"])
