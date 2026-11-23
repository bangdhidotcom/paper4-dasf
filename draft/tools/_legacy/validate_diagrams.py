# -*- coding: utf-8 -*-
"""Validasi geometri diagram: peta ASCII, benturan, batas, dan kontras teks."""
import sys, math
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"E:\paper-4\research\draft\tools")
from diagram_studio import DIAGRAMS, W, H, font
from PIL import ImageFont

COLORS = {
    "#EAF2F8": ".", "#D6EAF8": ",", "#AED6F1": ":", "#7FB3D5": ";",
    "#F8FBFD": " ", "#FFFFFF": " ",
    "#1ABC9C": "S", "#17A589": "a", "#F39C12": "B", "#E67E22": "r",
    "#27AE60": "G", "#2ECC71": "g", "#8E44AD": "P", "#5B2C6F": "p",
    "#FDEDEC": "V", "#C0392B": "X", "#E74C3C": "D", "#922B21": "x",
    "#BDC3C7": "n", "#1F4E79": "R", "#154360": "R", "#1B4F72": "R",
    "#2980B9": "C", "#1A5276": "C", "#B9770E": "o", "#186A3B": "e",
    "#D4AC0D": "Y", "#FCF3CF": "y", "#7FB3D5": ";", "#ABB2B9": "-",
    "#5D6D7E": "-", "#2C3E50": "#", "#1C2833": "#", "#7D6608": "y",
    "#0E6655": "s", "#7B7D7D": "n", "#AED6F1": ":", "#D6EAF8": ",",
}


def lum(hexc):
    h = hexc.lstrip("#")
    rgb = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    f = []
    for c in rgb:
        f.append(c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4)
    return 0.2126*f[0] + 0.7152*f[1] + 0.0722*f[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi+0.05)/(lo+0.05)


def char(c):
    return COLORS.get(c.upper(), "?")


def ascii_map(parts, cols=100, rows=40):
    grid = [[" "] * cols for _ in range(rows)]
    def put(x, y, ch):
        c = int(x/W*cols); r = int(y/H*rows)
        if 0 <= c < cols and 0 <= r < rows:
            grid[r][c] = ch
    for p in parts:
        k = p[0]
        if k in ("box", "oval", "rect"):
            _, x, y, w, h, fill, stroke, lines = p[:8]
            ch = char(fill)
            for xx in range(int(x), int(x+w), 100):
                for yy in range(int(y), int(y+h), 140):
                    if k == "oval":
                        cx, cy = x+w/2, y+h/2
                        if ((xx-cx)/(w/2))**2 + ((yy-cy)/(h/2))**2 <= 1:
                            put(xx, yy, ch)
                    else:
                        put(xx, yy, ch)
        elif k == "line":
            _, x1, y1, x2, y2 = p[:5]
            steps = 60
            for i in range(steps+1):
                t = i/steps
                put(x1+(x2-x1)*t, y1+(y2-y1)*t, "-" if p[8] else "/")
    return "\n".join("".join(r) for r in grid)


def bbox(p):
    if p[0] in ("box", "oval", "rect"):
        return p[1], p[2], p[1]+p[3], p[2]+p[4]
    return None


def overlap(a, b):
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def validate(name, parts):
    print("\n" + "="*70)
    print("DIAGRAM:", name)
    print("="*70)
    print(ascii_map(parts))
    issues = []
    shapes = []
    for p in parts:
        bb = bbox(p)
        if bb:
            x1, y1, x2, y2 = bb
            if x1 < 0 or y1 < 0 or x2 > W or y2 > H:
                issues.append("OUT_OF_BOUNDS %s" % (bb,))
            if p[0] in ("box", "oval") and p[7]:
                fill, fc = p[5], p[9]
                cr = contrast(fill, fc)
                if cr < 4.5:
                    issues.append("LOW_CONTRAST %s on %s = %.2f" % (fc, fill, cr))
            f = font(int(p[8]*0.7), True)
            for ln in p[7]:
                try:
                    tw = f.getlength(ln) * 15.0
                except Exception:
                    tw = len(ln) * p[8] * 8.0
                if tw > p[3] * 0.94:
                    issues.append("TEXT_OVERFLOW '%s' width %.0f > %.0f" % (ln, tw, p[3]*0.94))
            shapes.append((bb, p))
    # benturan antar shape non-background yang tidak disengaja
    bg = {"#EAF2F8", "#D6EAF8", "#AED6F1", "#7FB3D5", "#F8FBFD", "#FFFFFF"}
    core = [(bb, p) for bb, p in shapes if p[5].upper() not in bg]
    for i in range(len(core)):
        for j in range(i+1, len(core)):
            if overlap(core[i][0], core[j][0]):
                a, b = core[i][1], core[j][1]
                # void zone memang menaungi node gagal -> diizinkan
                if ("VOID AREA" in " ".join(a[7]) or "VOID AREA" in " ".join(b[7])):
                    continue
                issues.append("OVERLAP %s <> %s" % (" ".join(a[7])[:22], " ".join(b[7])[:22]))
    uniq = len(set(sh[1][5].upper() for sh in shapes))
    print("COLORS unique:", uniq, "SHAPES:", len(shapes))
    print("ISSUES:", len(issues))
    for x in issues[:25]:
        print("  -", x)
    return issues


SCALE_CORRECTION = 1.0
all_issues = 0
for nm, (parts, _) in DIAGRAMS.items():
    all_issues += len(validate(nm, parts))
print("\nTOTAL ISSUES:", all_issues)
