# -*- coding: utf-8 -*-
"""Library bersama untuk membangun figur baru (Bab 3 & Bab 4) di atas engine
yang sudah terbukti: uml_core (display list) -> uml_drawml (DrawingML shape Word)
-> uml_png (PNG) -> uml_validate + geometry_audit -> injeksi DOCX -> Word PDF.

Aturan pakai (WAJIB diikuti):
  * Kanvas 14,0 cm lebar (area teks UMM). Tinggi bebas 6,5 - 9,5 cm.
  * Semua figur = shape Word editabel (wps:wsp), output ganda .xml + .png + .json.
  * JANGAN menyentuh diagram_studio_v2.py (dipakai Bab 1/2) -- tulis file baru.
  * Angka diambil apa adanya dari sumber; JANGAN menghitung ulang statistik.
  * Verifikasi akhir SELALU Word COM -> PDF -> ekstraksi teks/PIL.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))           # geometry_audit
sys.path.insert(0, str(HERE / "jump2"))  # uml_core / uml_drawml / uml_png
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

from uml_core import Diagram, C                      # noqa: E402
from uml_drawml import to_drawingml                  # noqa: E402
from uml_png import render_png                       # noqa: E402
from uml_validate import validate, report_text_fit   # noqa: E402

from docx import Document                            # noqa: E402
from docx.oxml import OxmlElement                    # noqa: E402
from docx.oxml.ns import qn                          # noqa: E402
from lxml import etree as ET                         # noqa: E402

ROOT = Path(r"E:\paper-4\research")
GAM = ROOT / "draft" / "gambar"
PER = ROOT / "draft" / "per_bab"
WORK = HERE / "_work"
TOOLS = HERE

WPM = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"

# palet Material v3 (konsisten dengan Bab 1/2)
PAPER = "FAFCFE"
PANEL = "F2F6FE"
INK = "202124"
MUTED = "5F6368"
LINK = "80868B"
BLUE_D = "174EA6"
BLUE_M = "1A73E8"
BLUE_L = "E8F0FE"
RED_B = "D93025"
RED_L = "FCE8E6"
GRN_D = "0B6E33"
GRN_M = "188038"
GRN_L = "E6F4EA"
PUR_D = "6A1B9A"
PUR_L = "F3E8FD"
ORN_D = "8A4B00"
ORN_L = "FEF7E0"
GOLD = "D4AC0D"
GOLD_BG = "FEF9E7"
GOLD_TX = "7D6608"
# warna 4 protokol (dipakai konsisten di SEMUA grafik Bab 4)
PROTO = [
    ("DBR", "1A73E8", "E8F0FE"),     # (nama, aksen, tint)
    ("EEDBR", "6A1B9A", "F3E8FD"),
    ("VBF", "8A4B00", "FEF7E0"),
    ("DASF", "0B6E33", "E6F4EA"),
]


# ------------------------------------------------------------------ validate
def _contrast(a, b):
    """WCAG contrast ratio antara dua warna hex."""
    def lum(h):
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
             for c in rgb]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check_contrast(dg):
    bad = []
    texts = [o for o in dg.ops if o["k"] == "text"]
    shapes = [o for o in dg.ops if o["k"] == "shape"]
    for t in texts:
        b = t.get("box")
        if b is None:
            continue
        for s in shapes:
            sb = s["box"]
            if (abs(sb.x - b.x) < 1e-6 and abs(sb.y - b.y) < 1e-6
                    and abs(sb.w - b.w) < 1e-6 and abs(sb.h - b.h) < 1e-6
                    and s.get("fill")):
                cr = _contrast(s["fill"], t["color"])
                if cr < 4.5:
                    bad.append((t["lines"][0][:26], s["fill"], t["color"], round(cr, 2)))
                break
    return bad


def verify(dg, name, allow_edge_crossings=True):
    print("=" * 70)
    print("%s | canvas %.2f x %.2f cm | nodes=%d edges=%d ops=%d"
          % (name, dg.w, dg.h, len(dg.nodes), len(dg.edges), len(dg.ops)))
    tf = report_text_fit(dg)
    probs, warns = validate(dg, verbose=True,
                            allow_edge_crossings=allow_edge_crossings)
    cr = check_contrast(dg)
    for c in cr:
        print("   CONTRAST", c)
    ok = not tf and not probs and not cr
    print("   >> %s | textfit=%d structural=%d contrast=%d"
          % ("PASS" if ok else "GAGAL", len(tf), len(probs), len(cr)))
    return ok


# -------------------------------------------------------------------- emit
def emit(dg, base, doc_id, name):
    """Tulis base.xml (DrawingML), base.png (200 dpi), base.json (ops)."""
    from geometry_audit import audit as geom_audit
    issues = geom_audit(base, dg)
    if issues:
        print("AUDIT GAGAL %s (%d isu):" % (base, len(issues)))
        for i in issues[:20]:
            print("   ", i)
        raise SystemExit(1)
    GAM.mkdir(parents=True, exist_ok=True)
    xml = to_drawingml(dg, doc_id=doc_id, name=name)
    (GAM / (base + ".xml")).write_text(xml, encoding="utf-8")
    render_png(dg, GAM / (base + ".png"), dpi=200)
    spec = {
        "name": dg.name,
        "canvas_cm": [dg.w, dg.h],
        "emitter": "DrawingML wps:wsp",
        "renderer": "PIL 200 dpi (same display list)",
        "ops": [{k: ([v.x, v.y, v.w, v.h] if hasattr(v, "t") else v)
                 for k, v in op.items()} for op in dg.ops],
    }
    (GAM / (base + ".json")).write_text(
        json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print("   tulis %s.xml (%d B) + .png + .json  [audit 0 isu]"
          % (base, len(xml.encode("utf-8"))))
    return xml


# ------------------------------------------------------------------ inject
def _para_pPr(center=True):
    pPr = OxmlElement("w:pPr")
    keep = OxmlElement("w:keepLines")
    pPr.append(keep)
    if center:
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        pPr.append(jc)
    return pPr


def _caption_para(text):
    """Caption persis format Bab 1: Caption + ind firstLine=0 + jc center."""
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    st = OxmlElement("w:pStyle")
    st.set(qn("w:val"), "Caption")
    pPr.append(st)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:firstLine"), "0")
    pPr.append(ind)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    pPr.append(jc)
    p.append(pPr)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    p.append(r)
    return p


def _ptext(p):
    return "".join(n.text or "" for n in p._p.iter(qn("w:t")))


def inject_figure(docx_path, base, caption, anchor=None, name=None):
    """Sisipkan figur setelah paragraf `anchor` (kata kunci teks).

    Idempoten: jika figur sudah ada (dikenali dari wp:docPr name=...) maka
    drawing-nya DIPERBARUI (untuk iterasi desain) dan caption tidak diduplikasi.
    """
    xml = (GAM / (base + ".xml")).read_text(encoding="utf-8").strip()
    d = Document(str(docx_path))
    if name is None:
        name = base

    # ---- 1. sudah ada? -> refresh drawing saja
    for p in d.paragraphs:
        if ('name="%s"' % name) in p._p.xml:
            new_draw = ET.fromstring(xml)
            # Find the w:drawing element regardless of where it is
            found = False
            for elem in p._p.iter():
                if 'drawing' in elem.tag:
                    elem.getparent().replace(elem, new_draw)
                    found = True
                    break
            if not found:
                # Fallback to run replacement
                for r in p.runs:
                    old = r._r.find(qn("w:drawing"))
                    if old is not None:
                        r._r.replace(old, new_draw)
                        found = True
                        break
            
            if not found:
                raise SystemExit("paragraf penanda %s tanpa w:drawing" % name)
            
            _ensure_caption(d, caption, after=p)
            d.save(str(docx_path))
            print("   refresh figur %s di %s" % (base, Path(docx_path).name))
            return True

    # ---- 2. cari anchor
    target = None
    if anchor:
        for p in d.paragraphs:
            if anchor in (_ptext(p) or ""):
                target = p
                break
        if target is None:
            raise SystemExit(
                "ANCHOR TIDAK DITEMUKAN di %s: %r" % (Path(docx_path).name, anchor))

    # ---- 3. bangun paragraf gambar (w:drawing WAJIB di dalam w:r)
    dp = OxmlElement("w:p")
    dp.append(_para_pPr(center=True))
    run = OxmlElement("w:r")
    run.append(ET.fromstring(xml))
    dp.append(run)

    if target is None:                      # tanpa anchor -> sisipkan sebelum sectPr
        body = d.element.body
        sect = body.find(qn("w:sectPr"))
        if sect is not None:
            sect.addprevious(dp)
        else:
            body.append(dp)
    else:
        target._p.addnext(dp)

    _ensure_caption(d, caption, after=None, drawing_para=dp)
    d.save(str(docx_path))
    print("   sisip %s + caption ke %s" % (base, Path(docx_path).name))
    return True


def _ensure_caption(d, caption, after=None, drawing_para=None):
    if any((_ptext(p) or "").strip() == caption for p in d.paragraphs):
        return
    cp = _caption_para(caption)
    if drawing_para is not None:
        drawing_para.addnext(cp)
    elif after is not None:
        after._p.addnext(cp)


def has_figure(docx_path, name):
    x = Document(str(docx_path)).element.xml
    return ('name="%s"' % name) in x


# ------------------------------------------------------------------ Word QA
_LOCK = WORK / ".word.lock"
_LOCK_STALE = 240          # detik: proses pemilik dianggap sudah mati


def _acquire(timeout=300):
    """Kunci sederhana: hanya SATU proses yang boleh memakai Word COM."""
    import random
    WORK.mkdir(parents=True, exist_ok=True)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            fd = os.open(_LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            return True
        except FileExistsError:
            try:
                age = time.time() - os.path.getmtime(_LOCK)
            except OSError:
                continue
            if age > _LOCK_STALE:
                try:
                    _LOCK.unlink()
                except OSError:
                    pass
                continue
            time.sleep(1.5 + random.random())
    return False


def _release():
    try:
        _LOCK.unlink()
    except OSError:
        pass


def kill_word():
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-Process WINWORD -ErrorAction SilentlyContinue | "
                    "Stop-Process -Force"],
                   check=False, capture_output=True)
    time.sleep(1.0)


def to_pdf(docx_path, pdf_path, tries=3):
    """Word COM -> PDF. Dikunci agar proses lain tidak saling membunuh Word."""
    pdf_path = Path(pdf_path)
    got = _acquire()
    if not got:
        print("   to_pdf: menunggu kunci Word lewat %s" % pdf_path.name)
        got = _acquire()
    try:
        for k in range(tries):
            kill_word()
            if pdf_path.exists():
                pdf_path.unlink()
            r = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                 "-File", str(TOOLS / "word_to_pdf.ps1"),
                 "-Doc", str(docx_path), "-Pdf", str(pdf_path)],
                check=False, capture_output=True, text=True)
            ok = pdf_path.exists()
            kill_word()
            if ok:
                return True
            print("   to_pdf percobaan %d gagal: %s"
                  % (k + 1, ((r.stderr or "") + (r.stdout or ""))[:240]))
        return False
    finally:
        _release()


def pdf_page_text(pdf_path, page_index=0):
    import fitz
    with fitz.open(str(pdf_path)) as d:
        idx = min(page_index, d.page_count - 1)
        return d[idx].get_text(), idx, d.page_count


def find_page_with(pdf_path, needle):
    import fitz
    with fitz.open(str(pdf_path)) as d:
        for i in range(d.page_count):
            if needle in d[i].get_text():
                return i
    return 0


def check_strings(text, must_one_line, must_absent):
    """Kembalikan daftar masalah: teks hilang / terpotong."""
    bad = []
    flat = text.replace("\n", "").replace(" ", "")
    for s in must_one_line:
        if s.replace(" ", "") not in flat:
            bad.append("HILANG: %s" % s)
        elif s not in text:
            bad.append("TERPOTONG (wrap): %s" % s)
    for s in must_absent:
        if s in text:
            bad.append("SEHARUSNYA TIDAK ADA: %s" % s)
    return bad


def token_report(docx_path, names):
    x = zipfile_read(docx_path, "word/document.xml")
    print("   TOKEN %s | drawing=%d dlm_w:r=%d r:embed=%d wrap_square=%d "
          "noWrap=%d firstLine0=%d"
          % (Path(docx_path).name, x.count("<w:drawing"),
             x.count("<w:r><w:drawing"), x.count("r:embed"),
             x.count('wrap="square"'), x.count("noWrap"),
             x.count('w:firstLine="0"')))
    for n in names:
        print("      %-28s -> %s" % (n, ('name="%s"' % n) in x))
    return x


def zipfile_read(path, part):
    import zipfile
    with zipfile.ZipFile(path) as z:
        return z.read(part).decode("utf-8")
