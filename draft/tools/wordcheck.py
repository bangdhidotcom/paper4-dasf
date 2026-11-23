import sys
from pathlib import Path
import fitz
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = Path(r"E:\paper-4\research\draft\tools\_work")

PAL = {
    (244, 248, 254): ".", (227, 240, 250): ",", (205, 228, 243): ":",
    (169, 205, 230): ";", (213, 245, 236): "S", (253, 235, 208): "B",
    (216, 245, 228): "G", (250, 219, 216): "V", (238, 241, 245): "n",
    (242, 246, 254): "p", (255, 249, 231): "Y", (42, 95, 212): "R",
    (34, 48, 76): "K", (192, 57, 43): "X", (146, 43, 33): "x",
    (126, 110, 9): "y", (255, 255, 255): " ", (0, 0, 0): "#",
}


def near(px):
    return min(PAL.items(),
               key=lambda kv: sum((a - b) ** 2 for a, b in zip(kv[0], px)))[1]


for pdf in sorted(OUT.glob("bab*.pdf")):
    doc = fitz.open(pdf)
    print("\n=========", pdf.name, "pages", len(doc))
    for pi, page in enumerate(doc):
        pix = page.get_pixmap(dpi=110, alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        colored = sum(1 for px in im.resize((160, 220)).getdata()
                      if max(px) - min(px) > 28)
        if colored < 900:
            continue
        print("\n--- PAGE", pi + 1, "colored", colored)
        crop = im.crop((int(im.width * 0.19), int(im.height * 0.06),
                        int(im.width * 0.90), int(im.height * 0.62)))
        sm = crop.resize((100, 34))
        for y in range(sm.height):
            print("".join(near(sm.getpixel((x, y))) for x in range(sm.width)))
