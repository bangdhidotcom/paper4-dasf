# -*- coding: utf-8 -*-
"""
Gambar 1.2 - Ilustrasi Masalah Void pada Protokol DBR (perbandingan normal vs void).
Caption dokumen: "Gambar 1.2 Ilustrasi Masalah Void pada Protokol Depth-Based Routing"
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle, FancyArrowPatch, Circle
from matplotlib.lines import Line2D
import math, os

OUT = r'E:\paper-4\research\draft\figures'
W_CM, H_CM = 13.5, 8.6
XMAX = 157.0
YMAX = 100.0

GREEN = '#2E7D32'
RED = '#C62828'
BLUE = '#1565C0'
NAVY = '#0D47A1'
DARK = '#111827'
MUT = '#475569'

def node(ax, cx, cy, r, fc, label, sub=None):
    ax.add_patch(Ellipse((cx, cy), 2*r, 2*r, fc=fc, ec='#0B1220', lw=1.2, zorder=8))
    ax.text(cx, cy + (r*0.22 if sub else 0), label, ha='center', va='center',
            fontsize=6.6, fontweight='bold', color='white', zorder=9)
    if sub:
        ax.text(cx, cy - r*0.48, sub, ha='center', va='center', fontsize=4.8,
                color='#EAF2FA', zorder=9)

def sink(ax, cx, cy):
    ax.add_patch(Ellipse((cx, cy), 26, 8.4, fc=NAVY, ec='#0B1220', lw=1.2, zorder=8))
    ax.text(cx, cy, 'Sink / Buoy', ha='center', va='center', fontsize=6.8,
            fontweight='bold', color='white', zorder=9)

def arrow(ax, p0, p1, r0, r1, color, lw=1.8, ls='-', rad=0.0):
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-6:
        return
    ux, uy = dx/d, dy/d
    a = (p0[0]+ux*r0, p0[1]+uy*r0)
    b = (p1[0]-ux*r1, p1[1]-uy*r1)
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=10, lw=lw,
                                 color=color, linestyle=ls, shrinkA=0, shrinkB=0,
                                 zorder=6, connectionstyle='arc3,rad=%s' % rad))

fig = plt.figure(figsize=(W_CM/2.54, H_CM/2.54), dpi=400)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, XMAX); ax.set_ylim(0, YMAX); ax.axis('off')
fig.patch.set_facecolor('white')

# ================= PANEL KIRI: KONDISI NORMAL =================
LX0, LX1 = 3, 74
ax.add_patch(Rectangle((LX0, 8), LX1-LX0, 88, fc='#F1F8F3', ec='#C8E6C9', lw=1.0, zorder=0))
ax.text((LX0+LX1)/2, 97.2, 'Kondisi Normal (tanpa void)', ha='center', va='center',
        fontsize=7.4, fontweight='bold', color=GREEN)
ax.add_line(Line2D([LX0+2, LX1-2], [84, 84], color=NAVY, lw=2.4, zorder=5))
sink(ax, (LX0+LX1)/2, 88.5)

sL = (18, 24)
r1L = (26, 42)
r2L = (42, 60)
node(ax, *sL, 4.6, '#374151', 'S', 'Source')
node(ax, *r1L, 4.6, GREEN, 'R1', 'Relay')
node(ax, *r2L, 4.6, GREEN, 'R2', 'Relay')
arrow(ax, sL, r1L, 4.6, 4.6, GREEN, rad=0.05)
arrow(ax, r1L, r2L, 4.6, 4.6, GREEN, rad=-0.05)
arrow(ax, r2L, ((LX0+LX1)/2, 84.3), 4.6, 0.6, GREEN)
ax.text((LX0+LX1)/2, 14, 'Semua paket diteruskan ke node yang\nlebih dangkal sampai mencapai sink.',
        ha='center', va='center', fontsize=5.8, color=MUT)

# ================= PANEL KANAN: KONDISI VOID =================
RX0, RX1 = 83, 154
ax.add_patch(Rectangle((RX0, 8), RX1-RX0, 88, fc='#FDF1F1', ec='#F5C6C6', lw=1.0, zorder=0))
ax.text((RX0+RX1)/2, 97.2, 'Kondisi Void (ada area kosong)', ha='center', va='center',
        fontsize=7.4, fontweight='bold', color=RED)
ax.add_line(Line2D([RX0+2, RX1-2], [84, 84], color=NAVY, lw=2.4, zorder=5))
sink(ax, (RX0+RX1)/2, 88.5)

# area void (di atas jangkauan)
ax.add_patch(Rectangle((RX0+3, 54), RX1-RX0-6, 20, fc='#FDECEC', ec=RED, lw=1.0,
                       ls=(0, (4, 3)), hatch='//', alpha=0.9, zorder=2))
ax.text((RX0+RX1)/2, 67.5, 'AREA VOID\n(tidak ada node)', ha='center', va='center',
        fontsize=6.6, fontweight='bold', color=RED, zorder=3)

sR = (112, 33)
Rr = 16.0
node(ax, *sR, 5.0, '#374151', 'S', 'Source')
# jangkauan transmisi
ax.add_patch(Circle(sR, Rr, fc='none', ec=BLUE, lw=1.3, ls=(0, (3, 2)), zorder=4))
ax.text(sR[0]+Rr+1.5, sR[1], 'jangkauan\ntransmisi (R)', ha='left', va='center',
        fontsize=5.2, color=BLUE, zorder=5)

# paket gagal: panah putus-putus ke arah void
arrow(ax, sR, (sR[0], 55), 5.0, 0.0, RED, lw=1.8, ls=(0, (4, 3)))
ax.plot([sR[0]-2.4, sR[0]+2.4], [55.3, 57.7], color=RED, lw=2.4, zorder=9)
ax.plot([sR[0]-2.4, sR[0]+2.4], [57.7, 55.3], color=RED, lw=2.4, zorder=9)
ax.text(sR[0]+3.4, 56.5, 'drop', ha='left', va='center',
        fontsize=6.0, color=RED, fontweight='bold', zorder=9)
ax.text((RX0+RX1)/2, 12, 'Paket di-drop karena tidak ada node penerus\nyang lebih dangkal di dalam jangkauan.',
        ha='center', va='center', fontsize=5.8, color=MUT)

# ================= LEGENDA BAWAH =================
ax.add_line(Line2D([LX1+3, LX1+3], [10, 95], color='#B0BEC5', lw=0.8, ls=(0, (2, 3)), zorder=1))
ax.add_patch(Ellipse((10, 3.0), 3.0, 3.0, fc=GREEN, ec='#0B1220', lw=0.7, zorder=9))
ax.text(12.6, 3.0, 'forwarding berhasil', ha='left', va='center', fontsize=5.5, color=DARK)
ax.add_line(Line2D([52, 58], [3.0, 3.0], color=RED, lw=2.0, ls=(0, (3, 2)), zorder=9))
ax.text(60, 3.0, 'paket gagal (drop)', ha='left', va='center', fontsize=5.5, color=DARK)
ax.add_patch(Circle((102, 3.0), 2.4, fc='none', ec=BLUE, lw=1.2, ls=(0, (3, 2)), zorder=9))
ax.text(105.5, 3.0, 'jangkauan transmisi', ha='left', va='center', fontsize=5.5, color=DARK)
ax.add_patch(Rectangle((139, 1.6), 4.5, 2.8, fc='#FDECEC', ec=RED, lw=0.8, hatch='//', zorder=9))
ax.text(145, 3.0, 'area void', ha='left', va='center', fontsize=5.5, color=DARK)

fn = os.path.join(OUT, 'fig1_2_masalah_void.png')
fig.savefig(fn, dpi=400, facecolor='white')
plt.close(fig)
print('saved', fn, os.path.getsize(fn), 'bytes')
