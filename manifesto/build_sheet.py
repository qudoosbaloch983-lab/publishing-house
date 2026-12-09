"""Compose the 'Interconnected Yet Private' A3 concept manifesto sheet
from the SketchUp screenshots of the housing cluster.

Usage: python3 build_sheet.py <top.jpg> <eye.jpg> <aerial.jpg> <out_dir>
"""
import math
import random
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

random.seed(7)
np.random.seed(7)

W, H = 2480, 3508  # A3 portrait, ~212 dpi
PAPER = (241, 237, 228)
INK = (38, 37, 35)
PENCIL = (105, 101, 95)
TERRA = (172, 88, 58)
OLIVE = (122, 126, 76)

F = "/usr/share/fonts/opentype/inter/"
SERIF_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"


def font(name, size):
    path = SERIF_I if name == "serif_i" else F + name + ".otf"
    return ImageFont.truetype(path, size)


# ------------------------------------------------------------------ paper
def paper():
    base = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
    grain = np.random.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    blot = np.random.normal(0, 1, (H // 40, W // 40)).astype(np.float32)
    blot = cv2.resize(blot, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * 1.3
    img = np.clip(base + grain + blot, 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(260):  # faint fibres
        x, y = random.randint(0, W), random.randint(0, H)
        a = random.uniform(0, math.pi)
        l = random.randint(8, 30)
        d.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], fill=(150, 140, 125, 22), width=1)
    return im.convert("RGBA")


# ------------------------------------------------------------ pencil lines
def pline(d, p, q, col=PENCIL, a=150, w=2, jit=1.2, over=0, passes=2):
    (x1, y1), (x2, y2) = p, q
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    x1, y1, x2, y2 = x1 - ux * over, y1 - uy * over, x2 + ux * over, y2 + uy * over
    for k in range(passes):
        n = max(2, int(L / 60))
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append((x1 + (x2 - x1) * t + random.uniform(-jit, jit),
                        y1 + (y2 - y1) * t + random.uniform(-jit, jit)))
        d.line(pts, fill=col + (a if k == 0 else int(a * 0.45),), width=w if k == 0 else 1)


def prect(d, x, y, rw, rh, **kw):
    o = kw.pop("over", 6)
    pline(d, (x, y), (x + rw, y), over=o, **kw)
    pline(d, (x + rw, y), (x + rw, y + rh), over=o, **kw)
    pline(d, (x + rw, y + rh), (x, y + rh), over=o, **kw)
    pline(d, (x, y + rh), (x, y), over=o, **kw)


def dashed(d, p, q, col=INK, a=200, w=2, dash=14, gap=10):
    (x1, y1), (x2, y2) = p, q
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    s = 0
    while s < L:
        e = min(L, s + dash)
        pline(d, (x1 + ux * s, y1 + uy * s), (x1 + ux * e, y1 + uy * e), col=col, a=a, w=w, jit=0.6, passes=1)
        s += dash + gap


def hatch(d, x, y, w, h, step=12, col=PENCIL, a=90, ang=45):
    """Diagonal pencil hatching clipped to a rectangle."""
    t = math.tan(math.radians(ang))
    for c in range(-int(h * t), int(w) + 1, step):
        # line x = c + (yy - y) * ... ; compute clipped segment
        x0, y0 = x + c, y
        x1_, y1_ = x + c + h / t if t else x + c, y + h
        # clip
        pts = []
        for yy in (y, y + h):
            xx = x + c + (yy - y) / t
            pts.append((xx, yy))
        (ax, ay), (bx, by) = pts
        if ax < x:
            ay = ay + (x - ax) * t; ax = x
        if bx > x + w:
            by = by - (bx - (x + w)) * t; bx = x + w
        if ax > x + w or bx < x or ay > y + h or by < y:
            continue
        pline(d, (ax, ay), (bx, by), col=col, a=a, w=1, jit=0.8, passes=1)


def arrow(d, p, q, col=INK, a=220, w=2, head=14):
    pline(d, p, q, col=col, a=a, w=w, jit=0.6, passes=1)
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    for s in (-1, 1):
        b = ang + math.pi + s * 0.45
        pline(d, q, (q[0] + head * math.cos(b), q[1] + head * math.sin(b)), col=col, a=a, w=w, jit=0.3, passes=1)


def text(d, xy, s, f, col=INK, a=255, track=0, anchor="la"):
    if not track:
        d.text(xy, s, font=f, fill=col + (a,), anchor=anchor)
        return
    x, y = xy
    tot = sum(d.textlength(c, font=f) + track for c in s) - track
    if anchor[0] == "m":
        x -= tot / 2
    elif anchor[0] == "r":
        x -= tot
    for c in s:
        d.text((x, y), c, font=f, fill=col + (a,), anchor="l" + anchor[1])
        x += d.textlength(c, font=f) + track


def wrap(d, s, f, width):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    lines.append(cur)
    return lines


# ----------------------------------------------------------- screenshots
def treat(img, sat=0.82, contrast=1.04, warm=True):
    """De-moiré a phone photo of a screen and give it a muted print tone."""
    a = np.array(img.convert("RGB"))
    a = cv2.bilateralFilter(a, 9, 40, 7)
    a = cv2.GaussianBlur(a, (0, 0), 1.0)
    im = Image.fromarray(a)
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    if warm:
        r, g, b = im.split()
        r = r.point(lambda v: min(255, v * 1.02))
        b = b.point(lambda v: v * 0.95)
        im = Image.merge("RGB", (r, g, b))
    return im


def cut_sky(im):
    """Remove the sky (bright, low-chroma or bluish pixels connected to the top edge)."""
    a = np.array(im).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bright = (r + g + b) / 3
    chroma = np.max(a, 2) - np.min(a, 2)
    sky = ((bright > 150) & ((chroma < 42) | (b > r + 8))).astype(np.uint8)
    sky = cv2.morphologyEx(sky, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab = cv2.connectedComponents(sky)
    keep = set(lab[0, :][sky[0, :] > 0].tolist())
    mask = np.isin(lab, list(keep)).astype(np.uint8) if keep else np.zeros_like(sky)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    alpha = (1 - mask).astype(np.float32)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.0)
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)))
    return out


def framed(im, border=14, col=(250, 248, 243)):
    w, h = im.size
    f = Image.new("RGBA", (w + 2 * border, h + 2 * border), col + (255,))
    f.paste(im, (border, border), im if im.mode == "RGBA" else None)
    return f


def paste_shadow(sheet, im, x, y, angle=0, shadow=True):
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if shadow:
        a = im.split()[-1].filter(ImageFilter.GaussianBlur(10))
        sh = Image.new("RGBA", im.size, (40, 32, 25, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.28)))
        sheet.alpha_composite(sh, (int(x + 7), int(y + 9)))
    sheet.alpha_composite(im, (int(x), int(y)))
    return im.size


def tape(sheet, cx, cy, w=150, h=46, ang=0):
    t = Image.new("RGBA", (w, h), (226, 216, 190, 150))
    d = ImageDraw.Draw(t)
    for i in range(0, w, 6):  # torn ends
        d.rectangle([i, 0, i + 3, random.randint(0, 4)], fill=(0, 0, 0, 0))
        d.rectangle([i, h - random.randint(0, 4), i + 3, h], fill=(0, 0, 0, 0))
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    sheet.alpha_composite(t, (int(cx - t.size[0] / 2), int(cy - t.size[1] / 2)))


# ----------------------------------------------------- b/w people cutouts
def person(kind, h, facing=1, tone=40):
    """Flat black-and-white silhouette in the style of a scanned cutout."""
    S = 4
    Hh = h * S
    Wd = int(Hh * 0.6)
    m = Image.new("L", (Wd, Hh), 0)
    d = ImageDraw.Draw(m)
    u = Hh / 100.0
    cx = Wd / 2

    def P(pts):
        return [(cx + facing * x * u, y * u) for x, y in pts]

    if kind in ("man", "woman", "walk", "child"):
        d.ellipse([cx - 6 * u, 1 * u, cx + 6 * u, 14 * u], fill=255)               # head
        d.polygon(P([(-3, 13), (3, 13), (3.5, 17), (-3.5, 17)]), fill=255)          # neck
        torso = [(-10, 17), (10, 17), (9, 52), (-9, 52)]
        if kind == "woman":
            torso = [(-9, 17), (9, 17), (8, 40), (14, 70), (-14, 70), (-8, 40)]
        d.polygon(P(torso), fill=255)
        # arms
        if kind == "walk":
            d.polygon(P([(7, 18), (11, 19), (18, 44), (14, 46)]), fill=255)
            d.polygon(P([(-7, 18), (-11, 19), (-17, 43), (-13, 45)]), fill=255)
        else:
            d.polygon(P([(8, 18), (12, 19), (13, 50), (9, 50)]), fill=255)
            d.polygon(P([(-8, 18), (-12, 19), (-13, 50), (-9, 50)]), fill=255)
        # legs
        if kind in ("walk", "child"):
            d.polygon(P([(-1, 50), (8, 50), (15, 98), (9, 99)]), fill=255)
            d.polygon(P([(-8, 50), (1, 50), (-7, 99), (-13, 98)]), fill=255)
            d.polygon(P([(9, 96), (19, 97), (19, 100), (8, 100)]), fill=255)
            d.polygon(P([(-13, 96), (-4, 97), (-4, 100), (-14, 100)]), fill=255)
        else:
            d.polygon(P([(0.5, 50), (8.5, 50), (7.5, 98), (1.5, 98)]), fill=255)
            d.polygon(P([(-8.5, 50), (-0.5, 50), (-1.5, 98), (-7.5, 98)]), fill=255)
            d.polygon(P([(1, 96), (11, 97), (11, 100), (1, 100)]), fill=255)
            d.polygon(P([(-8, 96), (2, 97), (2, 100), (-8, 100)]), fill=255)
        if kind == "woman":
            d.polygon(P([(-6, 2), (7, 2), (9, 24), (-8, 24)]), fill=255)            # scarf / hair
    m = m.resize((Wd // S, Hh // S), Image.LANCZOS)
    # B/W photographic feel: slight tonal variation inside the figure
    w_, h_ = m.size
    grad = np.linspace(tone + 20, tone - 10, h_)[:, None] * np.ones((1, w_))
    grad += np.random.normal(0, 6, (h_, w_))
    body = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8)).convert("RGB")
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    edge = m.filter(ImageFilter.MaxFilter(3))  # thin white cut edge
    out.paste(Image.new("RGBA", m.size, (245, 243, 238, 255)), (0, 0), edge)
    out.paste(body.convert("RGBA"), (0, 0), m)
    return out


def place_person(img, kind, foot_x, foot_y, h, facing=1, tone=40):
    p = person(kind, h, facing, tone)
    w_, h_ = p.size
    sh = Image.new("RGBA", (int(h * 0.5), int(h * 0.08) + 4), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([0, 0, sh.size[0] - 1, sh.size[1] - 1], fill=(30, 25, 20, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    img.alpha_composite(sh, (int(foot_x - sh.size[0] / 2 + h * 0.12), int(foot_y - sh.size[1] / 2)))
    img.alpha_composite(p, (int(foot_x - w_ / 2), int(foot_y - h_)))


# =================================================================== build
def main(top_p, eye_p, aer_p, out_dir):
    sheet = paper()
    d = ImageDraw.Draw(sheet, "RGBA")

    # ---------- header
    text(d, (150, 120), "CONCEPT MANIFESTO", font("Inter-SemiBold", 34), col=INK, track=9)
    text(d, (2330, 120), "AFFORDABLE HOUSING CLUSTER  /  SHEET 01", font("Inter-Regular", 26),
         col=PENCIL, track=4, anchor="ra")
    # (right-anchored tracked text: draw manually)
    pline(d, (110, 185), (2370, 185), a=120, w=2, over=40)
    pline(d, (150, 60), (150, 3460), a=40, w=1, passes=1)              # construction verticals
    pline(d, (2330, 60), (2330, 3460), a=40, w=1, passes=1)

    # ---------- title
    ft = font("InterDisplay-Bold", 132)
    fy = font("InterDisplay-LightItalic", 132)
    parts = [("INTERCONNECTED ", ft, INK), ("yet ", fy, TERRA), ("PRIVATE", ft, INK)]
    tot = sum(d.textlength(s, font=f) for s, f, _ in parts)
    x = (W - tot) / 2 - 40
    for s, f, c in parts:
        d.text((x, 250), s, font=f, fill=c + (255,))
        x += d.textlength(s, font=f)
    text(d, (W / 2 - 40, 425), "homes, people and shared spaces  —  held together, kept apart",
         font("Inter-Light", 34), col=PENCIL, anchor="ma", track=2)
    pline(d, (110, 505), (2370, 505), a=60, w=1, over=40, passes=1)

    # ---------- main visual: eye-level perspective, sky cut out
    eye = Image.open(eye_p).crop((48, 290, 1000, 1150))
    eye = treat(eye)
    EW = 1620
    eye = eye.resize((EW, int(eye.size[1] * EW / eye.size[0])), Image.LANCZOS)
    eye = cut_sky(eye)
    k = EW / 952.0  # crop px -> sheet px
    EX, EY = 120, 560

    # people on the path / courtyard (coords in original crop px)
    place_person(eye, "walk", 505 * k, 752 * k, int(150 * k), facing=-1, tone=45)   # at private door
    place_person(eye, "man", 770 * k, 792 * k, int(178 * k), facing=-1, tone=35)   # talking pair
    place_person(eye, "woman", 830 * k, 798 * k, int(172 * k), facing=-1, tone=60)
    place_person(eye, "child", 650 * k, 812 * k, int(105 * k), facing=1, tone=40)   # on the green
    place_person(eye, "man", 600 * k, 640 * k, int(62 * k), facing=1, tone=60)     # back courtyard
    place_person(eye, "woman", 627 * k, 642 * k, int(60 * k), facing=-1, tone=70)

    # construction lines from the image edges
    eh = eye.size[1]
    for yy in (EY, EY + eh):
        pline(d, (60, yy), (2420, yy), a=45, w=1, passes=1)
    pline(d, (EX + EW, 520), (EX + EW, 2420), a=45, w=1, passes=1)
    sheet.alpha_composite(eye, (EX, EY))
    d = ImageDraw.Draw(sheet, "RGBA")

    # ---------- aerial view, taped top-right
    aer = Image.open(aer_p).crop((0, 0, 1080, 1125))
    aer = treat(aer)
    AW = 640
    aer = aer.resize((AW, int(aer.size[1] * AW / aer.size[0])), Image.LANCZOS).convert("RGBA")
    ak = AW / 1080.0
    place_person(aer, "walk", 600 * ak, 600 * ak, 34, facing=-1, tone=40)
    place_person(aer, "man", 520 * ak, 770 * ak, 30, facing=1, tone=45)
    place_person(aer, "woman", 545 * k * 0 + 548 * ak, 772 * ak, 29, facing=-1, tone=60)
    aerf = framed(aer, 12)
    AX, AY = 1715, 585
    paste_shadow(sheet, aerf, AX, AY, angle=-1.6)
    tape(sheet, AX + 120, AY + 8, ang=-8)
    tape(sheet, AX + 560, AY + 18, ang=6)
    d = ImageDraw.Draw(sheet, "RGBA")
    text(d, (AX + 40, AY + aerf.size[1] + 24), "aerial — the court between brick volumes",
         font("Inter-Italic", 23), col=PENCIL)

    # ---------- small top view, bottom-left over the perspective
    top = Image.open(top_p).crop((40, 0, 1080, 1440)).rotate(90, expand=True)
    top = treat(top, sat=0.55, contrast=1.0)
    TW = 520
    top = top.resize((TW, int(top.size[1] * TW / top.size[0])), Image.LANCZOS).convert("RGBA")
    td = ImageDraw.Draw(top, "RGBA")
    # mark the central L-shaped courtyard and one private entrance
    tw, th = top.size
    td.ellipse([tw * 0.36, th * 0.30, tw * 0.66, th * 0.72], outline=TERRA + (230,), width=3)
    topf = framed(top, 12)
    TX, TY = 70, EY + eh - 250
    paste_shadow(sheet, topf, TX, TY, angle=1.2)
    tape(sheet, TX + topf.size[0] - 40, TY + 10, w=120, ang=35)
    d = ImageDraw.Draw(sheet, "RGBA")
    text(d, (TX + 10, TY + topf.size[1] + 26), "CLUSTER — TOP VIEW", font("Inter-SemiBold", 22),
         col=INK, track=4)
    text(d, (TX + 10, TY + topf.size[1] + 58), "houses turned to frame one shared court",
         font("Inter-Italic", 22), col=PENCIL)

    # ---------- annotations on the perspective
    fa = font("Inter-Regular", 25)
    notes = [
        # (point in crop px, label position in crop px, label)
        ((110, 30), (545, 18), "jaali parapet — filtered privacy"),
        ((250, 420), (545, 230), "private balcony over the court"),
        ((452, 655), (150, 545), "individual entrance + sunshade"),
        ((565, 655), (545, 560), "semi-private courtyard"),
        ((690, 690), (735, 540), "pedestrian path"),
        ((610, 805), (335, 832), "shared green pocket"),
    ]
    for (px, py), (lx, ly), lab in notes:
        sx, sy = EX + px * k, EY + py * k
        lx, ly = EX + lx * k, EY + ly * k
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], outline=INK + (230,), width=2)
        tl = d.textlength(lab, font=fa)
        right = lx > sx
        ex = lx - 8 if right else lx + tl + 8
        pline(d, (sx, sy), (ex, ly + 14), col=INK, a=210, w=2, jit=0.5, passes=1)
        d.rectangle([lx - 6, ly - 4, lx + tl + 6, ly + 33], fill=PAPER + (225,))
        d.text((lx, ly), lab, font=fa, fill=INK + (255,))

    # ---------- privacy gradient (right column)
    GX, GY, GW = 1800, 1370, 480
    text(d, (GX, GY), "PRIVACY GRADIENT", font("Inter-SemiBold", 30), col=INK, track=5)
    text(d, (GX, GY + 44), "from the door step to the street", font("Inter-Italic", 23), col=PENCIL)
    cy0 = GY + 100
    S = GW
    rings = [  # (inset, fill colour, alpha)
        (0, (200, 196, 186), 90),
        (45, OLIVE, 70),
        (95, OLIVE, 140),
        (150, TERRA, 205),
    ]
    for inset, c, al in rings:
        x0, y0 = GX + inset, cy0 + inset
        s = S - 2 * inset
        d.rectangle([x0, y0, x0 + s, y0 + s], fill=c + (al,))
        prect(d, x0, y0, s, s, col=INK, a=170, w=2, jit=0.8)
    # four little houses in the centre ring + doors
    cxm, cym = GX + S / 2, cy0 + S / 2
    for dx, dy in ((-30, -38), (30, -38), (-30, 20), (30, 20)):
        hx, hy = cxm + dx - 22, cym + dy - 22
        d.rectangle([hx, hy, hx + 44, hy + 44], fill=(246, 242, 234, 255))
        prect(d, hx, hy, 44, 44, col=INK, a=230, w=2, jit=0.4, over=3)
    # labels on the rings
    fr = font("Inter-SemiBold", 19)
    ring_labels = [("PUBLIC — street", 0), ("SEMI-PUBLIC — gathering", 45),
                   ("SEMI-PRIVATE — court", 95)]
    for lab, off in ring_labels:
        d.text((GX + off + 10, cy0 + off + 12), lab, font=fr, fill=INK + (230,))
    d.text((cxm, cym + 50), "PRIVATE", font=fr, fill=(250, 246, 238, 255), anchor="ma")

    # legend
    ly = cy0 + S + 40
    leg = [
        (TERRA, 205, "Private", "the house, its own door and roof terrace"),
        (OLIVE, 140, "Semi-private", "cluster courtyard shared by a few families"),
        (OLIVE, 70, "Semi-public", "green pockets & gathering spots on the path"),
        ((200, 196, 186), 120, "Public", "neighbourhood streets and corner shops"),
    ]
    for c, al, h1, h2 in leg:
        d.rectangle([GX, ly + 4, GX + 34, ly + 38], fill=c + (al,))
        prect(d, GX, ly + 4, 34, 34, col=INK, a=180, w=1, jit=0.4, over=3)
        d.text((GX + 52, ly), h1.upper(), font=font("Inter-SemiBold", 22), fill=INK + (255,))
        d.text((GX + 52, ly + 30), h2, font=font("Inter-Regular", 20), fill=PENCIL + (255,))
        ly += 78
    d = ImageDraw.Draw(sheet, "RGBA")

    # ---------- manifesto paragraph
    MY = EY + eh + 75
    MX, MW = 700, 1020
    text(d, (MX, MY), "MANIFESTO", font("Inter-SemiBold", 24), col=TERRA, track=6)
    q = ("“Creating an interconnected living environment where homes, people and shared "
         "spaces come together, while preserving the privacy and individuality of every household.”")
    fq = font("serif_i", 50)
    yy = MY + 48
    for line in wrap(d, q, fq, MW):
        d.text((MX, yy), line, font=fq, fill=INK + (255,))
        yy += 66
    fs = font("Inter-Regular", 25)
    small = ("Affordable brick houses are turned in different directions so that every door opens "
             "onto its own threshold, while together they frame one shared green court and a "
             "continuous pedestrian path. Privacy is not achieved by walls alone but by orientation, "
             "level and distance.")
    yy += 20
    for line in wrap(d, small, fs, MW):
        d.text((MX, yy), line, font=fs, fill=PENCIL + (255,))
        yy += 38

    # ---------- six concept sketches
    SY = max(yy, ly) + 170
    pline(d, (60, SY - 60), (2420, SY - 60), a=110, w=2, over=0)
    text(d, (150, SY - 40 - 75), "CONCEPT DIAGRAMS", font("Inter-SemiBold", 24), col=TERRA, track=6)
    n, gap = 6, 34
    bw = (2330 - 150 - gap * (n - 1)) / n
    bh = min(bw * 1.3, H - 95 - 150 - SY)
    titles = ["Interconnected Living", "Privacy & Individuality", "Shared Spaces",
              "Spatial Continuity", "Social Interaction", "Incremental Growth"]
    subs = ["houses linked by one path network", "offset doors, no direct overlooking",
            "homes framing a common green", "one path flows through the cluster",
            "edges where neighbours meet", "rooms and floors added over time"]
    for i in range(n):
        bx = 150 + i * (bw + gap)
        prect(d, bx, SY, bw, bh, col=PENCIL, a=90, w=1, jit=0.6, over=10)
        sketch(d, i, bx, SY, bw, bh)
        d.text((bx, SY + bh + 22), f"0{i+1}", font=font("Inter-SemiBold", 26), fill=TERRA + (255,))
        d.text((bx + 48, SY + bh + 22), titles[i], font=font("Inter-SemiBold", 24), fill=INK + (255,))
        d.text((bx, SY + bh + 60), subs[i], font=font("Inter-Regular", 20), fill=PENCIL + (255,))

    # ---------- footer
    FY = H - 95
    pline(d, (110, FY), (2370, FY), a=90, w=1, over=40, passes=1)
    d.text((150, FY + 22), "concept stage  ·  housing cluster  ·  brick, courtyard, threshold",
           font=font("Inter-Regular", 22), fill=PENCIL + (255,))
    d.text((2330, FY + 22), "A3", font=font("Inter-SemiBold", 22), fill=PENCIL + (255,), anchor="ra")

    # unify everything with a light paper grain on top
    g = np.random.normal(0, 4, (H, W)).astype(np.float32)
    g = Image.fromarray(np.clip(128 + g, 0, 255).astype(np.uint8)).convert("RGB")
    out = sheet.convert("RGB")
    out = Image.blend(out, Image.composite(out, g, Image.new("L", (W, H), 245)), 0.35)
    out.save(f"{out_dir}/Interconnected_Yet_Private_Manifesto_A3.png", dpi=(212, 212))
    out.save(f"{out_dir}/Interconnected_Yet_Private_Manifesto_A3.pdf", resolution=212)
    out.resize((W // 3, H // 3), Image.LANCZOS).save(f"{out_dir}/preview_small.png")


# ------------------------------------------------------- concept sketches
def house(d, x, y, s, fill=(246, 242, 234), a=230, door=None):
    d.rectangle([x, y, x + s, y + s], fill=fill + (255,))
    prect(d, x, y, s, s, col=INK, a=a, w=2, jit=0.6, over=4)
    if door:  # small terracotta door mark on one side
        side = door
        L = s * 0.3
        if side == "s":
            pline(d, (x + s / 2 - L / 2, y + s), (x + s / 2 + L / 2, y + s), col=TERRA, a=255, w=5, jit=0.2, passes=1)
        if side == "n":
            pline(d, (x + s / 2 - L / 2, y), (x + s / 2 + L / 2, y), col=TERRA, a=255, w=5, jit=0.2, passes=1)
        if side == "e":
            pline(d, (x + s, y + s / 2 - L / 2), (x + s, y + s / 2 + L / 2), col=TERRA, a=255, w=5, jit=0.2, passes=1)
        if side == "w":
            pline(d, (x, y + s / 2 - L / 2), (x, y + s / 2 + L / 2), col=TERRA, a=255, w=5, jit=0.2, passes=1)


def blob(d, x, y, w, h, col=OLIVE, a=120):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=col + (a,))
    prect(d, x, y, w, h, col=OLIVE, a=200, w=1, jit=0.6, over=2)


def sketch(d, i, bx, by, bw, bh):
    cx, cy = bx + bw / 2, by + bh / 2
    s = bw * 0.2
    if i == 0:  # interconnected living
        pts = [(cx - bw * 0.3, cy - bh * 0.28), (cx + bw * 0.3, cy - bh * 0.3),
               (cx - bw * 0.28, cy + bh * 0.3), (cx + bw * 0.3, cy + bh * 0.26)]
        for p in pts:
            pline(d, p, (cx, cy), col=PENCIL, a=200, w=2)
            pline(d, (p[0] + 8, p[1] + 8), (cx + 8, cy + 8), col=PENCIL, a=110, w=1, passes=1)
        blob(d, cx - 30, cy - 30, 60, 60, a=150)
        for p in pts:
            house(d, p[0] - s / 2, p[1] - s / 2, s)
    elif i == 1:  # privacy & individuality
        house(d, bx + bw * 0.12, by + bh * 0.18, s * 1.3, door="s")
        house(d, bx + bw * 0.56, by + bh * 0.48, s * 1.3, door="e")
        hatch(d, bx + bw * 0.12, by + bh * 0.18 + s * 1.3 + 4, s * 1.3, 30, step=8, col=TERRA, a=150)
        hatch(d, bx + bw * 0.56 + s * 1.3 + 4, by + bh * 0.48, 26, s * 1.3, step=8, col=TERRA, a=150)
        # blocked direct view
        p, q = (bx + bw * 0.12 + s * 0.65, by + bh * 0.18 + s * 1.3), (bx + bw * 0.56, by + bh * 0.48 + s * 0.6)
        dashed(d, p, q, col=PENCIL, a=180, dash=9, gap=7)
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        pline(d, (mx - 12, my - 12), (mx + 12, my + 12), col=TERRA, a=255, w=3, passes=1)
        pline(d, (mx - 12, my + 12), (mx + 12, my - 12), col=TERRA, a=255, w=3, passes=1)
    elif i == 2:  # shared spaces: houses round an L-court
        blob(d, cx - bw * 0.2, cy - bh * 0.2, bw * 0.4, bh * 0.16, a=140)
        blob(d, cx - bw * 0.2, cy - bh * 0.06, bw * 0.17, bh * 0.28, a=140)
        for hx, hy in ((0.08, 0.08), (0.42, 0.06), (0.7, 0.1), (0.7, 0.42),
                       (0.62, 0.7), (0.32, 0.74), (0.06, 0.62), (0.06, 0.34)):
            house(d, bx + bw * hx, by + bh * hy, s * 0.95)
    elif i == 3:  # spatial continuity
        for hx, hy in ((0.08, 0.1), (0.5, 0.06), (0.24, 0.44), (0.66, 0.4), (0.1, 0.74), (0.52, 0.74)):
            house(d, bx + bw * hx, by + bh * hy, s * 1.05)
        path = [(bx + 8, by + bh * 0.36), (bx + bw * 0.42, by + bh * 0.33), (bx + bw * 0.55, by + bh * 0.62),
                (bx + bw * 0.86, by + bh * 0.66), (bx + bw - 6, by + bh * 0.9)]
        for a_, b_ in zip(path, path[1:]):
            dashed(d, a_, b_, col=TERRA, a=255, w=3, dash=12, gap=8)
        arrow(d, path[-2], path[-1], col=TERRA, a=255, w=3)
    elif i == 4:  # social interaction
        blob(d, bx + bw * 0.14, by + bh * 0.2, bw * 0.72, bh * 0.6, a=90)
        people = [(0.33, 0.4), (0.42, 0.44), (0.6, 0.38), (0.36, 0.64), (0.62, 0.62), (0.68, 0.66)]
        for px, py in people:
            x_, y_ = bx + bw * px, by + bh * py
            d.ellipse([x_ - 8, y_ - 8, x_ + 8, y_ + 8], fill=INK + (240,))
        for ccx, ccy, r in ((0.38, 0.42, 0.13), (0.64, 0.64, 0.12), (0.5, 0.5, 0.26)):
            x_, y_, rr = bx + bw * ccx, by + bh * ccy, bw * r
            for k in range(36):
                if k % 2:
                    continue
                a0, a1 = k * 10, k * 10 + 10
                d.arc([x_ - rr, y_ - rr, x_ + rr, y_ + rr], a0, a1, fill=TERRA + (220,), width=2)
        for hx, hy in ((0.02, 0.04), (0.76, 0.04), (0.02, 0.78), (0.76, 0.78)):
            house(d, bx + bw * hx, by + bh * hy, s * 0.9)
    elif i == 5:  # incremental growth (elevation)
        gx, gw_, fh = bx + bw * 0.24, bw * 0.52, bh * 0.2
        gy = by + bh * 0.82
        pline(d, (bx + 10, gy), (bx + bw - 10, gy), col=INK, a=230, w=3)
        d.rectangle([gx, gy - fh, gx + gw_, gy], fill=(196, 120, 92, 200))
        prect(d, gx, gy - fh, gw_, fh, col=INK, a=230, w=2, over=4)
        for lvl in (1, 2):
            y_ = gy - fh * (lvl + 1)
            ww = gw_ if lvl == 1 else gw_ * 0.55
            for (p, q) in (((gx, y_), (gx + ww, y_)), ((gx + ww, y_), (gx + ww, y_ + fh)),
                           ((gx, y_), (gx, y_ + fh))):
                dashed(d, p, q, col=INK, a=200, w=2, dash=10, gap=7)
            d.text((gx + gw_ + 30, y_ + fh / 2), f"+{lvl}", font=font("Inter-Regular", 22),
                   fill=PENCIL + (255,), anchor="lm")
        d.text((gx + gw_ + 30, gy - fh / 2), "G", font=font("Inter-Regular", 22),
               fill=PENCIL + (255,), anchor="lm")
        arrow(d, (gx - 30, gy - 10), (gx - 30, gy - fh * 3 + 10), col=TERRA, a=255, w=3)


if __name__ == "__main__":
    main(*sys.argv[1:5])
