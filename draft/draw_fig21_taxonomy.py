# -*- coding: utf-8 -*-
"""Gambar 2.1 - Taksonomi Protokol Routing UWSN Berdasarkan Informasi Forwarding."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D
import os

OUT = r'E:\paper-4\research\draft\figures'
W_CM, H_CM = 13.5, 8.6
XMAX = 157.0
YMAX = 100.0
DARK = '#111827'
MUT = '#475569'

fig = plt.figure(figsize=(W_CM/2.54, H_CM/2.54), dpi=400)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, XMAX); ax.set_ylim(0, YMAX); ax.axis('off')
fig.patch.set_facecolor('white')

# --- Root ---
root_w = 58
root_x = (XMAX - root_w)/2
ax.add_patch(FancyBboxPatch((root_x, 90), root_w, 7, boxstyle='round,pad=0,rounding_size=1.6',
                            fc='#1F2937', ec='#1F2937', lw=1.0, zorder=5))
ax.text(XMAX/2, 93.5, 'Protokol Routing UWSN', ha='center', va='center',
        fontsize=8.2, fontweight='bold', color='white', zorder=6)

CATS = [
    dict(title='Berbasis Lokasi', sub='(Location-Based)', color='#1565C0', tint='#E3F2FD',
         items=['VBF [15]', 'HH-VBF [16]', 'VBVA']),
    dict(title='Berbasis Kedalaman', sub='(Depth-Based)', color='#2E7D32', tint='#E8F5E9',
         items=['DBR [4]', 'EEDBR [7]', 'IDBR [8]', 'SDBR [6]',
                'ADBR [9]', 'DBR-SA [10]', 'PDBR [11]', 'QDBR [12]']),
    dict(title='Berbasis Vektor', sub='(Vector-Based)', color='#6A1B9A', tint='#F3E5F5',
         items=['Hydrocast', 'VAPR [17]']),
    dict(title='Hibrida / Lintas', sub='(Cross-Layer)', color='#B45309', tint='#FEF3C7',
         items=['GEDAR [18]', 'AVP [19]', 'DEEP [9]', 'UWF-RPL [20]', 'QELAR [12]']),
]

BW = 33.0          # lebar kotak
GAP = 5.0
TOTAL = 4*BW + 3*GAP
X0 = (XMAX - TOTAL)/2
TOP = 81.0         # atas kotak
HEADER_H = 8.0
LINE_H = 5.0
PAD = 2.2
centers = []

for i, cat in enumerate(CATS):
    bx = X0 + i*(BW+GAP)
    cx = bx + BW/2
    centers.append(cx)
    body_h = len(cat['items'])*LINE_H + 2*PAD
    # body
    ax.add_patch(Rectangle((bx, TOP-HEADER_H-body_h), BW, body_h, fc=cat['tint'],
                           ec=cat['color'], lw=1.0, zorder=3))
    # header
    ax.add_patch(FancyBboxPatch((bx, TOP-HEADER_H), BW, HEADER_H, boxstyle='round,pad=0,rounding_size=1.2',
                                fc=cat['color'], ec=cat['color'], lw=1.0, zorder=4))
    ax.text(cx, TOP-3.1, cat['title'], ha='center', va='center', fontsize=6.8,
            fontweight='bold', color='white', zorder=5)
    ax.text(cx, TOP-6.4, cat['sub'], ha='center', va='center', fontsize=5.3,
            color='#F1F5F9', zorder=5)
    # items
    y = TOP-HEADER_H-PAD-LINE_H/2
    for it in cat['items']:
        ax.text(cx, y, it, ha='center', va='center', fontsize=6.5, color=DARK, zorder=5)
        y -= LINE_H

# --- Konektor pohon ---
bus_y = 85.5
ax.add_line(Line2D([XMAX/2, XMAX/2], [90, bus_y], color='#374151', lw=1.2, zorder=2))
ax.add_line(Line2D([centers[0], centers[-1]], [bus_y, bus_y], color='#374151', lw=1.2, zorder=2))
for cx in centers:
    ax.add_line(Line2D([cx, cx], [bus_y, TOP], color='#374151', lw=1.2, zorder=2))

# --- Catatan bawah ---
ax.text(XMAX/2, 6.0, 'Angka di dalam tanda [ ] adalah nomor referensi (sitasi IEEE).',
        ha='center', va='center', fontsize=6.0, color=MUT, style='italic')

fn = os.path.join(OUT, 'fig2_1_taksonomi_routing.png')
fig.savefig(fn, dpi=400, facecolor='white')
plt.close(fig)
print('saved', fn, os.path.getsize(fn), 'bytes')
