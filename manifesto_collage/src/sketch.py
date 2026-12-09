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
PENCIL = {INK: "url(#gph)", GRAPH: "url(#gphs)", "#232220": "url(#gph)"}
MK = {TERRA_L: "mk_terra", TERRA: "mk_terra", TERRA_D: "mk_terra_d", OLIVE: "mk_olive", OLIVE_L: "mk_olive",
      "#d9d2c3": "mk_cream", "#d8cfbb": "mk_cream", "dark": "mk_dark", "grey": "mk_grey", "lgrey": "mk_grey2"}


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
    paint = PENCIL.get(col, col)
    if paint != col:
        w = w * R.uniform(1.0, 1.45)
        op = min(1.0, op * 1.12)
    s = (f'<path d="M{f(ax)},{f(ay)} Q{f(cx)},{f(cy)} {f(bx)},{f(by)}" fill="none" stroke="{paint}" '
         f'stroke-width="{w:.2f}" stroke-linecap="round" opacity="{op:.2f}"{da}/>')
    if paint != col and not double and L > 40 and R.random() < .22:
        double = True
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


def fill(pts, col, op=1.0, extra="", jit=0.0, flat=False):
    if not flat and not extra and col.startswith("#") and col != PAPER:
        c = col[1].lower()
        if c in "1234":
            return mfill(pts, "dark", op, angle=R.choice([65, 75, 105, 115]), layers=2)
        if c in "89ab" and col not in MK:
            return mfill(pts, "grey", op)
        if c in "cde" and col not in MK:
            return mfill(pts, "lgrey", op)
    if "url(#wash)" in extra:
        if col.startswith("#3") or col.startswith("#2"):
            return shade(pts)
        return mfill(pts, col, op)
    if col == PAPER:
        col = "url(#paperPat)"
    if jit:
        pts = [(x + j(jit), y + j(jit)) for x, y in pts]
    return f'<path d="{path_d(pts)}" fill="{col}" opacity="{op:.2f}" stroke="none" {extra}/>'


def mfill(pts, col, op=.8, angle=None, width=None, layers=None):
    """Alcohol-marker fill: overlapping parallel strokes, loosely clipped, unfinished ends."""
    tone = MK.get(col, "mk_cream")
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    size = max(x1 - x0, y1 - y0)
    width = width or max(3.0, min(9.0, size / 6))
    angle = (R.choice([78, 84, 90, 96]) if angle is None else angle)
    cid = uid("m")
    loose = [(x + j(1.8), y + j(1.8)) for x, y in pts]
    out = [f'<clipPath id="{cid}"><path d="{path_d(loose)}"/></clipPath>'
           f'<g clip-path="url(#{cid})" opacity="{min(1, op * 1.15):.2f}">']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = math.hypot(x1 - x0, y1 - y0) / 2 + 3
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    nl = layers or (2 if tone in ("mk_terra_d",) else 1)
    if tone == "mk_dark":
        width = min(width, 5.0)
    for layer in range(nl):
        t = -r + R.uniform(0, width)
        while t <= r:
            px, py = cx + nx * t, cy + ny * t
            s0 = -r + (R.uniform(0, r * .5) if R.random() < .18 else 0)
            s1 = r - (R.uniform(0, r * .6) if R.random() < .22 else 0)
            out.append(f'<path d="M{f(px + ux * s0)},{f(py + uy * s0)} L{f(px + ux * s1 + j(1))},{f(py + uy * s1 + j(1))}" '
                       f'stroke="url(#{tone})" stroke-width="{width * R.uniform(.9, 1.1):.1f}" stroke-linecap="round" fill="none"/>')
            t += width * R.uniform(.62, .8)
    out.append("</g>")
    return "".join(out)


def shade(pts, gap=3.0):
    """pencil-hatched cast shadow."""
    return hatch(pts, angle=R.choice([38, 45, 52]), gap=gap, w=.5, col=GRAPH, op=.55, wob=.8)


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


def ellipse_pts(cx, cy, rx, ry, n=22):
    return [(cx + rx * math.cos(6.283 * i / n) * R.uniform(.93, 1.05), cy + ry * math.sin(6.283 * i / n) * R.uniform(.93, 1.05)) for i in range(n)]


def pencil_blob(cx, cy, rx, ry, col=OLIVE, op=1.0):
    """coloured-pencil zigzag shading inside a loose oval."""
    pts = ellipse_pts(cx, cy, rx, ry)
    s = mfill(pts, col, .55 * op, angle=R.choice([30, 40, 140]), width=max(3, rx / 3.5))
    s += hatch(pts, angle=R.choice([60, 120]), gap=max(1.8, rx / 9), w=.55, col="#6d7348", op=.55 * op, wob=1.2)
    return s


def tree(x, y, h=60, r=26, wash=True, op=1.0):
    """Elevation tree: trunk + scribbled crown + olive wash."""
    s = ""
    cy = y - h + r * 0.4
    if wash:
        s += pencil_blob(x + j(3), cy + 2, r * .98, r * .84, OLIVE, op)
    s += line(x, y, x + j(1.5), cy + r * .2, 1.3, INK, .8 * op, over=0)
    s += line(x + j(1), cy + r * .35, x - r * .4, cy - r * .1, .7, INK, .6 * op, over=0)
    s += line(x + j(1), cy + r * .3, x + r * .45, cy - r * .2, .7, INK, .6 * op, over=0)
    s += scribble_crown(x, cy, r, r * .82, op=.55 * op)
    return s


def tree_plan(x, y, r, op=1.0):
    s = pencil_blob(x, y, r, r, OLIVE, op)
    s += circle(x, y, r, .6, INK, .6 * op, over=10)
    s += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.2" fill="{INK}" opacity="{.7 * op:.2f}"/>'
    for _ in range(int(r / 2)):
        a = R.uniform(0, 6.28); rr = R.uniform(.2, .85) * r
        s += line(x + rr * math.cos(a), y + rr * math.sin(a), x + rr * math.cos(a) + j(3), y + rr * math.sin(a) + j(3), .4, INK, .45 * op, over=0)
    return s


# ------------------------------------------------------------------ text
HANDS = ("Kalam", "Caveat", "Reenie", "Shadows", "Architect", "Nanum", "Gochi")


def note(x, y, txt, size=13, rot=None, col=GRAPH, font="Kalam", weight=400, anchor="start", op=0.95):
    if font == "Kalam" and col == GRAPH:
        col = INK
    if font == "Kalam":
        size = size * 1.08
    rot = j(1.2) if rot is None else rot
    lines = txt.split("\n")
    s = f'<g transform="translate({f(x)},{f(y)}) rotate({rot:.2f})" opacity="{op}">'
    for i, ln in enumerate(lines):
        paint = PENCIL.get(col, col) if font in HANDS else col
        dx = j(1.5) if font in HANDS else 0
        rr = j(.7) if font in HANDS else 0
        s += (f'<text x="{f(dx)}" y="{f(i * size * 1.14)}" transform="rotate({rr:.2f})" font-family="{font}" font-weight="{weight}" '
              f'font-size="{size}" fill="{paint}" text-anchor="{anchor}">{ln}</text>')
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


DETAIL = {
    "woman_walk": dict(head=(0.5, 8, 5.6), lines=[[(-13, 63), (0, 65.5), (15, 63)], [(-10, 17), (-15, 30), (-19, 52)],
                                                  [(-6, 12), (0, 15.5), (7, 12)], [(10, 21), (13.5, 38), (12.5, 51)], [(1, 66), (0.5, 80)]]),
    "man_stand": dict(head=(0, 8, 5.8), lines=[[(-13, 61), (0, 62.5), (13, 61)], [(-3, 15), (0, 21), (3, 15)], [(0, 21), (0, 34)],
                                               [(10, 20), (13, 40)], [(-10, 20), (-15, 36)], [(0, 63), (0, 96)]]),
    "woman_basket": dict(head=(0.5, 14, 5.4), lines=[[(-7, 6), (8, 6)], [(-13, 66), (0, 67.5), (14, 66)], [(9, 23), (16, 40), (17, 56)],
                                                     [(-4, 21), (0, 26), (5, 21)]]),
    "child_run": dict(head=(7, 10, 7.2), lines=[[(4, 24), (2, 46)]]),
    "child_jump": dict(head=(0, 12, 7.2), lines=[[(-5, 36), (5, 36)]]),
    "woman_sit_sew": dict(head=(0.5, 30, 5.4), lines=[[(27, 49), (41, 48)], [(30, 52), (36, 52)], [(-9, 62), (9, 63)]]),
    "elder_sit": dict(head=(0, 40, 5.6), lines=[[(-24, 79), (32, 79)]]),
}


def _fig_details(kind, tr, op=.85):
    d = DETAIL.get(kind)
    if not d:
        return ""
    hx, hy, hr = d["head"]
    s = f'<g transform="{tr}">'
    s += f'<circle cx="{hx}" cy="{hy}" r="{hr}" fill="#efe9de" opacity=".72"/>'
    s += (f'<path d="M{hx - hr},{hy} a{hr},{hr * 1.05} 0 1 1 {hr * 1.6},{hr * .7}" fill="none" stroke="#2a2927" '
          f'stroke-width="1" opacity="{op}" stroke-linecap="round" vector-effect="non-scaling-stroke"/>')
    # hair / dupatta mass on the back of the head
    s += f'<path d="M{hx - hr * .9},{hy - hr * .3} q{hr * .3},{-hr * 1.1} {hr * 1.4},{-hr * .9} q{-hr * .9},{hr * .2} {-hr * .9},{hr * 1.6} z" fill="#2e2c2a" opacity=".75"/>'
    for ln in d["lines"]:
        s += (f'<path d="{smooth(ln, False)}" fill="none" stroke="#2a2927" stroke-width="1" opacity="{op * .8:.2f}" '
              f'stroke-linecap="round" vector-effect="non-scaling-stroke"/>')
    return s + "</g>"


def _fig_shapes(kind, col):
    out = ""
    for p in FIG[kind]:
        if p[0] == "c":
            out += f'<circle cx="{p[1]}" cy="{p[2]}" r="{p[3]}" fill="{col}"/>'
        elif p[0] == "l":
            out += (f'<path d="{path_d(p[1], False)}" fill="none" stroke="{col}" stroke-width="{p[2]}" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>')
            if 3.5 < p[2] < 6.5:   # hands at arm ends
                ex, ey = p[1][-1]
                out += f'<circle cx="{ex}" cy="{ey}" r="{p[2] * .62:.1f}" fill="{col}"/>'
        else:
            out += f'<path d="{smooth(p[1])}" fill="{col}"/>'
    return out


def figure(kind, x, y, h, tone=0.25, flip=False, cut=True, op=1.0):
    """cut=True: a pencil-sketched person on white paper, scissor-cut and pasted.
    cut=False: small solid scale figure (silhouette)."""
    k = h / 100.0
    sx = -k if flip else k
    tr = f'translate({f(x)},{f(y - h)}) scale({sx:.3f},{k:.3f})'
    if not cut:
        g = int(255 * tone)
        col = f"rgb({g},{g},{max(0, g - 3)})"
        return f'<g opacity="{op}"><g transform="{tr}">{_fig_shapes(kind, col)}</g></g>'
    mid = uid("fm")
    bx0, bx1, by0, by1 = x - 32 * k, x + 32 * k, y - h - 4, y + 4
    s = (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{f(bx0 - 10)}" y="{f(by0 - 10)}" width="{f(bx1 - bx0 + 20)}" '
         f'height="{f(by1 - by0 + 20)}"><g transform="{tr}">{_fig_shapes(kind, "#fff")}</g></mask>')
    s += f'<g filter="url(#cutpaper)"><g transform="{tr}">{_fig_shapes(kind, "#000")}</g></g>'
    box = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
    shade_side = [(x, by0), (bx1, by0), (bx1, by1), (x, by1)] if not flip else [(bx0, by0), (x, by0), (x, by1), (bx0, by1)]
    s += f'<g mask="url(#{mid})">'
    s += mfill(box, "grey" if tone > .2 else "dark", .75 if tone < .2 else .9, angle=R.choice([70, 110]), width=6 * k + 2)
    s += hatch(shade_side, angle=R.choice([55, 125]), gap=2.4 + 2 * k * (tone + .1), w=.6, col=INK, op=.65, wob=1)
    if tone < .2:
        s += hatch(box, angle=35, gap=3.2, w=.5, col=INK, op=.5, wob=1)
    # hair / head shadow
    hx = x + (FIG[kind][0][1] if FIG[kind][0][0] == "c" else 0) * sx
    s += "</g>"
    s += _fig_details(kind, tr)
    s += f'<g filter="url(#edge1)"><g transform="{tr}">{_fig_shapes(kind, "#000")}</g></g>'
    s += f'<g filter="url(#edge2)" opacity=".55"><g transform="translate({j(1.2):.1f},{j(1.2):.1f})"><g transform="{tr}">{_fig_shapes(kind, "#000")}</g></g></g>'
    return f'<g opacity="{op}">{s}</g>'


def tiny_person(x, y, h=20, tone=.22, kind=None, flip=None):
    kind = kind or R.choice(["woman_walk", "man_stand", "woman_basket"])
    flip = R.random() < .5 if flip is None else flip
    return figure(kind, x, y, h, tone, flip, cut=False)


def tape(x, y, w=60, h=18, rot=0):
    return (f'<g transform="translate({f(x)},{f(y)}) rotate({rot})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" '
            f'fill="#e8e1cc" opacity=".72" filter="url(#torn)"/></g>')
