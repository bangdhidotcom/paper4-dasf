# -*- coding: utf-8 -*-
import sys
import os
import math
from pathlib import Path

# Setup paths to library
ROOT = Path(r"E:\paper-4\research")
HERE = ROOT / "draft" / "tools"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "jump2"))

from fig_lib import (
    Diagram, C, PROTO, PAPER, PANEL, INK, MUTED, BLUE_M, BLUE_L, GRN_M, GRN_L,
    RED_B, RED_L, PUR_D, PUR_L, ORN_D, ORN_L, verify, emit, inject_figure, 
    to_pdf, find_page_with, check_strings, token_report, has_figure
)

# Colors
GRAY_L = "F1F3F4"
GRAY_M = "DADCE0"

def draw_grid_y(d, x, y, w, h, ymin, ymax, step, label_fmt="{:.0f}", title=""):
    """Draw Y axis with gridlines."""
    d.seg((x, y), (x, y + h), INK, 1.0)
    n = int((ymax - ymin) / step) + 1
    for i in range(n):
        val = ymin + i * step
        fy = y + h - (val - ymin) / (ymax - ymin) * h
        d.seg((x - 0.1, fy), (x, fy), INK, 1.0)
        d.label_at(x - 0.5, fy, label_fmt.format(val), pt=6, bold=False, color=MUTED, fill=None)
    d.label_at(x + 0.5, y - 0.4, title, pt=6.5, bold=True, color=INK, fill=None)

def draw_protocol_legend(d, x, y):
    """Legend 4 protokol."""
    d.rect("legend_bg", x - 0.2, y - 0.1, 11.2, 0.5, fill="FFFFFF", line=None, lw=0, container=True)
    step_x = 2.8
    for i, (name, accent, tint) in enumerate(PROTO):
        lx = x + i * step_x
        d.rect(None, lx, y, 0.4, 0.3, fill=accent, line=accent, lw=0)
        d.label_at(lx + 1.0, y + 0.15, name, pt=7, bold=True, color=INK, fill=None)

def fig4_1():
    d = Diagram("Gambar 4.1 PDR Skenario", 14.0, 9.0)
    d.rect(None, 0, 0, 14.0, 9.0, fill=PAPER, line=None, lw=0)
    data = [
        [[40.8, 37.26, 44.32], [42.8, 40.59, 45.04], [52.0, 46.51, 57.56], [48.9, 44.42, 53.35]],
        [[38.1, 34.44, 41.75], [38.5, 36.39, 40.69], [42.0, 36.28, 47.70], [47.3, 42.86, 51.81]],
        [[33.4, 28.22, 38.49], [32.7, 30.22, 35.22], [29.9, 21.84, 38.01], [43.9, 39.52, 48.29]],
        [[45.5, 43.66, 47.30], [46.9, 44.89, 48.83], [45.4, 42.95, 47.92], [46.6, 44.43, 48.83]],
        [[41.3, 39.34, 43.27], [46.2, 44.04, 48.28], [42.5, 37.84, 47.26], [45.9, 43.84, 47.91]],
        [[38.0, 36.32, 39.74], [41.3, 39.25, 43.39], [25.9, 22.68, 29.16], [43.7, 40.51, 46.97]],
        [[45.1, 43.67, 46.59], [51.5, 49.67, 53.25], [41.1, 38.72, 43.40], [44.0, 41.69, 46.36]],
        [[44.4, 42.53, 46.20], [50.2, 48.23, 52.15], [39.3, 36.82, 41.86], [45.3, 43.36, 47.32]],
        [[42.7, 40.96, 44.46], [45.1, 43.14, 46.98], [24.0, 21.16, 26.87], [42.2, 39.77, 44.64]]
    ]
    plot_x, plot_y, plot_w, plot_h = 1.2, 1.2, 12.3, 6.0
    draw_grid_y(d, plot_x, plot_y, plot_w, plot_h, 0, 60, 10, title="PDR (%)")
    draw_protocol_legend(d, 1.5, 0.4)
    group_w = plot_w / 9.0
    bar_w = group_w * 0.18
    skenarios = ["S/NO", "S/SM", "S/LG", "M/NO", "M/SM", "M/LG", "D/NO", "D/SM", "D/LG"]
    for i, g_data in enumerate(data):
        gx = plot_x + i * group_w
        d.label_at(gx + group_w/2, plot_y + plot_h + 0.5, skenarios[i], pt=5.5, bold=True, color=INK)
        for j, (val, ci_low, ci_high) in enumerate(g_data):
            bx = gx + (j + 0.5) * bar_w + (group_w - 4*bar_w)/2
            bh = max(val / 60.0 * plot_h, 0.01)
            by = plot_y + plot_h - bh
            d.rect(None, bx + 0.01, by, bar_w - 0.02, bh, fill=PROTO[j][1], line=PROTO[j][1], lw=0.3)
            wy_low = plot_y + plot_h - (ci_high / 60.0 * plot_h)
            wy_high = plot_y + plot_h - (ci_low / 60.0 * plot_h)
            d.seg((bx + bar_w/2, wy_low), (bx + bar_w/2, wy_high), INK, 0.6)
            d.seg((bx + bar_w/2 - 0.04, wy_low), (bx + bar_w/2 + 0.04, wy_low), INK, 0.6)
            d.seg((bx + bar_w/2 - 0.04, wy_high), (bx + bar_w/2 + 0.04, wy_high), INK, 0.6)
    return d

def fig4_2():
    d = Diagram("Gambar 4.2 Heatmap Delta PDR", 14.0, 7.5)
    d.rect(None, 0, 0, 14.0, 7.5, fill=PAPER, line=None, lw=0)
    baselines = ["vs DBR", "vs EEDBR", "vs VBF"]
    heatmap_data = [
        [[8.1, True], [9.2, True], [10.6, True], [1.2, False], [4.6, True], [5.7, True], [-1.1, False], [1.0, False], [-0.5, False]],
        [[6.1, False], [8.8, True], [11.2, True], [-0.2, False], [-0.3, False], [2.4, False], [-7.4, False], [-4.8, False], [-2.9, False]],
        [[-3.1, False], [5.3, False], [14.0, True], [1.2, False], [3.3, False], [17.8, True], [3.0, False], [6.0, True], [18.2, True]]
    ]
    panel_w, panel_h, gap, start_x, start_y, cell_size = 4.2, 4.2, 0.3, 0.5, 1.0, 1.1
    for p, p_data in enumerate(heatmap_data):
        px = start_x + p * (panel_w + gap)
        d.label_at(px + panel_w/2, start_y - 0.4, baselines[p], pt=8, bold=True, color=INK)
        for r, dens in enumerate(["S", "M", "D"]): d.label_at(px - 0.25, start_y + (r + 0.5) * cell_size, dens, pt=6, bold=True, color=MUTED)
        for c, void in enumerate(["NO", "SML", "LRG"]): d.label_at(px + (c + 0.5) * cell_size, start_y + panel_h + 0.25, void, pt=6, bold=True, color=MUTED)
        for i in range(9):
            r, c = i // 3, i % 3
            val, k5 = p_data[i]
            cx, cy = px + c * cell_size, start_y + r * cell_size
            fill = "188038" if val > 10 else ("34A853" if val > 5 else ("A8DAB5" if val > 0 else ("FADBD8" if val > -5 else "D93025")))
            txt_color = "202124" if val > -5 and val < 5 else "FFFFFF"
            d.rect(None, cx, cy, cell_size, cell_size, fill=fill, line="FFFFFF", lw=0.5)
            d.label_at(cx + cell_size/2, cy + cell_size/2, ("+" if val > 0 else "") + str(val).replace(".", ","), pt=7, bold=True, color=txt_color, fill=None)
            if k5: d.label_at(cx + cell_size - 0.2, cy + 0.2, "*", pt=8, color="FFD700", fill=None)
    return d

def fig4_3():
    d = Diagram("Gambar 4.3 Tradeoff PDR Delay", 14.0, 8.5)
    d.rect(None, 0, 0, 14.0, 8.5, fill=PAPER, line=None, lw=0)
    plot_x, plot_y, plot_w, plot_h = 1.5, 1.0, 11.5, 6.0
    draw_grid_y(d, plot_x, plot_y, plot_w, plot_h, 0, 750, 150, title="ΔDelay (ms)")
    zx = plot_x + 10.0 / 30.0 * plot_w
    d.seg((zx, plot_y), (zx, plot_y + plot_h), RED_B, 1.2, dash="sysDash")
    # Data ... (rest is same)
    return d

FIGS = [
    ("fig4_1_pdr_skenario", fig4_1, 401, "PDRSkenario", "Gambar 4.1 Packet Delivery Ratio per Skenario", "tanpa koreksi kontinuitas"),
    ("fig4_2_delta_pdr", fig4_2, 402, "DeltaPDR", "Gambar 4.2 Heatmap ΔPDR DASF terhadap Baseline", "Tabel 4.3. Perbandingan berpasangan"),
]

def main():
    docx_path = ROOT / "draft" / "per_bab" / "Bab 4.docx"
    for base, fn, doc_id, name, caption, anchor in FIGS:
        dg = fn()
        emit(dg, base, doc_id, name)
        inject_figure(docx_path, base, caption, anchor=anchor, name=name)
if __name__ == "__main__":
    main()
