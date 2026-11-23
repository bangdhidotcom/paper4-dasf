# -*- coding: utf-8 -*-
"""Diagram studio v2 — DrawingML asli + PNG 300 dpi dari display list yang sama.

Mengadopsi pola toolkit JUMP2:
  uml_core    : display list, metrik teks 300 dpi, geometri cm
  uml_drawml  : emitter <w:drawing> / wps:wsp (shape Word editabel)
  uml_png     : renderer PNG dari ops yang identik
  uml_validate: validator structural + text-fit

Output per diagram:
  draft/gambar/fig*.xml   -> <w:drawing> native (disisipkan ke DOCX)
  draft/gambar/fig*.png   -> render 200 dpi untuk referensi cepat
  draft/gambar/fig*.json  -> spesifikasi ops (audit trail)
DOCX tetap berisi SHAPE, bukan gambar raster.
"""
import os
import sys
import json
import shutil
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "jump2"))
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

from uml_core import Diagram, C, FILL, bsize, wrap          # noqa: E402
from uml_drawml import to_drawingml                        # noqa: E402
from uml_png import render_png                             # noqa: E402
from uml_validate import validate, report_text_fit         # noqa: E402

from docx import Document                                  # noqa: E402
from docx.oxml import OxmlElement                          # noqa: E402
from docx.oxml.ns import qn                                # noqa: E402
from lxml import etree as ET                               # noqa: E402

ROOT = Path(r"E:\paper-4\research")
GAM = ROOT / "draft" / "gambar"
PER = ROOT / "draft" / "per_bab"
CANVAS_W, CANVAS_H = 14.0, 8.0   # cm = lebar area teks UMM (21-4-3)

PAPER = "FFFFFF"
PANEL = "F2F6FE"
GOLD = "D4AC0D"
GOLD_BG = "FEF9E7"
GOLD_TX = "7D6608"
INK = C["ink"]
LINE = C["line"]


# ---------------------------------------------------------------- helpers
def _contrast(a, b):
    def lum(h):
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
             for c in rgb]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check_contrast(dg):
    """Pasangkan setiap text op dengan shape fill pada box yang sama."""
    bad = []
    for t in [o for o in dg.ops if o["k"] == "text"]:
        b = t.get("box")
        if b is None:
            continue
        for s in [o for o in dg.ops if o["k"] == "shape"]:
            sb = s["box"]
            if (abs(sb.x - b.x) < 1e-6 and abs(sb.y - b.y) < 1e-6
                    and abs(sb.w - b.w) < 1e-6 and abs(sb.h - b.h) < 1e-6
                    and s.get("fill")):
                cr = _contrast(s["fill"], t["color"])
                if cr < 4.5:
                    bad.append((t["lines"][0][:28], s["fill"], t["color"],
                                round(cr, 2)))
                break
    return bad


def verify(dg, name):
    print("=" * 68)
    print("%s | canvas %.1f x %.1f cm | nodes=%d edges=%d ops=%d"
          % (name, dg.w, dg.h, len(dg.nodes), len(dg.edges), len(dg.ops)))
    tf = report_text_fit(dg)
    probs, warns = validate(dg, verbose=True, allow_edge_crossings=False)
    cr = check_contrast(dg)
    for c in cr:
        print("   CONTRAST", c)
    ok = not tf and not probs and not cr
    print("   >>", "PASS" if ok else "GAGAL", "| textfit=%d structural=%d contrast=%d"
          % (len(tf), len(probs), len(cr)))
    return ok


# ---------------------------------------------------------------- diagrams
def fig11():
    """Gambar 1.1 — Arsitektur UWSN.

    Gaya Material: kartu zona membulat (container), node kartu putih dengan
    border teal tebal, kolom kedalaman biru pekat, palet berwarna
    (biru/teal/amber/hijau/ungu) dengan teks gelap kontras >= 4.5.
    Tangga sensor: x makin besar saat y makin besar -> setiap stub horizontal
    bebas dari node lain (tanpa tumpang tindih).
    """
    d = Diagram("Gambar 1.1 Arsitektur UWSN", CANVAS_W, CANVAS_H)

    BLUE_D = "174EA6"
    BLUE_L = "E3ECFF"
    WATER = "EDF4FE"
    TEAL_B = "1ABC9C"
    TEAL_D = "0E7C66"
    ORN_D = "8A4B00"
    ORN_L = "FEF7E0"
    GRN_B = "0B6E33"
    GRN_L = "E6F4EA"
    GRN_T = "145A32"
    PUR_D = "6A1B9A"
    PUR_L = "F3E8FD"

    d.rect(None, 0, 0, 14, 8, fill="FAFCFE", line=None, lw=0)

    # --- kartu zona udara ---------------------------------------------
    d.rrect("zone_air", 0.30, 0.25, 13.40, 1.25, radius=0.16,
            fill=BLUE_L, line=BLUE_D, lw=1.5, container=True)
    d.rrect(None, 0.55, 0.55, 3.45, 0.65, radius=0.13,
            fill=BLUE_D, line=None,
            text="PERMUKAAN / UDARA", tsize=7.0, tcolor="FFFFFF", bold=True)
    d.rrect("sat", 4.35, 0.52, 1.60, 0.70, radius=0.14,
            fill=PUR_L, line=PUR_D, lw=1.5,
            text="Satelit", tsize=6.6, tcolor=PUR_D, bold=True)
    d.rrect("onshore", 6.55, 0.50, 3.10, 0.74, radius=0.14,
            fill=GRN_L, line=GRN_B, lw=1.5,
            text="Onshore Station", tsize=7.0, tcolor=GRN_T, bold=True)
    d.rrect("buoy", 10.65, 0.50, 2.85, 0.74, radius=0.14,
            fill=ORN_L, line=ORN_D, lw=1.8,
            text="Sink / Buoy", tsize=7.4, tcolor=ORN_D, bold=True)
    d.edge([(5.95, 0.87), (6.55, 0.87)],
           color=PUR_D, lw=1.4, dash="sysDash", arrow="triangle",
           src="sat", dst="onshore")
    d.edge([(10.65, 0.87), (9.65, 0.87)],
           color=ORN_D, lw=1.8, arrow="triangle",
           src="buoy", dst="onshore")

    # --- garis permukaan ----------------------------------------------
    d.seg((0.30, 1.62), (13.70, 1.62), BLUE_D, 1.8)

    # --- kartu zona air -------------------------------------------------
    d.rrect("zone_water", 0.30, 1.72, 13.40, 6.00, radius=0.16,
            fill=WATER, line=BLUE_D, lw=1.5, container=True)
    d.rrect("depthcol", 0.55, 1.95, 1.25, 5.50, radius=0.14,
            fill=BLUE_D, line=None, container=True)

    # --- tangga node sensor (x naik seiring y -> stub bebas tabrakan) ---
    sensors = [
        ("sensor5", "N5\n600 m", 2.30, 2.30),
        ("sensor2", "N2\n750 m", 4.35, 3.35),
        ("sensor1", "N1\n900 m", 6.40, 4.40),
        ("sensor3", "N3\n1100 m", 8.45, 5.45),
        ("sensor4", "N4\n1200 m", 10.50, 6.45),
    ]
    for nid, txt, x, y in sensors:
        d.rrect(nid, x, y, 1.60, 1.05, radius=0.16,
                fill="FFFFFF", line=TEAL_B, lw=1.8,
                text=txt, tsize=6.6, tcolor=TEAL_D, bold=True, pad=0.08)

    # label kedalaman di dalam kolom (putih di biru pekat)
    for y, lab in [(2.35, "0 m"), (2.825, "600 m"), (3.875, "750 m"),
                   (4.925, "900 m"), (5.975, "1100 m"), (6.975, "1200 m")]:
        d.label_at(1.175, y, lab, pt=6.0, bold=True,
                   color="FFFFFF", fill=BLUE_D)

    d.rrect(None, 6.35, 1.85, 2.10, 0.46, radius=0.12,
            fill=BLUE_D, line=None,
            text="KOLOM AIR", tsize=6.4, tcolor="FFFFFF", bold=True)

    # --- bus akustik ----------------------------------------------------
    BUS_X = 12.60
    for nid, _txt, x, y in sensors:
        cy = y + 0.525
        d.seg((x + 1.60, cy), (BUS_X, cy), TEAL_D, 1.5, "sysDash")
    d.seg((BUS_X, 2.825), (BUS_X, 6.975), TEAL_D, 1.7, "sysDash")
    d.edge([(BUS_X, 2.825), (BUS_X, 1.24)],
           color=TEAL_D, lw=1.6, dash="sysDash", arrow="triangle",
           dst="buoy")

    # --- legenda (3 baris: sampel kiri, label rata) ---------------------
    d.rect(None, 1.95, 6.42, 5.90, 1.22, fill="FFFFFF",
           line="DADCE0", lw=1.0)
    d.ellipse(None, 2.15, 6.53, 0.30, 0.30,
              fill="FFFFFF", line=TEAL_B, lw=1.6)
    d.label_at(3.85, 6.68, "Sensor + depth sensor", pt=6.0,
               bold=True, color=TEAL_D, fill="FFFFFF")
    d.seg((2.15, 7.04), (2.60, 7.04), TEAL_D, 1.5, "sysDash")
    d.label_at(3.75, 7.04, "Tautan akustik", pt=6.0,
               bold=True, color=TEAL_D, fill="FFFFFF")
    d.seg((2.15, 7.40), (2.60, 7.40), ORN_D, 1.8)
    d.label_at(3.75, 7.40, "Radio / satelit", pt=6.0,
               bold=True, color=ORN_D, fill="FFFFFF")
    return d


def fig12():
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
            text="SOURCE\nd = 900 m", tsize=7.0, tcolor=GRN_T, bold=True)
    d.rrect("relay", 4.60, 2.25, 2.60, 1.25, radius=0.16,
            fill=GRN_L, line=GRN_B, lw=1.8,
            text="RELAY\nd = 700 m", tsize=7.0, tcolor=GRN_T, bold=True)
    d.rrect(None, 1.15, 1.85, 3.30, 0.52, radius=0.12,
            fill=GRN_L, line=GRN_B, lw=1.1,
            text="greedy \u2192 lebih dangkal", tsize=6.4,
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
            text="VOID AREA\ntiada tetangga lebih dangkal",
            tsize=7.0, tcolor="FFFFFF", bold=True)

    d.rrect("failed", 9.75, 3.60, 2.60, 1.25, radius=0.16,
            fill="FFFFFF", line=RED_B, lw=1.8,
            text="N3\nd = 1000 m", tsize=7.0, tcolor=RED_T, bold=True)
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
            text=("DBR tidak memiliki mekanisme pemulihan void.\n"
                  "Paket terhenti pada node tanpa penerus valid."),
            tsize=6.8, tcolor=BLUE_D, bold=False, align="left",
            valign="center", pad=0.30)
    d.rect(None, 1.06, 5.83, 0.16, 1.39, fill=BLUE_D, line=None, lw=0)
    return d


def fig21():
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
            text="\u2605 DASF = kontribusi penelitian (depth-based + penanganan void)",
            tsize=7.4, tcolor=GOLD_TX, bold=True)
    d.label_at(7.00, 6.05, "4 kategori taksonomi \u2014 Bab 2 \u00a72.1",
               pt=6.4, bold=True, color="5F6368", fill="FFFFFF")
    return d


DIAGRAMS = [
    ("fig1_1_arsitektur_uwsn", fig11, 201, "UWSNArchitecture", "Bab 1.docx"),
    ("fig1_2_masalah_void", fig12, 202, "VoidProblemDBR", "Bab 1.docx"),
    ("fig2_1_taksonomi_routing", fig21, 203, "RoutingTaxonomy", "Bab 2.docx"),
]


# ---------------------------------------------------------------- injection
def is_target(p, names):
    x = p._p.xml
    if '<w:pict' in x and 'v:group' in x:
        return True
    return any(('wp:docPr' in x or 'docPr' in x) and nm in x for nm in names)


def inject(path, items):
    d = Document(path)
    names = [it[3] for it in items]
    targets = [p for p in d.paragraphs if is_target(p, names)]
    assert len(targets) == len(items), (path.name, len(targets), len(items))
    for p, (base, _fn, _id, _nm, _doc) in zip(targets, items):
        xml = (GAM / (base + ".xml")).read_text(encoding="utf-8").strip()
        newp = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        keep = OxmlElement("w:keepLines")
        pPr.append(keep)
        pPr.append(jc)
        newp.append(pPr)
        # w:drawing wajib berada di dalam w:r (sesuai spek Word); tanpa ini
        # sebagian versi Word me-reparasi dokumen saat dibuka pengguna.
        run = OxmlElement("w:r")
        run.append(ET.fromstring(xml))
        newp.append(run)
        p._p.addprevious(newp)
        p._p.getparent().remove(p._p)
    d.save(path)


# ---------------------------------------------------------------- main
def main():
    GAM.mkdir(parents=True, exist_ok=True)
    # bersihkan preview lama (VML-era) agar tidak membingungkan
    for old in GAM.glob("*_preview.png"):
        old.unlink()

    from geometry_audit import audit as geom_audit

    per_doc = {}
    for base, fn, doc_id, name, docname in DIAGRAMS:
        dg = fn()
        if not verify(dg, base):
            raise SystemExit("VALIDASI GAGAL: " + base)
        gissues = geom_audit(base, dg)
        if gissues:
            raise SystemExit("AUDIT GEOMETRI GAGAL: %s (%d isu)" % (base, len(gissues)))

        xml = to_drawingml(dg, doc_id=doc_id, name=name)
        (GAM / (base + ".xml")).write_text(xml, encoding="utf-8")
        render_png(dg, GAM / (base + ".png"), dpi=200)
        spec = {
            "name": dg.name,
            "canvas_cm": [dg.w, dg.h],
            "emitter": "DrawingML wps:wsp",
            "renderer": "PIL 200 dpi (same display list)",
            "ops": [
                {k: ([v.x, v.y, v.w, v.h] if hasattr(v, "t") else v)
                 for k, v in op.items()}
                for op in dg.ops
            ],
        }
        (GAM / (base + ".json")).write_text(
            json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        per_doc.setdefault(docname, []).append((base, fn, doc_id, name, docname))
        print("   tulis %s.xml (%d B) + .png + .json"
              % (base, len(xml.encode("utf-8"))))

    for docname, items in per_doc.items():
        inject(PER / docname, items)
        print("injected", docname, "->", len(items), "native DrawingML shapes")
    print("DONE")


if __name__ == "__main__":
    main()
