"""Black-and-white version of the 'Interconnected Yet Private' manifesto sheet,
laid out after the reference collage (hand lettering, perspective with wash
circle, top view top-right, spatial gradient column, key concepts, elevation).

Usage: python3 build_sheet_bw.py <top.jpg> <eye.jpg> <aerial.jpg> <out_dir>
"""
import math
import os
import random
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from build_sheet import (H, W, cut_sky, dashed, hatch, paper, pline, prect)

random.seed(11)
np.random.seed(11)

HERE = os.path.dirname(os.path.abspath(__file__))
HAND = os.path.join(HERE, "fonts", "ArchitectsDaughter.ttf")
INK = (30, 30, 30)
GREY = (95, 95, 95)
WASH = (160, 160, 160)
LIGHT = (205, 205, 205)


def hand(size):
    return ImageFont.truetype(HAND, size)


# ------------------------------------------------------------ image looks
def bw_sketch(img, light=1.0):
    """Greyscale render softened into a pencil / wash drawing."""
    a = np.array(img.convert("RGB"))
    a = cv2.bilateralFilter(a, 9, 45, 7)
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 1.1)
    inv = 255 - g
    blur = cv2.GaussianBlur(inv, (0, 0), 6)
    dodge = np.clip(g * 255.0 / np.maximum(1, 255 - blur), 0, 255)  # pencil lines
    tone = 255 - (255 - g) * 0.78 * light                              # lifted wash
    out = tone * (dodge / 255.0) ** 0.9
    out = np.clip(out * 1.02 + 6, 0, 255).astype(np.uint8)
    return Image.fromarray(out).convert("RGB")


def wash_shape(size, shape="rect", tone=150, alpha=150, rough=10):
    """Grey watercolour-like wash with uneven edge and blotchy fill."""
    w, h = size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    pad = rough
    if shape == "circle":
        d.ellipse([pad, pad, w - pad, h - pad], fill=255)
    else:
        d.rectangle([pad, pad, w - pad, h - pad], fill=255)
    n = np.random.normal(0, 1, (h // 6 + 1, w // 6 + 1)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    mm = np.array(m.filter(ImageFilter.GaussianBlur(rough / 2))).astype(np.float32) / 255
    mm = np.clip((mm + n * 0.12 - 0.5) * 4 + 0.5, 0, 1)
    fill = np.random.normal(0, 1, (h // 20 + 1, w // 20 + 1)).astype(np.float32)
    fill = cv2.resize(fill, (w, h), interpolation=cv2.INTER_CUBIC)
    a = np.clip(mm * (alpha + fill * 14 + np.random.normal(0, 2.5, (h, w))), 0, 255)
    edge = cv2.Canny((mm * 255).astype(np.uint8), 50, 150)  # darker pooled edge
    edge = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 1.2)
    a = np.clip(a + edge * 0.25, 0, 255)
    out = Image.new("RGBA", (w, h), (tone, tone, tone, 0))
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out


# ------------------------------------------------------------- figures
def figure(kind, h, facing=1, tone=120):
    """Pencil-outlined grey figure. kinds: man, woman, walker, child, kick, seated."""
    S = 4
    Hh = h * S
    Wd = int(Hh * 0.75)
    m = Image.new("L", (Wd, Hh), 0)
    d = ImageDraw.Draw(m)
    u = Hh / 100.0
    cx = Wd / 2

    def P(pts):
        return [(cx + facing * x * u, y * u) for x, y in pts]

    def head(y0=1):
        d.ellipse([cx - 6 * u, y0 * u, cx + 6 * u, (y0 + 13) * u], fill=255)

    if kind == "seated":
        head(23)
        d.polygon(P([(-9, 36), (9, 36), (10, 66), (-9, 66)]), fill=255)            # kameez torso
        d.polygon(P([(-6, 58), (24, 60), (25, 72), (-6, 72)]), fill=255)            # thighs
        d.polygon(P([(16, 64), (26, 64), (25, 98), (17, 98)]), fill=255)            # shins
        d.polygon(P([(16, 95), (31, 96), (31, 100), (16, 100)]), fill=255)
        d.polygon(P([(6, 38), (11, 39), (20, 58), (15, 60)]), fill=255)             # arm on knee
    else:
        if kind == "woman":
            d.ellipse([cx - 8 * u, -1 * u, cx + 8 * u, 16 * u], fill=255)             # dupatta over head
            d.polygon(P([(4, 8), (9, 10), (14, 46), (8, 48), (5, 20)]), fill=255)        # dupatta drape
        head()
        if kind in ("child", "kick"):
            d.polygon(P([(-9, 15), (9, 15), (9, 50), (-9, 50)]), fill=255)           # shirt
        else:
            kh = 70 if kind == "woman" else 64
            if kind == "woman":
                d.polygon(P([(-9, 16), (9, 16), (12, kh), (-12, kh)]), fill=255)
                d.polygon(P([(-8, 17), (-12, 18), (-13, 50), (-9, 50)]), fill=255)
            else:
                d.polygon(P([(-11, 16), (11, 16), (13, kh), (-13, kh)]), fill=255)       # kameez to knee
        if kind == "walker":
            d.polygon(P([(8, 17), (12, 18), (17, 45), (13, 46)]), fill=255)
            d.polygon(P([(-8, 17), (-12, 18), (-16, 44), (-12, 45)]), fill=255)
        elif kind == "kick":
            d.polygon(P([(8, 17), (12, 18), (22, 38), (18, 41)]), fill=255)
            d.polygon(P([(-8, 17), (-12, 18), (-20, 38), (-16, 40)]), fill=255)
        elif kind != "woman":
            d.polygon(P([(9, 17), (13, 18), (14, 52), (10, 52)]), fill=255)
            d.polygon(P([(-9, 17), (-13, 18), (-14, 52), (-10, 52)]), fill=255)
        top = 50 if kind in ("child", "kick") else 62
        if kind in ("walker", "child"):
            d.polygon(P([(-1, top), (8, top), (14, 98), (8, 99)]), fill=255)
            d.polygon(P([(-8, top), (1, top), (-7, 99), (-13, 98)]), fill=255)
        elif kind == "kick":
            d.polygon(P([(-8, top), (1, top), (-3, 99), (-9, 99)]), fill=255)
            d.polygon(P([(0, top), (8, top), (26, 82), (22, 88)]), fill=255)         # kicking leg
        else:
            d.polygon(P([(0.5, top), (9, top), (8, 97), (1.5, 97)]), fill=255)
            d.polygon(P([(-9, top), (-0.5, top), (-1.5, 97), (-8, 97)]), fill=255)
        d.polygon(P([(1, 95), (11, 96), (11, 100), (1, 100)]), fill=255)
        d.polygon(P([(-9, 95), (1, 96), (1, 100), (-9, 100)]), fill=255)
    m = m.resize((Wd // S, Hh // S), Image.LANCZOS)
    w_, h_ = m.size
    # tone: light from the left, slight grain
    xs = np.linspace(-1, 1, w_)[None, :] * facing
    body = tone + xs * 28 + np.random.normal(0, 7, (h_, w_))
    body = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8))
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    ed = m.filter(ImageFilter.MaxFilter(3))
    out.paste(Image.new("RGBA", m.size, INK + (255,)), (0, 0), ed)                   # pencil outline
    out.paste(Image.merge("RGBA", (body, body, body, Image.new("L", m.size, 255))), (0, 0), m)
    return out


def put(img, kind, fx, fy, h, facing=1, tone=120, shadow=True):
    f = figure(kind, h, facing, tone)
    if shadow:
        sh = Image.new("RGBA", (int(h * 0.55), int(h * 0.09) + 4), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.size[0] - 1, sh.size[1] - 1], fill=(20, 20, 20, 70))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        img.alpha_composite(sh, (int(fx - sh.size[0] / 2 + h * 0.12), int(fy - sh.size[1] / 2)))
    img.alpha_composite(f, (int(fx - f.size[0] / 2), int(fy - f.size[1])))


# --------------------------------------------------------------- trees
def tree(layer, x, base, h, spread=1.0, leaf=True):
    d = ImageDraw.Draw(layer, "RGBA")

    def branch(x0, y0, ang, L, wdt, depth):
        x1, y1 = x0 + L * math.cos(ang), y0 - L * math.sin(ang)
        pline(d, (x0, y0), (x1, y1), col=(60, 60, 60), a=220, w=max(1, int(wdt)), jit=0.6, passes=1)
        if depth == 0:
            if leaf:
                for _ in range(int(14 * spread)):
                    lx = x1 + random.gauss(0, h * 0.045)
                    ly = y1 + random.gauss(0, h * 0.035)
                    r = random.uniform(h * 0.008, h * 0.016)
                    t = random.randint(80, 150)
                    d.ellipse([lx - r * 1.4, ly - r, lx + r * 1.4, ly + r], fill=(t, t, t, 110))
            return
        for k in range(2 if depth > 1 else 3):
            na = ang + random.uniform(-0.6, 0.6) * spread
            branch(x1, y1, na, L * random.uniform(0.62, 0.78), wdt * 0.65, depth - 1)

    trunk = h * 0.42
    branch(x, base, math.pi / 2 + random.uniform(-0.05, 0.05), trunk, h * 0.022, 5)
    d.ellipse([x - h * 0.12, base - 6, x + h * 0.12, base + 6], fill=(40, 40, 40, 40))


# ------------------------------------------------------------- helpers
def htext(d, xy, s, size, col=INK, anchor="la"):
    d.text(xy, s, font=hand(size), fill=col + (255,), anchor=anchor)


def fit_size(d, s, max_w, start):
    size = start
    while d.textlength(s, font=hand(size)) > max_w:
        size -= 2
    return size


def bricks(d, x, y, w, h, step=9, a=55):
    for yy in np.arange(y + step, y + h, step):
        pline(d, (x + 2, yy), (x + w - 2, yy), col=GREY, a=a, w=1, jit=0.5, passes=1)


def window(d, x, y, w, h, shade=True):
    d.rectangle([x, y, x + w, y + h], fill=(70, 70, 70, 150))
    prect(d, x, y, w, h, col=INK, a=230, w=2, jit=0.4, over=2)
    for k in range(1, 5):
        xx = x + w * k / 5
        pline(d, (xx, y), (xx, y + h), col=(225, 225, 225), a=200, w=1, jit=0.3, passes=1)
    if shade:
        d.rectangle([x - 10, y - 14, x + w + 10, y - 6], fill=(235, 235, 235, 255))
        prect(d, x - 10, y - 14, w + 20, 8, col=INK, a=230, w=2, jit=0.3, over=2)


def railing(d, x, y, w, h=40):
    for yy in (y, y + h * 0.35, y + h * 0.7):
        pline(d, (x, yy), (x + w, yy), col=INK, a=210, w=2, jit=0.4, passes=1)
    for k in range(0, int(w) + 1, 28):
        pline(d, (x + k, y), (x + k, y + h), col=INK, a=210, w=2, jit=0.3, passes=1)


def jaali(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 60, 60, 120))
    for k in range(-int(h), int(w), 12):
        pline(d, (x + max(0, k), y + max(0, -k)), (x + min(w, k + h), y + min(h, h - (k + h - w) if k + h > w else h)),
              col=(230, 230, 230), a=160, w=1, jit=0.2, passes=1)
    prect(d, x, y, w, h, col=INK, a=230, w=2, jit=0.3, over=2)


def block(d, x, y, w, h, fill=(232, 232, 230)):
    d.rectangle([x, y, x + w, y + h], fill=fill + (255,))
    bricks(d, x, y, w, h)
    prect(d, x, y, w, h, col=INK, a=235, w=2, jit=0.6, over=5)


# ---------------------------------------------------------------- main
def main(top_p, eye_p, aer_p, out_dir):
    sheet = paper()
    # desaturate the paper
    g = sheet.convert("L").point(lambda v: min(255, v + 4))
    sheet = Image.merge("RGBA", (g, g, g, Image.new("L", g.size, 255)))
    d = ImageDraw.Draw(sheet, "RGBA")

    # ---------------- title block (top-left)
    htext(d, (140, 70), "CONCEPT MANIFESTO", 62)
    pline(d, (130, 150), (870, 146), col=INK, a=200, w=3, jit=1.2)
    s1 = fit_size(d, "INTERCONNECTED", 1420, 200)
    htext(d, (130, 175), "INTERCONNECTED", s1)
    band = wash_shape((1080, 205), tone=150, alpha=165, rough=8)
    sheet.alpha_composite(band, (125, 395))
    d = ImageDraw.Draw(sheet, "RGBA")
    htext(d, (165, 395), "YET PRIVATE", s1 - 10)
    pline(d, (150, 640), (150, 930), col=INK, a=230, w=4, jit=0.6)
    q = ["Creating an interconnected living", "environment where homes, people",
         "and shared spaces come together,", "while preserving the privacy",
         "and individuality of every", "household."]
    for i, line in enumerate(q):
        htext(d, (195, 635 + i * 52), line, 42, col=(45, 45, 45))

    # ---------------- top view (top-right)
    top = Image.open(top_p).crop((40, 0, 1080, 1440)).crop((0, 70, 1040, 1310))
    top = bw_sketch(top, light=0.95)
    TW = 730
    top = top.resize((TW, int(top.size[1] * TW / top.size[0])), Image.LANCZOS).convert("RGBA")
    sheet.alpha_composite(top, (1640, 40))
    d = ImageDraw.Draw(sheet, "RGBA")
    prect(d, 1640, 40, TW, top.size[1], col=INK, a=120, w=1, jit=0.8, over=14)
    htext(d, (1640, 40 + top.size[1] + 14), "cluster - top view", 30, col=GREY)
    TB = 40 + top.size[1]

    # ---------------- wash circle behind perspective + dashed arc
    circ = wash_shape((680, 680), "circle", tone=150, alpha=140, rough=12)
    sheet.alpha_composite(circ, (900, 640))
    d = ImageDraw.Draw(sheet, "RGBA")
    for k in range(0, 70, 2):  # dashed arc from text to circle
        a0 = 190 + k * 1.3
        d.arc([740, 600, 1420, 1280], a0, a0 + 1.3, fill=INK + (200,), width=2)

    # ---------------- main perspective
    eye = Image.open(eye_p).crop((48, 290, 1000, 1150))
    EW = 1660
    eye = eye.resize((EW, int(eye.size[1] * EW / eye.size[0])), Image.LANCZOS)
    alpha = cut_sky(eye.convert("RGB")).split()[-1]
    eb = bw_sketch(eye).convert("RGBA")
    eb.putalpha(alpha)
    k = EW / 952.0
    EX, EY = 40, 975
    eh = eb.size[1]
    # soft pencil fade at the bottom and left edge
    fade = np.ones((eh, EW), np.float32)
    fade[-160:, :] *= np.linspace(1, 0.0, 160)[:, None]
    fade[:, :60] *= np.linspace(0, 1, 60)[None, :]
    a2 = (np.array(eb.split()[-1]).astype(np.float32) * fade).astype(np.uint8)
    eb.putalpha(Image.fromarray(a2))

    # people (coords in original crop px)
    edr = ImageDraw.Draw(eb, "RGBA")
    # raised plinth seat in the left foreground for the two elders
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
    put(eb, "seated", 125 * k, py0 + 4 * k, int(165 * k), facing=1, tone=175, shadow=False)
    put(eb, "seated", 265 * k, py0 - 1 * k, int(165 * k), facing=-1, tone=150, shadow=False)
    put(eb, "kick", 590 * k, 815 * k, int(108 * k), facing=1, tone=110)
    put(eb, "child", 700 * k, 812 * k, int(104 * k), facing=-1, tone=150)
    bx, by, br = 640 * k, 806 * k, 9 * k
    edr.ellipse([bx - br, by - br, bx + br, by + br], fill=(245, 245, 245, 255), outline=INK + (255,), width=2)
    put(eb, "woman", 820 * k, 818 * k, int(185 * k), facing=-1, tone=150)
    put(eb, "walker", 605 * k, 652 * k, int(74 * k), facing=1, tone=170)

    # paper patches + trees behind / around the image
    patch = wash_shape((300, 520), tone=190, alpha=120, rough=6)
    sheet.alpha_composite(patch, (20, 1650))
    tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tree(tl, 1300, 1400, 560, spread=1.1)  # behind right building, over the circle
    sheet.alpha_composite(tl)
    sheet.alpha_composite(eb, (EX, EY))
    tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tree(tl, 110, 2330, 760, spread=0.9)
    tree(tl, 210, 2370, 280, spread=0.8)
    sheet.alpha_composite(tl)
    d = ImageDraw.Draw(sheet, "RGBA")
    # pencil ground under the perspective
    gy = EY + eh - 60
    for i in range(7):
        pline(d, (120 + i * 10, gy + i * 9), (1700 - i * 30, gy + i * 9 - 5), col=GREY, a=70 - i * 6, w=1, jit=1.5, passes=1)

    # ---------------- spatial gradient (right column)
    CX, CW = 1935, 440
    CY = max(TB + 80, 900)
    pline(d, (CX - 40, CY - 10), (CX - 40, 2370), col=INK, a=140, w=2, jit=0.6)
    htext(d, (CX, CY), "SPATIAL", 48)
    htext(d, (CX, CY + 52), "GRADIENT", 48)
    pline(d, (CX, CY + 118), (CX + 330, CY + 116), col=INK, a=200, w=2)
    labels = [("PRIVATE", "(Home / Unit)"), ("SEMI-PRIVATE", "(Cluster Court)"),
              ("SEMI-PUBLIC", "(Community Space)"), ("PUBLIC", "(Street / Market)")]
    slot = (2370 - (CY + 150)) / 4
    for i, (l1, l2) in enumerate(labels):
        y0 = CY + 150 + i * slot
        gs = y0 + slot * 0.58   # ground line
        pline(d, (CX, gs), (CX + CW, gs), col=INK, a=230, w=2)
        gradient_sketch(sheet, d, i, CX, y0, CW, gs)
        d = ImageDraw.Draw(sheet, "RGBA")
        htext(d, (CX + CW / 2, gs + 14), l1, 34, anchor="ma")
        htext(d, (CX + CW / 2, gs + 54), l2, 26, col=GREY, anchor="ma")

    # ---------------- key concepts
    KY = 2530
    htext(d, (90, KY), "KEY CONCEPTS", 52)
    pline(d, (80, KY + 75), (2400, KY + 72), col=INK, a=200, w=2, jit=1.0)
    names = [("INTERCONNECTED", "LIVING"), ("PRIVACY &", "INDIVIDUALITY"), ("SHARED", "SPACES"),
             ("SPATIAL", "CONTINUITY"), ("SOCIAL", "INTERACTION"), ("PRODUCTIVE", "HOUSING"),
             ("INCREMENTAL", "GROWTH")]
    n = len(names)
    cw = (2400 - 80) / n
    for i, (a_, b_) in enumerate(names):
        x0 = 80 + i * cw
        if i:
            pline(d, (x0, KY + 105), (x0, KY + 440), col=INK, a=110, w=1, jit=0.6)
        concept_icon(sheet, i, x0 + cw / 2, KY + 245)
        d = ImageDraw.Draw(sheet, "RGBA")
        htext(d, (x0 + cw / 2, KY + 330), a_, 30, anchor="ma")
        htext(d, (x0 + cw / 2, KY + 368), b_, 30, anchor="ma")

    # ---------------- street elevation
    elevation(sheet, 3030, 3420)
    d = ImageDraw.Draw(sheet, "RGBA")
    htext(d, (2400, 3440), "street elevation - indicative", 26, col=GREY, anchor="ra")

    # ---------------- output
    out = sheet.convert("L")
    gr = np.random.normal(0, 3, (H, W))
    out = Image.fromarray(np.clip(np.array(out).astype(np.float32) + gr, 0, 255).astype(np.uint8)).convert("RGB")
    base = f"{out_dir}/Interconnected_Yet_Private_Manifesto_A3_BW"
    out.save(base + ".png", dpi=(212, 212))
    out.save(base + ".pdf", resolution=212)


# -------------------------------------------------- spatial gradient sketches
def gradient_sketch(sheet, d, i, x, y0, w, gs):
    hgt = gs - y0
    if i == 0:  # private: room section, person seated inside
        wx = x + w * 0.22
        d.rectangle([wx, gs - hgt * 0.85, wx + 30, gs], fill=(150, 150, 150, 200))
        hatch(d, x + w * 0.62, gs - hgt * 0.85, 60, hgt * 0.85, step=10, col=INK, a=150)
        prect(d, x + w * 0.62, gs - hgt * 0.85, 60, hgt * 0.85, col=INK, a=220, w=2, over=2)
        pline(d, (wx, gs - hgt * 0.85), (x + w * 0.62 + 60, gs - hgt * 0.85), col=INK, a=230, w=3)
        prect(d, wx, gs - hgt * 0.85, 30, hgt * 0.85, col=INK, a=220, w=2, over=2)
        # chair
        cxp = x + w * 0.45
        pline(d, (cxp, gs), (cxp, gs - 40), col=INK, a=220, w=2)
        pline(d, (cxp, gs - 40), (cxp + 34, gs - 40), col=INK, a=220, w=2)
        pline(d, (cxp + 34, gs - 40), (cxp + 34, gs), col=INK, a=220, w=2)
        pline(d, (cxp, gs - 40), (cxp - 4, gs - 85), col=INK, a=220, w=2)
        put(sheet, "seated", cxp + 14, gs, int(hgt * 0.62), facing=1, tone=90, shadow=False)
    elif i == 1:  # semi-private: low walls, tree, two neighbours
        for xx in (x + 8, x + w - 68):
            hatch(d, xx, gs - hgt * 0.55, 60, hgt * 0.55, step=10, col=INK, a=150)
            prect(d, xx, gs - hgt * 0.55, 60, hgt * 0.55, col=INK, a=220, w=2, over=2)
        lay = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
        tree(lay, x + w * 0.68, gs, hgt * 0.8, spread=0.9)
        sheet.alpha_composite(lay)
        d2 = ImageDraw.Draw(sheet, "RGBA")
        pline(d2, (x + w * 0.36, gs - 32), (x + w * 0.52, gs - 32), col=INK, a=220, w=2)
        put(sheet, "seated", x + w * 0.3, gs, int(hgt * 0.6), facing=1, tone=90, shadow=False)
        put(sheet, "seated", x + w * 0.58, gs, int(hgt * 0.6), facing=-1, tone=130, shadow=False)
    elif i == 2:  # semi-public: pergola, bench, people
        top = gs - hgt * 0.8
        for xx in (x + 40, x + w - 40):
            pline(d, (xx, top), (xx, gs), col=INK, a=230, w=3)
        pline(d, (x + 10, top), (x + w - 10, top), col=INK, a=230, w=4)
        for xx in range(int(x + 20), int(x + w - 10), 26):
            pline(d, (xx, top - 8), (xx + 10, top + 4), col=INK, a=180, w=2, passes=1)
        pline(d, (x + w * 0.32, gs - 30), (x + w * 0.66, gs - 30), col=INK, a=220, w=3)
        put(sheet, "seated", x + w * 0.4, gs, int(hgt * 0.52), facing=1, tone=90, shadow=False)
        put(sheet, "seated", x + w * 0.56, gs, int(hgt * 0.52), facing=1, tone=140, shadow=False)
        lay = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
        tree(lay, x + w * 0.83, gs, hgt * 0.55, spread=0.7)
        sheet.alpha_composite(lay)
    else:  # public: shopfront with awning, people
        sx, sw = x + w * 0.2, w * 0.75
        top = gs - hgt * 0.95
        d.rectangle([sx, top, sx + sw, gs], fill=(232, 232, 230, 255))
        prect(d, sx, top, sw, hgt * 0.95, col=INK, a=220, w=2, over=3)
        aw = [(sx - 30, top + hgt * 0.36), (sx + sw + 10, top + hgt * 0.36), (sx + sw, top + 10), (sx, top + 10)]
        d.polygon(aw, fill=(120, 120, 120, 200))
        for kk in range(0, int(sw), 30):
            pline(d, (sx + kk, top + 10), (sx + kk - 26, top + hgt * 0.36), col=(235, 235, 235), a=200, w=6, passes=1)
        for a_, b_ in zip(aw, aw[1:] + aw[:1]):
            pline(d, a_, b_, col=INK, a=230, w=2, jit=0.4)
        d.rectangle([sx + sw * 0.55, gs - hgt * 0.5, sx + sw * 0.9, gs], fill=(80, 80, 80, 150))
        put(sheet, "man", x + w * 0.12, gs, int(hgt * 0.62), facing=1, tone=90)
        put(sheet, "woman", x + w * 0.38, gs, int(hgt * 0.6), facing=-1, tone=140)
        put(sheet, "walker", x + w * 0.62, gs, int(hgt * 0.6), facing=1, tone=110)


# ------------------------------------------------------- key concept icons
def concept_icon(sheet, i, cx, cy):
    d = ImageDraw.Draw(sheet, "RGBA")

    def sq(x, y, s, fill=(215, 215, 215), hatchit=False):
        d.rectangle([x, y, x + s, y + s], fill=fill + (255,))
        if hatchit:
            hatch(d, x, y, s, s, step=9, col=INK, a=140)
        prect(d, x, y, s, s, col=INK, a=230, w=2, jit=0.5, over=4)

    if i == 0:
        sq(cx - 120, cy - 105, 80); sq(cx + 40, cy - 95, 80); sq(cx - 50, cy - 5, 80)
        for p, q in (((cx - 30, cy - 70), (cx + 25, cy - 68)), ((cx + 75, cy - 5), (cx + 45, cy + 30)),
                     ((cx - 70, cy + 30), (cx - 90, cy - 15))):
            from build_sheet import arrow
            arrow(d, p, q, col=INK, a=230, w=2, head=12)
    elif i == 1:
        s = 140
        for side in ((cx - s / 2, cy - s / 2 - 30), ):
            x, y = side
            dashed(d, (x, y), (x + s, y), col=INK); dashed(d, (x + s, y), (x + s, y + s), col=INK)
            dashed(d, (x + s, y + s), (x, y + s), col=INK); dashed(d, (x, y + s), (x, y), col=INK)
        sq(cx - 40, cy - 70, 80, fill=(225, 225, 225), hatchit=True)
    elif i == 2:
        lay = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
        tree(lay, cx - 40, cy + 30, 190, spread=0.9)
        sheet.alpha_composite(lay)
        d = ImageDraw.Draw(sheet, "RGBA")
        pline(d, (cx - 130, cy + 30), (cx + 130, cy + 30), col=INK, a=230, w=2)
        d.rectangle([cx - 130, cy + 30, cx + 130, cy + 50], fill=(190, 190, 190, 200))
        pline(d, (cx - 80, cy + 5), (cx, cy + 5), col=INK, a=230, w=3)
        put(sheet, "seated", cx + 60, cy + 30, 95, facing=-1, tone=90, shadow=False)
    elif i == 3:
        from build_sheet import arrow
        pts = [(cx - 120, cy + 40), (cx - 50, cy + 40), (cx - 50, cy - 10), (cx + 20, cy - 10),
               (cx + 20, cy - 60), (cx + 90, cy - 60)]
        for a_, b_ in zip(pts, pts[1:]):
            pline(d, a_, b_, col=INK, a=230, w=3)
        arrow(d, (cx - 110, cy + 5), (cx - 40, cy - 30), col=GREY, a=230, w=3)
        arrow(d, (cx + 30, cy - 85), (cx + 110, cy - 115), col=GREY, a=230, w=3)
    elif i == 4:
        d.rectangle([cx - 120, cy + 10, cx + 120, cy + 50], fill=(200, 200, 200, 220))
        prect(d, cx - 120, cy + 10, 240, 40, col=INK, a=220, w=2, over=3)
        put(sheet, "seated", cx - 75, cy + 10, 100, facing=1, tone=90, shadow=False)
        put(sheet, "seated", cx, cy + 10, 85, facing=1, tone=150, shadow=False)
        put(sheet, "seated", cx + 70, cy + 10, 100, facing=-1, tone=110, shadow=False)
    elif i == 5:  # productive housing: house with a shop / work counter at ground floor
        x0, y0 = cx - 100, cy - 100
        d.rectangle([x0, y0, x0 + 200, y0 + 150], fill=(232, 232, 230, 255))
        bricks(d, x0, y0, 200, 150, step=10, a=70)
        prect(d, x0, y0, 200, 150, col=INK, a=230, w=2, over=4)
        d.rectangle([x0 + 20, y0 + 80, x0 + 120, y0 + 150], fill=(90, 90, 90, 170))
        pline(d, (x0 + 10, y0 + 80), (x0 + 130, y0 + 80), col=INK, a=230, w=4)
        for kk in range(4):
            pline(d, (x0 + 20, y0 + 92 + kk * 14), (x0 + 120, y0 + 92 + kk * 14), col=(230, 230, 230), a=200, w=2, passes=1)
        window(d, x0 + 140, y0 + 30, 40, 45, shade=False)
        pline(d, (x0 + 20, y0 + 128), (x0 + 120, y0 + 128), col=INK, a=230, w=3)
        put(sheet, "man", x0 + 70, y0 + 150, 70, facing=1, tone=180, shadow=False)
    else:
        from build_sheet import arrow
        sq(cx - 110, cy - 20, 80, fill=(225, 225, 225), hatchit=True)
        sq(cx - 20, cy - 60, 120, fill=(150, 150, 150))
        pts = [(cx - 110, cy - 50), (cx - 60, cy - 70), (cx - 20, cy - 95), (cx + 30, cy - 105), (cx + 90, cy - 140)]
        for a_, b_ in zip(pts, pts[1:]):
            dashed(d, a_, b_, col=INK, dash=9, gap=7)
        arrow(d, pts[-2], pts[-1], col=INK, a=230, w=2)


# ----------------------------------------------------------- elevation
def elevation(sheet, top, ground, tree_layer=None, people_layer=None):
    d = ImageDraw.Draw(sheet, "RGBA")
    pline(d, (40, ground), (2440, ground), col=INK, a=240, w=4, jit=0.8)
    pline(d, (60, ground + 12), (2420, ground + 12), col=GREY, a=90, w=1, jit=1.2, passes=1)
    fh = (ground - top) / 3.3  # floor height

    def house(x, w, floors, stair_side=None, balcony=True, jaali_roof=True):
        b = ground
        block(d, x, b - fh * floors, w, fh * floors)
        pline(d, (x - 12, b - fh * floors), (x + w + 12, b - fh * floors), col=INK, a=240, w=5)
        # plinth band + floor band
        d.rectangle([x, b - fh - 6, x + w, b - fh + 6], fill=(240, 240, 238, 255))
        prect(d, x, b - fh - 6, w, 12, col=INK, a=200, w=1, over=2)
        for f in range(floors):
            yb = b - fh * f
            wins = max(1, int(w // 150))
            for kk in range(wins):
                wx = x + (kk + 0.5) * w / wins - 28
                window(d, wx, yb - fh * 0.72, 56, fh * 0.42)
        if balcony and floors >= 2:
            railing(d, x + w * 0.1, b - fh - 6 - 38, w * 0.45, 38)
        # door
        dx = x + w * 0.62
        d.rectangle([dx, b - fh * 0.68, dx + 46, b], fill=(110, 110, 110, 200))
        prect(d, dx, b - fh * 0.68, 46, fh * 0.68, col=INK, a=230, w=2, over=2)
        if jaali_roof:
            jaali(d, x + w * 0.05, b - fh * floors - 30, w * 0.5, 30)
        if stair_side is not None:
            sx = x + (w - 110 if stair_side == "r" else 0)
            block(d, sx, b - fh * (floors + 0.9), 110, fh * 0.9)
            pline(d, (sx - 8, b - fh * (floors + 0.9)), (sx + 118, b - fh * (floors + 0.9)), col=INK, a=240, w=5)

    lay = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    for tx, th in ((110, 340), (900, 320), (1300, 330), (2340, 340)):
        tree(lay, tx, ground, th, spread=1.0)
    (tree_layer or sheet).alpha_composite(lay)
    d = ImageDraw.Draw(sheet, "RGBA")
    house(250, 380, 2, stair_side="r")
    # low boundary wall + gate between houses
    block(d, 630, ground - fh * 0.75, 200, fh * 0.75)
    railing(d, 630, ground - fh * 0.75 - 30, 200, 30)
    house(1000, 300, 2, stair_side=None)
    house(1450, 420, 2, stair_side="l")
    # open stair core between
    block(d, 1870, ground - fh * 2.4, 90, fh * 2.4, fill=(245, 245, 243))
    for kk in range(12):
        yy = ground - kk * fh * 0.2
        pline(d, (1875, yy), (1955, yy - 10), col=INK, a=180, w=1, passes=1)
    house(1960, 300, 2, stair_side="r")
    for px_, h_, k_, f_ in ((200, 78, "man", 1), (720, 72, "woman", -1), (760, 50, "child", 1),
                           (1350, 76, "walker", 1), (1395, 74, "man", -1), (1825, 75, "woman", 1)):
        put(people_layer or sheet, k_, px_, ground, h_, facing=f_, tone=80, shadow=False)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main(*sys.argv[1:5])
