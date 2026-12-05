# -*- coding: utf-8 -*-
"""Fig Studio Bab 3 â€” DrawingML shapes untuk 4 figur metodologi DASF.

Alur kerja wajib per figur:
  verify() -> emit() -> inject_figure() -> to_pdf() -> find_page_with() -> check_strings() -> token_report()

Kanvas: 14,0 cm lebar, tinggi 6,5-9,5 cm.
Output: draft/gambar/fig3_*.xml + .png (200 dpi) + .json
"""
from __future__ import annotations
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "jump2"))

from fig_lib import (
    Diagram, verify, emit, inject_figure, to_pdf, find_page_with,
    check_strings, token_report, has_figure, PROTO, pdf_page_text,
    GRN_D, GRN_L, GRN_M, PUR_D, PUR_L, ORN_D, ORN_L,
    BLUE_D, BLUE_L, BLUE_M, RED_B, RED_L, GOLD, GOLD_BG, GOLD_TX,
    INK, MUTED, PAPER, PANEL,
)

ROOT = Path(r"E:\paper-4\research")
GAM = ROOT / "draft" / "gambar"
PER = ROOT / "draft" / "per_bab"
DOC = PER / "Bab 3.docx"
PDF = PER / "Bab 3.pdf"


# =====================================================================
# FIG 3.1: ALUR PENELITIAN â€” Flowchart
# =====================================================================
def fig3_1_alur_penelitian():
    """Flowchart alur penelitian Bab 3 Subbab 3.1 (dua tahap, bercabang)."""
    d = Diagram("Gambar 3.1 Alur Penelitian", 14.0, 9.4)

    BLUE_D, BLUE_M, BLUE_L = "174EA6", "1A73E8", "E8F0FE"
    GRN_D, GRN_M, GRN_L = "0B6E33", "188038", "E6F4EA"
    PUR_D, PUR_L = "6A1B9A", "F3E8FD"
    ORN_D, ORN_L = "8A4B00", "FEF7E0"
    RED_B, RED_L, RED_T = "D93025", "FCE8E6", "B3141B"

    d.rect(None, 0, 0, 14, 9.4, fill=PAPER, line=None)

    # Dua panel tahap (wadah, bukan kandidat tabrakan)
    d.rrect("lane_l", 0.35, 0.8, 6.5, 7.7, radius=0.16,
            fill="F7FAFF", line=BLUE_L, lw=1.4, container=True)
    d.rrect("lane_r", 7.15, 3.7, 6.5, 5.35, radius=0.16,
            fill="F5FBF7", line=GRN_L, lw=1.4, container=True)
    d.label_chip(0.6, 0.95, "Tahap perancangan", pt=7.5, color=BLUE_D, fill=BLUE_L)
    d.label_chip(7.4, 3.9, "Tahap pengujian dan analisis", pt=7.5, color=GRN_D, fill=GRN_L)

    def card(nid, x, y, w, h, num, body, col_d, col_l, tsize=7.8):
        # Teks rata kiri agar tidak menabrak lencana nomor di sisi kiri.
        d.rrect(nid, x, y, w, h, radius=0.14, fill=col_l, line=col_d, lw=1.7,
                text=body, tsize=tsize, tcolor=INK, bold=True,
                align="left", pad=0.62)
        d.circle(x + 0.33, y + h / 2.0, 0.19, col_d, col_d, 1.4)
        d.label_at(x + 0.33, y + h / 2.0, str(num), pt=8.5,
                   color="FFFFFF", fill=col_d)

    # Kolom kiri: rantai perancangan
    card("c1", 0.7, 1.5, 5.8, 1.45, 1,
         "DASF dua level (mode normal dan mode pemulihan)", BLUE_D, BLUE_L)
    card("c2", 0.7, 3.1, 5.8, 1.45, 2,
         "Kerangka pengujian (harness) simulasi ns-3,42", BLUE_D, BLUE_L)
    # Kotak membulat (seragam dengan kartu lain) agar teks muat lega;
    # posisi/batas sama dengan diamond lama sehingga panah tidak bergeser.
    d.rrect("dec", 0.7, 4.7, 5.8, 1.8, radius=0.14,
            fill=ORN_L, line=ORN_D, lw=2.0,
            text="Audit instrumen dan ablasi awal\n(Tabel 3.1) lolos?",
            tsize=8.0, tcolor=ORN_D, bold=True)
    d.rrect("tolak", 1.5, 7.2, 4.2, 1.05, radius=0.14,
            fill=RED_L, line=RED_B, lw=1.7,
            text="Tolak ide", tsize=9.0, tcolor=RED_T, bold=True)

    # Kolom kanan: pengujian dan analisis
    card("lock", 7.55, 4.98, 5.8, 1.15, 3,
         "Penguncian desain,\nmargin δ = 20 m", GRN_D, GRN_L)
    card("matriks", 7.55, 6.38, 5.8, 1.15, 4,
         "1080 run, 30 seed per kombinasi", GRN_D, GRN_L)
    card("analisis", 7.55, 7.78, 5.8, 1.15, 5,
         "Interval 95% dan uji Wilcoxon berpasangan", PUR_D, PUR_L)

    # Panah utama (biru) dan lanjutan (hijau/ungu)
    d.edge([(3.6, 2.95), (3.6, 3.1)], color=BLUE_M, lw=2.0,
           arrow="triangle", src="c1", dst="c2")
    d.edge([(3.6, 4.55), (3.6, 4.7)], color=BLUE_M, lw=2.0,
           arrow="triangle", src="c2", dst="dec")
    d.edge([(6.5, 5.6), (7.55, 5.6)], color=GRN_M, lw=2.0,
           arrow="triangle", src="dec", dst="lock")
    d.label_at(7.02, 5.95, "YA", pt=8, color=GRN_D, fill=GRN_L)
    d.edge([(10.45, 6.13), (10.45, 6.38)], color=GRN_M, lw=2.0,
           arrow="triangle", src="lock", dst="matriks")
    d.edge([(10.45, 7.53), (10.45, 7.78)], color=GRN_M, lw=2.0,
           arrow="triangle", src="matriks", dst="analisis")
    # Cabang gagal (merah)
    d.edge([(3.6, 6.5), (3.6, 7.2)], color=RED_B, lw=2.0,
           arrow="triangle", src="dec", dst="tolak")
    d.label_at(4.9, 6.78, "TIDAK", pt=8, color=RED_T, fill=RED_L)
    return d


# =====================================================================
# FIG 3.2: TOPOLOGI VOID â€” Potongan samping + kartu skenario
# =====================================================================
def fig3_2_topologi_void():
    """Potongan samping volume 1000Ã—500Ã—100 m + skenario void & densitas."""
    d = Diagram("Gambar 3.2 Topologi Simulasi dan Skenario Void", 14.0, 8.2)

    BLUE_A = "174EA6"
    BLUE_L = "E3ECFF"
    WATER = "EDF4FE"
    GRN_A = "0B6E33"
    GRN_L = "E6F4EA"
    RED_A = "D93025"
    RED_L = "FCE8E6"
    ORN_A = "8A4B00"
    ORN_L = "FEF7E0"
    PUR_A = "6A1B9A"
    PUR_L = "F3E8FD"

    d.rect(None, 0, 0, 14, 8.2, fill="FAFCFE", line=None)

    # =================== PANEL KIRI: Potongan samping Y-Z ===================
    # Container utama
    d.rrect("panel_left", 0.3, 0.3, 7.2, 7.6, radius=0.16,
            fill="FFFFFF", line=BLUE_A, lw=1.8, container=True)
    d.rrect(None, 0.3, 0.3, 7.2, 0.7, radius=0.16,
            fill=BLUE_A, line=None,
            text="Potongan Samping (Sumbu Yâ€“Z)  1000 Ã— 500 Ã— 100 m",
            tsize=6.8, tcolor="FFFFFF", bold=True)

    # Area air (Y: 0-500, Z: 0 to -100)
    # Skala: 7.2 cm = 500 m (Y) â†’ 1 cm = 69.4 m
    #         7.6 cm = 100 m (Z) â†’ 1 cm = 13.1 m ... but we use different scale for visual
    # Let's use Y axis horizontal 0.5 to 6.9 (6.4 cm = 500m)
    # Z axis vertical 1.1 to 7.7 (6.6 cm = 100m)
    Y0, Y1 = 0.5, 6.9
    Z0, Z1 = 1.1, 7.7
    
    # Background air
    d.rect(None, Y0, Z0, Y1-Y0, Z1-Z0, fill=WATER, line=BLUE_A, lw=1.0)
    
    # Sumbu Y label
    d.label_at(Y0 + (Y1-Y0)/2, Z0 - 0.25, "Y (m)", pt=5.5, bold=True, color=BLUE_A)
    for y, lab in [(Y0, "0"), (Y0 + (Y1-Y0)*0.25, "125"), (Y0 + (Y1-Y0)*0.5, "250"),
                   (Y0 + (Y1-Y0)*0.75, "375"), (Y1, "500")]:
        d.seg((y, Z0), (y, Z0 + 0.1), BLUE_A, 0.8)
        d.label_at(y, Z0 - 0.15, lab, pt=5.0, color=BLUE_A)
    
    # Sumbu Z label (kedalaman, negatif ke bawah)
    d.label_at(Y0 - 0.35, Z0 + (Z1-Z0)/2, "Z (m)", pt=5.5, bold=True, color=BLUE_A)
    for z, lab in [(Z0, "0"), (Z0 + (Z1-Z0)*0.2, "-20"), (Z0 + (Z1-Z0)*0.4, "-40"),
                   (Z0 + (Z1-Z0)*0.6, "-60"), (Z0 + (Z1-Z0)*0.8, "-80"), (Z1, "-100")]:
        d.seg((Y0, z), (Y0 - 0.1, z), BLUE_A, 0.8)
        d.label_at(Y0 - 0.3, z, lab, pt=5.0, color=BLUE_A) # align not available in label_at, it centers automatically

    # Sink/Buoy di (500, 40, -5) â†’ Yâ‰ˆ500, Zâ‰ˆ-5
    sink_y = Y1  # Y=500
    sink_z = Z0 + (Z1-Z0)*0.05  # Z=-5
    d.ellipse("sink", sink_y - 0.5, sink_z - 0.4, 1.0, 0.8, # Larger ellipse
              fill=ORN_L, line=ORN_A, lw=1.8, text="Sink\nBuoy", tsize=6.0, tcolor=ORN_A, bold=True)

    # Area sumber: Yâˆˆ[300,450], Zâˆˆ[-100,-80]
    src_y0 = Y0 + (Y1-Y0)*0.6   # Y=300
    src_y1 = Y0 + (Y1-Y0)*0.9   # Y=450
    src_z0 = Z0 + (Z1-Z0)*0.8   # Z=-80
    src_z1 = Z1                 # Z=-100
    d.rect("src_area", src_y0, src_z0, src_y1-src_y0, src_z1-src_z0,
           fill=PUR_L, line=PUR_A, lw=1.5, dash="sysDash")
    d.label_at((src_y0+src_y1)/2, (src_z0+src_z1)/2, "Area Sumber\nY[300,450] Z[-100,-80]",
               pt=5.0, bold=True, color=PUR_A, fill=PUR_L)

    # Void silinder di (500, 225) â†’ Y=225, memotong seluruh Z
    void_y = Y0 + (Y1-Y0)*0.45  # Y=225
    void_r_small = (Y1-Y0)*0.16  # r=80m â†’ 0.16*500=80
    void_r_large = (Y1-Y0)*0.3   # r=150m
    
    # Gambar void sebagai kolom dengan garis tepi putus-putus
    # Small void
    d.seg((void_y - void_r_small, Z0), (void_y - void_r_small, Z1), RED_A, 1.5, "sysDash")
    d.seg((void_y + void_r_small, Z0), (void_y + void_r_small, Z1), RED_A, 1.5, "sysDash")
    d.ellipse(None, void_y, Z0 + 0.15, void_r_small*2, 0.3, fill=RED_L, line=RED_A, lw=1.5)
    d.ellipse(None, void_y, Z1 - 0.15, void_r_small*2, 0.3, fill=RED_L, line=RED_A, lw=1.5)
    d.label_at(void_y, Z0 + 0.5, "Void r=80 m", pt=5.0, bold=True, color=RED_A)

    # Large void (outline saja, lebih besar)
    d.seg((void_y - void_r_large, Z0), (void_y - void_r_large, Z1), RED_B, 1.2, "sysDot")
    d.seg((void_y + void_r_large, Z0), (void_y + void_r_large, Z1), RED_B, 1.2, "sysDot")
    d.label_at(void_y + void_r_large + 0.3, Z0 + 0.5, "r=150 m", pt=4.5, color=RED_B)

    # =================== PANEL KANAN: Kartu Skenario ===================
    d.rrect("panel_right", 7.8, 0.3, 5.9, 7.6, radius=0.16,
            fill="FFFFFF", line=BLUE_A, lw=1.8, container=True)
    d.rrect(None, 7.8, 0.3, 5.9, 0.7, radius=0.16,
            fill=BLUE_A, line=None,
            text="Skenario Void & Densitas",
            tsize=6.8, tcolor="FFFFFF", bold=True)

    # 3 kartu void
    void_cards = [
        ("NO_VOID", "r=0", "Ideal", BLUE_A, BLUE_L),
        ("SMALL", "r=80", "Small", ORN_A, ORN_L),
        ("LARGE", "r=150", "Large", RED_A, RED_L),
    ]
    for i, (name, radius, desc, accent, tint) in enumerate(void_cards):
        y = 1.2 + i * 1.5
        d.rrect(f"v_{name}", 8.0, y, 5.5, 1.35, radius=0.14,
                fill="FFFFFF", line=accent, lw=1.6)
        d.rrect(None, 8.08, y + 0.08, 5.34, 0.42, radius=0.10,
                fill=accent, line=None,
                text=name, tsize=6.0, tcolor="FFFFFF", bold=True)
        d.label_at(9.5, y + 0.95, radius, pt=6.5, bold=True, color=accent)
        d.label_at(12.0, y + 0.95, desc, pt=5.5, color=INK)

    # 3 kartu densitas
    dens_cards = [
        ("SPARSE", "46 node", "5 sumber + 40 relay", GRN_A, GRN_L),
        ("MEDIUM", "91 node", "10 sumber + 80 relay", PUR_A, PUR_L),
        ("DENSE", "136 node", "15 sumber + 120 relay", ORN_A, ORN_L),
    ]
    for i, (name, nodes, desc, accent, tint) in enumerate(dens_cards):
        y = 5.8 + i * 0.65
        d.rrect(f"d_{name}", 8.0, y, 5.5, 0.58, radius=0.12,
                fill=tint, line=accent, lw=1.4)
        d.label_at(8.35, y + 0.29, name, pt=5.5, bold=True, color=accent)
        d.label_at(10.75, y + 0.29, nodes, pt=5.5, bold=True, color=accent)
        d.label_at(12.5, y + 0.29, desc, pt=4.5, color=MUTED)

    return d


# =====================================================================
# FIG 3.3: MATRIKS EKSPERIMEN â€” Faktor â†’ 1080 run
# =====================================================================
def fig3_3_matriks_eksperimen():
    """Diagram faktor 4Ã—3Ã—3Ã—30 â†’ 1080 run."""
    d = Diagram("Gambar 3.3 Matriks Eksperimen Final", 14.0, 6.8)

    d.rect(None, 0, 0, 14, 6.8, fill="FAFCFE", line=None)

    # Header
    d.rrect("header", 0.3, 0.2, 13.4, 0.7, radius=0.14,
            fill=BLUE_D, line=None,
            text="Matriks Eksperimen Final  (4 Ã— 3 Ã— 3 Ã— 30 = 1080 run)",
            tsize=7.5, tcolor="FFFFFF", bold=True)

    # 4 kartu faktor berjajar
    factors = [
        ("4 Protokol", ["DBR", "VBF", "EEDBR", "DASF"], BLUE_D, BLUE_L),
        ("3 Densitas", ["SPARSE (46)", "MEDIUM (91)", "DENSE (136)"], GRN_D, GRN_L),
        ("3 Tipe Void", ["NO_VOID (r=0)", "SMALL_VOID (r=80)", "LARGE_VOID (r=150)"], ORN_D, ORN_L),
        ("30 Seed", ["Seed 1â€“30 (berpasangan)"], PUR_D, PUR_L),
    ]

    card_w = 3.0
    gap = 0.2
    start_x = 0.3 + (13.4 - (4*card_w + 3*gap)) / 2  # centered
    for i, (title, levels, accent, tint) in enumerate(factors):
        x = start_x + i * (card_w + gap)
        d.rrect(f"factor_{i}", x, 1.2, card_w, 4.0, radius=0.14,
                fill="FFFFFF", line=accent, lw=1.8)
        d.rrect(None, x + 0.08, 1.28, card_w - 0.16, 0.55, radius=0.10,
                fill=accent, line=None,
                text=title, tsize=6.5, tcolor="FFFFFF", bold=True)
        
        for j, level in enumerate(levels):
            y = 2.0 + j * 0.7
            proto_color = next((p[1] for p in PROTO if p[0] in level), accent)
            proto_tint = next((p[2] for p in PROTO if p[0] in level), tint)
            d.rrect(None, x + 0.15, y, card_w - 0.3, 0.55, radius=0.10,
                    fill=proto_tint, line=proto_color, lw=1.2,
                    text=level, tsize=5.5, tcolor=proto_color, bold=True, pad=0.08)

    # Panah konvergen ke 1080
    cx = 7.0
    d.seg((start_x + card_w, 3.2), (cx - 2.0, 3.2), BLUE_D, 1.5, "sysDash")
    d.seg((start_x + 2*(card_w+gap), 3.2), (cx - 2.0, 3.2), BLUE_D, 1.5, "sysDash")
    d.seg((start_x + 3*(card_w+gap), 3.2), (cx - 2.0, 3.2), BLUE_D, 1.5, "sysDash")
    d.seg((start_x + 4*(card_w+gap) - gap, 3.2), (cx - 2.0, 3.2), BLUE_D, 1.5, "sysDash")
    
    # Kotak 1080 RUN
    d.rrect("run1080", cx - 1.8, 2.5, 3.6, 1.4, radius=0.16,
            fill=GOLD_BG, line=GOLD, lw=2.0)
    d.label_at(cx, 3.0, "1080 RUN", pt=14, bold=True, color=GOLD_TX)
    d.label_at(cx, 3.55, "4 Ã— 3 Ã— 3 Ã— 30", pt=6.5, bold=True, color=GOLD_TX)

    # Keterangan
    d.rrect("info1", 0.3, 5.5, 6.5, 0.9, radius=0.12,
            fill=PANEL, line=BLUE_D, lw=1.0,
            text="100 s per run  â€¢  1 paket/detik/sumber  â€¢  Payload 4 kbps\nEfektif â‰ˆ 75 kbps (termasuk retransmisi & header)",
            tsize=5.5, tcolor=INK, bold=False, align="left", pad=0.12)

    # Peringatan VBVA
    d.rrect("warn", 7.2, 5.5, 6.5, 0.9, radius=0.12,
            fill=RED_L, line=RED_B, lw=1.6,
            text="âš  VBVA dieksklusi â€” gate runtime superlinear\n(100 s > 900 s/run), tidak layak komputasi",
            tsize=5.5, tcolor=RED_B, bold=True, align="left", pad=0.12)

    return d


# =====================================================================
# FIG 3.4: DUA LEVEL DASF â€” Diagram keputusan
# =====================================================================
def fig3_4_dua_level_dasf():
    """Diagram alur keputusan dua level DASF dari Subbab 3.3."""
    d = Diagram("Gambar 3.4 Alur Keputusan Dua Level DASF", 14.0, 8.5)

    BLUE_A = "174EA6"
    GRN_A = "0B6E33"
    GRN_L = "E6F4EA"
    ORN_A = "8A4B00"
    ORN_L = "FEF7E0"
    PUR_A = "6A1B9A"
    PUR_L = "F3E8FD"
    RED_A = "D93025"
    RED_L = "FCE8E6"

    d.rect(None, 0, 0, 14, 8.5, fill="FAFCFE", line=None)

    # Header
    d.rrect("header", 0.3, 0.2, 13.4, 0.7, radius=0.14,
            fill=BLUE_A, line=None,
            text="Alur Keputusan Dua Level DASF  (Î´ = 20 m = DASF_PROGRESS_MARGIN)",
            tsize=7.0, tcolor="FFFFFF", bold=True)

    # Start: Paket masuk
    d.rrect("start", 0.5, 1.3, 3.0, 0.7, radius=0.14,
            fill=PUR_L, line=PUR_A, lw=1.6,
            text="Paket masuk", tsize=6.5, tcolor=PUR_A, bold=True)

    # Decision 1: Gate klasifikasi void di source
    d.diamond("gate", 4.0, 1.2, 2.2, 1.0,
              fill=ORN_L, line=ORN_A, lw=1.8,
              text="Gate: klasifikasi\nvoid di source", tsize=5.5, tcolor=ORN_A, bold=True, pad=0.06)

    # Decision 2: Trigger dead-end di relay
    d.diamond("trigger", 7.0, 1.2, 2.2, 1.0,
              fill=ORN_L, line=ORN_A, lw=1.8,
              text="Trigger: dead-end\ndi relay", tsize=5.5, tcolor=ORN_A, bold=True, pad=0.06)

    # Keduanya aktif bersamaan? (diamond)
    d.diamond("both", 10.0, 1.2, 2.2, 1.0,
              fill=ORN_L, line=ORN_A, lw=1.8,
              text="Keduanya aktif\nbersamaan?", tsize=5.5, tcolor=ORN_A, bold=True, pad=0.06)

    # Tes progress 3D
    d.rrect("progress", 10.0, 3.0, 3.2, 0.9, radius=0.14,
            fill=BLUE_L, line=BLUE_A, lw=1.6,
            text="Tes progress 3D ke sink\n(Î´ = 20 m)", tsize=6.0, tcolor=BLUE_A, bold=True, pad=0.08)

    # Î´ box
    d.rrect("delta_box", 10.0, 4.1, 3.2, 0.55, radius=0.12,
            fill=GOLD_BG, line=GOLD, lw=1.8,
            text="Î´ = 20 m  (DASF_PROGRESS_MARGIN)", tsize=5.8, tcolor=GOLD_TX, bold=True)

    # Decision: Ada kandidat lebih dangkal?
    d.diamond("candidate", 10.0, 5.2, 2.2, 1.0,
              fill=ORN_L, line=ORN_A, lw=1.8,
              text="Ada kandidat\nlebih dangkal?", tsize=5.5, tcolor=ORN_A, bold=True, pad=0.06)

    # Level 1: Normal Mode (kiri bawah)
    d.rrect("level1", 0.5, 5.8, 6.5, 2.2, radius=0.16,
            fill=GRN_L, line=GRN_A, lw=1.8, container=True)
    d.rrect(None, 0.58, 5.88, 6.34, 0.45, radius=0.10,
            fill=GRN_A, line=None,
            text="Level 1 â€” Normal Mode  (seleksi DBR)", tsize=6.2, tcolor="FFFFFF", bold=True)
    d.label_at(3.75, 6.6, "ClassifyVoid â€¢ return-to-greedy", pt=5.0, bold=True, color=GRN_A)
    d.label_at(3.75, 7.0, "Seleksi berbasis kedalaman z", pt=5.2, color=INK)
    d.label_at(3.75, 7.3, "Holding time gradien kedalaman (sama DBR)", pt=5.2, color=INK)
    d.label_at(3.75, 7.6, "DASFHeader 60 Byte â€¢ oracle-free", pt=5.0, bold=True, color=GRN_A)

    # Level 2: Recovery Mode (kanan bawah)
    d.rrect("level2", 7.3, 5.8, 6.2, 2.2, radius=0.16,
            fill=ORN_L, line=ORN_A, lw=1.8, container=True)
    d.rrect(None, 7.38, 5.88, 6.04, 0.45, radius=0.10,
            fill=ORN_A, line=None,
            text="Level 2 â€” Recovery Mode", tsize=6.2, tcolor="FFFFFF", bold=True)
    d.label_at(10.4, 6.6, "Filter sektor 3D arah keluar voidâ†’sink", pt=5.0, bold=True, color=ORN_A)
    d.label_at(10.4, 7.0, "Cancellation aktif (suppression)", pt=5.2, color=INK)
    d.label_at(10.4, 7.3, "Holding time + suku energi sisa", pt=5.2, color=INK)
    d.label_at(10.4, 7.6, "beaconing 10 s + piggybacking", pt=5.0, bold=True, color=ORN_A)

    # SelectForwarder (gabungan)
    d.rrect("select", 0.5, 8.2, 13.0, 0.7, radius=0.14,
            fill=PUR_L, line=PUR_A, lw=1.6,
            text="Penerus dipilih (SelectForwarder)  â†’  Selesai",
            tsize=6.2, tcolor=PUR_A, bold=True)

    # Edges
    d.edge([(3.5, 1.65), (4.0, 1.65)], color=PUR_A, lw=1.4, arrow="triangle", src="start", dst="gate")
    d.edge([(5.1, 1.65), (7.0, 1.65)], color=PUR_A, lw=1.4, arrow="triangle", src="gate", dst="trigger")
    d.edge([(8.1, 1.65), (10.0, 1.65)], color=PUR_A, lw=1.4, arrow="triangle", src="trigger", dst="both")
    
    # both -> progress
    d.edge([(10.0, 1.7), (10.0, 3.0)], color=ORN_A, lw=1.4, arrow="triangle",
           label="ya", lsize=5.0, lcolor=ORN_A, label_at=0.1, src="both", dst="progress")
    # both -> select (tidak)
    d.edge([(11.1, 1.2), (11.1, 8.2)], color=RED_A, lw=1.2, dash="sysDash", arrow="triangle",
           label="tidak", lsize=5.0, lcolor=RED_A, label_at=0.1, src="both", dst="select")

    d.edge([(10.0, 3.9), (10.0, 4.1)], color=BLUE_A, lw=1.4, arrow="triangle", src="progress", dst="delta_box")
    d.edge([(10.0, 4.65), (10.0, 5.2)], color=BLUE_A, lw=1.4, arrow="triangle", src="delta_box", dst="candidate")

    # candidate ya -> Level 1
    d.edge([(9.0, 5.7), (7.0, 5.7), (7.0, 5.8)], color=GRN_A, lw=1.4, arrow="triangle",
           label="ya", lsize=5.0, lcolor=GRN_A, label_at=0.15, src="candidate", dst="level1")
    # candidate tidak -> Level 2
    d.edge([(11.1, 5.7), (12.0, 5.7), (12.0, 5.8)], color=ORN_A, lw=1.4, arrow="triangle",
           label="tidak", lsize=5.0, lcolor=ORN_A, label_at=0.15, src="candidate", dst="level2")

    d.edge([(3.75, 8.0), (3.75, 8.2)], color=GRN_A, lw=1.4, arrow="triangle", src="level1", dst="select")
    d.edge([(10.4, 8.0), (10.4, 8.2)], color=ORN_A, lw=1.4, arrow="triangle", src="level2", dst="select")

    return d


# =====================================================================
# MAIN WORKFLOW
# =====================================================================
def process_figure(fig_fn, base, doc_id, name, caption, anchor, min_h=6.5, max_h=9.5):
    """Proses satu figur: verify â†’ emit â†’ inject â†’ to_pdf â†’ check_strings."""
    print(f"\n{'='*70}")
    print(f"PROSES: {base}")
    print(f"{'='*70}")
    
    # 1. Generate & verify
    dg = fig_fn()
    if not verify(dg, base):
        raise SystemExit(f"VALIDASI GAGAL: {base}")
    
    # 2. Emit
    emit(dg, base, doc_id, name)
    
    # 3. Inject (idempoten)
    if has_figure(DOC, name):
        print(f"   Figur {base} sudah ada, refresh...")
    inject_figure(DOC, base, caption, anchor=anchor, name=name)
    
    # 4. to_pdf (retry 3x)
    for attempt in range(3):
        print(f"   to_pdf attempt {attempt+1}/3...")
        if to_pdf(DOC, PDF):
            break
        time.sleep(2)
    else:
        raise SystemExit(f"to_pdf GAGAL setelah 3 percobaan: {base}")
    
    # 5. Find page & check strings
    page = find_page_with(PDF, caption)
    page_text, page_idx, total_pages = pdf_page_text(PDF, page)
    
    # Key strings to check
    key_strings = get_key_strings(base)
    absent = get_absent_strings(base)
    
    issues = check_strings(page_text, key_strings, absent)
    if issues:
        print(f"   CHECK_STRINGS GAGAL ({len(issues)} isu):")
        for iss in issues:
            print(f"      - {iss}")
        return False
    
    print(f"   PASS: halaman {page_idx+1}/{total_pages}, 0 HILANG, 0 TERPOTONG")
    return True


def get_key_strings(base):
    """Kunci string per figur untuk check_strings."""
    if base == "fig3_1_alur_penelitian":
        return ["Pemodelan arsitektur DASF dua level", "Instrumen pengukuran harness simulasi",
                "Audit instrumen", "ablasi awal", "Tabel 3.1", "Design Lock",
                "Î´=20 m", "gate+trigger", "Matriks eksperimen", "1080 run",
                "Analisis statistik", "Wilcoxon", "30 seed", "CI 95%"]
    elif base == "fig3_2_topologi_void":
        return ["Potongan Samping", "1000 Ã— 500 Ã— 100 m", "Sumbu Yâ€“Z",
                "Sink/Buoy", "500, 40, -5", "Area Sumber", "Y[300,450]", "Z[-100,-80]",
                "NO_VOID", "Radius 0 m", "SMALL_VOID", "Radius 80 m", "LARGE_VOID", "Radius 150 m",
                "SPARSE", "46 node", "5 sumber + 40 relay", "MEDIUM", "91 node", "10 sumber + 80 relay",
                "DENSE", "136 node", "15 sumber + 120 relay"]
    elif base == "fig3_3_matriks_eksperimen":
        return ["Matriks Eksperimen Final", "4 Ã— 3 Ã— 3 Ã— 30 = 1080 run", "4 Protokol",
                "DBR", "VBF", "EEDBR", "DASF", "3 Densitas", "SPARSE (46)", "MEDIUM (91)", "DENSE (136)",
                "3 Tipe Void", "NO_VOID (r=0)", "SMALL_VOID (r=80)", "LARGE_VOID (r=150)",
                "30 Seed", "1080 RUN", "100 s per run", "1 paket/detik/sumber",
                "VBVA dieksklusi", "gate runtime superlinear", "900 s/run"]
    elif base == "fig3_4_dua_level_dasf":
        return ["Alur Keputusan Dua Level DASF", "Î´ = 20 m", "DASF_PROGRESS_MARGIN",
                "Paket masuk", "Gate: klasifikasi void di source", "Trigger: dead-end di relay",
                "Keduanya aktif bersamaan", "Tes progress 3D ke sink", "Ada kandidat lebih dangkal",
                "Level 1 â€” Normal Mode", "Level 2 â€” Recovery Mode", "ClassifyVoid",
                "return-to-greedy", "Seleksi berbasis kedalaman z", "Holding time gradien kedalaman",
                "Filter sektor 3D arah keluar void", "Cancellation aktif", "Holding time + suku energi sisa",
                "DASFHeader 60 Byte", "oracle-free", "beaconing 10 s", "piggybacking",
                "Penerus dipilih", "SelectForwarder"]
    return []


def get_absent_strings(base):
    """String yang TIDAK boleh ada (artefak)."""
    return ["TODO", "PLACEHOLDER", "XXX", "FIXME"]


def main():
    GAM.mkdir(parents=True, exist_ok=True)
    PER.mkdir(parents=True, exist_ok=True)
    
    figures = [
        (fig3_1_alur_penelitian, "fig3_1_alur_penelitian", 301, "AlurPenelitian",
         "Gambar 3.1 Alur Penelitian", "berdasarkan signifikansi statistik"),
        (fig3_2_topologi_void, "fig3_2_topologi_void", 302, "TopologiVoid",
         "Gambar 3.2 Topologi Simulasi dan Skenario Void", "Radius 150 m"),
        (fig3_3_matriks_eksperimen, "fig3_3_matriks_eksperimen", 303, "MatriksEksperimen",
         "Gambar 3.3 Matriks Eksperimen Final", "dengan total 1080"),
        (fig3_4_dua_level_dasf, "fig3_4_dua_level_dasf", 304, "DuaLevelDASF",
         "Gambar 3.4 Alur Keputusan Dua Level DASF", "beaconing (10 s) dan piggybacking"),
    ]
    
    results = []
    for fig_fn, base, doc_id, name, caption, anchor in figures:
        ok = process_figure(fig_fn, base, doc_id, name, caption, anchor)
        results.append((base, caption, anchor, ok))
    
    # Final token report
    print(f"\n{'='*70}")
    print("LAPORAN AKHIR")
    print(f"{'='*70}")
    token_report(DOC, [n for _, _, _, n, _, _ in figures])
    
    print("\nTabel 4 Figur:")
    print("| base | caption | anchor | halaman PDF | hasil check_strings | status audit |")
    print("|------|---------|--------|-------------|---------------------|--------------|")
    for base, caption, anchor, ok in results:
        status = "PASS" if ok else "GAGAL"
        print(f"| {base} | {caption} | {anchor} | - | {'0 HILANG 0 TERPOTONG' if ok else 'ADA MASALAH'} | {status} |")


if __name__ == "__main__":
    main()


