# -*- coding: utf-8 -*-
"""Ukur posisi pil/teks di render Word vs spek diagram (dalam cm)."""
import sys
from pathlib import Path

import fitz
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = Path(r"E:\paper-4\research\draft\tools\_work")
DPI = 400
PXD = DPI / 2.54


def hexrgb(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def near(px, rgb, tol=26):
    r, g, b = px
    return abs(r - rgb[0]) <= tol and abs(g - rgb[1]) <= tol and \
        abs(b - rgb[2]) <= tol


def bbox_color(im, rgb, win, tol=26):
    """win = (x0,y0,x1,y1) px; kembalikan bbox px + ukuran cm."""
    x0, y0, x1, y1 = win
    xs, ys = [], []
    px = im.load()
    for y in range(max(0, y0), min(im.height, y1)):
        for x in range(max(0, x0), min(im.width, x1)):
            if near(px[x, y], rgb, tol):
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def to_cm(bb, org):
    ox, oy = org
    return tuple(round((v - o) / PXD + add, 3)
                 for v, o, add in zip(bb, (ox, oy, ox, oy),
                                      (0.30, 0.25, 0.30, 0.25)))


def report(tag, bb, org):
    if bb is None:
        print("   %-18s TIDAK TERDETEKSI" % tag)
        return
    print("   %-18s px=%s  canvas=%s" % (tag, bb, to_cm(bb, org)))


doc = fitz.open(W / "bab1.pdf")
pix = doc[4].get_pixmap(dpi=DPI, alpha=False)
im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
px = im.load()

# origin: bbox piksel berwarna terluas -> kanvas (0.30, 0.25)
xs, ys = [], []
for y in range(0, im.height, 2):
    for x in range(0, im.width, 2):
        r, g, b = px[x, y]
        if max(r, g, b) - min(r, g, b) > 8:
            xs.append(x)
            ys.append(y)
org = (min(xs), min(ys))
print("origin px", org, "-> asumsi kanvas (0.30, 0.25) cm")

BLUE_D = hexrgb("174EA6")
PUR_D = hexrgb("6A1B9A")
TEAL_B = hexrgb("1ABC9C")
WHITE = (255, 255, 255)

# area perkiraan (cm) -> px
def win(cx0, cy0, cx1, cy1, pad=0.15):
    ox, oy = org
    return (int(ox + (cx0 - 0.30 - pad) * PXD), int(oy + (cy0 - 0.25 - pad) * PXD),
            int(ox + (cx1 - 0.30 + pad) * PXD), int(oy + (cy1 - 0.25 + pad) * PXD))


print("\n[1] pil judul PERMUKAAN / UDARA  spek (0.55,0.55)-(4.00,1.20)")
p = bbox_color(im, BLUE_D, win(0.55, 0.55, 4.00, 1.20))
report("pil(biru)", p, org)
if p:
    t = bbox_color(im, WHITE, (p[0] + 8, p[1] + 6, p[2] - 8, p[3] - 6), tol=30)
    report("teks putih", t, org)

print("\n[2] pil Satelit  spek (4.35,0.52)-(5.95,1.22)")
p = bbox_color(im, PUR_D, win(4.35, 0.52, 5.95, 1.22))
report("pil(ungu)", p, org)
if p:
    t = bbox_color(im, PUR_D, (p[0] + 10, p[1] + 8, p[2] - 10, p[3] - 8), tol=40)
    report("teks ungu", t, org)
    # teks putih? tidak, teks ungu. cari area tanpa fill di dalam pil
    # -> teks = piksel bukan fill di interior
    fill = PUR_D
    xs2, ys2 = [], []
    for y in range(p[1] + 10, p[3] - 10):
        for x in range(p[0] + 12, p[2] - 12):
            c = px[x, y]
            if not near(c, fill, 34):
                xs2.append(x)
                ys2.append(y)
    if xs2:
        report("non-fill interior", (min(xs2), min(ys2), max(xs2), max(ys2)), org)

print("\n[3] node N5  spek (2.30,2.30)-(3.90,3.35)")
p = bbox_color(im, TEAL_B, win(2.30, 2.30, 3.90, 3.35))
report("border teal", p, org)
if p:
    xs2, ys2 = [], []
    for y in range(p[1] + 12, p[3] - 12):
        for x in range(p[0] + 14, p[2] - 14):
            c = px[x, y]
            if not near(c, WHITE, 12):
                xs2.append(x)
                ys2.append(y)
    if xs2:
        report("teks dalam node", (min(xs2), min(ys2), max(xs2), max(ys2)), org)

print("\n[4] legenda  spek (1.95,6.42)-(7.85,7.64)")
p = bbox_color(im, hexrgb("DADCE0"), win(1.95, 6.42, 7.85, 7.64), tol=18)
report("border abu", p, org)
if p:
    xs2, ys2 = [], []
    for y in range(p[1] + 10, p[3] - 10):
        for x in range(p[0] + 12, p[2] - 12):
            c = px[x, y]
            if not near(c, WHITE, 14):
                xs2.append(x)
                ys2.append(y)
    if xs2:
        report("isi legenda", (min(xs2), min(ys2), max(xs2), max(ys2)), org)
