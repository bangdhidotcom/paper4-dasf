# -*- coding: utf-8 -*-
"""Gambar 1.1 - Arsitektur UWSN dengan Sink di Permukaan (versi rapi v3)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle, FancyArrowPatch
from matplotlib.lines import Line2D
import math, os

OUT = r'E:\paper-4\research\draft\figures'
W_CM, H_CM = 13.5, 8.6
XMAX = 157.0
YMAX = 100.0

C_SINK = '#0D47A1'
C_SHORE = '#006064'
C_SHAL = '#2E7D32'
C_MID = '#E65100'
C_DEEP = '#C62828'
C_ARR = '#1F2937'
C_TXT = '#111827'
C_MUT = '#475569'
BG_SHAL = '#E8F5E9'
BG_MID = '#FFF3E0'
BG_DEEP = '#FFEBEE'

def rbox(ax, x, y, w, h, fc, ec=None, lw=1.1, r=1.4, z=3):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=%s' % r,
                                fc=fc, ec=ec or fc, lw=lw, zorder=z))

def node(ax, cx, cy, r, fc, label, sub):
    ax.add_patch(Ellipse((cx, cy), 2*r, 2*r, fc=fc, ec='#0B1220', lw=1.2, zorder=6))
    ax.text(cx, cy + r*0.28, label, ha='center', va='center', fontsize=6.8,
            fontweight='bold', color='white', zorder=7)
    ax.text(cx, cy - r*0.42, sub, ha='center', va='center', fontsize=5.0,
            color='#EAF2FA', zorder=7)

def arrow(ax, p0, p1, r0, r1, color, lw=1.7, rad=0.0):
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-6:
        return
    ux, uy = dx/d, dy/d
    a = (p0[0]+ux*r0, p0[1]+uy*r0)
    b = (p1[0]-ux*r1, p1[1]-uy*r1)
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=10,
                                 lw=lw, color=color, shrinkA=0, shrinkB=0, zorder=5,
                                 connectionstyle='arc3,rad=%s' % rad))

fig = plt.figure(figsize=(W_CM/2.54, H_CM/2.54), dpi=400)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, XMAX); ax.set_ylim(0, YMAX); ax.axis('off')
fig.patch.set_facecolor('white')

# --- Zona air (tiga lapisan) ---
bands = [(63, 85, BG_SHAL, 'Dangkal', '0 - 30 m', '#1B5E20'),
         (37, 63, BG_MID, 'Menengah', '30 - 60 m', '#8A3E00'),
         (9, 37, BG_DEEP, 'Dalam', '60 - 100 m', '#8E1B1B')]
for y0, y1, c, nm, rng, tc in bands:
    ax.add_patch(Rectangle((3, y0), XMAX-6, y1-y0, fc=c, ec='#90A4AE', lw=0.6, zorder=1))
    ax.text(7, (y0+y1)/2 + 2.2, nm, ha='left', va='center', fontsize=7.0,
            fontweight='bold', color=tc, zorder=4)
    ax.text(7, (y0+y1)/2 - 2.4, rng, ha='left', va='center', fontsize=6.0,
            color=C_MUT, zorder=4)

# --- Zona udara ---
ax.add_patch(Rectangle((3, 85), XMAX-6, YMAX-85, fc='#F5F8FA', ec='none', zorder=0))
rbox(ax, 10, 89.5, 36, 8, C_SHORE)
ax.text(28, 94.2, 'Onshore Station', ha='center', va='center', fontsize=7.4,
        fontweight='bold', color='white')
ax.text(28, 90.8, 'Stasiun Darat', ha='center', va='center', fontsize=5.6, color='#D7F0EE')

ax.add_patch(Ellipse((122, 93.3), 36, 12.6, fc=C_SINK, ec='#0B1220', lw=1.3, zorder=6))
ax.text(122, 95.0, 'Sink / Buoy', ha='center', va='center', fontsize=7.4,
        fontweight='bold', color='white', zorder=7)
ax.text(122, 91.3, '(Gateway)', ha='center', va='center', fontsize=5.6, color='#CFE0F5', zorder=7)

ax.add_line(Line2D([46, 104], [93.3, 93.3], color='#334155', lw=1.3,
                   ls=(0, (4, 3)), zorder=4))

# --- Garis permukaan air ---
ax.add_line(Line2D([3, XMAX-3], [85, 85], color='#0D47A1', lw=3.0, zorder=6))
ax.text(4, 86.4, 'Permukaan Air (0 m)', ha='left', va='bottom', fontsize=6.8,
        fontweight='bold', color='#0D47A1', zorder=7)

# --- Node ---
R = 5.2
pos = {'S1': (32, 72), 'R1': (85, 72), 'R2': (127, 72),
       'R3': (36, 50), 'S2': (80, 50), 'R4': (125, 50),
       'R6': (53, 24), 'R7': (109, 24)}
role = {'S1': 'Source', 'R1': 'Relay', 'R2': 'Relay', 'R3': 'Relay',
        'S2': 'Source', 'R4': 'Relay', 'R6': 'Relay', 'R7': 'Relay'}
for k, (x, y) in pos.items():
    c = C_SHAL if y > 63 else (C_MID if y > 37 else C_DEEP)
    node(ax, x, y, R, c, k, role[k])

sink_b = (122, 86.4)
arrow(ax, pos['S1'], pos['R1'], R, R, C_SHAL, rad=-0.04)
arrow(ax, pos['R1'], pos['R2'], R, R, C_SHAL, rad=-0.04)
arrow(ax, pos['R2'], sink_b, R, 0.5, C_SHAL, rad=0.0)
arrow(ax, pos['R3'], pos['S1'], R, R, C_MID, rad=0.04)
arrow(ax, pos['S2'], pos['R1'], R, R, C_MID, rad=-0.04)
arrow(ax, pos['R4'], pos['R2'], R, R, C_MID, rad=0.04)
arrow(ax, pos['R6'], pos['S2'], R, R, C_DEEP, rad=-0.05)
arrow(ax, pos['R7'], pos['R4'], R, R, C_DEEP, rad=0.05)

# --- Legenda ---
ly = 6.0
items = [(C_SINK, 'Sink/Buoy'), (C_SHORE, 'Stasiun Darat'),
         (C_SHAL, 'Dangkal'), (C_MID, 'Menengah'), (C_DEEP, 'Dalam')]
xc = 7
for c, lab in items:
    ax.add_patch(Ellipse((xc, ly), 3.0, 3.0, fc=c, ec='#0B1220', lw=0.7, zorder=8))
    ax.text(xc + 2.6, ly, lab, ha='left', va='center', fontsize=5.6, color=C_TXT, zorder=8)
    xc += 3.0 + len(lab)*1.42 + 5.5
ax.text(XMAX/2, 1.8, 'panah = arah penerusan paket ke arah permukaan',
        ha='center', va='center', fontsize=5.4, color=C_MUT, style='italic', zorder=8)

fn = os.path.join(OUT, 'fig1_1_arsitektur_uwsn.png')
fig.savefig(fn, dpi=400, facecolor='white')
plt.close(fig)
print('saved', fn, os.path.getsize(fn), 'bytes')
