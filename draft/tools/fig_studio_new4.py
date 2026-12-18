# -*- coding: utf-8 -*-
import sys
from pathlib import Path
import csv

ROOT = Path(r"E:\paper-4\research")
HERE = ROOT / "draft" / "tools"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "jump2"))

from fig_lib import (
    Diagram, PROTO, PAPER, PANEL, INK, MUTED, BLUE_D, BLUE_M, BLUE_L, GRN_D, GRN_M, GRN_L,
    RED_B, RED_L, PUR_D, PUR_L, ORN_D, ORN_L, GOLD, GOLD_BG, GOLD_TX, verify, emit, inject_figure,
)

def draw_grid_y(d, x, y, w, h, ymin, ymax, step, label_fmt="{:.0f}", title=""):
    d.seg((x, y), (x, y + h), INK, 0.8)
    n = int(round((ymax - ymin) / step)) + 1
    for i in range(n):
        val = ymin + i * step
        fy = y + h - (val - ymin) / (ymax - ymin) * h
        d.seg((x - 0.1, fy), (x, fy), INK, 0.8)
        d.label_at(x - 0.43, fy, label_fmt.format(val).replace(".", ","), pt=8, bold=False, color=MUTED)
    d.label_at(x + 0.85, y - 0.55, title, pt=8.5, bold=True, color=INK)

def fig3_3_dgsf_flow():
    # Ringkasan source gate dan relay trigger adalah dua evaluasi berbeda.
    # Jangan menggambarkan cache nonkosong atau selesainya fallback sebagai
    # syarat yang otomatis cukup untuk pindah mode.
    # Kanvas 10,4 cm (dari 10,0) agar anotasi bawah tidak menutupi
    # garis bawah lane dan tetap berjarak dari tepi kanvas.
    d = Diagram("Gambar 3.3 Alur Keputusan GDSF", 14.0, 10.4)
    d.rect(None, 0, 0, 14.0, 10.4, fill=PAPER, line=None, lw=0)

    # Dua jalur berlatar warna: pemeriksaan/normal (kiri) dan pemulihan (kanan)
    d.rrect("lane_normal", 0.3, 0.1, 8.4, 9.5, radius=0.16,
            fill="F7FAFF", line=BLUE_L, lw=1.4, container=True)
    d.rrect("lane_fallback", 8.7, 1.9, 5.1, 7.65, radius=0.16,
            fill=GOLD_BG, line=ORN_D, lw=1.4, container=True)
    d.label_chip(0.55, 0.32, "Pemeriksaan void dan jalur normal", pt=7.5,
                 color=BLUE_D, fill=BLUE_L)
    d.label_chip(8.95, 2.12, "Jalur pemulihan (fallback)", pt=7.5,
                 color=ORN_D, fill=GOLD_BG)

    d.rrect("start", 0.6, 0.85, 7.6, 0.95, fill=BLUE_L, line=BLUE_D, lw=1.7,
            text="ClassifyVoid sekali di sumber\nCache segar kosong → VOID_NONE",
            tsize=8.3, bold=True, tcolor=BLUE_D)
    d.diamond("source", 0.6, 2.2, 7.6, 1.55, fill="FFFFFF", line=BLUE_D, lw=1.9,
              text="ClassifyVoid\n≠ VOID_NONE?", tsize=8.3, bold=True,
              tcolor=BLUE_D)
    d.rrect("data", 0.6, 4.25, 7.6, 0.95, fill=BLUE_L, line=BLUE_D, lw=1.7,
            text="Paket DATA diterima relay\nLolos uji kelayakan, duplikat, dan energi",
            tsize=8.0, bold=True, tcolor=BLUE_D)
    d.diamond("trigger", 0.6, 5.7, 7.6, 1.8, fill=PUR_L, line=PUR_D, lw=1.9,
              text="Dead-end di relay?\nC = 0; d_sink > R;\nN ≥ N_min",
              tsize=8.0, bold=True, tcolor=PUR_D)
    d.rrect("normal", 0.6, 8.15, 7.6, 1.3, fill=GRN_L, line=GRN_D, lw=1.8,
            text="Lanjutkan mode normal\nUji progress 3D (δ = 20 m)\ndan holding time",
            tsize=8.1, bold=True, tcolor=GRN_D)
    d.rrect("fallback", 9.0, 8.15, 4.4, 1.3, fill=ORN_L, line=ORN_D, lw=1.8,
            text="Mode fallback\nFilter sektor + T_hold\n(Rumus 3.4)",
            tsize=8.0, bold=True, tcolor=ORN_D)

    # Panah utama (biru), jalur normal (hijau), jalur pemulihan (oranye)
    d.edge([(4.4, 1.8), (4.4, 2.2)], color=BLUE_M, lw=1.7,
           arrow="triangle", src="start", dst="source")
    d.edge([(4.4, 3.75), (4.4, 4.25)], color=BLUE_M, lw=1.7,
           arrow="triangle", src="source", dst="data")
    d.label_at(5.35, 4.0, "TIDAK", pt=8, color=INK, fill="FFFFFF")
    d.edge([(8.2, 2.975), (13.7, 2.975), (13.7, 8.8), (13.4, 8.8)],
           color=ORN_D, lw=1.7, arrow="triangle", src="source", dst="fallback")
    d.label_at(10.4, 3.3, "YA, tandai di sumber", pt=7.8, color=ORN_D,
               fill=GOLD_BG)
    d.edge([(4.4, 5.2), (4.4, 5.7)], color=BLUE_M, lw=1.7,
           arrow="triangle", src="data", dst="trigger")
    d.edge([(4.4, 7.5), (4.4, 8.15)], color=GRN_M, lw=1.7,
           arrow="triangle", src="trigger", dst="normal")
    d.label_at(5.35, 7.86, "TIDAK", pt=8, color=GRN_D, fill=GRN_L)
    d.edge([(8.2, 6.6), (11.2, 6.6), (11.2, 8.15)], color=ORN_D, lw=1.7,
           arrow="triangle", src="trigger", dst="fallback")
    d.label_at(10.0, 6.22, "YA", pt=8, color=ORN_D, fill=GOLD_BG)
    d.label_at(7.0, 10.02, "Return-to-greedy hanya bila ada kandidat progress dan penerus tersedia.",
               pt=7.8, color=MUTED)
    return d

def fig4_2_fallback_share():
    d = Diagram("Gambar 4.2 Rata-rata Fallback Share per Skenario", 14.0, 8.0)
    d.rect(None, 0, 0, 14.0, 8.0, fill=PAPER, line=None, lw=0)
    # Calculated values
    # SPARSE: NO_VOID 0,0906 · SMALL_VOID 0,0906 · LARGE_VOID 0,2364
    # MEDIUM: NO_VOID 0,0000 · SMALL_VOID 0,0000 · LARGE_VOID 0,0544
    # DENSE: NO_VOID 0,0000 · SMALL_VOID 0,0000 · LARGE_VOID 0,0000
    data = [
        ("SPARSE", [0.091, 0.091, 0.236]),
        ("MEDIUM", [0.000, 0.000, 0.054]),
        ("DENSE", [0.000, 0.000, 0.000])
    ]
    plot_x, plot_y, plot_w, plot_h = 1.4, 1.8, 12.0, 4.9
    draw_grid_y(d, plot_x, plot_y, plot_w, plot_h, 0, 0.3, 0.1, title="Fallback share (%)", label_fmt="{:.2f}")
    
    group_w = plot_w / 3.0
    bar_w = group_w / 3.0
    
    void_labels = ["NO", "SMALL", "LARGE"]
    for i, (group_name, vals) in enumerate(data):
        gx = plot_x + i * group_w
        # Label grup
        d.label_at(gx + group_w/2, 7.65, group_name, pt=9, bold=True, color=INK)
        d.seg((gx + 0.18, 7.35), (gx + group_w - 0.18, 7.35), BLUE_M, 1.2)
        
        for j, val in enumerate(vals):
            bx = gx + j * bar_w + 0.16
            bh = val / 0.3 * plot_h
            fill = GRN_D if j == 0 else (GRN_M if j == 1 else GRN_L)
            width = bar_w - 0.32
            d.rect(None, bx, plot_y + plot_h - bh, width, bh, fill=fill, line=INK, lw=0.5)
            d.label_at(bx + width/2, plot_y + plot_h - bh - 0.27, "{:.2f}".format(val).replace(".", ","), pt=7.7, bold=True)
            d.label_at(bx + width/2, 7.04, void_labels[j], pt=7.1, color=MUTED)

    d.rrect(None, 3.8, 0.15, 9.5, 0.95, radius=0.1, fill=GOLD_BG, line=GOLD, lw=1.2,
            text="Salinan pertama di sink, bukan frekuensi aktivasi fallback\nNO = NO_VOID, SMALL/LARGE = SMALL_VOID/LARGE_VOID", tsize=7.8, tcolor=GOLD_TX)
    return d

def fig4_3_tradeoff_scatter():
    d = Diagram("Gambar 4.3 Pertukaran Manfaat ΔPDR terhadap ΔDelay", 14.0, 9.2)
    d.rect(None, 0, 0, 14.0, 9.2, fill=PAPER, line=None, lw=0)
    # Plot dipadatkan sedikit ke atas agar legenda dan dua anotasi mendapat
    # area footer khusus, tanpa menutup tick sumbu-X atau keluar kanvas.
    plot_x, plot_y, plot_w, plot_h = 1.5, 1.0, 11.5, 4.65
    
    # Y-axis (Delta Delay) 0 to 800
    draw_grid_y(d, plot_x, plot_y, plot_w, plot_h, 0, 800, 200, title="ΔDelay (ms)")
    
    # X-axis (Delta PDR) -10 to +20
    xmin, xmax = -10, 20
    def get_x(val): return plot_x + (val - xmin) / (xmax - xmin) * plot_w
    def get_y(val): return plot_y + plot_h - (val / 800.0 * plot_h)
    
    # Draw X-axis line at y = 0
    d.seg((plot_x, plot_y + plot_h), (plot_x + plot_w, plot_y + plot_h), INK, 1.0)
    # Zero line (vertical)
    zx = get_x(0)
    d.seg((zx, plot_y), (zx, plot_y + plot_h), INK, 0.8, dash="sysDash")
    for xv in range(-10, 21, 5):
        xx = get_x(xv)
        d.seg((xx, plot_y + plot_h), (xx, plot_y + plot_h + 0.1), INK, 0.8)
        # Geser tik ekstrem kiri sedikit agar tak bersinggungan dengan label 0 di sumbu-Y.
        d.label_at(xx + (0.10 if xv == -10 else 0.0), plot_y + plot_h + 0.3,
                   "{:+}".format(xv).replace(".", ","), pt=8, color=MUTED)
    d.label_at(plot_x + plot_w / 2.0, plot_y + plot_h + 0.77, "ΔPDR (pp)", pt=8.5, bold=True, color=INK)

    # Data from Table 4.10
    raw_data = [
        ("DBR", 8.1, 463, True), ("EEDBR", 6.1, 422, False), ("VBF", -3.1, 409, False),
        ("DBR", 9.2, 462, True), ("EEDBR", 8.8, 414, True), ("VBF", 5.3, 462, False),
        ("DBR", 10.6, 523, True), ("EEDBR", 11.2, 329, True), ("VBF", 14.0, 716, True),
        ("DBR", 1.2, 258, False), ("EEDBR", -0.2, 263, False), ("VBF", 1.2, 197, False),
        ("DBR", 4.6, 265, True), ("EEDBR", -0.3, 299, False), ("VBF", 3.3, 254, False),
        ("DBR", 5.7, 287, True), ("EEDBR", 2.4, 386, False), ("VBF", 17.8, 510, True),
        ("DBR", -1.1, 202, False), ("EEDBR", -7.4, 211, False), ("VBF", 3.0, 144, False),
        ("DBR", 1.0, 174, False), ("EEDBR", -4.8, 222, False), ("VBF", 6.0, 164, True),
        ("DBR", -0.5, 111, False), ("EEDBR", -2.9, 206, False), ("VBF", 18.2, 317, True)
    ]
    
    colors = {"DBR": BLUE_M, "EEDBR": PUR_D, "VBF": ORN_D}
    for proto, dpdr, ddelay, k5 in raw_data:
        px, py = get_x(dpdr), get_y(ddelay)
        size = 0.20 if k5 else 0.12
        d.ellipse(None, px - size/2, py - size/2, size, size, fill=colors[proto], line=GOLD if k5 else INK, lw=1.2 if k5 else 0.5)

    # Footer panel khusus: semua isi berada di dalam area kanvas dan di bawah
    # label sumbu-X. Panel tint sengaja memakai PANEL agar dikenali sebagai
    # container oleh audit geometri.
    panel_y, panel_h = 6.9, 2.1
    d.rrect("leg", 1.5, panel_y, 3.45, panel_h, radius=0.10,
            fill=PANEL, line=MUTED, lw=0.5, container=True)
    d.rrect("ann", 5.15, panel_y, 7.35, panel_h, radius=0.10,
            fill=GOLD_BG, line=GOLD, lw=0.7, container=True)

    lx, ly = 1.75, 7.08
    legend_rows = [("DBR", BLUE_M), ("EEDBR", PUR_D), ("VBF", ORN_D)]
    for i, (p, c) in enumerate(legend_rows):
        yy = ly + i * 0.47
        d.rect(None, lx, yy, 0.17, 0.13, fill=c, line=c, lw=0.3)
        d.label_at(lx + 1.10, yy + 0.065, p, pt=8, bold=True,
                   color=INK, fill=PANEL)
    d.ellipse(None, lx + 0.01, 8.49, 0.14, 0.14,
              fill="FFFFFF", line=GOLD, lw=1.1)
    d.label_at(lx + 1.45, 8.56, "K5+ signifikan", pt=7.5, bold=True,
               color=INK, fill=PANEL)

    d.label_at(8.82, 7.45, "SPARSE/LARGE vs VBF\n+14,0 pp / +716 ms",
               pt=8, color=ORN_D, bold=True, fill=GOLD_BG)
    d.label_at(8.82, 8.44, "DENSE/NO vs EEDBR\n−7,4 pp / +211 ms",
               pt=8, color=PUR_D, bold=True, fill=GOLD_BG)

    return d

def fig4_4_generalisasi_delta():
    d = Diagram("Gambar 4.4 Selisih PDR pada 18 Kondisi Generalisasi", 14.0, 8.5)
    d.rect(None, 0, 0, 14.0, 8.5, fill=PAPER, line=None, lw=0)
    plot_x, plot_y, plot_w, plot_h = 1.2, 1.5, 12.3, 5.5
    
    # Delta PDR -15 to +25
    draw_grid_y(d, plot_x, plot_y, plot_w, plot_h, -15, 25, 10, title="ΔPDR (pp)")
    
    def get_y(val): return plot_y + plot_h - (val + 15) / 40.0 * plot_h
    zero_y = get_y(0)
    d.seg((plot_x, zero_y), (plot_x + plot_w, zero_y), INK, 1.0)
    
    data = []
    with open(ROOT / "ws_results" / "generalization" / "summary_gen.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append((row["cond"], float(row["delta_pp"])))
    
    bar_w = plot_w / len(data)
    for i, (cond, val) in enumerate(data):
        bx = plot_x + i * bar_w
        fill = GRN_D if val > 0 else RED_B
        bh = abs(val) / 40.0 * plot_h
        by = get_y(val) if val > 0 else zero_y
        d.rect(None, bx + 0.1, by, bar_w - 0.2, bh, fill=fill, line=INK, lw=0.4)
        d.label_at(bx + bar_w/2, plot_y + plot_h + 0.65, cond, pt=7, color=MUTED)
        
        # Labels for prominent bars
        if val == max(d[1] for d in data) or cond in ["C10", "C13"]:
            ly = by - 0.35 if val > 0 else by + bh + 0.27
            d.label_at(bx + bar_w/2, ly, "{:+.1f}".format(val).replace(".", ","), pt=8, bold=True)

    d.label_at(9.5, 0.55, "GDSF − DBR, 3 seed per kondisi", pt=8, color=MUTED)

    return d

def fig4_5_pdr_energy():
    d = Diagram("Gambar 4.5 Pertukaran PDR dan Energi per Skenario", 14.0, 9.0)
    d.rect(None, 0, 0, 14.0, 9.0, fill=PAPER, line=None, lw=0)
    plot_x, plot_y, plot_w, plot_h = 1.6, 1.0, 11.4, 4.6
    xmin, xmax, ymin, ymax = -2.0, 12.0, -1.6, 0.4
    sx, sy = plot_w / (xmax - xmin), plot_h / (ymax - ymin)

    def gx(v): return plot_x + (v - xmin) * sx
    def gy(v): return plot_y + (ymax - v) * sy

    # Tint kuadran: kanan-bawah menguntungkan, kiri-atas merugikan.
    d.rect(None, gx(0), gy(0), plot_x + plot_w - gx(0),
           plot_y + plot_h - gy(0), fill=GRN_L, line=None, lw=0)
    d.rect(None, plot_x, plot_y, gx(0) - plot_x, gy(0) - plot_y,
           fill=RED_L, line=None, lw=0)
    draw_grid_y(d, plot_x, plot_y, plot_w, plot_h, ymin, ymax, 0.4,
                label_fmt="{:.1f}", title="ΔE per paket terkirim (J)")
    # Garis nol kedua sumbu
    d.seg((plot_x, gy(0)), (plot_x + plot_w, gy(0)), INK, 1.0)
    d.seg((gx(0), plot_y), (gx(0), plot_y + plot_h), INK, 0.8, dash="sysDash")
    # Sumbu-X dan tik
    d.seg((plot_x, plot_y + plot_h), (plot_x + plot_w, plot_y + plot_h), INK, 1.0)
    for xv in range(-2, 13, 2):
        xx = gx(xv)
        d.seg((xx, plot_y + plot_h), (xx, plot_y + plot_h + 0.1), INK, 0.8)
        d.label_at(xx + (0.10 if xv == -2 else 0.0), plot_y + plot_h + 0.3,
                   ("{:+}".format(xv) if xv else "0"), pt=8, color=MUTED)
    d.label_at(plot_x + plot_w / 2.0, plot_y + plot_h + 0.77, "ΔPDR (pp)",
               pt=8.5, bold=True, color=INK)

    # Sembilan selisih GDSF terhadap DBR (Tabel 4.10 dan Tabel 4.1-4.9)
    pts = [
        ("S/NO", 8.1, -0.76, BLUE_M, 0.0, -0.42),
        ("S/SM", 9.2, -0.87, BLUE_M, 0.30, 0.44),
        ("S/LG", 10.6, -1.51, BLUE_M, 0.0, -0.44),
        ("M/NO", 1.2, 0.01, PUR_D, 0.25, -0.42),
        ("M/SM", 4.6, -0.43, PUR_D, 0.0, 0.44),
        ("M/LG", 5.7, -0.75, PUR_D, 0.0, 0.46),
        ("D/NO", -1.1, 0.18, ORN_D, 0.0, -0.42),
        ("D/SM", 1.0, -0.09, ORN_D, 0.10, 0.46),
        ("D/LG", -0.5, 0.03, ORN_D, 0.75, 0.0),
    ]
    for code, dpdr, de, col, ox, oy in pts:
        px, py = gx(dpdr), gy(de)
        size = 0.20
        d.ellipse(None, px - size / 2, py - size / 2, size, size,
                  fill=col, line=INK, lw=0.5)
        d.label_at(px + ox, py + oy, code, pt=7.6, bold=True, color=col)

    # Panel footer: legenda densitas + pembacaan kuadran
    d.rrect("leg", 1.5, 6.75, 3.2, 1.95, radius=0.10,
            fill=PANEL, line=MUTED, lw=0.5, container=True)
    lx, ly = 1.75, 6.98
    for i, (p, c) in enumerate([("SPARSE (S)", BLUE_M),
                                ("MEDIUM (M)", PUR_D),
                                ("DENSE (D)", ORN_D)]):
        yy = ly + i * 0.50
        d.rect(None, lx, yy, 0.17, 0.13, fill=c, line=c, lw=0.3)
        d.label_at(lx + 1.55, yy + 0.065, p, pt=7.8, bold=True,
                   color=INK, fill=PANEL)
    d.rrect("ann", 4.9, 6.75, 7.6, 1.95, radius=0.10,
            fill=GOLD_BG, line=GOLD, lw=0.7, container=True,
            text=("Kanan-bawah: PDR naik, energi turun (6 dari 9 skenario)\n"
                  "Kiri-atas: dua skenario DENSE, yaitu NO_VOID dan\n"
                  "LARGE_VOID, turun PDR dengan energi lebih tinggi\n"
                  "NO = NO_VOID, SM = SMALL_VOID, LG = LARGE_VOID"),
            tsize=7.4, tcolor=GOLD_TX)
    return d

def main():
    figs = [
        (fig3_3_dgsf_flow, "fig3_3_dgsf_flow", 303, "GdsfFlow", "Gambar 3.3 Alur Keputusan GDSF"),
        (fig4_2_fallback_share, "fig4_2_fallback_share", 402, "FallbackShare", "Gambar 4.2 Rata-rata Fallback Share per Skenario"),
        (fig4_3_tradeoff_scatter, "fig4_3_tradeoff_scatter", 403, "TradeoffScatter", "Gambar 4.3 Pertukaran Manfaat ΔPDR terhadap ΔDelay"),
        (fig4_4_generalisasi_delta, "fig4_4_generalisasi_delta", 404, "GeneralisasiDelta", "Gambar 4.4 Selisih PDR pada 18 Kondisi Generalisasi"),
        (fig4_5_pdr_energy, "fig4_5_pdr_energy", 405, "PdrEnergyTradeoff", "Gambar 4.5 Pertukaran PDR dan Energi per Skenario"),
    ]
    for fn, base, doc_id, name, caption in figs:
        dg = fn()
        if verify(dg, base):
            emit(dg, base, doc_id, name)
        else:
            raise RuntimeError("Validasi figur gagal: " + base)

if __name__ == "__main__":
    main()
