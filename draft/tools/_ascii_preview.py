import sys
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PAL = {
    (244, 248, 254): ".", (227, 240, 250): ",", (205, 228, 243): ":",
    (169, 205, 230): ";", (213, 245, 236): "S", (253, 235, 208): "B",
    (216, 245, 228): "G", (250, 219, 216): "V", (238, 241, 245): "n",
    (242, 246, 254): "p", (255, 249, 231): "Y", (42, 95, 212): "R",
    (34, 48, 76): "K", (192, 57, 43): "X", (146, 43, 33): "x",
    (126, 110, 9): "y", (255, 255, 255): " ",
}


def near(px):
    return min(PAL.items(),
               key=lambda kv: sum((a - b) ** 2 for a, b in zip(kv[0], px)))[1]


base = r"E:\paper-4\research\draft\gambar"
for name in ["fig1_1_arsitektur_uwsn", "fig1_2_masalah_void",
             "fig2_1_taksonomi_routing"]:
    im = Image.open(base + "\\" + name + ".png").convert("RGB")
    sm = im.resize((100, 40))
    print("\n###", name)
    for y in range(sm.height):
        print("".join(near(sm.getpixel((x, y))) for x in range(sm.width)))
