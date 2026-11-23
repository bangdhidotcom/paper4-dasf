# -*- coding: utf-8 -*-
"""Ganti blok fig12/fig21 di diagram_studio_v2.py dengan desain Material v3."""
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE / "diagram_studio_v2.py"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FIG12 = '''def fig12():
    """Gambar 1.2 — Masalah void pada DBR.

    Zona void = kartu merah membulat (container) berpalang judul merah pekat,
    node sumber/relay hijau, node gagal putih berbingkai merah + badge X.
    """
    d = Diagram("Gambar 1.2 Masalah Void DBR", CANVAS_W, CANVAS_H)

    BLUE_D = "174EA6"
    BLUE_L = "E3ECFF"
    WATER = "EDF4FE"
    GRN_B = "0B6E33"
    GRN_L = "E6F4EA"
    GRN_T = "145A32"
    RED_B = "D93025"
    RED_T = "922B21"
    RED_L = "FCE8E6"

    d.rect(None, 0, 0, 14, 8, fill="FAFCFE", line=None, lw=0)

    # --- kartu zona udara ---------------------------------------------
    d.rrect("zone_air", 0.30, 0.25, 13.40, 1.25, radius=0.16,
            fill=BLUE_L, line=BLUE_D, lw=1.5, container=True)
    d.rrect(None, 0.55, 0.55, 3.00, 0.65, radius=0.13,
            fill=BLUE_D, line=None,
            text="PERMUKAAN", tsize=7.0, tcolor="FFFFFF", bold=True)
    d.seg((0.30, 1.62), (13.70, 1.62), BLUE_D, 1.8)

    # --- kartu zona air -------------------------------------------------
    d.rrect("zone_water", 0.30, 1.72, 13.40, 6.00, radius=0.16,
            fill=WATER, line=BLUE_D, lw=1.5, container=True)

    # --- node sumber / relay -------------------------------------------
    d.rrect("source", 1.00, 3.35, 2.60, 1.25, radius=0.16,
            fill=GRN_L, line=GRN_B, lw=1.8,
            text="SOURCE\\nd = 900 m", tsize=7.0, tcolor=GRN_T, bold=True)
    d.rrect("relay", 4.60, 2.25, 2.60, 1.25, radius=0.16,
            fill=GRN_L, line=GRN_B, lw=1.8,
            text="RELAY\\nd = 700 m", tsize=7.0, tcolor=GRN_T, bold=True)
    d.rrect(None, 1.15, 1.85, 3.30, 0.52, radius=0.12,
            fill=GRN_L, line=GRN_B, lw=1.1,
            text="greedy \\u2192 lebih dangkal", tsize=6.4,
            tcolor=GRN_T, bold=True)
    d.edge([(3.60, 3.75), (4.60, 2.85)],
           color=GRN_B, lw=2.0, arrow="triangle",
           src="source", dst="relay")

    # --- node tanpa penerus --------------------------------------------
    d.rrect(None, 5.95, 3.60, 2.30, 0.55, radius=0.12,
            fill=RED_L, line=RED_B, lw=1.1,
            text="tidak ada penerus", tsize=6.4,
            tcolor=RED_T, bold=True)

    # --- zona void (container) -----------------------------------------
    d.rect("void", 8.35, 1.95, 5.05, 4.35,
           fill=RED_L, line=RED_B, lw=2.0, dash="sysDash",
           container=True)
    d.rrect(None, 8.60, 2.20, 4.55, 1.10, radius=0.13,
            fill=RED_B, line=None,
            text="VOID AREA\\ntiada tetangga lebih dangkal",
            tsize=7.0, tcolor="FFFFFF", bold=True)

    d.rrect("failed", 9.75, 3.60, 2.60, 1.25, radius=0.16,
            fill="FFFFFF", line=RED_B, lw=1.8,
            text="N3\\nd = 1000 m", tsize=7.0, tcolor=RED_T, bold=True)
    d.rrect(None, 12.55, 3.62, 0.70, 0.55, radius=0.12,
            fill=RED_B, line=None,
            text="X", tsize=8.0, tcolor="FFFFFF", bold=True)

    d.edge([(7.20, 2.85), (8.35, 2.65)],
           color=RED_B, lw=1.8, dash="sysDash", arrow="triangle",
           src="relay", dst="void")

    # --- paket di-drop ---------------------------------------------------
    d.rrect("drop", 9.55, 5.25, 2.80, 0.95, radius=0.14,
            fill="FFFFFF", line=RED_B, lw=2.0,
            text="PAKET DI-DROP", tsize=8.0, tcolor=RED_T, bold=True)
    d.edge([(10.95, 4.85), (10.95, 5.25)],
           color=RED_B, lw=2.0, arrow="triangle",
           src="failed", dst="drop")

    # --- catatan callout (palang aksen di kiri, teks aman dari palang) ---
    d.rrect(None, 1.00, 5.75, 6.40, 1.55, radius=0.14,
            fill="FFFFFF", line=BLUE_D, lw=1.4,
            text=("DBR tidak memiliki mekanisme pemulihan void.\\n"
                  "Paket terhenti pada node tanpa penerus valid."),
            tsize=6.8, tcolor=BLUE_D, bold=False, align="left",
            valign="center", pad=0.30)
    d.rect(None, 1.06, 5.83, 0.16, 1.39, fill=BLUE_D, line=None, lw=0)
    return d


'''

FIG21 = '''def fig21():
    """Gambar 2.1 — Taksonomi routing UWSN sesuai Bab 2 §2.1.

    Kartu kategori putih berpalang judul berwarna (putih di atas aksen gelap),
    chip protocol sebagai pill bertint di dalam kartu, footer emas DASF.
    """
    d = Diagram("Gambar 2.1 Taksonomi Routing", CANVAS_W, CANVAS_H)

    BLUE_D = "174EA6"
    PUR_D = "6A1B9A"
    PUR_L = "F3E8FD"
    BLU_L = "E8F0FE"
    ORN_D = "8A4B00"
    ORN_L = "FEF7E0"
    GRN_D = "0B6E33"
    GRN_L = "E6F4EA"
    GOLD_BG = "FEF9E7"
    GOLD_TX = "7D6608"
    LINK = "80868B"

    d.rect(None, 0, 0, 14, 8, fill="FAFCFE", line=None, lw=0)

    d.rrect("root", 5.10, 0.30, 3.80, 1.05, radius=0.18,
            fill=BLUE_D, line=BLUE_D, lw=1.6,
            text="ROUTING UWSN", tsize=9.5, tcolor="FFFFFF", bold=True)

    cats = [
        ("LOCATION", "LOCATION-BASED", 0.35, PUR_D, PUR_L,
         ["VBF", "HH-VBF", "VBVA"]),
        ("DEPTH", "DEPTH-BASED", 3.68, BLUE_D, BLU_L,
         ["DBR", "EEDBR", "DASF"]),
        ("VECTOR", "VECTOR-BASED", 7.01, ORN_D, ORN_L,
         ["Hydrocast", "VAPR"]),
        ("HYBRID", "HYBRID / CROSS-LAYER", 10.34, GRN_D, GRN_L,
         ["GEDAR", "EAVARP"]),
    ]
    for key, title, x, accent, tint, chips in cats:
        cx = x + 1.525
        card = "cat_" + key
        d.rrect(card, x, 2.15, 3.05, 3.35, radius=0.16,
                fill="FFFFFF", line=accent, lw=1.8)
        d.rrect(None, x + 0.08, 2.23, 2.89, 0.66, radius=0.10,
                fill=accent, line=None,
                text=title, tsize=7.0 if len(title) < 16 else 6.2,
                tcolor="FFFFFF", bold=True)
        d.edge([(7.00, 1.35), (cx, 1.78), (cx, 2.15)],
               color=LINK, lw=1.4, src="root", dst=card)

        for j, chip in enumerate(chips):
            y = 3.10 + j * 0.78
            gold = chip == "DASF"
            d.rrect(None, x + 0.25, y, 2.55, 0.62, radius=0.14,
                    fill=GOLD_BG if gold else tint,
                    line=GOLD_BG if gold else accent,
                    lw=2.0 if gold else 1.4,
                    text=chip + (" ★" if gold else ""),
                    tsize=7.2, tcolor=GOLD_TX if gold else accent,
                    bold=True)

    # footer emas: kontribusi penelitian
    d.rrect(None, 1.60, 6.55, 10.80, 0.85, radius=0.14,
            fill=GOLD_BG, line="D4AC0D", lw=1.6,
            text="\\u2605 DASF = kontribusi penelitian (depth-based + penanganan void)",
            tsize=7.4, tcolor=GOLD_TX, bold=True)
    d.label_at(7.00, 6.05, "4 kategori taksonomi \\u2014 Bab 2 \\u00a72.1",
               pt=6.4, bold=True, color="5F6368", fill="FFFFFF")
    return d


'''


def replace_block(src, start_marker, end_marker, new_block):
    i = src.find(start_marker)
    if i < 0:
        raise SystemExit("start marker tidak ditemukan: %r" % start_marker)
    j = src.find(end_marker, i)
    if j < 0:
        raise SystemExit("end marker tidak ditemukan: %r" % end_marker)
    return src[:i] + new_block + src[j:]


def main():
    src = TARGET.read_text(encoding="utf-8")
    src = replace_block(src, "def fig12():", "def fig21():", FIG12)
    src = replace_block(src, "def fig21():", "injection", FIG21)
    TARGET.write_text(src, encoding="utf-8", newline="\n")
    # verifikasi
    out = TARGET.read_text(encoding="utf-8")
    for tok in ("zone_water", "depthcol", "PAKET DI-DROP", "cat_DEPTH",
                "ROUTING UWSN", "badge"):
        print("%-16s : %d" % (tok, out.count(tok)))
    print("fig12/fig21 ditulis ulang OK")


if __name__ == "__main__":
    main()
