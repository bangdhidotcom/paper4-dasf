# -*- coding: utf-8 -*-
"""Round14: sisipkan 3.2.4 (Bab3) dan 4.6 + Tabel 4.11 + Gambar 4.5 (Bab4)
ke DOCX per-bab dan final, termasuk entri Daftar Tabel/Gambar + bookmark.

Tidak mengubah angka mana pun. Tidak menjalankan build_combined/polish_docx.
"""
import sys, zipfile, shutil, json, re
from pathlib import Path
from lxml import etree as E

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
def q(t): return "{%s}%s" % (W, t)

ROOT = Path(r"E:\paper-4\research")
SRC_BAB3 = ROOT / "draft/per_bab/Bab 3.docx"
SRC_BAB4 = ROOT / "draft/per_bab/Bab 4.docx"
SRC_FIN = ROOT / "draft/final/202310370311484_Bambang Adhi Nurbiyanto.docx"
WORK = ROOT / "draft/tools/_work/round14_pdr_energy"
STAGE = WORK / "stage"
FIGXML = ROOT / "draft/gambar/fig4_5_pdr_energy.xml"

BM_T411 = ("GDSFRef1028", "186")   # bookmark Tabel 4.11 (fin only)
BM_G45 = ("GDSFRef1029", "187")    # bookmark Gambar 4.5 (fin only)

# ---------------------------------------------------------------- helpers
def ptext(p): return "".join(t.text or "" for t in p.iter(q("t")))
def pstyle(p):
    st = p.find("./w:pPr/w:pStyle", NS)
    return st.get(q("val")) if st is not None else None

def el(tag, **attrs):
    e = E.Element(q(tag))
    for k, v in attrs.items():
        e.set(q(k), v)
    return e

def sub(parent, tag, **attrs):
    e = E.SubElement(parent, q(tag))
    for k, v in attrs.items():
        e.set(q(k), v)
    return e

def run(text, bold=False, italic=False):
    r = el("r")
    if bold or italic:
        rPr = sub(r, "rPr")
        if bold:
            sub(rPr, "b"); sub(rPr, "bCs")
        if italic:
            sub(rPr, "i"); sub(rPr, "iCs")
    t = sub(r, "t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return r

def rich_runs(text):
    """Split *italic* segments -> runs."""
    out = []
    for i, seg in enumerate(re.split(r"(\*[^*]+\*)", text)):
        if not seg:
            continue
        if seg.startswith("*") and seg.endswith("*") and len(seg) > 2:
            out.append(run(seg[1:-1], italic=True))
        else:
            out.append(run(seg))
    return out

def para(style=None, runs=None, jc=None, keep=False, firstline=None):
    p = el("p")
    pPr = sub(p, "pPr")
    if style:
        sub(pPr, "pStyle", val=style)
    if keep:
        sub(pPr, "keepLines")
    if firstline is not None:
        sub(pPr, "ind", firstLine=str(firstline))
    if jc:
        sub(pPr, "jc", val=jc)
    for r in (runs or []):
        p.append(r)
    return p

def heading(text, style):
    return para(style=style, runs=[run(text)], firstline=0)

def bookmark_wrap(p, name, bid):
    """Sisipkan bookmarkStart/End mengelilingi isi paragraf."""
    start = el("bookmarkStart", id=bid, name=name)
    end = el("bookmarkEnd", id=bid)
    pPr = p.find("w:pPr", NS)
    idx = 1 if pPr is not None else 0
    p.insert(idx, start)
    p.append(end)
    return p

def caption_tabel(bold_txt, rest_txt, bm=None):
    p = para(style="BodyText", jc="center")
    p.append(run(bold_txt, bold=True))
    p.append(run(rest_txt))
    if bm:
        bookmark_wrap(p, bm[0], bm[1])
    return p

def caption_gambar(text, bm=None):
    p = para(style="Caption", runs=[run(text)], keep=True, firstline=0)
    if bm:
        bookmark_wrap(p, bm[0], bm[1])
    return p

def tc(text):
    c = el("tc")
    tcPr = sub(c, "tcPr")
    b = sub(tcPr, "tcBorders")
    for side in ("top", "left", "bottom", "right"):
        sub(b, side, val="single", sz="4", color="000000")
    p = sub(c, "p")
    pPr = sub(p, "pPr")
    sub(pPr, "pStyle", val="Compact")
    sub(pPr, "spacing", line="240", lineRule="auto")
    sub(pPr, "ind", firstLine="0")
    p.append(run(text))
    return c

def tabel_411():
    header = ["Densitas", "Void", "\u0394PDR (pp)", "\u0394E per paket (J)"]
    rows = [
        ("SPARSE", "NO_VOID", "+8,1", "-0,76"),
        ("SPARSE", "SMALL_VOID", "+9,2", "-0,87"),
        ("SPARSE", "LARGE_VOID", "+10,6", "-1,51"),
        ("MEDIUM", "NO_VOID", "+1,2", "+0,01"),
        ("MEDIUM", "SMALL_VOID", "+4,6", "-0,43"),
        ("MEDIUM", "LARGE_VOID", "+5,7", "-0,75"),
        ("DENSE", "NO_VOID", "-1,1", "+0,18"),
        ("DENSE", "SMALL_VOID", "+1,0", "-0,09"),
        ("DENSE", "LARGE_VOID", "-0,5", "+0,03"),
    ]
    tbl = el("tbl")
    tblPr = sub(tbl, "tblPr")
    sub(tblPr, "tblStyle", val="Table")
    sub(tblPr, "tblW", type="pct", w="5000")
    sub(tblPr, "tblLayout", type="fixed")
    sub(tblPr, "tblLook", firstRow="1", lastRow="0", firstColumn="0",
        lastColumn="0", noHBand="0", noVBand="0", val="0020")
    grid = sub(tbl, "tblGrid")
    for wv in (1700, 2500, 1858, 1858):
        sub(grid, "gridCol", w=str(wv))
    tr = sub(tbl, "tr")
    trPr = sub(tr, "trPr")
    sub(trPr, "tblHeader", val="on")
    for h in header:
        tr.append(tc(h))
    for row in rows:
        tr2 = sub(tbl, "tr")
        for cell in row:
            tr2.append(tc(cell))
    return tbl

def figure_para():
    xml = FIGXML.read_text(encoding="utf-8").strip()
    p = el("p")
    pPr = sub(p, "pPr")
    sub(pPr, "keepLines")
    sub(pPr, "jc", val="center")
    r = sub(p, "r")
    r.append(E.fromstring(xml.encode("utf-8")))
    return p

def daftar_entry(bold_txt, rest_txt, pageref, cached="0"):
    p = el("p")
    pPr = sub(p, "pPr")
    tabs = sub(pPr, "tabs")
    sub(tabs, "tab", val="right", leader="dot", pos="7937")
    sub(pPr, "spacing", line="240", lineRule="auto")
    sub(pPr, "ind", firstLine="0")
    sub(pPr, "jc", val="left")
    p.append(run(bold_txt, bold=True))
    p.append(run(rest_txt))
    r = sub(p, "r"); sub(r, "tab")
    r = sub(p, "r"); sub(r, "fldChar", fldCharType="begin")
    r = sub(p, "r")
    it = sub(r, "instrText")
    it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    it.text = " PAGEREF %s \\h" % pageref
    r = sub(p, "r"); sub(r, "fldChar", fldCharType="separate")
    r = sub(p, "r")
    rPr = sub(r, "rPr"); sub(rPr, "noProof")
    t = sub(r, "t"); t.text = cached
    r = sub(p, "r"); sub(r, "fldChar", fldCharType="end")
    return p

# ---------------------------------------------------------------- anchors
def find_heading(body, text, style):
    hits = [p for p in body.findall("w:p", NS)
            if pstyle(p) == style and ptext(p).strip() == text]
    if len(hits) != 1:
        raise SystemExit("ANCHOR heading %r style=%s -> %d hit" % (text, style, len(hits)))
    return hits[0]

def before_bookmarks(el_):
    """Geser anchor mundur melewati bookmarkStart/End pendahulunya."""
    prev = el_.getprevious()
    while prev is not None and prev.tag in (q("bookmarkStart"), q("bookmarkEnd")):
        el_ = prev
        prev = el_.getprevious()
    return el_

def style_after_heading(body, text, style):
    h = find_heading(body, text, style)
    nxt = h.getnext()
    while nxt is not None and nxt.tag != q("p"):
        nxt = nxt.getnext()
    return pstyle(nxt) or "BodyText"

# ---------------------------------------------------------------- isi
def isi_bab3(style_body):
    return [
        heading("3.2.4 Topologi Generalisasi", "Heading3"),
        para(style=style_body, runs=rich_runs(
            "Selain matriks utama pada Subbab 3.2.3, penelitian ini menyiapkan "
            "satu topologi generalisasi pada *harness* yang sama untuk menguji "
            "keberluasaan hasil di luar kombinasi jangkauan transmisi dan radius "
            "*void* yang dipakai pada matriks utama. Variasi yang diuji meliputi "
            "jangkauan transmisi pada 150 m, 250 m, dan 350 m serta radius *void* "
            "pada 0 m, 60 m, 80 m, 150 m, dan 200 m, dijalankan pada ketiga tingkat "
            "densitas pada Subbab 3.2.1. Uji generalisasi terdiri atas 18 kondisi "
            "dengan 2 protokol (GDSF dan DBR) serta 3 *seed* per kondisi sehingga "
            "total 108 *run*. Logika routing GDSF dan DBR serta model lapisan fisik "
            "(*PHY*) tidak diubah, hanya dua parameter pada *harness* yang "
            "disesuaikan. Rancangan, hasil, dan batas klaim uji ini diuraikan pada "
            "Subbab 4.5.1.")),
    ]

D = "\u0394"
def isi_bab4(fin):
    bm_t = BM_T411 if fin else None
    bm_g = BM_G45 if fin else None
    return [
        heading("4.6 Pertukaran PDR dan Energi", "Heading2"),
        para(style="BodyText", runs=[run(
            "Pada matriks utama, pertukaran antara rasio paket berhasil diterima "
            "(PDR) dan energi per paket terkirim dapat dibaca langsung dari selisih "
            "GDSF terhadap DBR pada sembilan skenario. Tabel 4.11 menyajikan " + D +
            "PDR dan " + D + "E untuk kesembilan skenario tersebut. Nilai " + D +
            "PDR diambil dari Tabel 4.10, sedangkan nilai " + D + "E dihitung dari "
            "rata-rata energi per paket terkirim pada Tabel 4.1 sampai Tabel 4.9 "
            "sehingga subbab ini tidak menambah pengukuran baru.")]),
        caption_tabel("Tabel 4.11.",
                      " Selisih PDR dan energi per paket terkirim GDSF terhadap DBR "
                      "pada sembilan skenario matriks utama.", bm_t),
        tabel_411(),
        para(style="BodyText", runs=[run(
            "Enam dari sembilan skenario berada pada zona yang menguntungkan GDSF "
            "pada kedua metrik, yaitu SPARSE pada ketiga tipe void, MEDIUM pada "
            "SMALL_VOID dan LARGE_VOID, serta DENSE pada SMALL_VOID. Pada zona "
            "tersebut " + D + "PDR berkisar dari +1,0 sampai +10,6 pp dengan "
            "penghematan energi dari 0,09 sampai 1,51 J per paket terkirim. "
            "Skenario MEDIUM/NO_VOID meningkat pada PDR sebesar +1,2 pp dengan "
            "energi hampir setara, yaitu +0,01 J, sedangkan dua skenario DENSE, "
            "yaitu NO_VOID dan LARGE_VOID, sedikit menurun pada PDR sekaligus "
            "sedikit meningkat pada energi.")]),
        figure_para(),
        caption_gambar("Gambar 4.5 Pertukaran PDR dan Energi per Skenario", bm_g),
        para(style="BodyText", runs=[run(
            "Gambar 4.5 memetakan kesembilan titik tersebut pada satu bidang dengan "
            "garis nol pada kedua sumbu. Enam titik berada di sisi kanan garis nol "
            + D + "PDR dan di bawah garis nol " + D + "E, yang berarti GDSF "
            "sekaligus meningkatkan PDR dan menurunkan energi per paket terkirim. "
            "Selisih energi terbesar terjadi pada SPARSE/LARGE_VOID, yaitu -1,51 J "
            "bersama " + D + "PDR +10,6 pp. Dua titik DENSE berada di sisi yang "
            "kurang menguntungkan dengan selisih kecil, yaitu -1,1 pp dengan "
            "+0,18 J pada NO_VOID dan -0,5 pp dengan +0,03 J pada LARGE_VOID.")]),
        para(style="BodyText", runs=[run(
            "Pola tersebut sejalan dengan pembacaan pada Subbab 4.4 bahwa "
            "keunggulan efisiensi GDSF kuat pada SPARSE dan tidak konsisten pada "
            "MEDIUM serta DENSE. Pada uji generalisasi, arah yang sama terlihat "
            "pada energi agregat 18 kondisi, yaitu 5,956 J untuk GDSF berbanding "
            "6,953 J untuk DBR sebagaimana dibahas pada Subbab 4.5.2. Karena "
            "dihitung dari rata-rata tabel yang sama, Tabel 4.11 dan Gambar 4.5 "
            "bersifat deskriptif dan tidak menambah klaim signifikansi di luar "
            "syarat K5 pada Subbab 4.4.")]),
    ]

# ---------------------------------------------------------------- patch
def load_docx(path):
    with zipfile.ZipFile(path) as z:
        data = {i.filename: z.read(i.filename) for i in z.infolist()}
        infos = z.infolist()
    root = E.fromstring(data["word/document.xml"])
    return root, data, infos

def save_docx(path, root, data, infos):
    data["word/document.xml"] = E.tostring(root, encoding="UTF-8",
                                           xml_declaration=True, standalone=True)
    tmp = path.with_suffix(".patch.docx")
    with zipfile.ZipFile(tmp, "w") as out:
        for info in infos:
            out.writestr(info, data[info.filename])
    tmp.replace(path)

def assert_unique(body, needle, label):
    n = len(body.findall(".//w:p", NS)) and sum(
        1 for p in body.findall(".//w:p", NS) if needle in ptext(p))
    if n != 1:
        raise SystemExit("ASSERT %s: %r ditemukan %d kali" % (label, needle, n))

def patch_bab3(path, fin):
    root, data, infos = load_docx(path)
    body = root.find(".//w:body", NS)
    if any("3.2.4 Topologi Generalisasi" in ptext(p) for p in body.findall("w:p", NS)):
        print("  SKIP (sudah ada) 3.2.4 di", path.name); return
    style_body = style_after_heading(body, "3.2.3 Matriks Eksperimen Akhir", "Heading3")
    anchor = before_bookmarks(find_heading(body, "3.3 Spesifikasi Protokol GDSF", "Heading2"))
    for e in isi_bab3(style_body):
        anchor.addprevious(e)
    save_docx(path, root, data, infos)
    print("  OK 3.2.4 (body style=%s) -> %s" % (style_body, path.name))

def patch_bab4(path, fin):
    root, data, infos = load_docx(path)
    body = root.find(".//w:body", NS)
    if any("4.6 Pertukaran PDR dan Energi" in ptext(p) for p in body.findall("w:p", NS)):
        print("  SKIP (sudah ada) 4.6 di", path.name); return
    if fin:
        x = E.tostring(root, encoding="unicode")
        for nm, _ in (BM_T411, BM_G45):
            if nm in x:
                raise SystemExit("bookmark %s sudah dipakai" % nm)
        anchor = before_bookmarks(find_heading(body, "BAB V KESIMPULAN DAN SARAN", "Heading1"))
    else:
        anchor = body.find("w:sectPr", NS)
        if anchor is None:
            raise SystemExit("sectPr tidak ada di " + path.name)
    for e in isi_bab4(fin):
        anchor.addprevious(e)
    # entri daftar (hanya final)
    if fin:
        g = [p for p in body.findall("w:p", NS)
             if ptext(p).strip().startswith("Gambar 4.4 Selisih")
             and p.find(".//w:fldChar", NS) is not None]
        t = [p for p in body.findall("w:p", NS)
             if ptext(p).strip().startswith("Tabel 4.10. Perbandingan")
             and p.find(".//w:fldChar", NS) is not None]
        if len(g) != 1 or len(t) != 1:
            raise SystemExit("entri daftar tidak unik: g=%d t=%d" % (len(g), len(t)))
        g[0].addnext(daftar_entry(
            "Gambar 4.5 ", "Pertukaran PDR dan Energi per Skenario", BM_G45[0]))
        t[0].addnext(daftar_entry(
            "Tabel 4.11.", " Selisih PDR dan energi per paket terkirim GDSF terhadap "
            "DBR pada sembilan skenario matriks utama.", BM_T411[0]))
    save_docx(path, root, data, infos)
    print("  OK 4.6+Tabel4.11+Gambar4.5%s -> %s" % ("+daftar" if fin else "", path.name))

def main():
    STAGE.mkdir(parents=True, exist_ok=True)
    (STAGE / "per_bab").mkdir(exist_ok=True)
    (STAGE / "final").mkdir(exist_ok=True)
    pairs = [
        (SRC_BAB3, STAGE / "per_bab" / "Bab 3.docx", False),
        (SRC_BAB4, STAGE / "per_bab" / "Bab 4.docx", False),
        (SRC_FIN, STAGE / "final" / SRC_FIN.name, True),
    ]
    for src, dst, _ in pairs:
        if not dst.exists():          # jangan timpa stager yang sudah ter-patch
            shutil.copy2(src, dst)
    # Bab 3: per-bab + final. Bab 4: per-bab + final.
    patch_bab3(STAGE / "per_bab" / "Bab 3.docx", False)
    patch_bab4(STAGE / "per_bab" / "Bab 4.docx", False)
    patch_bab3(STAGE / "final" / SRC_FIN.name, True)
    patch_bab4(STAGE / "final" / SRC_FIN.name, True)
    print("SELESAI")

if __name__ == "__main__":
    main()
