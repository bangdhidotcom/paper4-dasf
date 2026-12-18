# -*- coding: utf-8 -*-
"""fig_studio_r20.py — Tiga figur REVISI v3 (2026-12-18, putaran-2 feedback user).

Perubahan v3:
  * Checker kini ikut memeriksa KOTAK DALAM (hdr/cache/sink/rules/note/diamond):
    label tidak boleh memotong tepi kotak mana pun (menangkap kasus "tipe: BEACON").
  * Edge berhenti di BIBIR simpul (border-to-border), bukan menembus pusat — rapi.
  * fig1_3: 7 simpul luar tersebar SAMA BESAR (51,4°) + cincin antar-tetangga
    (meniru penyebaran multi-hop) + simpul berukuran berbeda.
  * fig2_2: kotak header dilebarkan, kolom field dirapikan, panah border-to-border.
  * fig2_3: garis acuan BERHENTI di tepi kotak sink; lingkaran pengirim diperbesar
    (r=0,75) agar label muat; kandidat LOLOS diisi hijau, tolak merah muda.
Font: sama dengan figur lama (semua tanpa typeface eksplisit -> mewarisi default
Word yang sama; emitter uml_drawml identik).
"""
import sys, math
from pathlib import Path

ROOT = Path(r"E:\paper-4\research")
HERE = ROOT / "draft" / "tools"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "jump2"))

from fig_lib import (  # noqa: E402
    Diagram, PAPER, INK, MUTED, BLUE_D, BLUE_M, BLUE_L, GRN_D, GRN_M, GRN_L,
    RED_B, RED_L, ORN_D, ORN_L, GOLD_BG,
    verify, emit, inject_figure,
)
from docx import Document                      # noqa: E402
from docx.oxml.ns import qn                    # noqa: E402
from docx.oxml import OxmlElement              # noqa: E402

PER = ROOT / "draft" / "per_bab"
FIN = ROOT / "draft" / "final" / "202310370311484_Bambang Adhi Nurbiyanto.docx"

CAP13 = "Gambar 1.3 Flooding Tanpa Batas dan Pemulihan Terbatas GDSF"
CAP22 = "Gambar 2.2 Beacon Mengisi Neighbor Cache untuk Deteksi Void"
CAP23 = "Gambar 2.3 Pembentukan Kerucut Sektor dan Aturan Lolos-Tolak"

EPS = 0.03          # toleransi tumpang tindih (cm)
MARGIN = 0.06       # jarak minimum label dari tepi panel luar (cm)
MARGIN_IN = 0.05    # jarak minimum label dari tepi kotak dalam (cm)


def _unit(p1, p2):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    n = math.hypot(dx, dy)
    return (dx / n, dy / n)


def _along(p, u, dist):
    return (p[0] + u[0] * dist, p[1] + u[1] * dist)


class Rec:
    """Perekam geometri EKSAK (box dari return label_at/label_chip)."""

    def __init__(self):
        self.labels = []
        self.ellipses = []
        self.panels = []   # panel luar + kotak dalam (kind: 'outer'|'inner')
        self.segs = []
        self._n = 0

    @staticmethod
    def box_of(b):
        return dict(x=b.x, y=b.y, x2=b.x + b.w, y2=b.y + b.h)

    def label(self, d, cx, cy, text, owner=None, **kw):
        b = d.label_at(cx, cy, text, **kw)
        self._n += 1
        self.labels.append(dict(id=self._n, box=self.box_of(b), owner=owner, text=text))
        return b

    def chip(self, d, x, y, text, owner=None, **kw):
        b = d.label_chip(x, y, text, **kw)
        self._n += 1
        self.labels.append(dict(id=self._n, box=self.box_of(b), owner=owner, text=text))
        return b

    def ell(self, d, eid, x, y, w, h, panel=None, **kw):
        d.ellipse(eid, x, y, w, h, **kw)
        self.ellipses.append(dict(id=eid, panel=panel,
                                  box=dict(x=x, y=y, x2=x + w, y2=y + h)))

    def panel(self, d, pid, x, y, w, h, kind="outer", **kw):
        d.rrect(pid, x, y, w, h, container=(kind == "outer"), **kw)
        self.panels.append(dict(id=pid, kind=kind,
                                box=dict(x=x, y=y, x2=x + w, y2=y + h)))

    def box(self, d, bid, x, y, w, h, **kw):
        """Kotak dalam (hdr/cache/sink/rules/note) — ikut diperiksa."""
        d.rrect(bid, x, y, w, h, **kw)
        self.panels.append(dict(id=bid, kind="inner",
                                box=dict(x=x, y=y, x2=x + w, y2=y + h)))

    def edge(self, d, p1, p2, owner=None, bridge=False, **kw):
        d.edge([p1, p2], **kw)
        self.segs.append(dict(p1=p1, p2=p2, owner=owner, bridge=bridge))

    def seg(self, d, p1, p2, color, lw, owner=None):
        d.seg(p1, p2, color, lw)
        self.segs.append(dict(p1=p1, p2=p2, owner=owner, bridge=False))


# ------------------------------------------------------------- checker util
def _seg_rect(p1, p2, r):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - r['x']), (dx, r['x2'] - x1),
                 (-dy, y1 - r['y']), (dy, r['y2'] - y1)):
        if abs(p) < 1e-12:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return t0 <= t1


def _ov(a, b, eps=EPS):
    return (min(a['x2'], b['x2']) - max(a['x'], b['x']) > eps and
            min(a['y2'], b['y2']) - max(a['y'], b['y']) > eps)


def _inside(inner, outer, margin=0.0):
    return (inner['x'] >= outer['x'] + margin and
            inner['x2'] <= outer['x2'] - margin and
            inner['y'] >= outer['y'] + margin and
            inner['y2'] <= outer['y2'] - margin)


def _point_in(p, r, m=0.0):
    return (r['x'] + m <= p[0] <= r['x2'] - m and
            r['y'] + m <= p[1] <= r['y2'] - m)


def check_overlaps(rec):
    bad = []
    L = rec.labels

    # 1. label x label (boleh menempel bila milik simpul yang sama)
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            if L[i]['owner'] is not None and L[i]['owner'] == L[j]['owner']:
                continue
            if _ov(L[i]['box'], L[j]['box']):
                bad.append('LABEL x LABEL: %r <-> %r' % (L[i]['text'][:26], L[j]['text'][:26]))

    # 2. label x simpul (kecuali pemiliknya)
    for lb in L:
        for e in rec.ellipses:
            if lb['owner'] == e['id']:
                continue
            if _ov(lb['box'], e['box']):
                bad.append('LABEL x SIMPUL: %r <-> %s' % (lb['text'][:26], e['id']))

    # 3. label x edge
    for lb in L:
        for s in rec.segs:
            if s['owner'] is not None and s['owner'] == lb['owner']:
                continue
            if _seg_rect(s['p1'], s['p2'], lb['box']):
                bad.append('LABEL x EDGE: %r <-> %s..%s' %
                          (lb['text'][:26], s['p1'], s['p2']))

    # 4. label tidak boleh MEMOTONG tepi panel/kotak mana pun;
    #    jika berada di dalam suatu wadah, jaraknya harus >= margin wadah terkecil.
    for lb in L:
        straddle = False
        for p in rec.panels:
            if _ov(lb['box'], p['box']) and not _inside(lb['box'], p['box']):
                straddle = True
        if straddle:
            bad.append('LABEL MEMOTONG TEPI WADAH: %r' % lb['text'][:32])
            continue
        containers = [p for p in rec.panels if _inside(lb['box'], p['box'])]
        if containers:
            inner = min(containers, key=lambda p:
                        (p['box']['x2'] - p['box']['x']) * (p['box']['y2'] - p['box']['y']))
            m = MARGIN_IN if inner['kind'] == 'inner' else MARGIN
            if not _inside(lb['box'], inner['box'], m):
                bad.append('LABEL TERLALU DEKAT TEPI %s: %r' % (inner['id'], lb['text'][:30]))

    # 5. simpul harus di dalam panelnya dengan margin
    for e in rec.ellipses:
        if e['panel']:
            p = next((p for p in rec.panels if p['id'] == e['panel']), None)
            if p and not _inside(e['box'], p['box'], 0.05):
                bad.append('SIMPUL KELUAR PANEL: %s' % e['id'])

    # 6. segmen non-jembatan harus berada di dalam satu panel luar
    for s in rec.segs:
        if s['bridge']:
            for p in rec.panels:
                if p['kind'] != 'outer':
                    continue
                if _point_in(s['p1'], p['box']) or _point_in(s['p2'], p['box']):
                    bad.append('JEMBATAN MASUK PANEL: %s..%s' % (s['p1'], s['p2']))
            continue
        host = None
        for p in rec.panels:
            if p['kind'] != 'outer':
                continue
            if _point_in(s['p1'], p['box'], 0.02) and _point_in(s['p2'], p['box'], 0.02):
                host = p
                break
        if host is None and not any(_point_in(s['p1'], p['box']) or _point_in(s['p2'], p['box'])
                                    for p in rec.panels if p['kind'] == 'outer'):
            continue
        if host is None:
            bad.append('EDGE MELEWATI TEPI PANEL: %s..%s' % (s['p1'], s['p2']))
    return bad


# ------------------------------------------------------------------ FIG 1.3
def fig1_3_flooding():
    d = Diagram(CAP13, 14.0, 8.6)
    r = Rec()
    d.rect(None, 0, 0, 14.0, 8.6, fill=PAPER, line=None, lw=0)

    # ================= panel kiri: flooding =================
    r.panel(d, "pnlL", 0.25, 0.1, 6.75, 7.6, radius=0.16, fill=RED_L, line=RED_B, lw=1.5)
    r.chip(d, 0.5, 0.3, "Flooding — pemulihan konvensional", pt=7.5, color=RED_B, fill="FFFFFF")

    cx, cy = 3.6, 3.45
    R_OUT = 2.05
    angles = [-90 + k * (360.0 / 7) for k in range(7)]
    outer = [(cx + R_OUT * math.cos(math.radians(a)),
              cy + R_OUT * math.sin(math.radians(a))) for a in angles]

    # cincin antar-tetangga (penyebaran multi-hop) di belakang simpul
    for k in range(7):
        p1, p2 = outer[k], outer[(k + 1) % 7]
        u = _unit(p1, p2)
        r.edge(d, _along(p1, u, 0.37), _along(p2, (-u[0], -u[1]), 0.37),
               color=RED_B, lw=1.0)
    # panah radial border-to-border
    for ox, oy in outer:
        u = _unit((cx, cy), (ox, oy))
        r.edge(d, _along((cx, cy), u, 0.67), _along((ox, oy), (-u[0], -u[1]), 0.37),
               owner="n0", color=RED_B, lw=1.5, arrow="triangle")
    # simpul luar
    for k, (ox, oy) in enumerate(outer):
        r.ell(d, "o%d" % k, ox - 0.35, oy - 0.35, 0.70, 0.70, panel="pnlL",
              fill="FFFFFF", line=RED_B, lw=1.6)
    # simpul void (lebih besar)
    r.ell(d, "n0", cx - 0.65, cy - 0.65, 1.30, 1.30, panel="pnlL",
          fill="FFFFFF", line=RED_B, lw=2.4)
    r.label(d, cx, cy - 0.17, "node", owner="n0", pt=6.8, bold=True, color=RED_B, fill="FFFFFF")
    r.label(d, cx, cy + 0.17, "void", owner="n0", pt=6.8, bold=True, color=RED_B, fill="FFFFFF")

    r.label(d, cx, 6.60, "1 paket → puluhan transmisi", pt=7.8, bold=True,
            color=RED_B, fill="FFFFFF")
    r.label(d, cx, 7.12, "energi terbuang + tabrakan antarpaket", pt=7.2,
            color=RED_B, fill="FFFFFF")

    # ================= panel kanan: pemulihan terbatas =================
    r.panel(d, "pnlR", 7.25, 0.1, 6.5, 7.6, radius=0.16, fill=GRN_L, line=GRN_D, lw=1.5)
    r.chip(d, 7.5, 0.3, "Pemulihan terbatas GDSF", pt=7.5, color=GRN_D, fill="FFFFFF")
    r.box(d, "sink", 12.25, 0.95, 1.15, 0.62, radius=0.1, fill=GRN_D,
          line=GRN_D, lw=1.2, text="sink", tsize=7.5, bold=True, tcolor="FFFFFF")

    nx, ny = 9.6, 4.0
    # arah menuju sink lalu dua sinar ±22,5°
    to_sink = _unit((nx, ny), (12.25, 1.26))
    base = math.atan2(to_sink[1], to_sink[0])
    for sign in (+1, -1):
        a = base + math.radians(22.5) * sign
        u = (math.cos(a), math.sin(a))
        # berhenti di tepi panel dalam
        t_r = (13.60 - nx) / u[0] if u[0] > 0 else 1e9
        t_t = (0.15 - ny) / u[1] if u[1] < 0 else 1e9
        t = min(t_r, t_t)
        r.seg(d, _along((nx, ny), u, 0.67), (nx + u[0] * t, ny + u[1] * t),
              ORN_D, 1.5, owner="n0r")
    r.label(d, 9.55, 0.95, "kerucut 45°", pt=7.2, bold=True, color=ORN_D, fill="FFFFFF")

    # simpul void kanan
    r.ell(d, "n0r", nx - 0.65, ny - 0.65, 1.30, 1.30, panel="pnlR",
          fill="FFFFFF", line=GRN_D, lw=2.4)
    r.label(d, nx, ny - 0.17, "node", owner="n0r", pt=6.8, bold=True, color=GRN_D, fill="FFFFFF")
    r.label(d, nx, ny + 0.17, "void", owner="n0r", pt=6.8, bold=True, color=GRN_D, fill="FFFFFF")

    # kandidat LOLOS (di dalam kerucut, diisi hijau)
    k1 = (11.34, 2.20)
    u1 = _unit((nx, ny), k1)
    r.edge(d, _along((nx, ny), u1, 0.67), _along(k1, (-u1[0], -u1[1]), 0.36),
           owner="n0r", color=GRN_M, lw=1.9, arrow="triangle")
    r.ell(d, "L1", k1[0] - 0.33, k1[1] - 0.33, 0.66, 0.66, panel="pnlR",
          fill=GRN_L, line=GRN_D, lw=2.0)
    r.label(d, k1[0], 1.55, "LOLOS", owner="L1", pt=6.6, bold=True,
            color=GRN_D, fill="FFFFFF")

    # kandidat tolak (diisi merah muda)
    x1 = (11.9, 5.05)
    r.ell(d, "X1", x1[0] - 0.33, x1[1] - 0.33, 0.66, 0.66, panel="pnlR",
          fill=RED_L, line=RED_B, lw=1.7)
    r.label(d, x1[0], x1[1] + 0.57, "TOLAK: luar sektor", owner="X1", pt=6.4,
            color=RED_B, fill="FFFFFF")
    x2 = (9.0, 5.90)
    r.ell(d, "X2", x2[0] - 0.33, x2[1] - 0.33, 0.66, 0.66, panel="pnlR",
          fill=RED_L, line=RED_B, lw=1.7)
    r.label(d, x2[0], x2[1] + 0.57, "TOLAK: lebih dalam", owner="X2", pt=6.4,
            color=RED_B, fill="FFFFFF")

    r.label(d, 10.6, 6.90, "hanya penerus terpilih yang dikirim", pt=7.5,
            bold=True, color=GRN_D, fill="FFFFFF")
    r.label(d, 10.6, 7.42, "kemajuan δ = 20 m · energi ≥ 1 J · p = 0,7",
            pt=6.9, color=GRN_D, fill="FFFFFF")

    r.label(d, 7.0, 8.18,
            "Konsekuensi: flooding melipatgandakan transmisi; GDSF "
            "membatasi ke arah sink, jarak, dan energi.",
            pt=7.4, color=MUTED, fill=PAPER)
    return d, r


# ------------------------------------------------------------------ FIG 2.2
def fig2_2_beacon():
    d = Diagram(CAP22, 14.0, 9.0)
    r = Rec()
    d.rect(None, 0, 0, 14.0, 9.0, fill=PAPER, line=None, lw=0)

    # ================= tahap 1 =================
    r.panel(d, "s1", 0.25, 0.1, 4.2, 7.9, radius=0.16, fill=BLUE_L, line=BLUE_D, lw=1.5)
    r.chip(d, 0.45, 0.3, "1 — Beacon dikirim", pt=7.5, color=BLUE_D, fill="FFFFFF")
    r.box(d, "hdr", 0.5, 1.15, 3.75, 3.45, radius=0.1, fill="FFFFFF", line=BLUE_D, lw=1.7)
    r.label(d, 2.37, 1.5, "GDSFHeader — 60 byte", pt=7.4, bold=True,
            color=BLUE_D, fill="FFFFFF")
    fields = [("posisi x, y, z", 0.66, 1.95), ("kedalaman", 2.48, 1.95),
              ("posisi sink", 0.66, 2.85), ("pktId unik", 2.48, 2.85),
              ("seqNum", 0.66, 3.75), ("tipe: BEACON", 2.48, 3.75)]
    for t, x, y in fields:
        r.chip(d, x, y, t, pt=6.5, color=BLUE_D, fill=BLUE_L)
    r.ell(d, "a1", 2.15, 5.2, 1.0, 1.0, panel="s1", fill=BLUE_D, line=BLUE_D, lw=1.2)
    r.label(d, 2.65, 6.45, "node A", owner="a1", pt=7.0, bold=True,
            color=BLUE_D, fill="FFFFFF")
    r.edge(d, (2.65, 5.2), (2.65, 4.68), owner="a1", color=BLUE_M, lw=1.6,
           arrow="triangle")
    r.label(d, 2.35, 7.0, "hanya header — tanpa data", pt=6.9, color=MUTED, fill=BLUE_L)
    r.label(d, 2.35, 7.45, "3 burst (0–1 dtk) + tiap 10 dtk", pt=7.0,
            bold=True, color=BLUE_D, fill=BLUE_L)

    r.edge(d, (4.5, 4.0), (4.92, 4.0), bridge=True, color=BLUE_M, lw=2.2,
           arrow="triangle")

    # ================= tahap 2 =================
    r.panel(d, "s2", 5.0, 0.1, 4.0, 7.9, radius=0.16, fill=GOLD_BG, line=ORN_D, lw=1.5)
    r.chip(d, 5.2, 0.3, "2 — Tetangga menerima", pt=7.5, color=ORN_D, fill="FFFFFF")
    a2 = (5.975, 3.975)
    r.ell(d, "a2", 5.5, 3.5, 0.95, 0.95, panel="s2", fill=ORN_D, line=ORN_D, lw=1.2)
    r.label(d, 5.975, 4.68, "node A", owner="a2", pt=6.6, bold=True,
            color=ORN_D, fill="FFFFFF")
    neigh = [(8.4, 2.3, "B"), (8.4, 4.05, "C"), (8.4, 5.8, "D")]
    for bx, by, nm in neigh:
        u = _unit(a2, (bx, by))
        r.edge(d, _along(a2, u, 0.50), _along((bx, by), (-u[0], -u[1]), 0.39),
               owner="a2", color=ORN_D, lw=1.4, arrow="triangle")
        r.ell(d, "n%s" % nm, bx - 0.37, by - 0.37, 0.74, 0.74, panel="s2",
              fill="FFFFFF", line=ORN_D, lw=1.7)
        r.label(d, bx, by + 0.60, nm, owner="n%s" % nm, pt=6.8, bold=True,
                color=ORN_D, fill="FFFFFF")
    r.label(d, 7.0, 1.8, "beacon 60 B", pt=6.6, bold=True, color=ORN_D, fill="FFFFFF")
    r.label(d, 6.95, 7.4, "diteruskan sebagai broadcast", pt=6.9, color=MUTED,
            fill=GOLD_BG)

    r.edge(d, (9.1, 4.0), (9.52, 4.0), bridge=True, color=ORN_D, lw=2.2,
           arrow="triangle")

    # ================= tahap 3 =================
    r.panel(d, "s3", 9.6, 0.1, 4.15, 7.9, radius=0.16, fill=GRN_L, line=GRN_D, lw=1.5)
    r.chip(d, 9.8, 0.3, "3 — Cache → deteksi void", pt=7.5, color=GRN_D, fill="FFFFFF")
    r.box(d, "cache", 9.85, 1.1, 3.65, 2.4, radius=0.1, fill="FFFFFF", line=GRN_D, lw=1.7)
    r.label(d, 11.67, 1.45, "Neighbor Cache", pt=7.4, bold=True, color=GRN_D, fill="FFFFFF")
    for i, nm in enumerate("BCD"):
        r.label(d, 11.67, 2.05 + i * 0.5, "%s   (x, y, z), depth" % nm,
                pt=6.6, color=INK, fill="FFFFFF")
    r.edge(d, (11.67, 3.5), (11.67, 4.12), owner="q", color=GRN_M, lw=1.6,
           arrow="triangle")
    d.diamond("q", 9.9, 4.12, 3.55, 1.5, fill="FFFFFF", line=GRN_D, lw=1.9,
              text="Ada tetangga\nlebih dangkal?", tsize=7.3, bold=True, tcolor=GRN_D)
    r.panels.append(dict(id="q", kind="inner",
                         box=dict(x=9.9, y=4.12, x2=13.45, y2=5.62)))
    r.edge(d, (10.55, 5.65), (10.55, 6.2), owner="q", color=GRN_M, lw=1.5,
           arrow="triangle")
    r.edge(d, (12.55, 5.65), (12.55, 6.2), owner="q", color=ORN_D, lw=1.5,
           arrow="triangle")
    r.label(d, 10.55, 6.6, "YA → normal", pt=6.5, bold=True, color=GRN_D, fill="FFFFFF")
    r.label(d, 12.5, 6.6, "TIDAK → cadangan", pt=6.2, bold=True, color=ORN_D, fill="FFFFFF")
    r.label(d, 11.67, 7.2, "sumber: beacon + piggybacking", pt=6.7, color=MUTED, fill=GRN_L)
    r.label(d, 11.67, 7.6, "entry basi setelah 30 dtk", pt=6.7, color=MUTED, fill=GRN_L)

    r.label(d, 7.0, 8.48,
            "Tanpa cache tetangga, deteksi void dua level (Bab II 2.6.2) "
            "tidak mungkin berjalan.",
            pt=7.4, color=MUTED, fill=PAPER)
    return d, r


# ------------------------------------------------------------------ FIG 2.3
def fig2_3_sektor():
    d = Diagram(CAP23, 14.0, 8.0)
    r = Rec()
    d.rect(None, 0, 0, 14.0, 8.0, fill=PAPER, line=None, lw=0)

    # ================= panel kiri =================
    r.panel(d, "gL", 0.25, 0.1, 7.2, 7.2, radius=0.16, fill=GOLD_BG, line=ORN_D, lw=1.5)
    r.chip(d, 0.5, 0.3, "Geometri kerucut", pt=7.0, color=ORN_D, fill="FFFFFF")

    sx, sy = 2.4, 4.6
    r.box(d, "sink", 6.15, 1.0, 1.1, 0.62, radius=0.1, fill=GRN_D, line=GRN_D,
          lw=1.2, text="sink", tsize=7.5, bold=True, tcolor="FFFFFF")

    # garis acuan: BERHENTI di tepi kotak sink
    r.seg(d, (sx, sy), (6.30, 1.62), MUTED, 1.0, owner="snd")
    # dua sinar kerucut (dari bibir lingkaran pengirim)
    r.seg(d, _along((sx, sy), _unit((sx, sy), (7.0, 3.46)), 0.77), (7.0, 3.46),
          ORN_D, 1.6, owner="snd")
    r.seg(d, _along((sx, sy), _unit((sx, sy), (4.85, 0.5)), 0.77), (4.85, 0.5),
          ORN_D, 1.6, owner="snd")

    r.label(d, 5.3, 1.40, "kerucut 45°", pt=7.0, bold=True, color=ORN_D, fill="FFFFFF")

    # kandidat 1: dalam kerucut -> LOLOS (isi hijau)
    k1 = (5.0, 3.1)
    u1 = _unit((sx, sy), k1)
    r.edge(d, _along((sx, sy), u1, 0.77), _along(k1, (-u1[0], -u1[1]), 0.36),
           owner="snd", color=GRN_M, lw=1.8, arrow="triangle")
    r.ell(d, "K1", k1[0] - 0.33, k1[1] - 0.33, 0.66, 0.66, panel="gL",
          fill=GRN_L, line=GRN_D, lw=2.0)
    r.label(d, 5.9, 3.1, "LOLOS", owner="K1", pt=6.6, bold=True, color=GRN_D, fill="FFFFFF")

    # kandidat 2: luar sektor (isi merah muda)
    k2 = (5.85, 4.35)
    u2 = _unit((sx, sy), k2)
    r.edge(d, _along((sx, sy), u2, 0.77), _along(k2, (-u2[0], -u2[1]), 0.36),
           owner="snd", color=RED_B, lw=1.2, arrow="triangle")
    r.ell(d, "K2", k2[0] - 0.33, k2[1] - 0.33, 0.66, 0.66, panel="gL",
          fill=RED_L, line=RED_B, lw=1.7)
    r.label(d, 5.9, 5.0, "TOLAK: luar sektor", owner="K2", pt=6.4,
            color=RED_B, fill="FFFFFF")

    # kandidat 3: lebih dalam (isi merah muda)
    k3 = (2.0, 6.25)
    u3 = _unit((sx, sy), k3)
    r.edge(d, _along((sx, sy), u3, 0.77), _along(k3, (-u3[0], -u3[1]), 0.36),
           owner="snd", color=RED_B, lw=1.2, arrow="triangle")
    r.ell(d, "K3", k3[0] - 0.33, k3[1] - 0.33, 0.66, 0.66, panel="gL",
          fill=RED_L, line=RED_B, lw=1.7)
    r.label(d, 3.75, 6.6, "TOLAK: lebih dalam", owner="K3", pt=6.4,
            color=RED_B, fill="FFFFFF")

    # node pengirim (LINGKARAN DIPERBESAR r=0,75)
    r.ell(d, "snd", sx - 0.75, sy - 0.75, 1.5, 1.5, panel="gL",
          fill="FFFFFF", line=ORN_D, lw=2.4)
    r.label(d, sx, sy - 0.17, "node", owner="snd", pt=6.8, bold=True,
            color=ORN_D, fill="FFFFFF")
    r.label(d, sx, sy + 0.19, "pengirim", owner="snd", pt=6.5, bold=True,
            color=ORN_D, fill="FFFFFF")
    r.label(d, 4.35, 5.65, "kandidat penerus", pt=6.6, color=MUTED, fill="FFFFFF")

    # ================= panel kanan =================
    r.panel(d, "gR", 7.65, 0.1, 6.1, 7.2, radius=0.16, fill=BLUE_L, line=BLUE_D, lw=1.5)
    r.chip(d, 7.9, 0.3, "Aturan lolos (kode dgsf.cc)", pt=7.5, color=BLUE_D, fill="FFFFFF")
    d.rrect("rules", 7.9, 1.1, 5.6, 3.75, radius=0.1, fill="FFFFFF", line=BLUE_D, lw=1.7,
            text=("Lolos bila SEMUA terpenuhi:\n"
                  "1.  arah penerus dalam 22,5° dari garis sink\n"
                  "2.  penerus lebih dangkal dari pengirim\n"
                  "3.  dalam jangkauan transmisi R = 250 m\n"
                  "4.  sisa energi node ≥ 1 J\n"
                  "5.  lolos probabilistik p = 0,7"),
            tsize=7.5, bold=False, tcolor=INK)
    r.panels.append(dict(id="rules", kind="inner",
                         box=dict(x=7.9, y=1.1, x2=13.5, y2=4.85)))
    d.rrect("note", 7.9, 5.1, 5.6, 1.5, radius=0.1, fill=GOLD_BG, line=ORN_D, lw=1.5,
            text=("Sudut sektor mengikuti kelas void\n"
                  "(22,5°–30° per sisi); hanya halfSectorAngle\n"
                  "yang dipakai oleh keputusan routing."),
            tsize=7.2, bold=False, tcolor=ORN_D)
    r.panels.append(dict(id="note", kind="inner",
                         box=dict(x=7.9, y=5.1, x2=13.5, y2=6.6)))
    r.label(d, 10.7, 7.0, "Kandidat luar kerucut dibuang lebih awal.",
            pt=7.0, color=MUTED, fill=BLUE_L)

    r.label(d, 7.0, 7.62,
            "Hanya arah ke sink yang dipakai — tanpa koordinat penuh, tanpa oracle.",
            pt=7.4, color=MUTED, fill=PAPER)
    return d, r


# ------------------------------------------------------- centering paragraph
def fix_centering(path, names):
    doc = Document(str(path))
    n = 0
    for p in doc.paragraphs:
        xml = p._p.xml
        if not any(('name="%s"' % nm) in xml for nm in names):
            continue
        pPr = p._p.find(qn('w:pPr'))
        if pPr is None:
            pPr = OxmlElement('w:pPr')
            p._p.insert(0, pPr)
        for el in pPr.findall(qn('w:ind')):
            pPr.remove(el)
        ind = OxmlElement('w:ind')
        ind.set(qn('w:left'), '0')
        ind.set(qn('w:right'), '0')
        ind.set(qn('w:firstLine'), '0')
        jc = pPr.find(qn('w:jc'))
        if jc is not None:
            jc.addprevious(ind)
        else:
            pPr.append(ind)
        n += 1
    doc.save(str(path))
    return n


# -------------------------------------------------------------------- MAIN
def main():
    jobs = [
        ("fig1_3_flooding", fig1_3_flooding, CAP13,
         "kolisi paket (tabrakan antarpaket)", [PER / "Bab 1.docx", FIN]),
        ("fig2_2_beacon", fig2_2_beacon, CAP22,
         "paket ditandai FALLBACK sejak awal", [PER / "Bab 2.docx", FIN]),
        ("fig2_3_sektor", fig2_3_sektor, CAP23,
         "tidak memengaruhi keputusan routing", [PER / "Bab 2.docx", FIN]),
    ]
    names = [j[0] for j in jobs]
    all_ok = True
    for base, fn, cap, anchor, targets in jobs:
        print("\n" + "=" * 70)
        dg, rec = fn()
        ok = verify(dg, base)
        bad = check_overlaps(rec)
        if bad:
            print("   TUMPAANG TINDIH (%d):" % len(bad))
            for b in bad:
                print("     -", b)
        else:
            print("   OK - nol tumpang tindih (%d label, %d simpul, %d wadah, %d segmen)"
                  % (len(rec.labels), len(rec.ellipses), len(rec.panels), len(rec.segs)))
        ok = ok and not bad
        all_ok &= ok
        if not ok:
            print("   GAGAL untuk %s — emit dibatalkan." % base)
            continue
        emit(dg, base, {"fig1_3_flooding": 91001, "fig2_2_beacon": 91002,
                        "fig2_3_sektor": 91003}[base], base)
        for t in targets:
            inject_figure(str(t), base, cap, anchor=anchor, name=base)
    for t in [PER / "Bab 1.docx", PER / "Bab 2.docx", FIN]:
        n = fix_centering(str(t), names)
        print("centering fix: %d paragraf gambar di %s" % (n, t.name))
    print("\nRINGKASAN:", "SEMUA OK" if all_ok else "ADA GAGAL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
