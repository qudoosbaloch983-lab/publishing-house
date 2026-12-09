"""Layered, editable Photoshop (.psd) version of the black-and-white manifesto sheet.

Every element sits on its own named layer, sorted into groups
(Background, Title, Top View, Main Perspective, People, Spatial Gradient,
Key Concepts, Street Elevation, Paper Grain).

Usage: python3 build_psd_bw.py <top.jpg> <eye.jpg> <aerial.jpg> <out_dir>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage
from psd_tools.api.layers import Group, PixelLayer
from psd_tools.constants import BlendMode

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from build_sheet import H, W, cut_sky, hatch, paper, pline, prect  # noqa: E402
from build_sheet_bw import (GREY, INK, bw_sketch, concept_icon, elevation,  # noqa: E402
                            fit_size, gradient_sketch, htext, put, tree, wash_shape)


class Doc:
    def __init__(self):
        self.psd = PSDImage.new("RGB", (W, H), color=(255, 255, 255))
        self.g = self.psd

    def group(self, name):
        self.g = Group.new(self.psd, name=name)
        return self.g

    @staticmethod
    def canvas():
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def add(self, name, img, x=0, y=0, opacity=255, blend=None):
        """Add a layer; img is RGBA, placed at (x, y). Cropped to its content."""
        r, g, b, a = img.split()
        lum = Image.merge("RGB", (r, g, b)).convert("L")  # black & white
        img = Image.merge("RGBA", (lum, lum, lum, a))
        bb = a.getbbox()
        if not bb:
            return None
        crop = img.crop(bb)
        layer = PixelLayer.frompil(crop, self.g, name=name, top=int(y + bb[1]), left=int(x + bb[0]))
        layer.opacity = opacity
        if blend:
            layer.blend_mode = blend
        self.g.append(layer) if layer not in list(self.g) else None
        return layer


def text_layer(doc, name, xy, s, size, col=INK, anchor="la"):
    c = doc.canvas()
    htext(ImageDraw.Draw(c, "RGBA"), xy, s, size, col=col, anchor=anchor)
    doc.add(name, c)


def main(top_p, eye_p, aer_p, out_dir):
    doc = Doc()

    # ------------------------------------------------ background
    doc.group("Background")
    pap = paper()
    g = pap.convert("L").point(lambda v: min(255, v + 4))
    doc.add("Paper", Image.merge("RGBA", (g, g, g, Image.new("L", g.size, 255))))

    # ------------------------------------------------ title
    doc.group("Title & Manifesto")
    measure = ImageDraw.Draw(doc.canvas())
    text_layer(doc, "TEXT - CONCEPT MANIFESTO", (140, 70), "CONCEPT MANIFESTO", 62)
    c = doc.canvas()
    pline(ImageDraw.Draw(c, "RGBA"), (130, 150), (870, 146), col=INK, a=200, w=3, jit=1.2)
    doc.add("Underline", c)
    s1 = fit_size(measure, "INTERCONNECTED", 1420, 200)
    text_layer(doc, "TEXT - INTERCONNECTED", (130, 175), "INTERCONNECTED", s1)
    doc.add("Grey wash band", wash_shape((1080, 205), tone=150, alpha=165, rough=8), 125, 395)
    text_layer(doc, "TEXT - YET PRIVATE", (165, 395), "YET PRIVATE", s1 - 10)
    c = doc.canvas()
    pline(ImageDraw.Draw(c, "RGBA"), (150, 640), (150, 930), col=INK, a=230, w=4, jit=0.6)
    doc.add("Manifesto rule", c)
    q = ["Creating an interconnected living", "environment where homes, people",
         "and shared spaces come together,", "while preserving the privacy",
         "and individuality of every", "household."]
    c = doc.canvas()
    dd = ImageDraw.Draw(c, "RGBA")
    for i, line in enumerate(q):
        htext(dd, (195, 635 + i * 52), line, 42, col=(45, 45, 45))
    doc.add("TEXT - Manifesto paragraph", c)

    # ------------------------------------------------ top view
    doc.group("Top View")
    top = Image.open(top_p).crop((40, 0, 1080, 1440)).crop((0, 70, 1040, 1310))
    top = bw_sketch(top, light=0.95)
    TW = 730
    top = top.resize((TW, int(top.size[1] * TW / top.size[0])), Image.LANCZOS).convert("RGBA")
    doc.add("Cluster top view (SketchUp)", top, 1640, 40)
    c = doc.canvas()
    prect(ImageDraw.Draw(c, "RGBA"), 1640, 40, TW, top.size[1], col=INK, a=120, w=1, jit=0.8, over=14)
    doc.add("Pencil frame", c)
    text_layer(doc, "TEXT - cluster top view", (1640, 40 + top.size[1] + 14), "cluster - top view", 30, col=GREY)
    TB = 40 + top.size[1]

    # ------------------------------------------------ main perspective
    doc.group("Main Perspective")
    doc.add("Grey wash circle", wash_shape((680, 680), "circle", tone=150, alpha=140, rough=12), 900, 640)
    c = doc.canvas()
    dd = ImageDraw.Draw(c, "RGBA")
    for kk in range(0, 70, 2):
        a0 = 190 + kk * 1.3
        dd.arc([740, 600, 1420, 1280], a0, a0 + 1.3, fill=INK + (200,), width=2)
    doc.add("Dashed arc", c)
    doc.add("Grey paper patch", wash_shape((300, 520), tone=190, alpha=120, rough=6), 20, 1650)
    c = doc.canvas()
    tree(c, 1300, 1400, 560, spread=1.1)
    doc.add("Tree - behind building", c)

    eye = Image.open(eye_p).crop((48, 290, 1000, 1150))
    EW = 1660
    eye = eye.resize((EW, int(eye.size[1] * EW / eye.size[0])), Image.LANCZOS)
    alpha = cut_sky(eye.convert("RGB")).split()[-1]
    eb = bw_sketch(eye).convert("RGBA")
    k = EW / 952.0
    EX, EY = 40, 975
    eh = eb.size[1]
    fade = np.ones((eh, EW), np.float32)
    fade[-160:, :] *= np.linspace(1, 0.0, 160)[:, None]
    fade[:, :60] *= np.linspace(0, 1, 60)[None, :]
    eb.putalpha(Image.fromarray((np.array(alpha).astype(np.float32) * fade).astype(np.uint8)))
    doc.add("Eye-level perspective (SketchUp, sky cut out)", eb, EX, EY)

    # plinth seat
    c = Image.new("RGBA", eb.size, (0, 0, 0, 0))
    edr = ImageDraw.Draw(c, "RGBA")
    px0, py0 = 60 * k, 748 * k
    edr.polygon([(px0, py0), (px0 + 300 * k, py0 - 10 * k), (px0 + 300 * k, py0 + 48 * k), (px0, py0 + 62 * k)],
                fill=(205, 205, 203, 255))
    edr.polygon([(px0, py0), (px0 + 300 * k, py0 - 10 * k), (px0 + 285 * k, py0 - 22 * k), (px0 - 10 * k, py0 - 12 * k)],
                fill=(232, 232, 230, 255))
    for (a_, b_) in (((px0, py0), (px0 + 300 * k, py0 - 10 * k)), ((px0 + 300 * k, py0 - 10 * k), (px0 + 300 * k, py0 + 48 * k)),
                     ((px0, py0), (px0, py0 + 62 * k)), ((px0 - 10 * k, py0 - 12 * k), (px0 + 285 * k, py0 - 22 * k)),
                     ((px0, py0 + 62 * k), (px0 + 300 * k, py0 + 48 * k)), ((px0 - 10 * k, py0 - 12 * k), (px0, py0)),
                     ((px0 + 285 * k, py0 - 22 * k), (px0 + 300 * k, py0 - 10 * k))):
        pline(edr, a_, b_, col=INK, a=220, w=2, jit=0.7)
    hatch(edr, px0 + 4, py0 + 6, 290 * k, 48 * k, step=10, col=GREY, a=90)
    doc.add("Raised seat (plinth)", c, EX, EY)

    c = doc.canvas()
    tree(c, 110, 2330, 760, spread=0.9)
    doc.add("Tree - left large", c)
    c = doc.canvas()
    tree(c, 210, 2370, 280, spread=0.8)
    doc.add("Tree - left small", c)
    c = doc.canvas()
    dd = ImageDraw.Draw(c, "RGBA")
    gy = EY + eh - 60
    for i in range(7):
        pline(dd, (120 + i * 10, gy + i * 9), (1700 - i * 30, gy + i * 9 - 5), col=GREY, a=70 - i * 6, w=1, jit=1.5, passes=1)
    doc.add("Pencil ground lines", c)

    # ------------------------------------------------ people (one layer each)
    doc.group("People (replace with cutouts)")
    people = [
        ("Elder seated 1", "seated", 125 * k, py0 + 4 * k, int(165 * k), 1, 175, False),
        ("Elder seated 2", "seated", 265 * k, py0 - 1 * k, int(165 * k), -1, 150, False),
        ("Child kicking ball", "kick", 590 * k, 815 * k, int(108 * k), 1, 110, True),
        ("Child standing", "child", 700 * k, 812 * k, int(104 * k), -1, 150, True),
        ("Woman with dupatta", "woman", 820 * k, 818 * k, int(185 * k), -1, 150, True),
        ("Person in back courtyard", "walker", 605 * k, 652 * k, int(74 * k), 1, 170, True),
    ]
    for name, kind, fx, fy, h, f, tone, sh in people:
        c = doc.canvas()
        put(c, kind, EX + fx, EY + fy, h, facing=f, tone=tone, shadow=sh)
        doc.add(name, c)
    c = doc.canvas()
    bx, by, br = EX + 640 * k, EY + 806 * k, 9 * k
    ImageDraw.Draw(c, "RGBA").ellipse([bx - br, by - br, bx + br, by + br], fill=(245, 245, 245, 255),
                                      outline=INK + (255,), width=2)
    doc.add("Football", c)

    # ------------------------------------------------ spatial gradient
    doc.group("Spatial Gradient")
    CX, CW = 1935, 440
    CY = max(TB + 80, 900)
    c = doc.canvas()
    dd = ImageDraw.Draw(c, "RGBA")
    pline(dd, (CX - 40, CY - 10), (CX - 40, 2370), col=INK, a=140, w=2, jit=0.6)
    pline(dd, (CX, CY + 118), (CX + 330, CY + 116), col=INK, a=200, w=2)
    doc.add("Divider + underline", c)
    c = doc.canvas()
    dd = ImageDraw.Draw(c, "RGBA")
    htext(dd, (CX, CY), "SPATIAL", 48)
    htext(dd, (CX, CY + 52), "GRADIENT", 48)
    doc.add("TEXT - SPATIAL GRADIENT", c)
    labels = [("PRIVATE", "(Home / Unit)"), ("SEMI-PRIVATE", "(Cluster Court)"),
              ("SEMI-PUBLIC", "(Community Space)"), ("PUBLIC", "(Street / Market)")]
    slot = (2370 - (CY + 150)) / 4
    for i, (l1, l2) in enumerate(labels):
        y0 = CY + 150 + i * slot
        gs = y0 + slot * 0.58
        c = doc.canvas()
        dd = ImageDraw.Draw(c, "RGBA")
        pline(dd, (CX, gs), (CX + CW, gs), col=INK, a=230, w=2)
        gradient_sketch(c, dd, i, CX, y0, CW, gs)
        doc.add(f"Sketch - {l1.title()}", c)
        c = doc.canvas()
        dd = ImageDraw.Draw(c, "RGBA")
        htext(dd, (CX + CW / 2, gs + 14), l1, 34, anchor="ma")
        htext(dd, (CX + CW / 2, gs + 54), l2, 26, col=GREY, anchor="ma")
        doc.add(f"TEXT - {l1} label", c)

    # ------------------------------------------------ key concepts
    doc.group("Key Concepts")
    KY = 2530
    text_layer(doc, "TEXT - KEY CONCEPTS", (90, KY), "KEY CONCEPTS", 52)
    names = [("INTERCONNECTED", "LIVING"), ("PRIVACY &", "INDIVIDUALITY"), ("SHARED", "SPACES"),
             ("SPATIAL", "CONTINUITY"), ("SOCIAL", "INTERACTION"), ("PRODUCTIVE", "HOUSING"),
             ("INCREMENTAL", "GROWTH")]
    cw = (2400 - 80) / len(names)
    c = doc.canvas()
    dd = ImageDraw.Draw(c, "RGBA")
    pline(dd, (80, KY + 75), (2400, KY + 72), col=INK, a=200, w=2, jit=1.0)
    for i in range(1, len(names)):
        x0 = 80 + i * cw
        pline(dd, (x0, KY + 105), (x0, KY + 440), col=INK, a=110, w=1, jit=0.6)
    doc.add("Rule + column dividers", c)
    for i, (a_, b_) in enumerate(names):
        x0 = 80 + i * cw
        c = doc.canvas()
        concept_icon(c, i, x0 + cw / 2, KY + 245)
        doc.add(f"Icon - {a_.title().replace(' &', ' &')} {b_.title()}", c)
        c = doc.canvas()
        dd = ImageDraw.Draw(c, "RGBA")
        htext(dd, (x0 + cw / 2, KY + 330), a_, 30, anchor="ma")
        htext(dd, (x0 + cw / 2, KY + 368), b_, 30, anchor="ma")
        doc.add(f"TEXT - {a_} {b_}", c)

    # ------------------------------------------------ elevation
    doc.group("Street Elevation")
    trees_c, houses_c, people_c = doc.canvas(), doc.canvas(), doc.canvas()
    elevation(houses_c, 3030, 3420, tree_layer=trees_c, people_layer=people_c)
    doc.add("Elevation trees", trees_c)
    doc.add("Elevation houses + ground line", houses_c)
    doc.add("Elevation people", people_c)
    text_layer(doc, "TEXT - elevation caption", (2400, 3440), "street elevation - indicative", 26,
               col=GREY, anchor="ra")

    # ------------------------------------------------ grain
    doc.group("Paper Grain")
    gr = np.clip(np.abs(np.random.normal(0, 7, (H, W))), 0, 255).astype(np.uint8)
    gimg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gimg.putalpha(Image.fromarray(gr))
    doc.add("Grain (lower opacity or hide for a cleaner print)", gimg)

    out = os.path.join(out_dir, "Interconnected_Yet_Private_Manifesto_A3_BW_layered.psd")
    doc.psd.save(out)
    return out


if __name__ == "__main__":
    print(main(*sys.argv[1:5]))
