# -*- coding: utf-8 -*-
"""QA round14 v2: DOCX (pronomina/titik koma/label/kehadiran) + fitz PDF
(kehadiran per berkas, attached caption, konsistensi nomor TOC/daftar) + PNG."""
import re, json, sys
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
ROOT = Path(r"E:\paper-4\research")
STAGE = ROOT / "draft/tools/_work/round14_pdr_energy/stage"
OUT = ROOT / "draft/tools/_work/round14_qa"
OUT.mkdir(parents=True, exist_ok=True)
FIN = list((STAGE / "final").glob("*.docx"))[0]
FINPDF = list((STAGE / "final").glob("*.pdf"))[0]
CASES = [
    (STAGE / "per_bab" / "Bab 3.docx", STAGE / "per_bab" / "Bab 3.pdf",
     ["3.2.4 Topologi Generalisasi", "Subbab 4.5.1"]),
    (STAGE / "per_bab" / "Bab 4.docx", STAGE / "per_bab" / "Bab 4.pdf",
     ["4.6 Pertukaran PDR dan Energi", "Tabel 4.11.",
      "Gambar 4.5 Pertukaran PDR dan Energi per Skenario"]),
    (FIN, FINPDF,
     ["3.2.4 Topologi Generalisasi", "4.6 Pertukaran PDR dan Energi",
      "Tabel 4.11.", "Gambar 4.5 Pertukaran PDR dan Energi per Skenario",
      "DASFRef1028", "DASFRef1029"]),
]
PRON = re.compile(r"\b(aku|saya|kami|kita)\b", re.I)
LEADIN = {"catatan batas statistik", "penting", "catatan", "perhatian", "note"}
masalah = []

def para_text(p):
    return "".join(t.text or "" for t in
                   p.xpath(".//w:t[not(ancestor::w:txbxContent)]", namespaces=NS))

def is_bold_only(p):
    runs = p.xpath(".//w:r[w:t]", namespaces=NS)
    return bool(runs) and all(
        r.find("w:rPr", NS) is not None and r.find("w:rPr", NS).find("w:b", NS) is not None
        for r in runs)

# ---------------- DOCX
for dx, _pdf, needles in CASES:
    with ZipFile(dx) as z:
        x = z.read("word/document.xml").decode("utf-8")
        root = E.fromstring(x.encode("utf-8"))
    for nd in needles:
        if nd not in x:
            masalah.append("%s: %r HILANG" % (dx.name, nd))
    paras = root.find("w:body", NS).findall("w:p", NS)
    for i, p in enumerate(paras):
        t = para_text(p).strip()
        if not t:
            continue
        if PRON.search(t):
            masalah.append("%s pron p%d: %s" % (dx.name, i, t[:80]))
        if ";" in t and not any(k in t for k in ("double ", "std::", "Uniform(", "d_sink")):
            masalah.append("%s semi p%d: %s" % (dx.name, i, t[:80]))
        if t.lower() in LEADIN and is_bold_only(p):
            masalah.append("%s leadin p%d: %r" % (dx.name, i, t))

# ---------------- PDF
import fitz
for dx, pdf, needles in CASES:
    doc = fitz.open(str(pdf))
    texts = [doc[i].get_text() for i in range(doc.page_count)]
    low = [t.lower() for t in texts]
    # kehadiran
    for nd in needles:
        if nd.startswith("DASFRef"):
            continue
        pages = [i + 1 for i, t in enumerate(low) if nd.lower() in t]
        if not pages:
            masalah.append("%s PDF: %r TIDAK ADA" % (pdf.name, nd))
        print("%-14s %-55s pages=%s" % (pdf.name[:13], nd[:55], pages))
    # titik koma: hanya halaman kode (Bab3 hlm5/7/8, final hlm31/33/34)
    CODE_PAGES = {5, 7, 8} if "Bab 3" in pdf.name else ({31, 33, 34} if pdf.name == FINPDF.name else set())
    for i, t in enumerate(texts):
        if ";" in t:
            if (i + 1) not in CODE_PAGES:
                for line in t.splitlines():
                    if ";" in line:
                        masalah.append("%s semi hlm%d (bukan halaman kode): %s"
                                       % (pdf.name, i + 1, line[:80]))
    # pronomina: final = kecualikan kata pengantar (hlm1-6)
    for i, t in enumerate(texts):
        m = PRON.search(t)
        if m:
            if pdf.name == FINPDF.name and i + 1 <= 6:
                continue  # kata pengantar / lembar persetujuan
            ctx = t[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")
            masalah.append("%s pron hlm%d: ...%s..." % (pdf.name, i + 1, ctx))
    # attached: caption & isi di halaman sama (pakai kemunculan BODY, bukan daftar)
    if "Tabel 4.11." in "\n".join(texts):
        caps = [i for i, t in enumerate(texts) if "Tabel 4.11." in t]
        isi = [i for i, t in enumerate(texts) if "SMALL_VOID" in t and "-1,51" in t]
        if not isi:
            masalah.append("%s: isi Tabel 4.11 tidak ada" % pdf.name)
        elif caps[-1] != isi[0]:
            masalah.append("%s: caption Tabel4.11 hlm%d != isi hlm%d"
                           % (pdf.name, caps[-1] + 1, isi[0] + 1))
        else:
            print("   Tabel 4.11 attached hlm%d" % (caps[-1] + 1))
    if "Gambar 4.5 Pertukaran" in "\n".join(texts):
        caps = [i for i, t in enumerate(texts) if "Gambar 4.5 Pertukaran" in t]
        isi = [i for i, t in enumerate(texts) if "kanan-bawah" in t.lower()]
        if not isi:
            masalah.append("%s: isi Gambar 4.5 tidak ada" % pdf.name)
        elif caps[-1] != isi[0]:
            masalah.append("%s: caption Gambar4.5 hlm%d != isi hlm%d"
                           % (pdf.name, caps[-1] + 1, isi[0] + 1))
        else:
            print("   Gambar 4.5 attached hlm%d" % (caps[-1] + 1))
    doc.close()

# ---------------- konsistensi nomor TOC/daftar final (offset cetak)
doc = fitz.open(str(FINPDF))
texts = [doc[i].get_text() for i in range(doc.page_count)]
def actual(nd):
    low = nd.lower()
    return [i + 1 for i, t in enumerate(texts) if low in t.lower()]
toc = {}
for i in range(4, 11):
    for line in texts[i].splitlines():
        m = re.match(r"^(.*?)\s*\.{3,}\s*(\d+)$", line.strip())
        if m:
            toc[m.group(1).strip()] = int(m.group(2))
daftar = {}
for i in range(7, 13):
    for line in texts[i].splitlines():
        m = re.match(r"^(Gambar [\d.]+ .*?|Tabel [\d.]+\. .*?)\s*\.{3,}\s*(\d+)$", line.strip())
        if m:
            daftar[m.group(1).strip()] = int(m.group(2))
offsets = {}
def collect(d, label):
    for key, pg in d.items():
        if not (re.match(r"^\d", key) or key.startswith("BAB") or
                key.startswith("Gambar") or key.startswith("Tabel")):
            continue
        body = [h for h in actual(key) if h > 11]
        if not body:
            masalah.append("%s: %r tidak ada body-nya" % (label, key))
            continue
        diff = min(abs(pg - h) for h in body)
        if diff != 0:
            offsets.setdefault(diff, []).append((label, key, pg, body))
collect(toc, "TOC")
collect(daftar, "DAFTAR")
doc.close()
# offset halaman cetak yang lazim = 1 (sampul tanpa nomor). Deviasi >1 = salah.
for diff, items in sorted(offsets.items()):
    if diff > 1:
        for it in items:
            masalah.append("NOMOR SALAH %s: %r toc=%s actual=%s" % it)
    else:
        print("offset halaman %d menyalahi %d entri (lazim: selisih cetak vs indeks PDF = 1)"
              % (diff, len(items)))
print("TOC entries=%d, daftar entries=%d" % (len(toc), len(daftar)))

# ---------------- PNG
def png(pdf, idx, name):
    d = fitz.open(str(pdf))
    d[idx].get_pixmap(dpi=110).save(str(OUT / name))
    d.close()
    print("PNG", name, "hlm", idx + 1)

def body_page(pdf, nd, minpage=11):
    d = fitz.open(str(pdf))
    hits = [i for i in range(d.page_count)
            if nd.lower() in d[i].get_text().lower() and i + 1 > minpage]
    d.close()
    return hits[0] if hits else None

jobs = [
    (STAGE / "per_bab" / "Bab 3.pdf",
     body_page(STAGE / "per_bab" / "Bab 3.pdf", "3.2.4 Topologi Generalisasi", 0),
     "bab3_324.png"),
    (STAGE / "per_bab" / "Bab 4.pdf",
     body_page(STAGE / "per_bab" / "Bab 4.pdf", "Tabel 4.11.", 0), "bab4_t411.png"),
    (STAGE / "per_bab" / "Bab 4.pdf",
     body_page(STAGE / "per_bab" / "Bab 4.pdf", "Gambar 4.5 Pertukaran", 0), "bab4_g45.png"),
    (FINPDF, body_page(FINPDF, "3.2.4 Topologi Generalisasi"), "fin_324.png"),
    (FINPDF, body_page(FINPDF, "Tabel 4.11."), "fin_t411.png"),
    (FINPDF, body_page(FINPDF, "Gambar 4.5 Pertukaran"), "fin_g45.png"),
]
for pdf, idx, nm in jobs:
    if idx is None:
        masalah.append("PNG gagal, halaman %s tidak ketemu: %s" % (nm, pdf.name))
    else:
        png(pdf, idx, nm)
# halaman daftar
d = fitz.open(str(FINPDF))
for nd, nm in [("DAFTAR GAMBAR", "fin_daftar_gambar.png"),
               ("DAFTAR TABEL", "fin_daftar_tabel.png")]:
    pg = next(i for i in range(d.page_count) if nd in d[i].get_text())
    d[pg].get_pixmap(dpi=110).save(str(OUT / nm))
    print("PNG", nm, "hlm", pg + 1)
d.close()

print("\n=== MASALAH: %d ===" % len(masalah))
for m in masalah:
    print(" -", m)
