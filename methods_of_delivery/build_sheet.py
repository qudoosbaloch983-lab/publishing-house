#!/usr/bin/env python3
"""Generates the METHODS OF DELIVERY A3 infographic sheet as SVG (mm units).

Run:  python3 build_sheet.py  ->  methods_of_delivery.svg / .html
Then: node render.js           ->  PDF (vector) + 300 dpi PNG
"""
import math, base64, os

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(HERE, "fonts"))

# ---------------------------------------------------------------- palette
BG = "#F4F1ED"; PANEL = "#EBE7E2"; PANEL2 = "#E4DFDA"
GREY = "#B0AFAB"; GREY_L = "#D5D3CF"; GREY_D = "#8F8D89"
ROSE = "#B57D77"; ROSE_L = "#DDBDB7"; ROSE_D = "#9C6761"
TERRA = "#C47765"; TERRA_L = "#E0AE9F"; TERRA_D = "#A65F50"
PEACH = "#E8B39B"; PEACH_L = "#F4DACC"; PEACH_D = "#D69A80"
INK = "#3A3431"; INK2 = "#6E6561"

# house face sets: (top, left/front, right/side)
H_BASE = ("#E3C4BC", TERRA, ROSE_D)
H_EXP = (PEACH_L, PEACH, PEACH_D)
H_SHOP = ("#E7E2DC", GREY, GREY_D)
H_CENTRE = (PEACH_L, PEACH, PEACH_D)
GROUND = ("#E6E1DB", "#CEC8C1", "#BDB6AE")

C30 = math.cos(math.radians(30))
out = []
MARK = {}


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def add(s):
    out.append(s)


def style(fill="none", stroke=INK, sw=0.18, dash=None, op=None, extra=""):
    s = f'fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="round" stroke-linecap="round"'
    if dash:
        s += f' stroke-dasharray="{dash}"'
    if op is not None:
        s += f' opacity="{op}"'
    return s + extra


def poly(pts, **kw):
    return f'<polygon points="{" ".join(f(x)+","+f(y) for x, y in pts)}" {style(**kw)}/>'


def pline(pts, **kw):
    return f'<polyline points="{" ".join(f(x)+","+f(y) for x, y in pts)}" {style(**kw)}/>'


def line(x1, y1, x2, y2, **kw):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" {style(**kw)}/>'


def circ(x, y, r, **kw):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" {style(**kw)}/>'


def rect(x, y, w, h, rx=0, **kw):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" {style(**kw)}/>'


def path(d, **kw):
    return f'<path d="{d}" {style(**kw)}/>'


def text(x, y, s, size=2.0, weight=400, anchor="start", fill=INK, ls=0.0, italic=False, op=None):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{f(ls)}"' if ls else ""
    i = ' font-style="italic"' if italic else ""
    o = f' opacity="{op}"' if op is not None else ""
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{f(size)}" font-weight="{weight}" fill="{fill}"{a}{l}{i}{o}>{s}</text>'


def mtext(x, y, lines, size=1.7, lh=None, **kw):
    lh = lh or size * 1.25
    return "".join(text(x, y + i * lh, s, size, **kw) for i, s in enumerate(lines))


def arrow(x1, y1, x2, y2, color=INK, sw=0.3, head=1.3, dash=None, op=None):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    s = line(x1, y1, bx, by, stroke=color, sw=sw, dash=dash, op=op)
    p1 = (x2, y2)
    p2 = (bx + head * 0.45 * math.sin(a), by - head * 0.45 * math.cos(a))
    p3 = (bx - head * 0.45 * math.sin(a), by + head * 0.45 * math.cos(a))
    return s + poly([p1, p2, p3], fill=color, stroke=color, sw=0.05, op=op)


def arrowhead(x, y, ang, color=INK, head=1.3):
    bx, by = x - head * math.cos(ang), y - head * math.sin(ang)
    return poly([(x, y), (bx + head * .45 * math.sin(ang), by - head * .45 * math.cos(ang)),
                 (bx - head * .45 * math.sin(ang), by + head * .45 * math.cos(ang))],
                fill=color, stroke=color, sw=0.05)


def chevron(x, y, size=2.2, color=TERRA):
    return pline([(x - size * .45, y - size * .6), (x + size * .3, y), (x - size * .45, y + size * .6)],
                 stroke=color, sw=0.45)


# ---------------------------------------------------------------- isometric
class Iso:
    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k

    def p(self, x, y, z=0):
        return (self.ox + (x - y) * C30 * self.k, self.oy + (x + y) * 0.5 * self.k - z * self.k)

    def poly(self, pts3, **kw):
        return poly([self.p(*q) for q in pts3], **kw)

    def pline(self, pts3, **kw):
        return pline([self.p(*q) for q in pts3], **kw)

    def line(self, a, b, **kw):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        return line(x1, y1, x2, y2, **kw)

    def rect(self, x, y, w, d, z=0, **kw):
        return self.poly([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], **kw)

    def box(self, x, y, z, w, d, h, faces=H_BASE, sw=0.16, stroke=INK, dashed=False, op=None):
        top, lf, rt = faces
        if dashed:
            kw = dict(fill=PEACH_L, stroke=TERRA, sw=0.2, dash="0.6,0.45", op=0.75)
            return (self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], **kw)
                    + self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], **kw)
                    + self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], **kw)
                    + self.line((x, y, z), (x, y, z + h), stroke=TERRA, sw=0.15, dash="0.6,0.45")
                    + self.line((x, y, z), (x + w, y, z), stroke=TERRA, sw=0.15, dash="0.6,0.45")
                    + self.line((x, y, z), (x, y + d, z), stroke=TERRA, sw=0.15, dash="0.6,0.45"))
        s = self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], fill=lf, stroke=stroke, sw=sw, op=op)
        s += self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], fill=rt, stroke=stroke, sw=sw, op=op)
        s += self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], fill=top, stroke=stroke, sw=sw, op=op)
        return s

    def lface(self, yplane, x0, x1, z0, z1, **kw):
        return self.poly([(x0, yplane, z0), (x1, yplane, z0), (x1, yplane, z1), (x0, yplane, z1)], **kw)

    def rface(self, xplane, y0, y1, z0, z1, **kw):
        return self.poly([(xplane, y0, z0), (xplane, y1, z0), (xplane, y1, z1), (xplane, y0, z1)], **kw)

    def shadow(self, x, y, w, d, h, z=0):
        # cast toward +x (screen right-down), soft
        L = h * 0.75
        pts = [(x, y + d), (x + w, y + d), (x + w + L, y + d), (x + w + L, y), (x + w, y)]
        return self.poly([(a, b, z) for a, b in pts], fill=INK, stroke="none", sw=0, op=0.09)

    def house(self, x, y, w, d, h, z=0, faces=H_BASE, door=True, win=True, dashed=False, parapet=True):
        s = self.box(x, y, z, w, d, h, faces, dashed=dashed)
        if dashed:
            return s
        k = self.k
        if door:
            dx = x + w * 0.22
            s += self.lface(y + d, dx, dx + min(1.1, w * .22), z, z + min(h * 0.68, 2.2), fill=INK, stroke="none", sw=0, op=0.75)
        if win:
            wx = x + w * 0.58
            s += self.lface(y + d, wx, wx + w * .22, z + h * .45, z + h * .75, fill=PEACH_L, stroke=INK, sw=0.1)
            s += self.rface(x + w, y + d * .3, y + d * .62, z + h * .45, z + h * .75, fill=PEACH_L, stroke=INK, sw=0.1)
        if parapet:
            s += self.pline([(x, y + d, z + h + 0.25), (x + w, y + d, z + h + .25), (x + w, y, z + h + .25)], stroke=INK, sw=0.1, op=0.6)
            s += self.line((x, y + d, z + h), (x, y + d, z + h + .25), stroke=INK, sw=0.1, op=.6)
            s += self.line((x + w, y + d, z + h), (x + w, y + d, z + h + .25), stroke=INK, sw=0.1, op=.6)
            s += self.line((x + w, y, z + h), (x + w, y, z + h + .25), stroke=INK, sw=0.1, op=.6)
        return s

    def ground(self, w, d, t=1.2, faces=GROUND, sw=0.16):
        return self.box(0, 0, -t, w, d, t, faces, sw=sw)


# ---------------------------------------------------------------- figures + trees
def person(X, Y, h=3.0, fill=TERRA, kind="m"):
    r = h * 0.115
    s = circ(X, Y - h + r, r, fill=INK, stroke="none", sw=0)
    sh = Y - h + 2.25 * r
    if kind == "f":  # long kameez / dupatta silhouette
        d = (f"M{f(X-h*.13)},{f(sh+h*.04)} Q{f(X)},{f(sh-h*.05)} {f(X+h*.13)},{f(sh+h*.04)} "
             f"L{f(X+h*.19)},{f(Y-h*.22)} L{f(X-h*.19)},{f(Y-h*.22)} Z")
        s += path(d, fill=fill, stroke=INK, sw=0.08)
        s += line(X - h * .06, Y - h * .22, X - h * .06, Y, stroke=INK, sw=h * .045)
        s += line(X + h * .06, Y - h * .22, X + h * .06, Y, stroke=INK, sw=h * .045)
    else:
        d = (f"M{f(X-h*.15)},{f(sh+h*.04)} Q{f(X)},{f(sh-h*.05)} {f(X+h*.15)},{f(sh+h*.04)} "
             f"L{f(X+h*.12)},{f(Y-h*.42)} L{f(X-h*.12)},{f(Y-h*.42)} Z")
        s += path(d, fill=fill, stroke=INK, sw=0.08)
        s += line(X - h * .055, Y - h * .43, X - h * .07, Y, stroke=INK, sw=h * .06)
        s += line(X + h * .055, Y - h * .43, X + h * .07, Y, stroke=INK, sw=h * .06)
    return s


def tree(X, Y, size=4.0, c1=ROSE, c2=TERRA_L, shadow=True):
    s = ""
    if shadow:
        s += f'<ellipse cx="{f(X+size*.18)}" cy="{f(Y)}" rx="{f(size*.32)}" ry="{f(size*.12)}" fill="{INK}" opacity="0.10"/>'
    s += line(X, Y, X, Y - size * .55, stroke=INK, sw=size * .05)
    cy = Y - size * .78
    for dx, dy, r, c in [(-.17, .06, .26, c1), (.17, .04, .27, c1), (0, -.14, .3, c1), (-.05, -.06, .2, c2), (.1, -.2, .12, c2)]:
        s += circ(X + dx * size, cy + dy * size, r * size, fill=c, stroke=INK if c == c1 else "none", sw=0.08, op=0.95)
    return s


def coin(x, y, r=1.0, fill=PEACH):
    return circ(x, y, r, fill=fill, stroke=INK, sw=0.12) + circ(x, y, r * .62, stroke=INK, sw=0.08, op=0.6)


def coin_stack(x, y, n=3, r=1.3, fill=PEACH):
    s = ""
    for i in range(n):
        yy = y - i * r * 0.42
        s += f'<ellipse cx="{f(x)}" cy="{f(yy+r*.18)}" rx="{f(r)}" ry="{f(r*.42)}" fill="{fill}" stroke="{INK}" stroke-width="0.1"/>'
        s += f'<ellipse cx="{f(x)}" cy="{f(yy)}" rx="{f(r)}" ry="{f(r*.42)}" fill="{PEACH_L if fill==PEACH else fill}" stroke="{INK}" stroke-width="0.1"/>'
    return s


# ---------------------------------------------------------------- icons (stakeholders)
def ic_government(x, y, s=1.0, fill=GREY_L):
    g = ""
    w = 9 * s
    g += poly([(x - w / 2, y - 3.6 * s), (x, y - 6.2 * s), (x + w / 2, y - 3.6 * s)], fill=GREY, stroke=INK, sw=0.15)
    g += rect(x - w / 2, y - 3.6 * s, w, 0.7 * s, fill=fill, stroke=INK, sw=0.15)
    for i in range(4):
        cx = x - w / 2 + (i + 0.5) * w / 4
        g += rect(cx - .45 * s, y - 2.9 * s, .9 * s, 3.4 * s, fill=BG, stroke=INK, sw=0.12)
    g += rect(x - w / 2 - .5 * s, y + .5 * s, w + s, .6 * s, fill=fill, stroke=INK, sw=0.15)
    g += rect(x - w / 2 - 1 * s, y + 1.1 * s, w + 2 * s, .6 * s, fill=GREY, stroke=INK, sw=0.15)
    return g


def ic_bank(x, y, s=1.0):
    g = ""
    g += rect(x - 4.2 * s, y - 4.6 * s, 6.2 * s, 6.3 * s, fill=ROSE_L, stroke=INK, sw=0.15)
    for r in range(3):
        for c in range(3):
            g += rect(x - 3.5 * s + c * 1.9 * s, y - 3.9 * s + r * 1.8 * s, 1.0 * s, 1.0 * s, fill=BG, stroke=INK, sw=0.08)
    g += coin_stack(x + 2.6 * s, y + 1.0 * s, 4, 1.5 * s, PEACH)
    return g


def ic_crane(x, y, s=1.0, col=TERRA):
    g = ""
    mx = x - 2.2 * s
    g += line(mx, y + 1.6 * s, mx, y - 5.4 * s, stroke=INK, sw=0.35 * s)
    for i in range(6):
        yy = y + 1.6 * s - i * 1.15 * s
        g += line(mx - .5 * s, yy, mx + .5 * s, yy - 1.15 * s, stroke=INK, sw=0.1)
    g += line(mx - 2.0 * s, y - 5.4 * s, x + 4.6 * s, y - 5.4 * s, stroke=col, sw=0.45 * s)
    g += line(mx, y - 6.8 * s, mx - 2.0 * s, y - 5.4 * s, stroke=INK, sw=0.1)
    g += line(mx, y - 6.8 * s, x + 4.6 * s, y - 5.4 * s, stroke=INK, sw=0.1)
    g += rect(mx - 2.6 * s, y - 5.6 * s, 1.3 * s, 1.0 * s, fill=GREY, stroke=INK, sw=0.1)
    g += line(x + 2.8 * s, y - 5.4 * s, x + 2.8 * s, y - 2.6 * s, stroke=INK, sw=0.08)
    g += rect(x + 1.9 * s, y - 2.6 * s, 1.8 * s, 1.2 * s, fill=PEACH, stroke=INK, sw=0.1)
    g += rect(x + .4 * s, y - .4 * s, 4.4 * s, 2.0 * s, fill=TERRA_L, stroke=INK, sw=0.12)
    g += line(mx - 1.2 * s, y + 1.6 * s, x + 5.2 * s, y + 1.6 * s, stroke=INK, sw=0.2)
    return g


def ic_family(x, y, s=1.0):
    g = ""
    g += pline([(x - 4.5 * s, y + 1.6 * s), (x - 4.5 * s, y - 3.0 * s), (x - 1.2 * s, y - 5.8 * s), (x + 2.1 * s, y - 3.0 * s), (x + 2.1 * s, y - 1.6 * s)],
               stroke=INK2, sw=0.15, dash="0.5,0.4")
    g += person(x - 2.6 * s, y + 1.6 * s, 5.0 * s, TERRA)
    g += person(x + 0.2 * s, y + 1.6 * s, 4.6 * s, PEACH, "f")
    g += person(x + 2.6 * s, y + 1.6 * s, 3.0 * s, ROSE)
    g += person(x + 4.4 * s, y + 1.6 * s, 2.4 * s, PEACH, "f")
    return g


def ic_architect(x, y, s=1.0):
    g = ""
    # drawing sheet with a plan + set square
    g += poly([(x - 4.4 * s, y + 1.4 * s), (x + 2.4 * s, y + 1.4 * s), (x + 3.6 * s, y - 3.6 * s), (x - 3.2 * s, y - 3.6 * s)], fill=BG, stroke=INK, sw=0.14)
    g += poly([(x - 3.0 * s, y + .6 * s), (x + 0.4 * s, y + .6 * s), (x + 1.2 * s, y - 2.6 * s), (x - 2.2 * s, y - 2.6 * s)], fill=ROSE_L, stroke=INK, sw=0.12)
    g += line(x - 1.3 * s, y + .6 * s, x - .5 * s, y - 2.6 * s, stroke=INK, sw=0.12)
    g += line(x - 2.6 * s, y - 1.0 * s, x - 0.9 * s, y - 1.0 * s, stroke=INK, sw=0.12)
    g += poly([(x + 1.6 * s, y + 0.8 * s), (x + 4.8 * s, y + 0.8 * s), (x + 4.8 * s, y - 2.4 * s)], fill="none", stroke=TERRA, sw=0.3)
    g += line(x + 2.2 * s, y - 4.6 * s, x + 4.2 * s, y - 2.0 * s, stroke=INK, sw=0.35)
    g += circ(x + 2.2 * s, y - 4.6 * s, .25 * s, fill=PEACH, stroke=INK, sw=0.08)
    return g


def ic_contractor(x, y, s=1.0):
    g = ""
    for r in range(3):
        off = (r % 2) * 1.0 * s
        for c in range(3):
            g += rect(x - .6 * s + off + c * 2.0 * s, y - .3 * s - r * 1.0 * s, 2.0 * s, 1.0 * s, fill=TERRA_L if (r + c) % 2 else TERRA, stroke=INK, sw=0.1)
    g += person(x - 2.6 * s, y + 0.7 * s, 5.0 * s, GREY)
    # hard hat
    g += path(f"M{f(x-3.45*s)},{f(y-3.6*s)} Q{f(x-2.6*s)},{f(y-4.75*s)} {f(x-1.75*s)},{f(y-3.6*s)} Z", fill=PEACH, stroke=INK, sw=0.1)
    g += line(x - 3.8 * s, y - 3.6 * s, x - 1.5 * s, y - 3.6 * s, stroke=INK, sw=0.18)
    return g


def ic_community(x, y, s=1.0):
    g = f'<ellipse cx="{f(x)}" cy="{f(y+.2*s)}" rx="{f(3.0*s)}" ry="{f(1.2*s)}" fill="{PEACH_L}" stroke="{INK}" stroke-width="0.12"/>'
    g += person(x - 3.6 * s, y + 0.6 * s, 4.0 * s, ROSE)
    g += person(x + 3.6 * s, y + 0.6 * s, 4.0 * s, PEACH, "f")
    g += person(x - 1.2 * s, y - 0.9 * s, 3.4 * s, TERRA)
    g += person(x + 1.3 * s, y - 0.9 * s, 3.4 * s, PEACH, "f")
    g += person(x, y + 2.0 * s, 4.2 * s, GREY)
    return g


def ic_sewing(x, y, s=1.0):
    g = ""
    g += rect(x - 4.5 * s, y + 0.6 * s, 9 * s, 1.0 * s, fill=GREY, stroke=INK, sw=0.12)
    g += path(f"M{f(x-3.4*s)},{f(y+.6*s)} L{f(x-3.4*s)},{f(y-3.2*s)} Q{f(x-3.4*s)},{f(y-4.2*s)} {f(x-2.4*s)},{f(y-4.2*s)} "
              f"L{f(x+2.8*s)},{f(y-4.2*s)} L{f(x+2.8*s)},{f(y-1.6*s)} L{f(x+1.8*s)},{f(y-1.6*s)} L{f(x+1.8*s)},{f(y-3.0*s)} "
              f"L{f(x-2.2*s)},{f(y-3.0*s)} L{f(x-2.2*s)},{f(y+.6*s)} Z", fill=TERRA, stroke=INK, sw=0.12)
    g += line(x + 2.3 * s, y - 1.6 * s, x + 2.3 * s, y - .2 * s, stroke=INK, sw=0.15)
    g += circ(x - 2.8 * s, y - 2.0 * s, .8 * s, fill=PEACH, stroke=INK, sw=0.1)
    g += rect(x + 3.0 * s, y - 4.9 * s, 1.0 * s, 1.4 * s, fill=PEACH, stroke=INK, sw=0.1)
    g += path(f"M{f(x+3.5*s)},{f(y-3.5*s)} Q{f(x+3.9*s)},{f(y-1.6*s)} {f(x+2.3*s)},{f(y-.4*s)}", stroke=TERRA, sw=0.1)
    return g


# ---------------------------------------------------------------- page parts
W, H = 420, 297
M = 10


def section_header(x, y, letter, title, sub=None, width=120):
    s = circ(x + 2.6, y - 1.2, 2.6, fill=TERRA, stroke="none", sw=0)
    s += text(x + 2.6, y - 0.2, letter, 2.8, 500, "middle", BG)
    s += text(x + 7.2, y, title, 3.4, 500, ls=0.35)
    s += line(x, y + 2.4, x + width, y + 2.4, stroke=INK, sw=0.2)
    s += line(x, y + 2.4, x + 20, y + 2.4, stroke=TERRA, sw=0.6)
    if sub:
        s += text(x + width, y, sub, 1.75, 400, "end", INK2, ls=0.1)
    return s


def build():
    add(rect(0, 0, W, H, fill=BG, stroke="none", sw=0))
    # paper grain: very faint grid
    for gx in range(M, W - M + 1, 10):
        add(line(gx, M, gx, H - M, stroke=GREY, sw=0.05, op=0.18))
    for gy in range(M, H - M + 1, 10):
        add(line(M, gy, W - M, gy, stroke=GREY, sw=0.05, op=0.18))
    add(rect(M, M, W - 2 * M, H - 2 * M, fill="none", stroke=INK, sw=0.35))
    add(rect(M + 1.2, M + 1.2, W - 2 * M - 2.4, H - 2 * M - 2.4, fill="none", stroke=INK, sw=0.1))

    title_band()
    sec_A(14, 38, 134, 106)
    sec_B(154, 38, 120, 106)
    sec_C(280, 38, 126, 106)
    sec_D(14, 150, 392, 62)
    sec_E(14, 218, 392, 68)


# ---------------------------------------------------------------- title
def title_band():
    x, y = 16, 25
    add(text(x, y, "METHODS OF DELIVERY", 9.2, 300, ls=1.4))
    add(line(x, y + 2.6, x + 126, y + 2.6, stroke=INK, sw=0.25))
    add(line(x, y + 2.6, x + 30, y + 2.6, stroke=TERRA, sw=0.9))
    add(text(x + 132, y - 4.6, "LOW-INCOME HOUSING", 2.3, 500, fill=TERRA, ls=0.6))
    add(text(x + 132, y - 1.2, "how the project is funded, organised, designed, built, occupied and grown", 2.0, 400, fill=INK2))
    # section index A–E as a strip of chips
    items = [("A", "FUNDING"), ("B", "STAKEHOLDERS"), ("C", "DECISIONS"), ("D", "DELIVERY"), ("E", "COMPONENTS")]
    cx = 270
    for i, (l, n) in enumerate(items):
        xx = cx + i * 27
        add(circ(xx, y - 2.6, 2.0, fill=[GREY, ROSE, TERRA, PEACH, ROSE_L][i], stroke="none", sw=0))
        add(text(xx, y - 1.85, l, 2.1, 600, "middle", BG if i < 3 else INK))
        add(text(xx + 3.0, y - 1.9, n, 1.75, 500, fill=INK, ls=0.25))
        if i < 4:
            add(chevron(xx + 23.2, y - 2.6, 1.6, GREY_D))


# ---------------------------------------------------------------- A funding
SRC_COL = {"gov": GREY_D, "fi": ROSE, "dev": TERRA, "res": PEACH_D}


def sec_A(x0, y0, w, h):
    add(section_header(x0, y0 + 4, "A", "FUNDING ARRANGEMENT", "who could fund what · roles, no shares assumed", w))
    rows = [y0 + 19, y0 + 36, y0 + 53, y0 + 70]
    sx = x0 + 11
    # sources
    ic = [("GOVERNMENT", lambda X, Y: ic_government(X, Y + 1.5, 1.0)),
          ("FINANCIAL INST.", lambda X, Y: ic_bank(X, Y + 1.5, 0.95)),
          ("DEVELOPER", lambda X, Y: ic_crane(X, Y + 1.6, 0.9)),
          ("RESIDENTS", lambda X, Y: ic_family(X, Y + 1.2, 0.95))]
    keys = ["gov", "fi", "dev", "res"]
    for (name, fn), Y, k in zip(ic, rows, keys):
        add(circ(sx, Y - 1.2, 6.6, fill=PANEL, stroke="none", sw=0))
        add(fn(sx, Y))
        add(text(sx, Y + 8.2, name, 1.65, 600, "middle", INK, ls=0.2))
        add(rect(sx - 6, Y + 9.0, 12, 0.45, fill=SRC_COL[k], stroke="none", sw=0))

    # receivers (isometric objects)
    rx = x0 + 99
    recv = ["LAND", "INFRASTRUCTURE", "BASIC HOUSE", "FUTURE EXPANSION"]
    for i, Y in enumerate(rows):
        iso = Iso(rx - 1.7, Y - 6.2, 1.0)
        g = iso.ground(12, 8, 0.8)
        if i == 0:
            for t in range(1, 12, 2):
                g += iso.line((t, 0, 0), (t - 1.2, 8, 0), stroke=GREY_D, sw=0.08)
            g += iso.line((6, 0, 0), (6, 8, 0), stroke=INK, sw=0.15, dash="0.5,0.4")
            for px, py in [(0.4, 0.4), (11.6, .4), (11.6, 7.6), (.4, 7.6), (6, .4), (6, 7.6)]:
                g += iso.line((px, py, 0), (px, py, 1.6), stroke=INK, sw=0.12)
                g += iso.poly([(px, py, 1.6), (px + .9, py, 1.35), (px, py, 1.1)], fill=TERRA, stroke="none", sw=0)
        elif i == 1:
            g += iso.rect(0, 5, 12, 3, fill=GREY, stroke=INK, sw=0.1)
            for t in range(1, 12, 3):
                g += iso.line((t, 6.5, 0), (t + 1.2, 6.5, 0), stroke=PEACH_L, sw=0.25)
            g += iso.line((0, 4.4, 0), (12, 4.4, 0), stroke=GREY_D, sw=0.25, dash="0.6,0.3")
            g += iso.line((0, 3.8, 0), (12, 3.8, 0), stroke=INK, sw=0.2, dash="1.0,0.3,0.2,0.3")
            for px in (2, 10):
                g += iso.line((px, 4.6, 0), (px, 4.6, 4.2), stroke=INK, sw=0.18)
                g += iso.line((px - .5, 4.6, 3.8), (px + .5, 4.6, 3.8), stroke=INK, sw=0.12)
            g += path("M" + " ".join(f"{f(a)},{f(b)}" for a, b in [iso.p(2, 4.6, 3.8)]) +
                      " Q" + " ".join(f"{f(a)},{f(b)}" for a, b in [iso.p(6, 4.6, 2.9), iso.p(10, 4.6, 3.8)]), stroke=TERRA, sw=0.15)
            # cut section pipes on front face
            for px, col in [(2.5, GREY_D), (5, INK), (8.5, TERRA)]:
                X, Yp = iso.p(px, 8, -0.45)
                g += circ(X, Yp, 0.28, fill=BG, stroke=col, sw=0.15)
        elif i == 2:
            g += iso.shadow(3, 1.5, 6, 4.5, 3.4)
            g += iso.house(3, 1.5, 6, 4.5, 3.4)
        else:
            g += iso.shadow(3, 1.5, 6, 4.5, 6.8)
            g += iso.house(3, 1.5, 6, 4.5, 3.4)
            g += iso.box(3, 1.5, 3.4, 6, 4.5, 3.0, dashed=True)
            X, Yp = iso.p(9.6, 1.5, 4.2)
            g += arrow(X + 1.8, Yp + 2.6, X + 1.8, Yp - 2.2, TERRA, 0.25, 1.0)
        add(g)
        add(mtext(rx + 13.0, Y - 0.6, recv[i].split(" ") if i==3 else [recv[i]], 1.65, weight=600, fill=INK, ls=0.2))

    # flows
    flows = [("gov", 0, "public land"),
             ("gov", 1, "trunk roads · water · sewer · power"),
             ("dev", 1, "internal streets + services"),
             ("gov", 2, "support / subsidy scheme"),
             ("fi", 2, "long-term housing loans"),
             ("dev", 2, "builds basic units · cost recovered"),
             ("res", 2, "down payment + monthly instalments"),
             ("fi", 3, "small loans for added rooms"),
             ("res", 3, "own savings + self-build")]
    groups = {}
    for fl in flows:
        groups.setdefault(fl[1], []).append(fl)
    src_count = {}
    for fl in flows:
        src_count[fl[0]] = src_count.get(fl[0], 0) + 1
    src_i = {k: 0 for k in src_count}
    chip_x = x0 + 46
    sx_out = sx + 7.2
    for r, items in groups.items():
        Y = rows[r] - 0.2
        n = len(items)
        ys = [Y + (i - (n - 1) / 2) * 3.4 for i in range(n)]
        for (src, _, lab), cy in zip(items, ys):
            si = keys.index(src)
            k = src_count[src]
            sy = rows[si] - 1.2 + (src_i[src] - (k - 1) / 2) * 1.5
            src_i[src] += 1
            col = SRC_COL[src]
            add(path(f"M{f(sx_out)},{f(sy)} C{f(sx_out+12)},{f(sy)} {f(chip_x-12)},{f(cy)} {f(chip_x-1.4)},{f(cy)}", stroke=col, sw=1.05, op=0.78))
            add(circ(chip_x, cy, 0.95, fill=col, stroke=BG, sw=0.25))
            add(text(chip_x + 1.9, cy + 0.6, lab, 1.6, 400, fill=INK))
        bx = x0 + 82.5
        add(line(bx, ys[0] - 1.1, bx, ys[-1] + 1.1, stroke=INK, sw=0.15))
        add(arrow(bx, Y, bx + 3.6, Y, INK, 0.2, 1.0))

    # bottom: repayment cycle
    yb = y0 + 91
    add(line(x0, yb - 6.5, x0 + w, yb - 6.5, stroke=GREY, sw=0.12, dash="0.6,0.6"))
    xs = [x0 + 22, x0 + 67, x0 + 112]
    labs = ["basic house built", "repaid through instalments", "expansion from savings + loans"]
    iso = Iso(xs[0] - 1.5, yb - 6.2, 0.95)
    g = iso.ground(10, 7, 0.6) + iso.shadow(2, 1.2, 6, 4.5, 3.4) + iso.house(2, 1.2, 6, 4.5, 3.4)
    add(g)
    # instalment calendar
    cx = xs[1]
    for i in range(12):
        r, c = divmod(i, 6)
        fill = TERRA if i < 7 else (PEACH_L if i < 9 else BG)
        add(rect(cx - 8 + c * 2.7, yb - 5.0 + r * 2.7, 2.2, 2.2, rx=0.3, fill=fill, stroke=INK, sw=0.1))
    add(coin_stack(cx + 10.5, yb + 0.6, 4, 1.4))
    iso = Iso(xs[2] - 1.5, yb - 6.2, 0.95)
    g = iso.ground(10, 7, 0.6) + iso.shadow(2, 1.2, 6, 4.5, 6.4) + iso.house(2, 1.2, 6, 4.5, 3.4)
    g += iso.box(2, 1.2, 3.4, 6, 4.5, 2.9, H_EXP) + iso.lface(5.7, 3.5, 5.2, 4.8, 5.9, fill=PEACH_L, stroke=INK, sw=0.1)
    add(g)
    for i, (xx, lb) in enumerate(zip(xs, labs)):
        add(text(xx + 2, yb + 6.2, lb, 1.65, 400, "middle", INK))
        if i < 2:
            add(arrow(xx + 14, yb - 1.2, xs[i + 1] - 13, yb - 1.2, TERRA, 0.35, 1.3))
    add(text(x0, yb + 6.2, "", 1.6))


# ---------------------------------------------------------------- B stakeholders
def mini_cluster(cx, cy, k=0.62):
    iso = Iso(cx - 3 * C30 * k, cy - 8.5 * k, k)
    g = iso.ground(20, 14, 0.8)
    g += iso.rect(6, 5, 8, 4.5, fill=PEACH_L, stroke=INK, sw=0.1)
    hs = [(1, 1, 5, 4, 3.2), (14, 1, 5, 4, 3.2), (1, 9.5, 5, 4, 3.2), (14, 9.5, 5, 4, 3.2), (7.5, 0.5, 5, 3.6, 3.2)]
    for (x, y, w, d, h) in sorted(hs, key=lambda q: q[0] + q[1]):
        g += iso.shadow(x, y, w, d, h)
        g += iso.house(x, y, w, d, h, win=False)
    g += iso.box(14, 1, 3.2, 5, 4, 2.6, H_EXP)
    for (px, py, c, kd) in [(8, 7, TERRA, "m"), (10, 6.5, PEACH, "f"), (11.8, 8, ROSE, "f")]:
        X, Y = iso.p(px, py)
        g += person(X, Y, 3.0, c, kd)
    X, Y = iso.p(12.8, 6.0)
    g += tree(X, Y, 4.0)
    return g


def sec_B(x0, y0, w, h):
    add(section_header(x0, y0 + 4, "B", "ROLE OF KEY STAKEHOLDERS", None, w))
    cx, cy = x0 + w / 2, y0 + 56
    rx, ry = 41, 33
    nodes = [("GOVERNMENT", ["land · approvals", "trunk infrastructure"], ic_government, GREY_D),
             ("ARCHITECTS", ["user study · house +", "cluster design · expansion guide"], ic_architect, ROSE),
             ("DEVELOPERS", ["project delivery · basic", "units + internal services"], ic_crane, TERRA),
             ("FINANCIAL INST.", ["housing loans +", "expansion loans"], ic_bank, ROSE),
             ("CONTRACTORS", ["build to drawings", "and standards"], ic_contractor, TERRA),
             ("RESIDENTS", ["pay · occupy · expand", "care for the sehan"], ic_family, PEACH_D),
             ("COMMUNITY ORG.", ["run shared spaces", "centre + upkeep"], ic_community, PEACH_D)]
    add(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="none" stroke="{GREY}" stroke-width="0.2" stroke-dasharray="0.8,0.8"/>')
    add(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx-9)}" ry="{f(ry-7)}" fill="none" stroke="{GREY_L}" stroke-width="0.12"/>')
    R0 = 15.5
    pos = []
    for i in range(7):
        a = math.radians(-90 + i * 360 / 7)
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a), a))
    # spokes
    for (nx, ny, a), nd in zip(pos, nodes):
        dx, dy = cx - nx, cy - ny
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        add(arrow(nx + ux * 7.6, ny + uy * 7.6, cx - ux * (R0 + 0.8), cy - uy * (R0 + 0.8), nd[3], 0.35, 1.4))
    # centre
    add(circ(cx, cy, R0 + 1.6, fill="none", stroke=TERRA, sw=0.2, dash="0.5,0.6"))
    add(circ(cx, cy, R0, fill=PANEL, stroke=INK, sw=0.25))
    add(mini_cluster(cx, cy - 1.8, 0.8))
    add(text(cx, cy + 9.2, "HOUSING", 1.9, 600, "middle", INK, ls=0.3))
    add(text(cx, cy + 11.6, "COMMUNITY", 1.9, 600, "middle", INK, ls=0.3))
    # nodes
    for (nx, ny, a), (name, roles, fn, col) in zip(pos, nodes):
        add(circ(nx, ny, 7.2, fill=BG, stroke=col, sw=0.45))
        add(circ(nx, ny, 6.3, fill=PANEL, stroke="none", sw=0))
        add(fn(nx, ny + 1.6, 0.78))
        top = math.sin(a) < -0.95
        if top:
            ly = ny - 13.6
            add(text(nx + 9.0, ny - 2.4, name, 1.75, 600, "start", INK, ls=0.2))
            add(mtext(nx + 9.0, ny + 0.4, roles, 1.55, fill=INK2))
            continue
        side = math.cos(a)
        if abs(side) > 0.6 and math.sin(a) < 0.5:
            anc = "middle"
        anc = "middle"
        ly = ny + 10.0
        add(text(nx, ly, name, 1.75, 600, anc, INK, ls=0.2))
        add(mtext(nx, ly + 2.5, roles, 1.5, anchor=anc, fill=INK2))


# ---------------------------------------------------------------- C decisions
def plan_rooms(x, y, rooms, w=13, h=8.5):
    """simple plan: thick walls, rooms split along width, sehan strip in front"""
    g = rect(x, y, w, h, fill=PEACH_L, stroke="none", sw=0)
    g += rect(x, y, w, h * .62, fill="#EADAD3", stroke="none", sw=0)
    rw = w / rooms
    for i in range(rooms):
        g += rect(x + i * rw + .25, y + .25, rw - .5, h * .62 - .5, fill=ROSE_L if i % 2 == 0 else "#E7CDC7", stroke="none", sw=0)
    g += rect(x, y, w, h, fill="none", stroke=INK, sw=0.5)
    for i in range(1, rooms):
        g += line(x + i * rw, y, x + i * rw, y + h * .62, stroke=INK, sw=0.3)
    g += line(x, y + h * .62, x + w, y + h * .62, stroke=INK, sw=0.3)
    for i in range(rooms):  # door openings + swing
        dx = x + i * rw + rw * .35
        g += line(dx, y + h * .62, dx + 1.0, y + h * .62, stroke=PEACH_L, sw=0.45)
        g += path(f"M{f(dx)},{f(y+h*.62)} A1,1 0 0 1 {f(dx+1)},{f(y+h*.62-1)}", stroke=INK, sw=0.08)
    g += line(x + w * .45, y + h, x + w * .45 + 1.6, y + h, stroke=BG, sw=0.6)
    return g


def section_house(x, y, stage):
    """small architectural section; stage 0 = basic, 1 = + room, 2 = + upper floor"""
    g = line(x - 1.5, y, x + 13.5, y, stroke=INK, sw=0.35)
    for t in range(6):
        g += line(x - 1 + t * 2.6, y + .25, x - 2 + t * 2.6, y + 1.2, stroke=INK, sw=0.08)
    g += rect(x, y - 4.0, 6.5, 4.0, fill=TERRA_L, stroke=INK, sw=0.35)
    g += rect(x + 0.4, y - 3.6, 5.7, 3.6, fill="#EED7CF", stroke="none", sw=0)
    g += line(x - .3, y - 4.0, x + 6.8, y - 4.0, stroke=INK, sw=0.5)
    if stage >= 1:
        g += rect(x + 6.5, y - 4.0, 5.0, 4.0, fill=PEACH_L if stage > 1 else "none", stroke=TERRA if stage == 1 else INK,
                  sw=0.3, dash="0.6,0.4" if stage == 1 else None)
    if stage >= 2:
        g += rect(x, y - 7.6, 6.5, 3.6, fill="none", stroke=TERRA, sw=0.3, dash="0.6,0.4")
        g += path(f"M{f(x+8.2)},{f(y-.2)} l1.1,0 l0,-1 l1.1,0 l0,-1 l1.1,0 l0,-1", stroke=INK, sw=0.15)
    return g


def sec_C(x0, y0, w, h):
    add(section_header(x0, y0 + 4, "C", "DECISION-MAKING", None, w))
    add(text(x0 + 2, y0 + 11.5, "USER NEEDS", 1.6, 600, fill=TERRA, ls=0.4))
    add(text(x0 + 48, y0 + 11.5, "DESIGN DECISIONS", 1.6, 600, fill=TERRA, ls=0.4))
    rows = [y0 + 20, y0 + 36, y0 + 52, y0 + 68, y0 + 84]
    needs = [["HOUSEHOLD", "SIZE"], ["FAMILY", "STRUCTURE"], ["PRIVACY", "NEEDS"], ["INCOME", "ACTIVITIES"], ["AFFORDABILITY"]]
    decis = [["number + size", "of rooms"], ["when + how the", "house expands"], ["own house + own entry", "sehan shared by", "selected houses"],
             ["women's tailoring", "centre + centralized", "shops"], ["basic unit first", "expand later"]]
    ix, nx, ax, dx, tx = x0 + 7, x0 + 15, x0 + 33, x0 + 44, x0 + 98
    for i, Y in enumerate(rows):
        add(rect(x0, Y - 7.2, w, 14.4, rx=1.0, fill=PANEL if i % 2 == 0 else BG, stroke="none", sw=0))
        add(circ(ix, Y, 6.0, fill=BG, stroke=GREY, sw=0.15))
        add(mtext(nx, Y - (len(needs[i]) - 1) * 1.1 + 0.6, needs[i], 1.65, weight=600, ls=0.15))
        add(arrow(ax - 2.5, Y, ax + 5.5, Y, TERRA, 0.4, 1.4))
        add(mtext(tx, Y - (len(decis[i]) - 1) * 1.0 + 0.55, decis[i], 1.55, lh=2.0, fill=INK))
    # 1 household size -> rooms
    Y = rows[0]
    for j, (hh, c, k) in enumerate([(4.2, TERRA, "m"), (3.9, PEACH, "f"), (2.6, ROSE, "m"), (2.2, PEACH, "f"), (3.4, GREY, "f")]):
        add(person(ix - 3.4 + j * 1.7, Y + 2.6, hh * 0.95, c, k))
    add(plan_rooms(dx, Y - 4.6, 2, 11, 8.5))
    add(text(dx + 5.5, Y + 6.3, "5", 1.6, 600, "middle", TERRA))
    add(arrow(dx + 12.4, Y - .3, dx + 15.6, Y - .3, GREY_D, 0.25, 0.9))
    add(plan_rooms(dx + 17, Y - 4.6, 4, 18, 8.5))
    add(text(dx + 26, Y + 6.3, "13", 1.6, 600, "middle", TERRA))
    add(text(dx + 36.5, Y + 6.3, "people", 1.4, 400, "end", INK2))
    # 2 family structure -> expansion (sections over time)
    Y = rows[1]
    add(circ(ix, Y - 3.2, 1.0, fill=GREY, stroke=INK, sw=0.1))
    for j in (-1, 1):
        add(line(ix, Y - 2.2, ix + j * 2.6, Y - .4, stroke=INK, sw=0.15))
        add(circ(ix + j * 2.6, Y - .1, 0.95, fill=TERRA, stroke=INK, sw=0.1))
        for q in (-1, 1):
            add(line(ix + j * 2.6, Y + .8, ix + j * 2.6 + q * 1.2, Y + 2.4, stroke=INK, sw=0.12))
            add(circ(ix + j * 2.6 + q * 1.2, Y + 2.9, 0.7, fill=PEACH, stroke=INK, sw=0.1))
    for j in range(3):
        add(section_house(dx + j * 17.5 - 0.5, Y + 4.4, j))
    for j in range(2):
        add(chevron(dx + 14.0 + j * 17.5, Y + 1.0, 1.4, GREY_D))
    # 3 privacy -> own entry, shared sehan cluster plan
    Y = rows[2]
    # icon: house front with screen wall
    add(rect(ix - 3.4, Y - 3.0, 6.8, 5.0, fill=TERRA_L, stroke=INK, sw=0.15))
    add(rect(ix - .7, Y - .6, 1.4, 2.6, fill=INK, stroke="none", sw=0))
    add(rect(ix - 4.6, Y + 2.0, 9.2, 0.5, fill=GREY, stroke=INK, sw=0.1))
    add(rect(ix + 1.4, Y - 1.6, .4, 3.6, fill=INK2, stroke="none", sw=0))
    add(line(ix + 1.6, Y - 1.6, ix + 4.0, Y - 1.6, stroke=INK2, sw=0.35))
    # plan
    px, py = dx, Y - 5.6
    add(rect(px, py, 36, 11.2, fill="#EAE4DE", stroke="none", sw=0))
    add(rect(px + 9.5, py + 2.6, 17, 6.0, fill=PEACH_L, stroke=PEACH_D, sw=0.15))
    add(text(px + 18, py + 6.2, "SEHAN", 1.3, 600, "middle", PEACH_D, ls=0.3))
    for (hx, hy, door) in [(px + .5, py + .5, "r"), (px + 27, py + .5, "l"), (px + .5, py + 5.9, "r"), (px + 27, py + 5.9, "l")]:
        add(rect(hx, hy, 8.5, 4.8, fill=ROSE_L, stroke=INK, sw=0.45))
        ddx = hx + 8.5 if door == "r" else hx
        add(line(ddx, hy + 1.6, ddx, hy + 2.9, stroke=PEACH_L, sw=0.6))
        add(arrow(ddx + (2.2 if door == "r" else -2.2), hy + 2.25, ddx + (0.4 if door == "r" else -0.4), hy + 2.25, TERRA, 0.2, 0.7))
    for (hx, hy) in [(px + 11, py + .3), (px + 18.5, py + .3)]:
        add(rect(hx, hy, 6.5, 2.0, fill="none", stroke=INK, sw=0.15, dash="0.5,0.4"))
    add(text(px + 18, py + 10.6, "own entry each · shared court", 1.2, 400, "middle", INK2))
    # 4 income -> tailoring centre + shops
    Y = rows[3]
    add(ic_sewing(ix, Y + 1.4, 0.85))
    iso = Iso(dx + 11, Y - 5.4, 0.56)
    g = iso.ground(30, 12, 0.6)
    g += iso.rect(0, 10, 30, 2, fill=GREY, stroke=INK, sw=0.08)
    shops = [(0.5 + i * 3.6, 6.5, 3.2, 3.2, 2.8) for i in range(4)]
    for (x, y, ww, d, hh) in shops:
        g += iso.box(x, y, 0, ww, d, hh, H_SHOP)
        g += iso.lface(y + d, x + .4, x + ww - .4, 0, 1.9, fill=INK, stroke="none", sw=0, op=0.7)
        g += iso.poly([(x, y + d, 2.2), (x + ww, y + d, 2.2), (x + ww, y + d + .9, 1.6), (x, y + d + .9, 1.6)], fill=TERRA, stroke=INK, sw=0.08)
    g += iso.shadow(16, 1.5, 12, 8, 3.6)
    g += iso.box(16, 1.5, 0, 12, 8, 3.6, H_CENTRE)
    for j in range(4):
        g += iso.lface(9.5, 17 + j * 2.7, 18.6 + j * 2.7, 1.0, 2.6, fill=BG, stroke=INK, sw=0.08)
    add(g)
    for (px_, py_, c, k) in [(4, 11, PEACH, "f"), (8, 11.2, ROSE, "f"), (23, 11, PEACH, "f"), (26, 10.8, TERRA, "f")]:
        X, Yp = iso.p(px_, py_)
        add(person(X, Yp, 2.2, c, k))
    a1 = iso.p(8, 5.5, 3.5)
    add(text(dx + 1.0, Y + 6.2, "SHOPS", 1.2, 600, "start", INK2, ls=0.2))
    a2 = iso.p(22, 1.5, 4.2)
    add(text(dx + 21.0, Y - 4.6, "TAILORING CENTRE", 1.2, 600, "start", INK2, ls=0.2))
    # 5 affordability
    Y = rows[4]
    add(coin_stack(ix - 1.6, Y + 2.4, 5, 1.6))
    add(coin_stack(ix + 2.4, Y + 2.4, 2, 1.6, TERRA_L))
    iso = Iso(dx + 6.5, Y - 4.4, 0.85)
    add(iso.ground(8, 6, 0.5) + iso.shadow(1, 1, 6, 4, 3.2) + iso.house(1, 1, 6, 4, 3.2))
    add(arrow(dx + 14.5, Y + 1.0, dx + 20, Y + 1.0, GREY_D, 0.25, 0.9))
    iso = Iso(dx + 27.5, Y - 4.4, 0.85)
    add(iso.ground(8, 6, 0.5) + iso.shadow(1, 1, 6, 4, 6.2) + iso.house(1, 1, 6, 4, 3.2) + iso.box(1, 1, 3.2, 6, 4, 3.0, dashed=True))
    X, Yp = iso.p(7, 1, 5)
    add(text(dx + 4, Y + 6.3, "NOW", 1.25, 600, "middle", TERRA, ls=0.3))
    add(text(dx + 25, Y + 6.3, "LATER", 1.25, 600, "middle", TERRA, ls=0.3))
    # user study strip
    MARK["C_study"] = len(out)
    ys = y0 + 100
    add(text(x0 + 1, ys, "FROM THE USER STUDY", 1.45, 600, fill=TERRA, ls=0.35))
    items = [("5–13", "people under one roof"), ("✂", "stitching done at home"), ("₨", "rent + monthly budget pressure")]
    xx = x0 + 32
    for big, lab in items[:1]:
        add(text(xx, ys + 0.3, big, 2.6, 500, fill=TERRA))
        add(text(xx + 7.5, ys, lab, 1.45, 400, fill=INK2))
    add(ic_sewing(x0 + 70, ys - 0.2, 0.32))
    add(text(x0 + 72.5, ys, "stitching done at home", 1.45, 400, fill=INK2))
    add(coin_stack(x0 + 102, ys + 0.3, 2, 0.9))
    add(text(x0 + 104, ys, "rent + budget pressure", 1.45, 400, fill=INK2))


# ---------------------------------------------------------------- D sequence
def stage_site(iso, st):
    g = iso.ground(24, 14, 1.4)
    # stage 1: survey texture
    if st == 1:
        for t in range(0, 26, 2):
            g += iso.line((t, 0, 0), (max(0, t - 14), min(14, t), 0) if False else (t - 1.6 if t > 1.6 else 0, 14, 0), stroke=GREY, sw=0.08)
        g += iso.rect(0.4, 0.4, 23.2, 13.2, fill="none", stroke=TERRA, sw=0.2, dash="0.8,0.6")
        for px, py in [(.4, .4), (23.6, .4), (23.6, 13.6), (.4, 13.6), (12, .4), (12, 13.6)]:
            g += iso.line((px, py, 0), (px, py, 2.2), stroke=INK, sw=0.14)
            g += iso.poly([(px, py, 2.2), (px + 1.2, py, 1.85), (px, py, 1.5)], fill=TERRA, stroke="none", sw=0)
    if st >= 2:
        # road + services
        g += iso.rect(0, 10.6, 24, 3.4, fill=GREY, stroke=INK, sw=0.12)
        for t in range(1, 24, 3):
            g += iso.line((t, 12.3, 0), (t + 1.4, 12.3, 0), stroke=PEACH_L, sw=0.3)
        g += iso.line((0, 10.2, 0), (24, 10.2, 0), stroke=GREY_D, sw=0.28, dash="0.7,0.35")
        g += iso.line((0, 9.75, 0), (24, 9.75, 0), stroke=INK, sw=0.22, dash="1.2,0.35,0.25,0.35")
        for mx in (5, 17):
            X, Y = iso.p(mx, 12.0)
            g += f'<ellipse cx="{f(X)}" cy="{f(Y)}" rx="0.7" ry="0.4" fill="{GREY_D}" stroke="{INK}" stroke-width="0.08"/>'
        for px, col, rr in [(2.0, GREY_D, .38), (4.0, INK, .42), (6.2, TERRA, .3)]:
            X, Y = iso.p(px, 14, -0.8)
            g += circ(X, Y, rr, fill=BG, stroke=col, sw=0.18)
    if st == 2:
        g += iso.rect(0.4, 0.4, 23.2, 9.0, fill="none", stroke=GREY_D, sw=0.12, dash="0.5,0.5")
    if st >= 3:
        tints = [ROSE_L, "#E9D4CF", ROSE_L, "#E9D4CF"]
        for i in range(4):
            g += iso.rect(i * 6 + .25, .25, 5.5, 9.1, fill=tints[i] if st == 3 else "#E9DDD7", stroke=INK, sw=0.16)
    if st >= 5:
        g += iso.rect(1.0, 5.6, 10.0, 3.5, fill=PEACH_L, stroke=PEACH_D, sw=0.12)
        g += iso.rect(13.0, 5.6, 10.0, 3.5, fill=PEACH_L, stroke=PEACH_D, sw=0.12)
    items = []  # (depth, svg)
    if st == 3:
        for i in range(4):
            X, Y = iso.p(i * 6 + 3, 4.7)
            g += circ(X, Y, 1.5, fill=BG, stroke=INK, sw=0.15) + text(X, Y + 0.6, str(i + 1), 1.7, 600, "middle", TERRA)
    if st >= 4:
        for i in range(4):
            x = i * 6 + .8
            if st == 4 and i == 3:
                # under construction: frame + crane
                items.append((x + 3, iso.box(x, 0.8, 0, 4.4, 4.6, 1.2, H_BASE) +
                              "".join(iso.line((x + a, .8 + b, 1.2), (x + a, .8 + b, 3.4), stroke=INK, sw=0.18) for a, b in [(0, 4.6), (4.4, 4.6), (4.4, 0)]) +
                              iso.pline([(x, .8 + 4.6, 3.4), (x + 4.4, .8 + 4.6, 3.4), (x + 4.4, .8, 3.4)], stroke=INK, sw=0.18) +
                              iso.box(x - .5, .8 + 4.6, 0, 5.4, 0.4, 3.6, (GREY_L, "none", "none"), sw=0.08, op=0.6)))
                X, Y = iso.p(x + 6.4, 0.3)
                items.append((x + 6, ic_crane(X - 2.5, Y - 0.5, 1.05)))
                continue
            h = 3.4
            items.append((x + 1, iso.shadow(x, .8, 4.4, 4.6, h) + iso.house(x, .8, 4.4, 4.6, h)))
    if st >= 6:
        exp = {1: [(0, "up_dashed"), (2, "up_solid")],
               2: [(0, "up_solid"), (1, "up_dashed"), (2, "up_solid"), (3, "back_solid")]}[1 if st == 6 else 2]
        if st == 7:
            exp = [(0, "up_solid"), (1, "up_solid"), (2, "up_solid"), (3, "up_dashed")]
        for i, kind in exp:
            x = i * 6 + .8
            if kind == "up_solid":
                items.append((x + 1.2, iso.box(x, .8, 3.4, 4.4, 3.2, 2.9, H_EXP) +
                              iso.lface(4.0, x + 1.2, x + 2.6, 4.5, 5.6, fill=PEACH_L, stroke=INK, sw=0.08)))
            elif kind == "up_dashed":
                items.append((x + 1.2, iso.box(x, .8, 3.4, 4.4, 3.2, 2.9, dashed=True)))
        if st == 6:
            for i in (0, 2):
                X, Y = iso.p(i * 6 + 5.6, .8, 6.6)
                items.append((99, arrow(X + 1.2, Y + 1.5, X + 1.2, Y - 2.4, TERRA, 0.28, 1.0)))
            items.append((5, iso.box(18.8 + 4.4 - 4.4, 5.4, 0, 4.4, 1.8, 2.6, H_EXP)))
    if st >= 5:
        ppl = [(3.0, 7.3, TERRA, "m", 3.0), (4.8, 6.6, PEACH, "f", 2.8), (7.2, 7.9, ROSE, "m", 2.0),
               (15.5, 7.0, PEACH, "f", 2.8), (18.0, 7.6, GREY, "m", 2.9), (9.5, 12.5, TERRA, "m", 3.0), (20.5, 12.0, PEACH, "f", 2.8)]
        if st == 7:
            ppl = [(9.4, 7.2, TERRA, "m", 3.0), (10.6, 6.3, PEACH, "f", 2.8), (12.2, 6.2, ROSE, "f", 2.8), (13.6, 7.2, GREY, "m", 3.0),
                   (12.6, 8.6, PEACH, "f", 2.8), (10.4, 8.8, TERRA, "m", 2.2), (3.0, 12.4, PEACH, "f", 2.8), (21, 12.6, ROSE, "m", 3.0)]
        for (px, py, c, k, hh) in ppl:
            X, Y = iso.p(px, py)
            items.append((px + py, person(X, Y, hh, c, k)))
    if st == 4:
        X, Y = iso.p(17.5, 8.5)
        items.append((26, person(X, Y, 3.0, GREY, "m")))
    if st in (1, 7):
        for (px, py) in ([(22.8, 1.4), (1.4, 9.2)] if st == 1 else [(5.8, 8.3), (17.8, 8.6), (23.2, 9.3)]):
            X, Y = iso.p(px, py)
            items.append((px + py, tree(X, Y, 5.2)))
    if st >= 2:
        for px in (3, 15, 23):
            b = iso.p(px, 10.35, 0)
            t = iso.p(px, 10.35, 7.2)
            items.append((px + 10.3, line(b[0], b[1], t[0], t[1], stroke=INK, sw=0.2) +
                          line(t[0] - .7, t[1] + .5, t[0] + .7, t[1] + .5, stroke=INK, sw=0.14)))
        w = [iso.p(px, 10.35, 6.9) for px in (3, 15, 23)]
        items.append((99, path(f"M{f(w[0][0])},{f(w[0][1])} Q{f((w[0][0]+w[1][0])/2)},{f((w[0][1]+w[1][1])/2+1.4)} {f(w[1][0])},{f(w[1][1])} "
                              f"Q{f((w[1][0]+w[2][0])/2)},{f((w[1][1]+w[2][1])/2+0.9)} {f(w[2][0])},{f(w[2][1])}", stroke=TERRA, sw=0.14)))
    items.sort(key=lambda q: q[0])
    g += "".join(s for _, s in items)
    if st == 7:
        c = iso.p(12, 7.2)
        g += f'<ellipse cx="{f(c[0])}" cy="{f(c[1])}" rx="14" ry="6.6" fill="none" stroke="{TERRA}" stroke-width="0.28" stroke-dasharray="0.9,0.7"/>'
    return g


def sec_D(x0, y0, w, h):
    add(section_header(x0, y0 + 4, "D", "SEQUENCE OF DELIVERY", "from empty land to a self-managed community", w))
    stages = [("LAND", "government"), ("INFRASTRUCTURE", "government + developer"), ("PLOT ALLOCATION", "authority / developer"),
              ("BASIC HOUSE", "developer + contractor"), ("OCCUPANCY", "residents"), ("INCREMENTAL EXPANSION", "residents + loans"),
              ("COMMUNITY MANAGEMENT", "community org. + residents")]
    pw = w / 7
    base_y = y0 + 37
    # continuous plinth band
    add(rect(x0, y0 + 9, w, 33.5, rx=1.0, fill=PANEL, stroke="none", sw=0))
    ty = y0 + 47
    add(line(x0 + pw / 2, ty, x0 + w - pw / 2, ty, stroke=INK, sw=0.3))
    for i, (name, lead) in enumerate(stages):
        cx = x0 + pw * i + pw / 2
        k = 1.18
        iso = Iso(cx - 5 * C30 * k, y0 + 27.5 - 9.5 * k, k)
        add(stage_site(iso, i + 1))
        add(circ(cx, ty, 2.6, fill=TERRA if i in (0, 6) else BG, stroke=TERRA, sw=0.35))
        add(text(cx, ty + 0.75, f"0{i+1}", 1.8, 600, "middle", BG if i in (0, 6) else TERRA))
        add(text(cx, ty + 5.6, name, 1.85, 600, "middle", INK, ls=0.25))
        add(text(cx, ty + 8.3, "lead · " + lead, 1.5, 400, "middle", INK2))
        if i < 6:
            add(chevron(cx + pw / 2, ty, 1.8, TERRA))
            add(line(cx + pw / 2, y0 + 12, cx + pw / 2, y0 + 39.5, stroke=GREY, sw=0.12, dash="0.5,0.6"))


# ---------------------------------------------------------------- E components
def layer_land(iso, w, d):
    g = iso.ground(w, d, 1.0)
    for t in range(2, int(w + d), 3):
        a = (min(t, w), max(0, t - w))
        b = (max(0, t - d), min(t, d))
        g += iso.line((a[0], a[1], 0), (b[0], b[1], 0), stroke=GREY, sw=0.07)
    for i in range(1, 4):
        g += iso.line((i * w / 4, 0, 0), (i * w / 4, d - 4.5, 0), stroke=INK, sw=0.14, dash="0.6,0.4")
    g += iso.line((0, d - 4.5, 0), (w, d - 4.5, 0), stroke=INK, sw=0.14, dash="0.6,0.4")
    return g


def layer_infra(iso, w, d, z):
    g = iso.rect(0, 0, w, d, z, fill=BG, stroke=GREY, sw=0.15, op=0.55)
    g += iso.rect(0, d - 3.8, w, 3.2, z, fill=GREY, stroke=INK, sw=0.12)
    g += iso.rect(w - 3.6, 0, 3.0, d - 3.8, z, fill=GREY, stroke=INK, sw=0.12)
    for t in range(1, int(w) - 3, 3):
        g += iso.line((t, d - 2.2, z), (t + 1.3, d - 2.2, z), stroke=PEACH_L, sw=0.3)
    g += iso.line((0, d - 4.4, z), (w - 4.0, d - 4.4, z), stroke=GREY_D, sw=0.3, dash="0.7,0.35")
    g += iso.line((0, d - 5.0, z), (w - 4.6, d - 5.0, z), stroke=INK, sw=0.22, dash="1.2,0.35,0.25,0.35")
    for bx in (6, 13, 20):
        g += iso.line((bx, d - 5.0, z), (bx, 1.0, z), stroke=INK, sw=0.15, dash="1.2,0.35,0.25,0.35")
        g += iso.line((bx + .6, d - 4.4, z), (bx + .6, 1.0, z), stroke=GREY_D, sw=0.2, dash="0.7,0.35")
    for px in (3, 11, 19):
        b = iso.p(px, d - 4.0, z)
        t = iso.p(px, d - 4.0, z + 4.2)
        g += line(b[0], b[1], t[0], t[1], stroke=INK, sw=0.18) + line(t[0] - .6, t[1] + .4, t[0] + .6, t[1] + .4, stroke=INK, sw=0.12)
    a, b, c = iso.p(3, d - 4, z + 4), iso.p(11, d - 4, z + 4), iso.p(19, d - 4, z + 4)
    g += path(f"M{f(a[0])},{f(a[1])} Q{f((a[0]+b[0])/2)},{f((a[1]+b[1])/2+1.0)} {f(b[0])},{f(b[1])} Q{f((b[0]+c[0])/2)},{f((b[1]+c[1])/2+1.0)} {f(c[0])},{f(c[1])}", stroke=TERRA, sw=0.15)
    return g


def built_form(iso, w, d, z=0, people=False, trees=False, expand=False):
    """houses around shared sehans + centralized shops + tailoring centre"""
    g = ""
    sehan = [(1.0, 5.2, 10.5, 2.6), (13.2, 5.2, 8.5, 2.6)]
    for (x, y, ww, dd) in sehan:
        g += iso.rect(x, y, ww, dd, z, fill=PEACH_L, stroke=PEACH_D, sw=0.12)
    items = []
    houses = [(1 + i * 3.6, 1.0, 3.2, 4.0, 2.6) for i in range(3)] + [(13.2 + i * 3.0, 1.0, 2.7, 4.0, 2.6) for i in range(3)]
    houses += [(1 + i * 3.6, 7.9, 3.2, 3.4, 2.6) for i in range(3)] + [(13.2 + i * 3.0, 7.9, 2.7, 3.4, 2.6) for i in range(2)]
    for n, (x, y, ww, dd, hh) in enumerate(houses):
        s = iso.shadow(x, y, ww, dd, hh, z) + iso.house(x, y, ww, dd, hh, z, win=False, parapet=False)
        if expand and n in (0, 2, 4, 6, 9):
            s += iso.box(x, y, z + hh, ww, dd * .75, 2.2, H_EXP)
        elif expand and n in (1, 7):
            s += iso.box(x, y, z + hh, ww, dd * .75, 2.2, dashed=True)
        items.append((x + y, s))
    # centralized shops along the road
    for i in range(4):
        x = 1 + i * 2.7
        y = d - 6.0 + 0.0
        s = iso.box(x, y + 0.6, z, 2.4, 1.6, 2.0, H_SHOP) + iso.poly([(x, y + 2.2, z + 1.6), (x + 2.4, y + 2.2, z + 1.6), (x + 2.4, y + 2.9, z + 1.2), (x, y + 2.9, z + 1.2)], fill=TERRA, stroke=INK, sw=0.07)
        items.append((x + y + 1, s))
    # tailoring centre
    s = iso.shadow(12.6, d - 7.0 + 1.2, 6.8, 3.2, 2.8, z) + iso.box(12.6, d - 7.0 + 1.2, z, 6.8, 3.2, 2.8, H_CENTRE)
    for j in range(3):
        s += iso.lface(d - 7.0 + 1.2 + 3.2, 13.2 + j * 2.1, 14.4 + j * 2.1, z + .8, z + 2.0, fill=BG, stroke=INK, sw=0.07)
    items.append((12.6 + d - 5, s))
    if trees:
        for (px, py) in [(11.8, 6.6), (21.2, 5.6), (23.2, 9.0)]:
            X, Y = iso.p(px, py, z)
            items.append((px + py, tree(X, Y, 3.6)))
    if people:
        for (px, py, c, k) in [(4, 6.4, TERRA, "m"), (6, 6.0, PEACH, "f"), (8.5, 7.0, ROSE, "f"), (15, 6.5, PEACH, "f"), (18, 6.2, GREY, "m"),
                               (14.6, d - 2.4, PEACH, "f"), (5, d - 2.0, TERRA, "m"), (20, 9.5, ROSE, "m")]:
            X, Y = iso.p(px, py, z)
            items.append((px + py, person(X, Y, 2.3, c, k)))
    items.sort(key=lambda q: q[0])
    return g + "".join(s for _, s in items)


def layer_people(iso, w, d, z):
    g = iso.rect(0, 0, w, d, z, fill="none", stroke=GREY_D, sw=0.15, dash="0.6,0.5")
    pts = [(4, 6.4, TERRA, "m"), (6, 6.0, PEACH, "f"), (8.5, 7.0, ROSE, "f"), (15, 6.5, PEACH, "f"), (18, 6.2, GREY, "m"),
           (14.6, d - 2.4, PEACH, "f"), (5, d - 2.0, TERRA, "m"), (20, 9.5, ROSE, "m"), (2.5, 3, PEACH, "f"), (16, 2.5, TERRA, "m")]
    for (px, py, c, k) in sorted(pts, key=lambda q: q[0] + q[1]):
        X, Y = iso.p(px, py, z)
        g += f'<ellipse cx="{f(X)}" cy="{f(Y)}" rx="0.7" ry="0.32" fill="{INK}" opacity="0.15"/>'
        g += person(X, Y, 2.5, c, k)
    return g


def sec_E(x0, y0, w, h):
    add(section_header(x0, y0 + 4, "E", "SEQUENCE OF BASIC COMPONENTS", "people → land → infrastructure → built form → people → housing community", w))
    # --- start: people (user needs)
    sx, sy = x0 + 10, y0 + 36
    add(circ(sx, sy - 1.5, 8.5, fill=PANEL, stroke="none", sw=0))
    add(ic_family(sx + 0.5, sy + 1.0, 1.1))
    add(text(sx, sy + 11.0, "PEOPLE", 1.8, 600, "middle", INK, ls=0.3))
    add(text(sx, sy + 13.4, "user needs", 1.5, 400, "middle", INK2))
    # --- exploded axonometric stack
    w_, d_ = 24.0, 16.0
    k = 0.75
    cx = x0 + 52
    ox = cx - (w_ - d_) / 2 * C30 * k
    base = y0 + 51.5  # land layer origin y (back corner)
    gap = 10.2
    ly = {"LAND": y0 + 66, "INFRASTRUCTURE": y0 + 55, "BUILT FORM": y0 + 44, "PEOPLE": y0 + 33}
    # vertical alignment lines at corners
    for (px, py) in [(0, d_), (w_, d_), (w_, 0), (0, 0)]:
        a = Iso(ox, ly["LAND"] - 21, k).p(px, py)
        b = Iso(ox, ly["PEOPLE"] - 21, k).p(px, py)
        add(line(a[0], a[1], b[0], b[1], stroke=GREY_D, sw=0.12, dash="0.5,0.6"))
    lc = Iso(ox, ly["LAND"] - 21, k).p(0, d_ * .6)
    add(arrow(sx + 9.5, sy - 1.5, lc[0] - 1.5, lc[1], TERRA, 0.35, 1.3))
    iso = Iso(ox, ly["LAND"] - 21, k); add(layer_land(iso, w_, d_))
    iso = Iso(ox, ly["INFRASTRUCTURE"] - 21, k); add(layer_infra(iso, w_, d_, 0))
    iso = Iso(ox, ly["BUILT FORM"] - 21, k)
    add(iso.rect(0, 0, w_, d_, 0, fill=BG, stroke=GREY, sw=0.15, op=0.6))
    add(built_form(iso, w_, d_))
    iso = Iso(ox, ly["PEOPLE"] - 21, k); add(layer_people(iso, w_, d_, 0))
    # labels with leaders
    lx = x0 + 78
    lab = [("PEOPLE", "occupy · expand · manage", 4), ("BUILT FORM", "houses · sehan · shops · tailoring centre", 3),
           ("INFRASTRUCTURE", "makes plots usable: roads · water · sewer · power", 2), ("LAND", "gives the plots", 1)]
    lab_y = []
    for name, sub, n in lab:
        iso = Iso(ox, ly[name] - 21, k)
        px, py = iso.p(w_, d_ * 0.5)
        yy = py + 0.5
        lab_y.append(yy)
        add(line(px + 1.0, py, lx - 1.5, yy, stroke=INK, sw=0.12))
        add(circ(px + 1.0, py, 0.45, fill=INK, stroke="none", sw=0))
        add(circ(lx + 1.5, yy - 0.6, 2.0, fill=TERRA if n in (1, 4) else BG, stroke=TERRA, sw=0.3))
        add(text(lx + 1.5, yy + 0.05, str(n), 1.7, 600, "middle", BG if n in (1, 4) else TERRA))
        add(text(lx + 4.8, yy - 0.3, name, 1.85, 600, fill=INK, ls=0.25))
        add(text(lx + 4.8, yy + 2.1, sub, 1.5, 400, fill=INK2))
    # vertical arrow showing build-up order
    

    for a, b in zip(lab_y[1:], lab_y[:-1]):
        add(arrow(lx + 1.5, a - 2.9, lx + 1.5, b + 1.7, GREY_D, 0.18, 0.8))
    # --- assembled housing community
    MARK["E_stack_end"] = len(out)
    vx = x0 + 168
    add(arrow(x0 + 138, y0 + 37, vx - 2, y0 + 37, TERRA, 0.5, 2.0))
    add(text((x0 + 138 + vx) / 2 - 1, y0 + 34.6, "assembled", 1.5, 400, "middle", INK2, italic=True))
    MARK["E_vig_start"] = len(out)
    W2, D2 = 30.0, 20.0
    k2 = 1.42
    vc = vx + 50
    iso = Iso(vc - (W2 - D2) / 2 * C30 * k2, y0 + 14.0, k2)
    add(f'<ellipse cx="{f(vc)}" cy="{f(y0+39)}" rx="58" ry="22" fill="{PANEL}" stroke="none"/>')
    add(iso.ground(W2, D2, 1.6))
    # infrastructure on ground
    add(iso.rect(0, D2 - 3.6, W2, 3.2, fill=GREY, stroke=INK, sw=0.12))
    add(iso.rect(W2 - 3.4, 0, 3.0, D2 - 3.6, fill=GREY, stroke=INK, sw=0.12))
    for t in range(1, int(W2) - 4, 3):
        add(iso.line((t, D2 - 2.0, 0), (t + 1.3, D2 - 2.0, 0), stroke=PEACH_L, sw=0.3))
    for px, col, rr in [(3.0, GREY_D, .45), (5.2, INK, .5), (7.6, TERRA, .35)]:
        X, Y = iso.p(px, D2, -0.95)
        add(circ(X, Y, rr, fill=BG, stroke=col, sw=0.2))
    add(built_form(Iso(iso.ox, iso.oy, k2), W2 - 4, D2, 0, people=True, trees=True, expand=True))
    for px in (3, 12, 21):
        b = iso.p(px, D2 - 4.0, 0); t = iso.p(px, D2 - 4.0, 5.0)
        add(line(b[0], b[1], t[0], t[1], stroke=INK, sw=0.2) + line(t[0] - .7, t[1] + .5, t[0] + .7, t[1] + .5, stroke=INK, sw=0.14))
    # callouts
    def call(px, py, pz, tx, ty, s, anchor="start"):
        X, Y = iso.p(px, py, pz)
        add(circ(X, Y, 0.45, fill=INK, stroke="none", sw=0))
        add(pline([(X, Y), (tx, ty), (tx + (3 if anchor == "start" else -3), ty)], stroke=INK, sw=0.12))
        add(text(tx + (3.6 if anchor == "start" else -3.6), ty + 0.55, s, 1.5, 500, anchor, INK, ls=0.15))
    call(14.4, 1.0, 4.8, vc + 22, y0 + 13.5, "EXPANSION")
    call(17.0, 6.4, 0, vc + 36, y0 + 22, "SHARED SEHAN")
    call(16.0, D2 - 5.8, 2.8, vc + 44, y0 + 33, "TAILORING CENTRE")
    call(26.0, D2 - 2.0, 0, vc + 44, y0 + 45, "ROAD + WATER + SEWER + POWER")
    call(3.6, D2 - 5.4, 2.0, vc - 40, y0 + 44, "CENTRALIZED SHOPS", "end")
    call(2.5, 2.0, 2.6, vc - 34, y0 + 16, "HOUSE + OWN ENTRY", "end")
    call(6.0, 6.0, 0, vc - 42, y0 + 30, "RESIDENTS MANAGE", "end")
    # result
    MARK["E_vig_end"] = len(out)
    rx = x0 + w - 2
    add(text(rx, y0 + 55.5, "HOUSING COMMUNITY", 2.6, 500, "end", TERRA, ls=0.5))
    add(text(rx, y0 + 59.0, "affordable + socially supportive", 1.75, 400, "end", INK2, italic=True))
    # key / legend
    MARK["E_key"] = len(out)
    kx, ky = x0 + w - 44, y0 + 12
    add(text(kx, ky, "KEY", 1.55, 600, fill=TERRA, ls=0.4))
    leg = [("line", GREY_D, "0.7,0.35", "water"), ("line", INK, "1.2,0.35,0.25,0.35", "sewerage"), ("line", TERRA, None, "electricity"),
           ("box", H_BASE[1], None, "basic house"), ("box", PEACH, None, "expansion"), ("dash", TERRA, None, "future expansion"), ("box", PEACH_L, None, "sehan")]
    for i, (kind, col, dash, lb) in enumerate(leg):
        yy = ky + 3.0 + i * 2.75
        if kind == "line":
            add(line(kx, yy, kx + 5, yy, stroke=col, sw=0.3, dash=dash))
        elif kind == "box":
            add(rect(kx + .5, yy - 1.0, 4, 2.0, fill=col, stroke=INK, sw=0.1))
        else:
            add(rect(kx + .5, yy - 1.0, 4, 2.0, fill=PEACH_L, stroke=col, sw=0.18, dash="0.6,0.4"))
        add(text(kx + 7, yy + 0.55, lb, 1.45, 400, fill=INK2))


def main():
    build()
    fonts = ""
    for wgt in (300, 400, 500, 600):
        p = os.path.join(FONT_DIR, f"jost{wgt}.ttf")
        if os.path.exists(p):
            b64 = base64.b64encode(open(p, "rb").read()).decode()
            fonts += f"@font-face{{font-family:'Jost';font-weight:{wgt};src:url(data:font/ttf;base64,{b64}) format('truetype');}}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
           f"<style>{fonts} text{{font-family:'Jost','Inter',sans-serif;}}</style>" + "".join(out) + "</svg>")
    open(os.path.join(HERE, "methods_of_delivery.svg"), "w").write(svg)
    html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Methods of Delivery</title>"
            "<style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0;background:#F4F1ED}svg{display:block;width:420mm;height:297mm}</style>"
            "</head><body>" + svg + "</body></html>")
    open(os.path.join(HERE, "methods_of_delivery.html"), "w").write(html)


if __name__ == "__main__":
    main()
