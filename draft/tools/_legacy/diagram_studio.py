# -*- coding: utf-8 -*-
"""Diagram studio: satu spesifikasi -> VML XML editabel + preview PNG."""
from pathlib import Path
import html
from lxml import etree as ET
from PIL import Image, ImageDraw, ImageFont
from docx import Document

ROOT = Path(r"E:\paper-4\research")
GAM = ROOT / "draft" / "gambar"
PER = ROOT / "draft" / "per_bab"
W, H = 10000, 5600
SCALE = 0.1

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "o": "urn:schemas-microsoft-com:office:office",
    "v": "urn:schemas-microsoft-com:vml",
    "w10": "urn:schemas-microsoft-com:office:word",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}


def esc(t):
    return html.escape(str(t), quote=False)


def txt_lines(lines, fs=16, color="#FFFFFF", bold=True, align="center"):
    out = []
    for line in lines:
        b = "<w:b/>" if bold else ""
        out.append(
            '<w:p><w:pPr><w:jc w:val="%s"/><w:spacing w:before="0" w:after="0"/></w:pPr>'
            '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial"/>%s'
            '<w:sz w:val="%d"/><w:color w:val="%s"/></w:rPr>'
            '<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % (align, b, fs, color.lstrip("#"), esc(line))
        )
    return "".join(out)


def shape(tag, x, y, w, h, fill, stroke, lines, fs=16, fcolor="#FFFFFF",
          bold=True, dash=False, shadow=True, arc=None, filled=True, sw=2):
    st = ['position:absolute', 'left:%d' % x, 'top:%d' % y,
          'width:%d' % w, 'height:%d' % h, 'v-text-anchor:middle']
    attrs = 'id="shape_%d_%d" o:spid="_x0000_s%d" style="%s"' % (x, y, 3000 + x + y, ";".join(st))
    attrs += ' fillcolor="%s" filled="%s" stroked="t" strokecolor="%s" strokeweight="%dpt"' % (
        fill, "t" if filled else "f", stroke, sw)
    if dash:
        attrs += ' dashed="t"'
    if tag == "v:roundrect":
        attrs += ' arcsize="%s"' % (arc or "0.12")
    inner = ""
    if shadow:
        inner += '<v:shadow on="t" color="#7F8C8D" offset="2pt,2pt"/>'
    if lines:
        inner += ('<v:textbox inset="3pt,1pt,3pt,1pt" style="mso-fit-shape-to-text:f">'
                  '<w:txbxContent>%s</w:txbxContent></v:textbox>' %
                  txt_lines(lines, fs, fcolor, bold))
    return '<%s %s>%s</%s>' % (tag, attrs, inner, tag)


def box(x, y, w, h, fill, stroke, lines, **kw):
    return shape("v:roundrect", x, y, w, h, fill, stroke, lines, **kw)


def oval(x, y, w, h, fill, stroke, lines, **kw):
    return shape("v:oval", x, y, w, h, fill, stroke, lines, **kw)


def rect(x, y, w, h, fill, stroke, lines=None, **kw):
    return shape("v:rect", x, y, w, h, fill, stroke, lines or [], **kw)


def line(x1, y1, x2, y2, color="#2C3E50", width=2, arrow=True, dash=False):
    d = ' dashstyle="dash"' if dash else ""
    a = ' endarrow="block"' if arrow else ""
    return ('<v:line id="line_%d_%d_%d" o:spid="_x0000_s%d" style="position:absolute" '
            'from="%d,%d" to="%d,%d" strokecolor="%s" strokeweight="%dpt">'
            '<v:stroke%s%s/></v:line>') % (x1, y1, x2, 4000 + x1 + y1 + x2,
                                           x1, y1, x2, y2, color, width, d, a)


def build_vml(parts):
    body = "".join(parts)
    return (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        '<w:p xmlns:w="%(w)s" xmlns:r="%(r)s" xmlns:o="%(o)s" xmlns:v="%(v)s" '
        'xmlns:w10="%(w10)s" xmlns:a="%(a)s">'
        '<w:pPr><w:keepLines/><w:jc w:val="center"/></w:pPr><w:r><w:pict>'
        '<v:group id="diagram_group" o:spid="_x0000_s1999" o:spt="203" '
        'style="position:relative;width:500pt;height:280pt" coordorigin="0,0" coordsize="10000,5600">'
        '<o:lock v:ext="edit" aspectratio="f"/>%(body)s</v:group></w:pict></w:r></w:p>'
    ) % dict(NS, body=body)


# ---------------- preview ----------------
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"


def font(sz, bold=True):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT, max(10, int(sz)))
    except Exception:
        return ImageFont.load_default()


def ptext(d, cx, cy, lines, px=15, color="#FFFFFF", bold=True):
    f = font(px, bold)
    heights = []
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f)
        heights.append(bb[3] - bb[1])
    total = sum(heights) + 3 * (len(lines) - 1)
    y = cy - total / 2
    for ln, hh in zip(lines, heights):
        bb = d.textbbox((0, 0), ln, font=f)
        d.text((cx - (bb[2] - bb[0]) / 2, y), ln, font=f, fill=color)
        y += hh + 3


def preview(parts, out):
    im = Image.new("RGB", (int(W * SCALE), int(H * SCALE)), "#FFFFFF")
    d = ImageDraw.Draw(im)
    for p in parts:
        kind = p[0]
        if kind == "box":
            _, x, y, w, h, fill, stroke, lines, fs, fc, dash = p[:11]
            xy = [x*SCALE, y*SCALE, (x+w)*SCALE, (y+h)*SCALE]
            d.rounded_rectangle(xy, radius=8, fill=fill, outline=stroke, width=2)
            ptext(d, (xy[0]+xy[2])/2, (xy[1]+xy[3])/2, lines, int(fs*0.95), fc)
        elif kind == "oval":
            _, x, y, w, h, fill, stroke, lines, fs, fc, dash = p[:11]
            xy = [x*SCALE, y*SCALE, (x+w)*SCALE, (y+h)*SCALE]
            d.ellipse(xy, fill=fill, outline=stroke, width=2)
            ptext(d, (xy[0]+xy[2])/2, (xy[1]+xy[3])/2, lines, int(fs*0.95), fc)
        elif kind == "rect":
            _, x, y, w, h, fill, stroke, lines, fs, fc, dash = p[:11]
            xy = [x*SCALE, y*SCALE, (x+w)*SCALE, (y+h)*SCALE]
            if dash:
                # dashed outline approximation
                d.rectangle(xy, fill=fill)
                for xx in range(int(xy[0]), int(xy[2]), 14):
                    d.line([(xx, xy[1]), (min(xx+7, xy[2]), xy[1])], fill=stroke, width=2)
                    d.line([(xx, xy[3]), (min(xx+7, xy[2]), xy[3])], fill=stroke, width=2)
                for yy in range(int(xy[1]), int(xy[3]), 14):
                    d.line([(xy[0], yy), (xy[0], min(yy+7, xy[3]))], fill=stroke, width=2)
                    d.line([(xy[2], yy), (xy[2], min(yy+7, xy[3]))], fill=stroke, width=2)
            else:
                d.rectangle(xy, fill=fill, outline=stroke, width=2)
            if lines:
                ptext(d, (xy[0]+xy[2])/2, (xy[1]+xy[3])/2, lines, int(fs*0.95), fc)
        elif kind == "line":
            _, x1, y1, x2, y2, col, wd, arrow, dash = p
            a = (x1*SCALE, y1*SCALE); b = (x2*SCALE, y2*SCALE)
            if dash:
                dx, dy = b[0]-a[0], b[1]-a[1]
                length = max(1, int((dx*dx+dy*dy)**0.5))
                for i in range(0, length, 12):
                    t1, t2 = i/length, min((i+7)/length, 1)
                    d.line([(a[0]+dx*t1, a[1]+dy*t1), (a[0]+dx*t2, a[1]+dy*t2)], fill=col, width=wd)
            else:
                d.line([a, b], fill=col, width=wd)
            if arrow:
                import math
                ang = math.atan2(b[1]-a[1], b[0]-a[0])
                L = 9
                for da in (2.6, -2.6):
                    d.line([b, (b[0]-L*math.cos(ang+da), b[1]-L*math.sin(ang+da))], fill=col, width=wd)
    im.save(out)
    return out


def P_box(x,y,w,h,fill,stroke,lines,fs=16,fc="#FFFFFF",dash=False,sw=2):
    return ("box",x,y,w,h,fill,stroke,lines,fs,fc,dash,sw)


def P_oval(x,y,w,h,fill,stroke,lines,fs=16,fc="#FFFFFF",dash=False):
    return ("oval",x,y,w,h,fill,stroke,lines,fs,fc,dash)


def P_rect(x,y,w,h,fill,stroke,lines=None,fs=14,fc="#FFFFFF",dash=False):
    return ("rect",x,y,w,h,fill,stroke,lines or [],fs,fc,dash)


def P_line(x1,y1,x2,y2,col="#2C3E50",wd=2,arrow=True,dash=False):
    return ("line",x1,y1,x2,y2,col,wd,arrow,dash)


def to_vml(p):
    k = p[0]
    if k == "box":
        return box(p[1],p[2],p[3],p[4],p[5],p[6],p[7],fs=p[8],fcolor=p[9],dash=p[10],
                   sw=p[11] if len(p) > 11 else 2)
    if k == "oval":
        return oval(p[1],p[2],p[3],p[4],p[5],p[6],p[7],fs=p[8],fcolor=p[9],dash=p[10])
    if k == "rect":
        return rect(p[1],p[2],p[3],p[4],p[5],p[6],p[7],fs=p[8],fcolor=p[9],dash=p[10])
    if k == "line":
        return line(p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8])


# ---------------- diagrams ----------------
def fig11():
    p = []
    p += [P_rect(0,0,10000,1100,"#EAF2F8","#EAF2F8"),
          P_rect(0,1100,10000,900,"#D6EAF8","#D6EAF8"),
          P_rect(0,2000,10000,1800,"#AED6F1","#AED6F1"),
          P_rect(0,3800,10000,1800,"#7FB3D5","#7FB3D5")]
    p.append(P_line(0,1100,10000,1100,"#2E86C1",3,False))
    p.append(P_rect(300,300,1900,400,"#EAF2F8","#EAF2F8",["PERMUKAAN / UDARA"],12,"#1B4F72"))
    p.append(P_rect(300,2600,1200,400,"#AED6F1","#AED6F1",["KOLOM AIR"],14,"#154360"))
    # depth ruler
    p.append(P_line(650,1100,650,5200,"#1B4F72",2,False))
    for yy,lab in [(1100,"0 m"),(2800,"500 m"),(4500,"1000 m")]:
        p.append(P_line(580,yy,720,yy,"#1B4F72",2,False))
        p.append(P_rect(20,yy-160,600,320,"#AED6F1","#AED6F1",[lab],11,"#1B2631"))
    # acoustic links (behind nodes)
    sink = (7000,1050)
    for sx,sy in [(1900,2500),(3300,3300),(2000,4300),(4400,4600),(5400,3100)]:
        p.append(P_line(sx,sy,*sink,"#17A589",2,False,True))
    p.append(P_line(7750,900,8550,900,"#E67E22",3,True))
    p.append(P_line(8800,500,8800,650,"#8E44AD",2,True,True))
    # sensors
    for i,(sx,sy,d) in enumerate([(1900,2500,"900 m"),(3300,3300,"750 m"),(2000,4300,"1100 m"),
                                  (4400,4600,"1200 m"),(5400,3100,"600 m")],1):
        p.append(P_oval(sx-330,sy-230,660,460,"#1ABC9C","#0E6655",["N%d"%i,d],15,"#17202A"))
    p.append(P_box(6350,650,1300,500,"#F39C12","#B9770E",["Sink / Buoy"],16,"#17202A"))
    p.append(P_box(8550,650,1400,500,"#27AE60","#186A3B",["Onshore Station"],16,"#17202A"))
    p.append(P_oval(8450,180,700,340,"#8E44AD","#5B2C6F",["Satelit"],14))
    # legend
    p.append(P_rect(7000,4550,2600,850,"#FFFFFF","#BDC3C7"))
    p.append(P_rect(7150,4680,220,140,"#1ABC9C","#0E6655"))
    p.append(P_rect(7150,4920,220,140,"#17A589","#17A589"))
    p.append(P_rect(7150,5160,220,140,"#E67E22","#E67E22"))
    p.append(P_rect(7560,4670,2300,200,"#FFFFFF","#FFFFFF",["Node sensor + depth sensor"],12,"#1C2833"))
    p.append(P_rect(7560,4910,2300,200,"#FFFFFF","#FFFFFF",["Tautan akustik (dashed)"],12,"#1C2833"))
    p.append(P_rect(7560,5150,2300,200,"#FFFFFF","#FFFFFF",["Tautan radio / satelit"],12,"#1C2833"))
    return p


def fig12():
    p = []
    p += [P_rect(0,0,10000,900,"#EAF2F8","#EAF2F8"),
          P_rect(0,900,10000,4700,"#D6EAF8","#D6EAF8")]
    p.append(P_line(0,900,10000,900,"#2E86C1",3,False))
    p.append(P_rect(300,250,1800,360,"#EAF2F8","#EAF2F8",["PERMUKAAN"],14,"#1B4F72"))
    # void zone
    p.append(P_rect(5600,1250,3500,2700,"#FDEDEC","#C0392B",["VOID AREA","tiada tetangga lebih dangkal"],17,"#922B21",True))
    # failed node inside void with X
    p.append(P_oval(6700,2350,800,480,"#BDC3C7","#7B7D7D",["N3","1000 m"],14,"#17202A"))
    p.append(P_line(6700,2350,7500,2830,"#C0392B",3,False))
    p.append(P_line(7500,2350,6700,2830,"#C0392B",3,False))
    # forwarding arrows
    p.append(P_line(2050,2500,3950,1900,"#27AE60",4,True))
    p.append(P_rect(2000,1450,1950,300,"#D6EAF8","#D6EAF8",["greedy → lebih dangkal"],11,"#196F3D"))
    p.append(P_line(4900,1900,5550,2100,"#C0392B",4,True,True))
    p.append(P_rect(4100,1400,1450,300,"#D6EAF8","#D6EAF8",["tidak ada penerus"],12,"#922B21"))
    p.append(P_line(7350,3950,7800,4400,"#C0392B",4,True))
    # nodes
    p.append(P_oval(1200,2250,900,520,"#27AE60","#186A3B",["SOURCE","d = 900 m"],16,"#17202A"))
    p.append(P_oval(3950,1650,950,520,"#2ECC71","#186A3B",["RELAY","d = 700 m"],16,"#17202A"))
    p.append(P_box(7100,4400,1900,560,"#C0392B","#922B21",["PAKET DI-DROP"],17,"#FFFFFF"))
    # note
    p.append(P_rect(500,4550,5200,700,"#FFFFFF","#AED6F1",
                    ["DBR tidak memiliki mekanisme pemulihan void.",
                     "Paket terhenti pada node tanpa penerus valid."],15,"#1B4F72"))
    return p


def fig21():
    p = [P_rect(0,0,10000,5600,"#F8FBFD","#F8FBFD")]
    p.append(P_box(3850,250,2300,620,"#1F4E79","#154360",["ROUTING UWSN"],20))
    cats = [
        (1400,"#8E44AD","#5B2C6F","LOCATION-BASED",["VBF","HH-VBF","VBVA"]),
        (3800,"#1B4F72","#154360","DEPTH-BASED",["DBR","EEDBR","DASF ★"]),
        (6200,"#F39C12","#B9770E","VECTOR-BASED",["Hydrocast","VAPR"]),
        (8600,"#27AE60","#186A3B","HYBRID / CROSS-LAYER",["GEDAR","EAVARP"]),
    ]
    for cx,fill,stroke,title,chips in cats:
        p.append(P_line(5000,870,cx,1500,"#2E4053",2,False))
        cat_fc = "#17202A" if fill in ("#F39C12", "#27AE60") else "#FFFFFF"
        p.append(P_box(cx-1000,1500,2000,620,fill,stroke,[title],15,cat_fc))
        for j,ch in enumerate(chips):
            cy = 2420 + j*470
            p.append(P_line(cx,2120,cx,cy,"#ABB2B9",2,False))
            gold = "★" in ch
            p.append(P_box(cx-850,cy,1700,330,
                           "#FEF9E7" if gold else "#FFFFFF",
                           "#D4AC0D" if gold else stroke,
                           [ch.replace(" ★","")],14,
                           "#7D6608" if gold else "#1C2833",
                           sw=3 if gold else 2))
    p.append(P_rect(300,5000,9400,420,"#FFFFFF","#D4AC0D",
                    ["★ DASF = kontribusi penelitian (depth-based + penanganan void)"],15,"#7D6608"))
    return p


DIAGRAMS = {
    "fig1_1_arsitektur_uwsn": (fig11(), "Bab 1.docx"),
    "fig1_2_masalah_void": (fig12(), "Bab 1.docx"),
    "fig2_1_taksonomi_routing": (fig21(), "Bab 2.docx"),
}


def main():
    GAM.mkdir(parents=True, exist_ok=True)
    generated = {}
    for name,(parts,docname) in DIAGRAMS.items():
        xml = build_vml([to_vml(x) for x in parts])
        (GAM/(name+".xml")).write_text(xml, encoding="utf-8")
        ET.fromstring(xml.encode("utf-8"))
        preview(parts, GAM/(name+"_preview.png"))
        generated[name] = (xml, docname)
        print("generated", name, len(xml))
    # sisipkan ke docx, ganti shape paragraph lama secara berurutan
    counts = {}
    for name,(xml,docname) in generated.items():
        counts[docname] = counts.get(docname,0)+1
    for docname,n in counts.items():
        path = PER/docname
        d = Document(path)
        old = [p for p in d.paragraphs if p._p.xpath(".//w:pict")]
        # Batasi hanya shape diagram (Bab3 punya horizontal rule v:rect); ambil yang punya v:group
        old = [p for p in old if p._p.xpath('.//*[local-name()="group"]')]
        assert len(old) >= n, (docname, len(old), n)
        order = [k for k,(x,dn) in generated.items() if dn==docname]
        for p,k in zip(old[:n],order):
            new = ET.fromstring(generated[k][0].encode("utf-8"))
            p._p.addprevious(new)
            p._p.getparent().remove(p._p)
        d.save(path)
        print("injected",docname,n)
    print("DONE")


if __name__ == "__main__":
    main()
