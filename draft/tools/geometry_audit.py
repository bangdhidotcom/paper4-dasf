# -*- coding: utf-8 -*-
"""Audit geometri menyeluruh: semua shape + semua kotak teks + semua segmen.

Validator JUMP2 hanya mengecek `dg.nodes`/`dg.containers`. Di diagram kita,
banyak elemen (label_at, legenda, chip non-registered, band) tidak masuk
registry -> overlap tidak terdeteksi. Script ini memeriksa display list mentah.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "jump2"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from uml_core import Box, bsize, lh, seg_hits_rect                    # noqa: E402
from diagram_studio_v2 import fig11, fig12, fig21                    # noqa: E402

BG = {"F4F8FE", "E3F0FA", "CDE4F3", "A9CDE6", "FAFCFF", "FAFCFE"}
CONTAINER_FILLS = {"F2F6FE", "FEF9E7"}
CONTAINER_AREA = 9.0   # cm²: zona/kartu besar = latar, bukan kandidat tabrakan


def box_of(b):
    return Box(b.x, b.y, b.w, b.h)


def is_container(box, fill, dashed):
    """Zona/kartu besar memang menaungi isinya -> bukan tabrakan."""
    return bool(dashed) or box.w * box.h >= CONTAINER_AREA or fill in CONTAINER_FILLS


def text_render_box(op):
    """Perkiraan area teks setelah Word melebar 14% (pola uml_drawml)."""
    b = op["box"]
    pad = op.get("pad", 0.10)
    bw, bh = bsize(op["lines"], op["pt"], op.get("bold", False))
    bw *= 1.14
    bh = max(len(op["lines"]) * lh(op["pt"]) + 0.06, bh)
    bw = min(bw, b.w * 1.14)
    align = op.get("align", "center")
    valign = op.get("valign", "center")
    if align == "left":
        bx = b.x + pad
    elif align == "right":
        bx = b.x2 - pad - bw
    else:
        bx = b.x + (b.w - bw) / 2.0
    if valign == "top":
        by = b.y + pad
    elif valign == "bottom":
        by = b.y2 - pad - bh
    else:
        by = b.y + (b.h - bh) / 2.0
    return Box(bx, by, bw, bh)


def is_dashed(op):
    return bool(op.get("dash"))


def audit(name, dg):
    issues = []
    shapes = [o for o in dg.ops if o["k"] == "shape"]
    texts = [o for o in dg.ops if o["k"] == "text"]
    segs = [o for o in dg.ops if o["k"] in ("seg", "path")]

    visual = []   # (label, Box, fill, dashed, container)
    for i, s in enumerate(shapes):
        if s.get("fill") in BG:
            continue
        bb = box_of(s["box"])
        dashed = is_dashed(s)
        visual.append(("shape#%d(%s)" % (i, s["geom"]), bb,
                       s.get("fill"), dashed,
                       is_container(bb, s.get("fill"), dashed)))

    tb = []
    box2label = {}
    for slabel, sbox, _sf, _sd, _sc in visual:
        box2label[(round(sbox.x, 4), round(sbox.y, 4),
                   round(sbox.w, 4), round(sbox.h, 4))] = slabel
    for i, t in enumerate(texts):
        r = text_render_box(t)
        bkey = (round(t["box"].x, 4), round(t["box"].y, 4),
                round(t["box"].w, 4), round(t["box"].h, 4))
        tb.append(("text#%d:%s" % (i, t["lines"][0][:18]), r,
                   box2label.get(bkey)))
        parent = box_of(t["box"])
        if t["box"].w / max(t["box"].h, 1e-6) < 1.9 and any(
                s["geom"] == "ellipse" and s["box"].t() == t["box"].t()
                for s in shapes):
            # elips: area teks Word ±0,707 dari kotak; pakai 0,68 untuk aman
            safe_x = t["box"].x + t["box"].w * 0.16
            safe_y = t["box"].y + t["box"].h * 0.16
            safe = Box(safe_x, safe_y, t["box"].w * 0.68, t["box"].h * 0.68)
            if r.x < safe.x - 0.01 or r.x2 > safe.x2 + 0.01 or \
               r.y < safe.y - 0.01 or r.y2 > safe.y2 + 0.01:
                issues.append("ELLIPSE-TEXT-OUT %s render=(%.2f,%.2f,%.2f,%.2f)"
                              % (t["lines"][0][:18], r.x, r.y, r.w, r.h))

    # shape vs shape
    for i in range(len(visual)):
        for j in range(i + 1, len(visual)):
            a, b = visual[i], visual[j]
            if not a[1].overlaps(b[1]):
                continue
            # anak di dalam induk (nesting) bukan tabrakan
            if a[1].contains(b[1]) or b[1].contains(a[1]):
                continue
            # zona/kartu besar = latar yang memang menaungi isinya
            if a[4] or b[4]:
                continue
            ox = min(a[1].x2, b[1].x2) - max(a[1].x, b[1].x)
            oy = min(a[1].y2, b[1].y2) - max(a[1].y, b[1].y)
            issues.append("SHAPE-OVERLAP %s <> %s (%.2fx%.2f cm)"
                          % (a[0], b[0], ox, oy))

    # teks vs teks
    for i in range(len(tb)):
        for j in range(i + 1, len(tb)):
            a, b = tb[i], tb[j]
            if a[1].overlaps(b[1]):
                ox = min(a[1].x2, b[1].x2) - max(a[1].x, b[1].x)
                oy = min(a[1].y2, b[1].y2) - max(a[1].y, b[1].y)
                issues.append("TEXT-OVERLAP %s <> %s (%.2fx%.2f cm)"
                              % (a[0], b[0], ox, oy))

    # teks vs shape asing (bukan induknya)
    for ti, (tlabel, tr, _plabel) in enumerate(tb):
        parent = texts[ti]["box"]
        for slabel, sb, _fill, _dash, _cont in visual:
            if sb.x == parent.x and sb.y == parent.y and \
               sb.w == parent.w and sb.h == parent.h:
                continue
            if not tr.overlaps(sb):
                continue
            # zona/kartu besar & panel memang sengaja menaungi teks di dalamnya
            if _cont or sb.contains(tr) or tr.contains(sb):
                continue
            ox = min(tr.x2, sb.x2) - max(tr.x, sb.x)
            oy = min(tr.y2, sb.y2) - max(tr.y, sb.y)
            issues.append("TEXT-ON-SHAPE %s <> %s (%.2fx%.2f cm)"
                          % (tlabel, slabel, ox, oy))

    # segmen vs kotak teks / shape (garis boleh menempel pada induknya sendiri)
    for si, s in enumerate(segs):
        pts = s["pts"] if s["k"] == "path" else [s["p1"], s["p2"]]
        for a, b in zip(pts, pts[1:]):
            attached = set()
            for _lab, sb, _f, _d, _c in visual:
                if _c:
                    continue
                for p in (a, b):
                    if sb.x - 0.08 <= p[0] <= sb.x2 + 0.08 and \
                       sb.y - 0.08 <= p[1] <= sb.y2 + 0.08:
                        attached.add(_lab)
                        break
            for tlabel, tr, plabel in tb:
                if plabel in attached:
                    continue
                if seg_hits_rect(a, b, tr, margin=0.01):
                    issues.append("SEG-HITS-TEXT seg#%d -> %s" % (si, tlabel))
            for slabel, sb, _f, _d, _c in visual:
                if _c or _d or slabel in attached:
                    continue
                if seg_hits_rect(a, b, sb, margin=0.01):
                    issues.append("SEG-HITS-SHAPE seg#%d -> %s" % (si, slabel))

    print("=" * 72)
    print(name, "| shapes", len(visual), "texts", len(tb), "segs", len(segs),
          "| ISSUES", len(issues))
    for x in issues[:80]:
        print("  -", x)
    return issues


if __name__ == "__main__":
    ALL = []
    for nm, fn in [("fig1_1", fig11), ("fig1_2", fig12), ("fig2_1", fig21)]:
        ALL += audit(nm, fn())
    print("\nTOTAL:", len(ALL))
