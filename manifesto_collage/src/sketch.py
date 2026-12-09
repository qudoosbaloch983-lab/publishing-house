"""Hand-drawn SVG primitives: wobbly lines with overshoot, hatching, scribbles,
cut-out figures, handwritten notes. All coordinates are sheet px (A3 = 1485 x 2100)."""
import math, random

R = random.Random(23)
INK = "#232220"
GRAPH = "#4a4845"
TERRA = "#b4613f"
TERRA_L = "#c98a68"
TERRA_D = "#8a4630"
OLIVE = "#7d8455"
OLIVE_L = "#a7ab83"
PAPER = "#efebe1"

_uid = [0]


def uid(p="id"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def j(a=1.0):
    return R.uniform(-a, a)


def f(v):
    return f"{v:.1f}"


# ------------------------------------------------------------------ lines
def line(x1, y1, x2, y2, w=1.1, col=INK, op=0.88, over=3.0, wob=1.0, dash=None, double=False):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    o1 = R.uniform(0.2, over) if over else 0
    o2 = R.uniform(0.2, over) if over else 0
    ax, ay = x1 - ux * o1 + j(wob * .3), y1 - uy * o1 + j(wob * .3)
    bx, by = x2 + ux * o2 + j(wob * .3), y2 + uy * o2 + j(wob * .3)
    nx, ny = -uy, ux
    m = R.uniform(-wob, wob) * min(1.0, L / 120)
    cx, cy = (ax + bx) / 2 + nx * m, (ay + by) / 2 + ny * m
    da = f' stroke-dasharray="{dash}"' if dash else ""
    s = (f'<path d="M{f(ax)},{f(ay)} Q{f(cx)},{f(cy)} {f(bx)},{f(by)}" fill="none" stroke="{col}" '
         f'stroke-width="{w:.2f}" stroke-linecap="round" opacity="{op:.2f}"{da}/>')
    if double and L > 12:
        s += line(x1 + j(.8), y1 + j(.8), x2 + j(.8), y2 + j(.8), w * .55, col, op * .45, over * .6, wob, dash)
    return s


def poly(pts, closed=True, **kw):
    out = []
    n = len(pts)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        a, b = pts[i], pts[(i + 1) % n]
        out.append(line(a[0], a[1], b[0], b[1], **kw))
    return "".join(out)


def path_d(pts, closed=True):
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    return d + (" Z" if closed else "")


def fill(pts, col, op=1.0, extra="", jit=0.0):
    if jit:
        pts = [(x + j(jit), y + j(jit)) for x, y in pts]
    return f'<path d="{path_d(pts)}" fill="{col}" opacity="{op:.2f}" stroke="none" {extra}/>'


def smooth(pts, closed=True):
    """Catmull-Rom -> cubic bezier."""
    n = len(pts)
    if n < 3:
        return path_d(pts, closed)
    if closed:
        P = [pts[-1]] + list(pts) + list(pts[:2]); segs = n
    else:
        P = [pts[0]] + list(pts) + [pts[-1]]; segs = n - 1
    d = f"M{f(P[1][0])},{f(P[1][1])}"
    for i in range(segs):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + (" Z" if closed else "")


def circle(cx, cy, r, w=0.8, col=INK, op=0.7, over=25, dash=None):
    a0 = R.uniform(0, 360)
    sweep = 360 + R.uniform(5, over)
    pts = []
    N = max(24, int(r / 3))
    for i in range(N + 1):
        a = math.radians(a0 + sweep * i / N)
        rr = r * (1 + 0.012 * math.sin(i * 0.7) + R.uniform(-.004, .004)) + i * 0.02
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{smooth(pts, False)}" fill="none" stroke="{col}" stroke-width="{w}" '
            f'opacity="{op}" stroke-linecap="round"{da}/>')


def arrow(x1, y1, x2, y2, w=1.0, col=INK, op=.85, head=8, curve=0.0, dash=None):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    cx, cy = (x1 + x2) / 2 + nx * curve, (y1 + y2) / 2 + ny * curve
    da = f' stroke-dasharray="{dash}"' if dash else ""
    s = (f'<path d="M{f(x1)},{f(y1)} Q{f(cx)},{f(cy)} {f(x2)},{f(y2)}" fill="none" stroke="{col}" '
         f'stroke-width="{w}" opacity="{op}" stroke-linecap="round"{da}/>')
    tx, ty = x2 - cx, y2 - cy
    tl = math.hypot(tx, ty) or 1
    tx, ty = tx / tl, ty / tl
    for s_ in (1, -1):
        a = math.radians(24 * s_ + j(4))
        hx = -(tx * math.cos(a) - ty * math.sin(a)) * head
        hy = -(tx * math.sin(a) + ty * math.cos(a)) * head
        s += line(x2, y2, x2 + hx, y2 + hy, w, col, op, over=0.5, wob=0.3)
    return s


def hatch(pts, angle=45, gap=4.0, w=0.5, col=INK, op=0.55, cross=False, wob=0.6):
    cid = uid("h")
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = math.hypot(x1 - x0, y1 - y0) / 2 + 4
    out = [f'<clipPath id="{cid}"><path d="{path_d(pts)}"/></clipPath><g clip-path="url(#{cid})">']
    for ang in ([angle, angle + 90] if cross else [angle]):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        t = -r
        while t <= r:
            px, py = cx + nx * t, cy + ny * t
            out.append(line(px - ux * r, py - uy * r, px + ux * r, py + uy * r, w, col, op, over=0, wob=wob))
            t += gap * R.uniform(0.8, 1.2)
    out.append("</g>")
    return "".join(out)


def scribble_crown(cx, cy, rx, ry, col=INK, w=0.6, op=0.7, loops=None):
    """Cloud-bump outline (like a quick pen tree) + a few inner leaf flicks."""
    n = max(9, int((rx + ry) / 3.2))
    a0 = R.uniform(0, 6.28)
    pts = []
    for i in range(n + 1):
        a = a0 + 6.283 * i / n + R.uniform(-.06, .06)
        k = R.uniform(.9, 1.04)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(1, len(pts)):
        (x1, y1), (x2, y2) = pts[i - 1], pts[i]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = mx - cx, my - cy
        L = math.hypot(dx, dy) or 1
        bump = R.uniform(.18, .32) * (rx + ry) / 2 * 0.55
        d += f" Q{f(mx + dx / L * bump)},{f(my + dy / L * bump)} {f(x2)},{f(y2)}"
    s = (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" '
         f'stroke-linecap="round" stroke-linejoin="round"/>')
    for _ in range(int(n * .8)):
        a = R.uniform(0, 6.28); r = R.uniform(.15, .75)
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        s += (f'<path d="M{f(x)},{f(y)} q{f(R.uniform(1.5, 3.5))},{f(R.uniform(-2.5, -1))} {f(R.uniform(3, 6))},0" '
              f'fill="none" stroke="{col}" stroke-width="{w * .8:.2f}" opacity="{op * .7:.2f}" stroke-linecap="round"/>')
    return s


def tree(x, y, h=60, r=26, wash=True, op=1.0):
    """Elevation tree: trunk + scribbled crown + olive wash."""
    s = ""
    cy = y - h + r * 0.4
    if wash:
        s += f'<ellipse cx="{f(x + j(3))}" cy="{f(cy + 2)}" rx="{f(r * 1.02)}" ry="{f(r * .86)}" fill="{OLIVE}" opacity="{.32 * op:.2f}" filter="url(#wash)" style="mix-blend-mode:multiply"/>'
    s += line(x, y, x + j(1.5), cy + r * .2, 1.3, INK, .8 * op, over=0)
    s += line(x + j(1), cy + r * .35, x - r * .4, cy - r * .1, .7, INK, .6 * op, over=0)
    s += line(x + j(1), cy + r * .3, x + r * .45, cy - r * .2, .7, INK, .6 * op, over=0)
    s += scribble_crown(x, cy, r, r * .82, op=.55 * op)
    return s


def tree_plan(x, y, r, op=1.0):
    s = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{OLIVE}" opacity="{.3 * op:.2f}" filter="url(#wash)" style="mix-blend-mode:multiply"/>'
    s += circle(x, y, r, .6, INK, .6 * op, over=10)
    s += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.2" fill="{INK}" opacity="{.7 * op:.2f}"/>'
    for _ in range(int(r / 2)):
        a = R.uniform(0, 6.28); rr = R.uniform(.2, .85) * r
        s += line(x + rr * math.cos(a), y + rr * math.sin(a), x + rr * math.cos(a) + j(3), y + rr * math.sin(a) + j(3), .4, INK, .45 * op, over=0)
    return s


# ------------------------------------------------------------------ text
def note(x, y, txt, size=13, rot=None, col=GRAPH, font="Kalam", weight=300, anchor="start", op=0.95):
    rot = j(1.2) if rot is None else rot
    lines = txt.split("\n")
    s = f'<g transform="translate({f(x)},{f(y)}) rotate({rot:.2f})" opacity="{op}">'
    for i, ln in enumerate(lines):
        s += (f'<text x="0" y="{f(i * size * 1.12)}" font-family="{font}" font-weight="{weight}" '
              f'font-size="{size}" fill="{col}" text-anchor="{anchor}">{ln}</text>')
    return s + "</g>"


def leader(x1, y1, x2, y2, col=INK, op=.7):
    return (line(x1, y1, x2, y2, .6, col, op, over=0.5, wob=1.5) +
            f'<circle cx="{f(x2)}" cy="{f(y2)}" r="1.8" fill="{col}" opacity="{op}"/>')


# ------------------------------------------------------------------ figures
# Figure library: primitives in a 100-unit tall frame, feet at y=100.
# ('c', x, y, r) | ('l', [pts], width) | ('p', [pts])   (p = smooth filled shape)
FIG = {
    "woman_walk": [
        ("p", [(-5, 1), (2, -1), (7, 4), (8, 12), (11, 17), (12, 30), (14, 47), (16, 64), (9, 66), (-8, 66), (-14, 64), (-12, 46), (-11, 30), (-10, 17), (-7, 12), (-7, 5)]),
        ("p", [(-10, 16), (-17, 28), (-21, 46), (-19, 56), (-14, 50), (-12, 32)]),
        ("l", [(-3, 64), (-5, 82), (-7, 96)], 9), ("l", [(4, 64), (8, 82), (11, 96)], 9),
        ("l", [(-9, 98), (-3, 98)], 4), ("l", [(9, 98), (15, 98)], 4),
        ("l", [(10, 20), (14, 38), (13, 52)], 5),
        ("c", 0.5, 8, 6),
    ],
    "man_stand": [
        ("c", 0, 8, 6.3),
        ("p", [(-11, 17), (-4, 15), (4, 15), (11, 17), (13, 40), (14, 63), (-14, 63), (-13, 40)]),
        ("l", [(-5, 60), (-5, 96)], 10), ("l", [(5, 60), (6, 96)], 10),
        ("l", [(-8, 98), (-2, 98)], 4), ("l", [(5, 98), (11, 98)], 4),
        ("l", [(11, 19), (15, 40), (14, 56)], 6), ("l", [(-11, 19), (-17, 36), (-21, 44)], 6),
    ],
    "child_run": [
        ("c", 7, 10, 8),
        ("l", [(5, 20), (0, 48)], 14),
        ("l", [(5, 24), (16, 33), (25, 28)], 5), ("l", [(2, 25), (-8, 36), (-15, 46)], 5),
        ("l", [(0, 48), (12, 69), (11, 95)], 7.5), ("l", [(0, 48), (-12, 65), (-25, 72)], 7.5),
    ],
    "child_jump": [
        ("c", 0, 12, 8),
        ("l", [(0, 22), (0, 52)], 15),
        ("l", [(3, 25), (11, 12), (15, 1)], 5), ("l", [(-3, 25), (-11, 12), (-14, 2)], 5),
        ("l", [(2, 52), (8, 74), (11, 95)], 7), ("l", [(-2, 52), (-9, 72), (-16, 88)], 7),
    ],
    "woman_sit_sew": [
        ("p", [(-6, 24), (1, 22), (6, 26), (7, 32), (9, 37), (10, 50), (11, 64), (-10, 64), (-10, 46), (-9, 36), (-7, 31)]),
        ("p", [(-9, 35), (-15, 46), (-16, 62), (-11, 60)]),
        ("c", 0.5, 30, 6),
        ("l", [(-2, 64), (20, 66)], 12), ("l", [(20, 66), (21, 92)], 8), ("l", [(17, 97), (26, 97)], 4),
        ("l", [(8, 38), (19, 52), (29, 54)], 5),
        ("p", [(26, 46), (41, 45), (44, 49), (44, 56), (27, 57)]),
        ("l", [(24, 58), (48, 58)], 3), ("l", [(28, 58), (28, 99)], 2.4), ("l", [(45, 58), (45, 99)], 2.4),
        ("l", [(-10, 66), (-10, 99)], 2.4), ("l", [(6, 66), (6, 99)], 2.4),
    ],
    "elder_sit": [
        ("c", 0, 40, 6.2),
        ("l", [(0, 48), (-2, 72)], 14),
        ("l", [(-2, 72), (17, 74)], 11), ("l", [(17, 74), (19, 96)], 8),
        ("l", [(1, 52), (10, 64), (15, 63)], 5),
        ("l", [(-26, 76), (34, 76)], 3), ("l", [(-24, 76), (-24, 99)], 2.6), ("l", [(32, 76), (32, 99)], 2.6),
    ],
    "woman_basket": [
        ("p", [(-7, 4), (8, 4), (9, 10), (-8, 10)]),
        ("c", 0.5, 14, 6),
        ("p", [(-10, 22), (10, 22), (13, 44), (15, 68), (-15, 68), (-12, 44)]),
        ("p", [(9, 22), (18, 36), (19, 58), (14, 56), (12, 36)]),
        ("l", [(-4, 66), (-6, 96)], 9), ("l", [(4, 66), (6, 96)], 9),
        ("l", [(-10, 24), (-12, 14), (-8, 6)], 4.5),
    ],
}


def figure(kind, x, y, h, tone=0.25, flip=False, cut=True, op=1.0):
    """Black/white cut-out figure, feet at (x,y), height h px."""
    k = h / 100.0
    g = int(255 * tone)
    col = f"rgb({g},{g},{max(0, g - 3)})"
    sx = -k if flip else k
    flt = "cutout" if cut else "grain"
    if cut:
        col = "url(#figL)" if tone > .26 else ("url(#figM)" if tone > .16 else "url(#figD)")
    s = (f'<g filter="url(#{flt})" opacity="{op}">' if cut else f'<g opacity="{op}">')
    s += f'<g transform="translate({f(x)},{f(y - h)}) scale({sx:.3f},{k:.3f})">'
    for p in FIG[kind]:
        if p[0] == "c":
            s += f'<circle cx="{p[1]}" cy="{p[2]}" r="{p[3]}" fill="{col}"/>'
        elif p[0] == "l":
            s += (f'<path d="{path_d(p[1], False)}" fill="none" stroke="{col}" stroke-width="{p[2]}" '
                  f'stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            s += f'<path d="{smooth(p[1])}" fill="{col}"/>'
    # a lighter fold / highlight to read as photographic
    if kind in ("woman_walk", "woman_basket", "man_stand"):
        hl = min(255, g + 45)
        s += f'<path d="M-6,22 Q-2,40 -4,60" stroke="rgb({hl},{hl},{hl})" stroke-width="2.5" fill="none" opacity=".45"/>'
    return s + "</g></g>"


def tiny_person(x, y, h=20, tone=.22, kind=None, flip=None):
    kind = kind or R.choice(["woman_walk", "man_stand", "woman_basket"])
    flip = R.random() < .5 if flip is None else flip
    return figure(kind, x, y, h, tone, flip, cut=False)


def tape(x, y, w=60, h=18, rot=0):
    return (f'<g transform="translate({f(x)},{f(y)}) rotate({rot})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" '
            f'fill="#e8e1cc" opacity=".72" filter="url(#torn)"/></g>')
