"""Sheet layout: title, manifesto, main collage overlays, privacy threshold diagram,
seven keyword studies, footer."""
import math
from sketch import *
from axon import Axon, FL

W, H = 1485, 2100


def defs():
    return ""


# ====================================================================== header / title
def header():
    s = ""
    s += note(66, 50, "design studio — low-income housing — khokar town, lahore", 12, -.3, INK, "Courier", 400)
    s += note(W - 70, 52, "concept manifesto / sheet 01", 12, .4, INK, "Courier", 400, anchor="end")
    s += line(64, 63, 560, 61, .6, INK, .6, over=4, wob=2)
    s += line(1080, 64, W - 66, 66, .6, INK, .6, over=4, wob=2)
    # pin holes / tape at corners instead of print marks
    s += tape(70, 24, 80, 20, -6) + tape(W - 76, 28, 76, 20, 7)
    return s


def strip(x, y, w, h, rot, inner, paper="#f8f6ef"):
    return (f'<g transform="translate({f(x)},{f(y)}) rotate({rot})">'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="{paper}" filter="url(#torn)"/>{inner}</g>')


def title():
    s = ""
    t1 = (f'<text x="16" y="124" font-family="Archivo" font-weight="700" font-size="150" letter-spacing="-3" '
          f'fill="#1e1d1b" filter="url(#grain)">INTERCONNECTED</text>')
    s += strip(50, 82, 1150, 146, -0.7, t1)
    t2 = (f'<text x="14" y="112" font-family="Archivo" font-weight="700" font-size="150" letter-spacing="-3" '
          f'fill="#1e1d1b" filter="url(#grain)">PRIVATE</text>')
    s += strip(214, 226, 590, 132, 1.3, t2)
    s += tape(232, 236, 64, 20, -24) + tape(790, 262, 60, 20, 30) + tape(1182, 98, 64, 20, 18)
    s += note(70, 330, "yet", 116, -7, TERRA, "Nanum", 400)
    s += line(232, 372, 780, 384, 4.5, TERRA, .55, over=8, wob=4)
    s += line(250, 378, 700, 388, 2.2, TERRA, .45, over=8, wob=5)
    # manifesto typed on a scrap
    para = ("Creating an interconnected living",
            "environment where homes, people and",
            "shared spaces come together, while",
            "preserving the privacy and individuality",
            "of every household.")
    inner = f'<text x="22" y="34" font-family="Courier" font-weight="700" font-size="13" fill="{TERRA_D}" letter-spacing="2">MANIFESTO —</text>'
    for i, ln in enumerate(para):
        inner += (f'<text x="22" y="{62 + i * 21}" font-family="Courier" font-size="15.5" fill="#262422" '
                  f'filter="url(#grain)">{"“" if i == 0 else ""}{ln}{"”" if i == 4 else ""}</text>')
    s += strip(986, 242, 418, 176, -1.6, inner, paper="#f4f0e6")
    s += tape(1196, 246, 74, 20, 3)
    return s


# ====================================================================== supporting drawings around collage
def torn_photo(x, y, w, h, img, rot=0, op=1.0, blend="multiply"):
    cid = uid("tp")
    return (f'<g transform="translate({f(x)},{f(y)}) rotate({rot})" opacity="{op}" style="mix-blend-mode:{blend}">'
            f'<clipPath id="{cid}"><rect x="0" y="0" width="{w}" height="{h}" filter="url(#tornflat)"/></clipPath>'
            f'<g filter="url(#torn)"><image href="{img}" x="-10" y="-10" width="{w + 20}" height="{h + 20}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})"/></g></g>')


def tracing(x, y, w, h, rot=0, op=.62):
    return (f'<g transform="translate({f(x)},{f(y)}) rotate({rot})"><rect x="0" y="0" width="{w}" height="{h}" '
            f'fill="#f8f6f0" opacity="{op}" filter="url(#torn)"/></g>')


def partial_elevation(x, y):
    """Partial elevation of a courtyard house face: brick, door + thara, jaali, roof terrace."""
    s = ""
    w, h = 190, 300        # 1 m = 29 px ; 6.5 m wide, 3 floors
    m = 29
    G = y + h
    # brick photo clipped to facade minus openings
    cid = uid("el")
    holes = []
    s += f'<clipPath id="{cid}"><rect x="{x}" y="{y + 14}" width="{w}" height="{h - 14}"/></clipPath>'
    s += (f'<image href="photo_brick_col.jpg" x="{x - 20}" y="{y - 10}" width="{w + 60}" height="{h + 30}" '
          f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})" opacity=".82" style="mix-blend-mode:multiply"/>')
    # fade upper floor into line drawing (unfinished look)
    s += f'<rect x="{x - 2}" y="{y}" width="{w + 4}" height="{m * 3.3}" fill="{PAPER}" opacity=".78" filter="url(#tornflat)"/>'
    # outlines
    s += poly([(x, G), (x + w, G), (x + w, y + 14), (x, y + 14)], closed=True, w=1.1, op=.9)
    for k in (1, 2):
        yy = G - k * FL * m
        s += line(x, yy, x + w, yy, .6, INK, .55, over=8)
    # door + thara
    dx = x + 40
    s += fill([(dx, G), (dx + 32, G), (dx + 32, G - 64), (dx, G - 64)], "#2b2724", .9)
    s += poly([(dx, G), (dx + 32, G), (dx + 32, G - 64), (dx, G - 64)], w=.8)
    s += fill([(dx - 18, G), (dx + 70, G), (dx + 70, G - 13), (dx - 18, G - 13)], "#cfc8ba", .95)
    s += poly([(dx - 18, G), (dx + 70, G), (dx + 70, G - 13), (dx - 18, G - 13)], w=.8)
    # ground window (work room)
    s += fill([(x + 118, G - 26), (x + 168, G - 26), (x + 168, G - 66), (x + 118, G - 66)], "#2b2724", .85)
    s += poly([(x + 118, G - 26), (x + 168, G - 26), (x + 168, G - 66), (x + 118, G - 66)], w=.7)
    # first floor jaali panel
    jx, jy = x + 60, G - FL * m - 70
    s += f'<rect x="{jx}" y="{jy}" width="80" height="56" fill="url(#jaaliBig)" opacity=".95"/>'
    s += poly([(jx, jy), (jx + 80, jy), (jx + 80, jy + 56), (jx, jy + 56)], w=.8)
    # second floor small window + chajja
    wx, wy = x + 112, G - 2 * FL * m - 66
    s += fill([(wx, wy), (wx + 40, wy), (wx + 40, wy + 42), (wx, wy + 42)], "#2b2724", .8)
    s += poly([(wx, wy), (wx + 40, wy), (wx + 40, wy + 42), (wx, wy + 42)], w=.7)
    s += line(wx - 10, wy - 3, wx + 50, wy - 3, 1.6, INK, .8, over=1)
    # roof: parapet + laundry line
    s += line(x + 20, y + 4, x + 150, y - 4, .5, INK, .6, over=0)
    for k in range(5):
        px = x + 36 + k * 24
        s += f'<rect x="{px}" y="{y - 2 + k * -1.6}" width="10" height="{R.uniform(10, 16):.0f}" fill="{R.choice([TERRA_L, OLIVE_L, "#d8d2c4"])}" opacity=".85"/>'
    # dims + labels
    s += line(x, G + 14, x + w, G + 14, .5, INK, .7, over=6)
    for xx in (x, x + w):
        s += line(xx - 3, G + 17, xx + 3, G + 11, .7, INK, .8, over=0)
    s += note(x + w / 2, G + 30, "6.5 m plot", 11, 0, anchor="middle")
    s += note(x, G + 52, "PARTIAL ELEVATION", 15, -.6, INK, "Architect", 400)
    s += note(x, G + 66, "brick, jaali, thara: a soft threshold", 12, -.5)
    s += line(x - 18, G, x + w + 26, G, 1.3, INK, .9, over=4)
    return s


def unit_exploded(x, y):
    """Exploded axon of one dwelling: work / family / future floor / roof terrace."""
    A = Axon(x, y, 15)
    s = ""
    labels = []
    gaps = [0, 4.6, 9.2]
    names = [("G", "work / shop", "women's home enterprise"), ("1", "family rooms", "private, inward-looking"),
             ("2", "future floor", "built when affordable")]
    for i, z0 in enumerate(gaps):
        if i == 2:
            q3 = [(0, 0, z0), (4.5, 0, z0), (4.5, 6.5, z0), (0, 6.5, z0)]
            q4 = [(a, b, z0 + FL) for a, b, _ in q3]
            for a3, b3 in zip(q3, q4):
                p, q = A.P(*a3), A.P(*b3)
                s += line(p[0], p[1], q[0], q[1], .8, TERRA_D, .9, over=2, dash="4 3")
            s += poly(A.Q(q4), w=.8, col=TERRA_D, op=.9, dash="4 3")
            s += poly(A.Q(q3), w=.8, col=TERRA_D, op=.9, dash="4 3")
        else:
            s += A.box(0, 0, 4.5, 6.5, z0, FL, "photo" if i == 0 else "wash")
            # opening on court side
            s += A.window(("y", 6.5), 1.2, 2.3, z0, z0 + 2.2) if i == 0 else A.window(("y", 6.5), 1.0, 2.6, z0 + .9, z0 + 2.2, jaali=True)
        lx, ly = A.P(4.5, 0, z0 + FL * .6)
        labels.append((lx, ly, names[i]))
    # connection dashed lines between floors
    for (a, b) in ((0, 0), (4.5, 0), (4.5, 6.5), (0, 6.5)):
        p, q = A.P(a, b, FL), A.P(a, b, 4.6)
        s += line(p[0], p[1], q[0], q[1], .4, INK, .5, over=0, dash="2 3")
        p, q = A.P(a, b, 4.6 + FL), A.P(a, b, 9.2)
        s += line(p[0], p[1], q[0], q[1], .4, INK, .5, over=0, dash="2 3")
    for (lx, ly, (n, t, t2)) in labels:
        s += leader(lx + 4, ly, lx + 30, ly - 6)
        s += note(lx + 34, ly - 4, f"{n} — {t}", 12.5, -1)
        s += note(lx + 34, ly + 10, t2, 11, -1, "#6a6660")
    s += note(x - 70, y + 146, "ONE DWELLING, THREE LIVES", 15, -.8, INK, "Architect", 400)
    s += note(x - 70, y + 162, "exploded axonometric · 4.5 x 6.5 m plot", 11.5, 0)
    return s


# ====================================================================== privacy diagram
def privacy_diagram(x0, y0):
    s = ""
    G = y0 + 228
    m = 22   # px per metre
    s += note(x0, y0 + 2, "SPATIAL HIERARCHY", 19, -.5, INK, "Architect", 400)
    s += note(x0 + 214, y0 + 2, "— four thresholds between the home and the city (section, nts)", 15, -.3, GRAPH, "Kalam", 300)
    s += line(x0, y0 + 12, x0 + 200, y0 + 11, 1.0, TERRA, .7, over=4, wob=2)
    zones = [(x0, x0 + 262), (x0 + 262, x0 + 524), (x0 + 524, x0 + 786), (x0 + 786, x0 + 1048)]
    # ground + datum
    s += line(x0 - 20, G, zones[-1][1] + 20, G, 1.4, INK, .9, over=6)
    s += hatch([(x0 - 20, G), (zones[-1][1] + 20, G), (zones[-1][1] + 20, G + 8), (x0 - 20, G + 8)], 45, 5, .4, INK, .45)

    # --- zone 1: private house section
    hx0, hx1 = x0 + 40, x0 + 214
    f1, f2, f3 = G - 3.1 * m, G - 6.2 * m, G - 9.3 * m
    wall = 9
    for xx in (hx0, hx1 - wall):
        q = [(xx, G), (xx + wall, G), (xx + wall, f2 - 22), (xx, f2 - 22)]
        if xx == hx1 - wall:   # door opening and jaali cut in court wall
            q1 = [(xx, f1 + 8), (xx + wall, f1 + 8), (xx + wall, f2 - 22), (xx, f2 - 22)]
            s += fill(q1, TERRA_L, .9) + hatch(q1, 45, 3, .4, TERRA_D, .8) + poly(q1, w=.9)
            q0 = [(xx, f1 + 8), (xx + wall, f1 + 8), (xx + wall, G - 50), (xx, G - 50)]
            s += fill(q0, TERRA_L, .9) + hatch(q0, 45, 3, .4, TERRA_D, .8) + poly(q0, w=.9)
        else:
            s += fill(q, TERRA_L, .9) + hatch(q, 45, 3, .4, TERRA_D, .8) + poly(q, w=.9)
    for yy in (f1, f2):
        q = [(hx0, yy), (hx1 + 14, yy), (hx1 + 14, yy + 8), (hx0, yy + 8)]
        s += fill(q, "#3a3633", .85) + poly(q, w=.7)
    # jaali cut
    s += f'<rect x="{hx1 - wall}" y="{f1 - 46}" width="{wall}" height="28" fill="url(#jaaliBig)"/>'
    # stair
    for k in range(7):
        s += line(hx0 + 12 + k * 8, G - k * 9.7, hx0 + 20 + k * 8, G - k * 9.7, .6, INK, .7, over=0)
        s += line(hx0 + 20 + k * 8, G - k * 9.7, hx0 + 20 + k * 8, G - (k + 1) * 9.7, .6, INK, .7, over=0)
    # future floor dashed
    for xx in (hx0, hx1):
        s += line(xx, f2, xx, f3, .8, TERRA_D, .9, over=1, dash="4 3")
    s += line(hx0, f3, hx1, f3, .8, TERRA_D, .9, over=3, dash="4 3")
    s += note(hx0 + 50, f3 + 26, "+ future floor", 12, -1, TERRA_D)
    # roof laundry + parapet
    s += line(hx1 - 6, f2 - 22, hx1 + 4, f2 - 22, 1, INK, .8)
    s += line(hx0 + 30, f2 - 30, hx0 + 120, f2 - 34, .5, INK, .6, over=0)
    for k in range(4):
        s += f'<rect x="{hx0 + 36 + k * 22}" y="{f2 - 31 - k * 1.0:.1f}" width="8" height="12" fill="{R.choice([TERRA_L, OLIVE_L, "#d6d0c2"])}" opacity=".9"/>'
    # people inside
    s += figure("woman_sit_sew", hx0 + 96, G, 52, .22, flip=False, cut=False)
    s += figure("man_stand", hx0 + 104, f1, 46, .28, cut=False)
    s += figure("child_jump", hx0 + 132, f1, 30, .18, cut=False)
    # door + thara
    s += fill([(hx1 + 2, G), (hx1 + 36, G), (hx1 + 36, G - 11), (hx1 + 2, G - 11)], "#cfc8ba", .95)
    s += poly([(hx1 + 2, G), (hx1 + 36, G), (hx1 + 36, G - 11), (hx1 + 2, G - 11)], w=.8)
    s += fill([(hx1 - wall + 1, G), (hx1 - 1, G), (hx1 - 1, G - 50), (hx1 - wall + 1, G - 50)], PAPER, 1)

    # --- zone 2: shared cluster courtyard
    z = zones[1]
    s += tree(z[0] + 140, G, 136, 44)
    s += figure("child_run", z[0] + 70, G, 34, .2, cut=False)
    s += figure("child_jump", z[0] + 104, G, 33, .3, cut=False)
    s += figure("elder_sit", z[0] + 196, G, 44, .25, cut=False)
    s += figure("woman_walk", z[0] + 232, G, 47, .18, flip=True, cut=False)
    # cluster gate (piers + lintel)
    gx = z[1] - 6
    for xx in (gx - 6, gx + 6):
        pass
    q = [(gx - 6, G), (gx + 6, G), (gx + 6, G - 74), (gx - 6, G - 74)]
    s += fill(q, TERRA_L, .9) + hatch(q, 45, 3, .4, TERRA_D, .8) + poly(q, w=.9)
    s += line(gx - 26, G - 74, gx + 26, G - 74, 2.2, INK, .8, over=1)

    # --- zone 3: neighbourhood community space (shade pergola)
    z = zones[2]
    px0, px1, ph = z[0] + 40, z[0] + 200, G - 84
    for xx in (px0, px1):
        s += line(xx, G, xx, ph, 1.8, INK, .85, over=0)
    s += line(px0 - 16, ph, px1 + 16, ph, 1.6, INK, .9, over=2)
    for k in range(13):
        xx = px0 - 10 + k * 14
        s += fill([(xx, ph - 7), (xx + 4, ph - 7), (xx + 4, ph), (xx, ph)], INK, .8)
    s += fill([(px0 - 16, ph - 7), (px1 + 16, ph - 7), (px1 + 16, ph + 2), (px0 - 16, ph + 2)], TERRA_L, .35, 'filter="url(#wash)"')
    s += line(px0 + 20, G - 18, px1 - 20, G - 18, 2, INK, .8, over=0)   # bench
    s += figure("elder_sit", z[0] + 80, G, 43, .3, cut=False)
    s += figure("man_stand", z[0] + 142, G, 47, .15, flip=True, cut=False)
    s += figure("woman_basket", z[0] + 168, G, 46, .26, cut=False)
    s += figure("child_run", z[0] + 228, G, 30, .2, flip=True, cut=False)
    s += tree(z[1] - 14, G, 104, 28)

    # --- zone 4: bazaar / public
    z = zones[3]
    bx0, bx1 = z[0] + 120, z[1] + 6
    q = [(bx0, G), (bx1, G), (bx1, G - 9.3 * m - 14), (bx0, G - 9.3 * m - 14)]
    s += fill(q, PAPER, 1)
    s += f'<image href="photo_brick_copy.jpg" x="{bx0}" y="{G - 9.3 * m - 14}" width="{bx1 - bx0}" height="{9.3 * m + 14 - 3.1 * m}" preserveAspectRatio="xMidYMid slice" opacity=".75" style="mix-blend-mode:multiply"/>'
    s += poly(q, w=1)
    s += fill([(bx0 + 10, G), (bx1 - 6, G), (bx1 - 6, G - 58), (bx0 + 10, G - 58)], "#2a2725", .88)
    for k in range(6):
        yy = G - 58 + k * 12
        s += line(bx0 + 12, yy, bx1 - 8, yy, .4, "#8b867d", .8, over=0)
    s += fill([(bx0 - 46, G - 56), (bx0 + 2, G - 66), (bx0 + 2, G - 61), (bx0 - 46, G - 51)], TERRA, .85)
    for k in (1, 2):
        yy = G - k * 3.1 * m
        s += line(bx0, yy, bx1, yy, .6, INK, .6)
        s += fill([(bx0 + 40, yy - 52), (bx0 + 86, yy - 52), (bx0 + 86, yy - 20), (bx0 + 40, yy - 20)], "#2b2724", .82)
    # vendor cart + crowd
    s += fill([(z[0] + 18, G - 26), (z[0] + 74, G - 26), (z[0] + 74, G - 38), (z[0] + 18, G - 38)], TERRA_D, .8)
    s += circle(z[0] + 28, G - 8, 8, .9, INK, .8, 5) + circle(z[0] + 64, G - 8, 8, .9, INK, .8, 5)
    s += figure("man_stand", z[0] + 90, G, 47, .12, cut=False)
    s += figure("woman_walk", z[0] + 30, G, 46, .3, flip=True, cut=False)
    s += figure("woman_basket", z[0] + 112, G, 44, .22, flip=True, cut=False)

    # --- thresholds
    names = ["door + thara", "cluster gate", "bazaar edge"]
    for i, (a, b) in enumerate(zones[1:]):
        s += line(a, G + 4, a, y0 + 30, .7, TERRA_D, .9, over=0, dash="3 4")
        s += circle(a, y0 + 22, 9, .8, TERRA_D, .9, 15)
        s += note(a, y0 + 26.5, str(i + 1), 12, 0, TERRA_D, "Cormorant", 500, anchor="middle")
        s += note(a + 14, y0 + 44, names[i], 12, -1.5, TERRA_D)
    # gaze line: see without being seen
    s += arrow(zones[1][0] + 88, G - 40, hx1 + 4, f1 - 32, .8, INK, .7, 7, curve=-10, dash="2 3")
    s += note(hx1 + 44, f1 - 2, "jaali: light & air in,\nno direct view", 12, -2)

    # --- tone strip + labels
    ty = G + 22
    tones = [(5, True), (5, False), (9, False), (0, False)]
    labs = ["PRIVATE", "SEMI-PRIVATE", "SEMI-PUBLIC", "PUBLIC"]
    subs = ["individual house +\nprivate entrance", "shared cluster\ncourtyard", "neighbourhood\ncommunity space",
            "commercial market +\npublic gathering"]
    for i, (a, b) in enumerate(zones):
        q = [(a + 2, ty), (b - 2, ty), (b - 2, ty + 12), (a + 2, ty + 12)]
        g, cr = tones[i]
        if g:
            s += hatch(q, 45, g * .55, .5, INK, .8, cross=cr)
        else:
            for k in range(26):
                s += f'<circle cx="{f(R.uniform(a + 4, b - 4))}" cy="{f(R.uniform(ty + 2, ty + 10))}" r=".9" fill="{INK}" opacity=".6"/>'
        s += poly(q, w=.6, op=.7, over=1.5)
        s += note(a + 4, ty + 46, labs[i], 25, j(1.2), INK if i != 1 else TERRA_D, "Architect", 400)
        if i < 3:
            s += arrow(b - 40, ty + 37, b - 8, ty + 37, 1.1, TERRA, .95, 7)
        s += note(a + 4, ty + 68, subs[i], 14.5, None, INK, "Kalam", 300)
    return s


def threshold_plan(x, y):
    """Plan diagram: houses ring a shared court; cluster sits in lanes; bazaar at its edge."""
    s = ""
    u = 6.2   # px per m
    # outer public band (bazaar)
    s += note(x, y + 2, "THRESHOLD PLAN", 18, -.8, INK, "Architect", 400)
    ox, oy = x + 18, y + 26
    span = 26.5 * u
    # semi-public lanes (dashed boundary)
    s += poly([(ox - 12, oy - 10), (ox + span + 12, oy - 10), (ox + span + 12, oy + span + 10), (ox - 12, oy + span + 10)],
              w=.7, op=.7, dash="5 4", over=4)
    # bazaar shops along bottom
    by = oy + span + 20
    for k in range(6):
        q = [(ox + k * 28, by), (ox + k * 28 + 24, by), (ox + k * 28 + 24, by + 16), (ox + k * 28, by + 16)]
        s += fill(q, TERRA, .45, 'filter="url(#wash)"') + poly(q, w=.6, op=.8, over=1)
    s += note(ox + span / 2, by + 32, "bazaar — public", 11.5, 0, anchor="middle")
    # courtyard
    c0, c1 = ox + 6.5 * u, ox + 20 * u
    cq = [(c0, oy + 6.5 * u), (c1, oy + 6.5 * u), (c1, oy + 20 * u), (c0, oy + 20 * u)]
    s += fill(cq, TERRA_L, .3, 'filter="url(#wash)" style="mix-blend-mode:multiply"')
    s += tree_plan((c0 + c1) / 2, oy + 13.25 * u, 17)
    # houses
    D, Wd = 6.5 * u, 4.5 * u
    houses = []
    for i in range(3):
        houses.append((c0 + i * Wd, oy, Wd, D, "s"))
        houses.append((c0 + i * Wd, oy + 20 * u, Wd, D, "n"))
        houses.append((ox, oy + 6.5 * u + i * Wd, D, Wd, "e"))
        houses.append((c1, oy + 6.5 * u + i * Wd, D, Wd, "w"))
    for (hx, hy, hw, hh, d) in houses:
        q = [(hx, hy), (hx + hw, hy), (hx + hw, hy + hh), (hx, hy + hh)]
        s += fill(q, "#d9d2c4", .9) + hatch(q, 45, 3.2, .45, INK, .7, cross=True) + poly(q, w=.8, over=1.5)
        # door tick toward courtyard
        if d == "s":
            s += line(hx + hw * .5, hy + hh, hx + hw * .5, hy + hh + 6, 2, TERRA_D, .95, over=0)
        elif d == "n":
            s += line(hx + hw * .5, hy, hx + hw * .5, hy - 6, 2, TERRA_D, .95, over=0)
        elif d == "e":
            s += line(hx + hw, hy + hh * .5, hx + hw + 6, hy + hh * .5, 2, TERRA_D, .95, over=0)
        else:
            s += line(hx, hy + hh * .5, hx - 6, hy + hh * .5, 2, TERRA_D, .95, over=0)
    # corner gateways
    for (gx, gy) in ((ox + 3.2 * u, oy + 3.2 * u), (ox + 23.3 * u, oy + 23.3 * u)):
        s += arrow(gx - 12, gy - 12, gx + 7, gy + 7, .9, TERRA, .9, 5)
    lx = ox + span + 22
    s += leader(lx - 4, oy + 18, c0 + 8, oy + 10)
    s += note(lx, oy + 22, "home\nprivate", 11.5, 0)
    s += leader(lx - 4, oy + 82, c1 - 20, oy + 60)
    s += note(lx, oy + 86, "shared court\nsemi-private", 11.5, 0)
    s += leader(lx - 4, oy + span - 2, ox + span + 12, oy + span - 10)
    s += note(lx, oy + span + 2, "lanes\nsemi-public", 11.5, 0)
    return s


# ====================================================================== keywords
def kw_frame(i, x, y, w, title, cap):
    s = ""
    s += note(x - 2, y + 10, f"0{i}", 46, -4, TERRA, "Nanum", 400)
    for k, ln in enumerate(title.split("\n")):
        s += note(x + 44, y - 8 + k * 17, ln.upper(), 15, j(1), INK, "Architect", 400)
    s += line(x + 44, y + 16, x + w - 14, y + 15, .7, INK, .6, over=3, wob=2)
    s += note(x + 2, y + 214, cap, 13.5, j(1.5), INK, "Kalam", 400)
    return s


def kw1(x, y):  # interconnected living
    s = ""
    cs = [(x + 40, y + 50), (x + 130, y + 40), (x + 92, y + 130)]
    for (cx, cy) in cs:
        for k in range(8):
            a = k / 8 * 6.283
            hx, hy = cx + 22 * math.cos(a), cy + 22 * math.sin(a)
            q = [(hx - 6, hy - 6), (hx + 6, hy - 6), (hx + 6, hy + 6), (hx - 6, hy + 6)]
            s += fill(q, TERRA_L, .7) + poly(q, w=.6, op=.8, over=1)
        s += circle(cx, cy, 10, .5, OLIVE, .9, 10)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        (x1, y1), (x2, y2) = cs[a], cs[b]
        s += arrow(x1 + (x2 - x1) * .3, y1 + (y2 - y1) * .3, x1 + (x2 - x1) * .7, y1 + (y2 - y1) * .7, .9, INK, .8, 6, curve=12)
    for (cx, cy) in cs:
        s += f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{INK}"/>'
    s += circle(x + 88, y + 76, 78, .4, INK, .4, 30, dash="2 4")
    return s


def kw2(x, y):  # privacy & individuality: offset entry + baffle wall
    s = ""
    # house walls (plan)
    wl = [(x + 20, y + 20), (x + 160, y + 20), (x + 160, y + 110), (x + 20, y + 110)]
    q = [(x + 20, y + 20), (x + 160, y + 20), (x + 160, y + 28), (x + 20, y + 28)]
    s += fill(q, INK, .85)
    s += fill([(x + 20, y + 20), (x + 28, y + 20), (x + 28, y + 110), (x + 20, y + 110)], INK, .85)
    s += fill([(x + 152, y + 20), (x + 160, y + 20), (x + 160, y + 110), (x + 152, y + 110)], INK, .85)
    s += fill([(x + 20, y + 102), (x + 58, y + 102), (x + 58, y + 110), (x + 20, y + 110)], INK, .85)
    s += fill([(x + 88, y + 102), (x + 160, y + 102), (x + 160, y + 110), (x + 88, y + 110)], INK, .85)
    # door swing
    s += f'<path d="M{x + 58},{y + 102} A30,30 0 0 1 {x + 88},{y + 72}" fill="none" stroke="{INK}" stroke-width=".6" opacity=".7"/>'
    s += line(x + 58, y + 102, x + 58, y + 72, .6, INK, .7, over=0)
    # baffle wall
    s += fill([(x + 50, y + 62), (x + 110, y + 62), (x + 110, y + 68), (x + 50, y + 68)], TERRA_D, .9)
    s += hatch([(x + 28, y + 28), (x + 152, y + 28), (x + 152, y + 60), (x + 28, y + 60)], 45, 6, .4, TERRA, .5)
    # thara
    q = [(x + 50, y + 110), (x + 100, y + 110), (x + 100, y + 124), (x + 50, y + 124)]
    s += fill(q, "#d1cabc", .9) + poly(q, w=.6)
    # gaze
    s += arrow(x + 74, y + 168, x + 76, y + 76, .9, INK, .8, 7, dash="2 3")
    s += line(x + 70, y + 74, x + 82, y + 82, 1.6, TERRA, 1, over=0) + line(x + 82, y + 74, x + 70, y + 82, 1.6, TERRA, 1, over=0)
    s += f'<ellipse cx="{x + 74}" cy="{y + 172}" rx="7" ry="4" fill="none" stroke="{INK}" stroke-width=".8"/><circle cx="{x + 74}" cy="{y + 172}" r="1.8" fill="{INK}"/>'
    s += note(x + 112, y + 150, "no direct\nview in", 12, -2)
    return s


def kw3(x, y):  # shared spaces: mini axon courtyard
    A = Axon(x + 74, y + 28, 4.6)
    s = ""
    items = []
    D, Wd = 6.5, 4.5
    for i in range(3):
        items.append((D + i * Wd, 0, D + (i + 1) * Wd, D))
        items.append((0, D + i * Wd, D, D + (i + 1) * Wd))
        items.append((D + 13.5, D + i * Wd, 26.5, D + (i + 1) * Wd))
        items.append((D + i * Wd, D + 13.5, D + (i + 1) * Wd, 26.5))
    q = A.Q([(D, D, 0), (D + 13.5, D, 0), (D + 13.5, D + 13.5, 0), (D, D + 13.5, 0)])
    s += fill(q, TERRA_L, .35, 'filter="url(#wash)"')
    out = []
    for (a, b, c, d) in items:
        far = (b + d) / 2 < 13 or (a + c) / 2 < 6.5
        out.append((A.depth((a + c) / 2, (b + d) / 2), A.box(a, b, c, d, 0, 6.2 if far else 3.1, "wash" if far else "line")))
    out.append((A.depth(13.25, 13.25), A.tree(13.25, 13.25, 2.6, 5)))
    for (px, py) in ((10, 11), (11, 12.2), (16, 15), (15, 9.5), (9, 17)):
        out.append((A.depth(px, py), A.person(px, py, R.choice(["child_run", "woman_walk", "man_stand"]), 1.7)))
    for _, sv in sorted(out, key=lambda t: t[0]):
        s += sv
    return s


def kw4(x, y):  # spatial continuity: section of thresholds along a continuous ground
    s = ""
    G = y + 140
    s += line(x + 2, G, x + 180, G, 1.2, INK, .9, over=4)
    frames = [(x + 22, 100, 8), (x + 72, 80, 5), (x + 118, 62, 3), (x + 160, 46, 1.5)]
    for (fx, h, wt) in frames:
        q = [(fx - 5, G), (fx + 5, G), (fx + 5, G - h), (fx - 5, G - h)]
        s += fill(q, TERRA_L, .25 + wt * .07) + poly(q, w=.6, op=.8, over=1)
        s += line(fx - 16, G - h, fx + 16, G - h, wt * .5 + .6, INK, .85, over=1)
    s += arrow(x + 6, G - 26, x + 178, G - 26, 1.2, TERRA, .9, 8, curve=-14)
    s += figure("woman_walk", x + 46, G, 34, .2, cut=False)
    s += figure("child_run", x + 96, G, 20, .25, cut=False)
    s += note(x + 4, G + 18, "home   court   lane   bazaar", 11.5, 0)
    return s


def kw5(x, y):  # social interaction: two fronts, thara, conversation
    s = ""
    G = y + 150
    for (hx, w) in ((x + 6, 62), (x + 116, 62)):
        q = [(hx, G), (hx + w, G), (hx + w, G - 120), (hx, G - 120)]
        s += fill(q, TERRA_L, .5, 'filter="url(#wash)" style="mix-blend-mode:multiply"') + poly(q, w=.8, over=2)
        s += hatch(q, 0, 7, .35, TERRA_D, .5)
        dx = hx + (w - 22 if hx < x + 50 else 8)
        s += fill([(dx, G), (dx + 16, G), (dx + 16, G - 38), (dx, G - 38)], "#2a2724", .9)
        s += fill([(hx + w * .3, G - 90), (hx + w * .3 + 22, G - 90), (hx + w * .3 + 22, G - 70), (hx + w * .3, G - 70)], "url(#jaaliBig)", 1)
    for (tx0, tx1) in ((x + 60, x + 90), (x + 92, x + 122)):
        q = [(tx0, G), (tx1, G), (tx1, G - 9), (tx0, G - 9)]
        s += fill(q, "#cfc8ba", .95) + poly(q, w=.6)
    s += figure("elder_sit", x + 72, G - 9, 40, .2, cut=False)
    s += figure("woman_sit_sew", x + 104, G - 9, 40, .3, flip=True, cut=False)
    s += figure("child_jump", x + 88, G, 24, .25, cut=False)
    for r in (16, 24, 32):
        s += f'<path d="M{x + 92 - r},{G - 50} A{r},{r} 0 0 1 {x + 92 + r},{G - 50}" fill="none" stroke="{TERRA}" stroke-width=".8" stroke-dasharray="2 3" opacity=".9"/>'
    s += line(x, G, x + 182, G, 1.2, INK, .9, over=3)
    return s


def kw6(x, y):  # productive housing section
    s = ""
    G = y + 150
    m = 15
    hx0, hx1 = x + 50, x + 170
    f1, f2 = G - 3.1 * m * 1.6, G - 6.2 * m * 1.6
    for xx in (hx0, hx1 - 6):
        top = f2 - 8
        q = [(xx, G - 0 if xx == hx1 - 6 else G), (xx + 6, G), (xx + 6, top), (xx, top)]
        if xx == hx0:
            q = [(xx, G - 50), (xx + 6, G - 50), (xx + 6, top), (xx, top)]
        s += fill(q, TERRA_L, .9) + hatch(q, 45, 3, .4, TERRA_D, .8) + poly(q, w=.7)
    for yy in (f1, f2):
        q = [(hx0 - 22, yy), (hx1, yy), (hx1, yy + 5), (hx0 - 22, yy + 5)] if yy == f1 else [(hx0, yy), (hx1, yy), (hx1, yy + 5), (hx0, yy + 5)]
        s += fill(q, "#3a3633", .85)
    # counter open to the lane
    s += fill([(hx0 - 4, G), (hx0 + 10, G), (hx0 + 10, G - 24), (hx0 - 4, G - 24)], "#cfc8ba", .95)
    s += figure("woman_sit_sew", hx0 + 58, G, 50, .22, cut=False)
    s += figure("man_stand", hx0 - 28, G, 46, .3, cut=False)
    s += figure("woman_walk", hx0 + 70, f1, 44, .2, flip=True, cut=False)
    s += figure("child_jump", hx0 + 40, f1, 28, .3, cut=False)
    s += note(hx1 + 2, f1 + 40, "work", 13, 0, TERRA_D, "Caveat", 500)
    s += note(hx1 + 2, f2 + 40, "live", 13, 0, TERRA_D, "Caveat", 500)
    s += line(x, G, x + 182, G, 1.2, INK, .9, over=3)
    return s


def kw7(x, y):  # incremental growth
    s = ""
    for i, fl in enumerate((1, 2, 3)):
        A = Axon(x + 18 + i * 58, y + 128, 5)
        s += A.box(0, 0, 4.5, 6.5, 0, fl * FL, "wash" if i < 2 else "photo")
        z = fl * FL
        if i < 2:
            q3 = [(0, 0, z), (4.5, 0, z), (4.5, 6.5, z), (0, 6.5, z)]
            q4 = [(a, b, z + FL) for a, b, _ in q3]
            for a3, b3 in zip(q3, q4):
                p, q = A.P(*a3), A.P(*b3)
                s += line(p[0], p[1], q[0], q[1], .6, TERRA_D, .9, over=1, dash="3 2")
            s += poly(A.Q(q4), w=.6, col=TERRA_D, op=.9, dash="3 2")
        s += note(x + 22 + i * 58, y + 186, ["yr 0", "yr 5", "yr 12"][i], 12, 0, anchor="middle")
    s += arrow(x + 40, y + 160, x + 70, y + 160, .8, INK, .8, 5)
    s += arrow(x + 98, y + 160, x + 128, y + 160, .8, INK, .8, 5)
    return s


def keywords(x0, y0):
    s = ""
    s += note(x0, y0 + 2, "SEVEN SPATIAL IDEAS", 19, -.6, INK, "Architect", 400)
    s += note(x0 + 236, y0 + 2, "— small studies, pencil + marker + cut paper", 15, -.4, GRAPH, "Kalam", 300)
    s += line(x0, y0 + 12, x0 + 220, y0 + 10, 1.0, TERRA, .7, over=4, wob=2)
    ws, gap = 180, 16
    data = [
        ("Interconnected\nLiving", "clusters stitched by\nwalkable links", kw1),
        ("Privacy\n& Individuality", "offset door + baffle:\nthe home is never exposed", kw2),
        ("Shared\nSpaces", "the courtyard as a\ncommon room under the sky", kw3),
        ("Spatial\nContinuity", "one ground, many\nthresholds — no hard edges", kw4),
        ("Social\nInteraction", "the thara: where\nneighbours stop and talk", kw5),
        ("Productive\nHousing", "work at the street,\nfamily life above", kw6),
        ("Incremental\nGrowth", "a frame that grows\nwith the family", kw7),
    ]
    for i, (t, cap, fn) in enumerate(data):
        x = x0 + i * (ws + gap) + j(6)
        y = y0 + 52 + j(7)
        rot = R.uniform(-2.2, 2.2)
        cx, cy = x + ws / 2, y + 120
        card = ""
        if i % 3 != 2:
            card += (f'<rect x="{f(x - 6)}" y="{f(y - 34)}" width="{ws + 4}" height="{270}" '
                     f'fill="{"#f9f7f1" if i % 2 else "#f3efe5"}" filter="url(#torn)"/>')
        else:
            card += tracing(x - 6, y - 34, ws + 4, 270, 0, op=.6)
        card += f'<g filter="url(#pencil)">{fn(x, y + 14)}</g>'
        card += kw_frame(i + 1, x, y, ws, t, cap)
        s += f'<g transform="rotate({rot:.2f} {f(cx)} {f(cy)})">{card}</g>'
        if i % 2 == 0:
            s += tape(cx + j(20), y - 36, 58, 18, R.uniform(-12, 12))
    return s


# ====================================================================== sheet
def ax_ghost(A, P_):
    px, py = A.P(P_["SPAN"] + P_["GAP"] + 18, -9.5, 7.2)
    return note(px - 150, py - 52, "next cluster →", 15, -2, GRAPH, "Caveat", 500)


def sheet(Wd, Hd, main_axon):
    s = ""
    s += header()
    # faint construction lines across sheet
    for yy in (372, 1318, 1700):
        s += line(R.uniform(20, 300), yy + j(3), R.uniform(1100, W - 20), yy + j(3), .45, GRAPH, .3, over=0, wob=3)

    # background collage photos (torn, multiplied)
    s += torn_photo(1156, 404, 244, 158, "photo_brick_copy.jpg", rot=2.6, op=.9)
    s += torn_photo(1312, 500, 112, 92, "photo_jaali_col.jpg", rot=-6, op=.95)
    s += tape(1170, 410, 56, 17, -30) + tape(1360, 498, 50, 16, 14)
    s += note(1160, 580, "local fired brick —\naffordable, repairable,\nfamiliar to every mistri", 12, -1)
    s += note(1330, 616, "jaali bond", 12, -3, TERRA_D)
    s += torn_photo(44, 664, 124, 176, "photo_jaali_copy.jpg", rot=-3.5, op=.85)

    # main axon
    OX, OY, SC = 452, 520, 13.2
    A, ax_svg, P_ = main_axon(OX, OY, SC)
    s = f"<defs>{A.defs()}</defs>" + s
    ca = A.P(13.25, 13.25)
    cb = A.P(P_["SPAN"] + P_["GAP"] + 13.25, 13.25)
    s += circle(ca[0], ca[1], 215, .5, INK, .35, 40)
    s += circle(cb[0], cb[1], 128, .5, TERRA_D, .5, 30, dash="6 5")
    s += ax_svg
    s += circle(ca[0], ca[1], 62, .9, TERRA, .85, 30)
    s += line(ca[0], ca[1], cb[0], cb[1], .5, INK, .5, over=30, dash="2 4")

    def ann(wx, wy, wz, tx, ty, txt, anchor="start", rot=None, size=13.5):
        px, py = A.P(wx, wy, wz)
        out = leader(tx + (6 if anchor == "end" else -6), ty - 4, px, py)
        return out + note(tx, ty, txt, size + 2.5, rot, INK, "Kalam", 300, anchor)
    SP, GP = P_["SPAN"], P_["GAP"]
    s += ann(13.25, 13.25, 0, 300, 500, "shared cluster courtyard —\nchildren play under\nmany watching windows", "end", -1)
    s += ann(6.5, 6.5 + 1.6, 1.0, 300, 600, "private entrance +\nthara (raised step)", "end", .5)
    s += ann(10, SP, 1.5, 290, 1160, "shop below, home above —\nthe bazaar edge", "end", -1)
    s += ann(SP + 2.5, -4.5, 0, 660, 452, "pedestrian spine —\nlinks cluster to cluster", "start", 1)
    s += ann(SP + 2, 11.5, 3.2, 860, 496, "neighbourhood shade:\nsemi-public meeting", "start", 0)
    s += ann(SP + GP + 6.5 + 4.5 * 2.5, 3, 10.2, 1110, 690, "future floor — grows\nwith the family", "start", -1)
    s += ann(2 * SP + GP, 12.5, 5, 1110, 1198, "jaali screens: see\nwithout being seen", "start", 1)
    s += ann(13, 23, 3.1, 330, 1080, "cut-away: the courtyard\nbehind the shops", "end", -1, 12.5)
    s += note(70, 396, "fig. 01 — two clusters, one bazaar", 15, -1, INK, "Caveat", 500)
    s += note(70, 414, "cut-away axonometric, brick, 2–3 storeys", 11.5, -1)

    # supporting drawings
    s += tracing(1112, 770, 320, 390, rot=-1.5, op=.72)
    s += tape(1170, 776, 70, 18, -8) + tape(1410, 1150, 64, 18, 12)
    s += unit_exploded(1196, 1000)
    s += partial_elevation(96, 690)

    # big cut-out figures (foreground collage layer)
    s += figure("woman_walk", 380, 1302, 196, .22)
    s += figure("child_run", 520, 1296, 112, .14)
    s += figure("child_jump", 588, 1290, 106, .34)
    s += figure("man_stand", 925, 1306, 184, .3, flip=True)
    s += figure("woman_basket", 1008, 1300, 178, .18, flip=True)
    s += figure("woman_sit_sew", 120, 1300, 120, .2)
    s += note(110, 1322, "home-based work: tailoring, embroidery", 12, -1)
    s += note(640, 1270, "people first — the lane is a room", 16, -2, INK, "Caveat", 500)

    # privacy diagram + plan
    s += privacy_diagram(80, 1352)
    s += threshold_plan(1150, 1352)

    # keywords
    s += keywords(64, 1714)

    # footer
    s += note(70, 2072, "PEOPLE CAN LIVE TOGETHER, SHARE SPACES AND BUILD A COMMUNITY — WITHOUT LOSING THEIR PRIVACY.", 17, -.5, INK, "Architect", 400)
    s += line(70, 2080, 900, 2084, 1.2, TERRA, .6, over=6, wob=3)
    s += note(W - 70, 2072, "brick · courtyard · thara · jaali · incremental", 14, .5, GRAPH, "Kalam", 300, anchor="end")
    s += title()
    nx, ny = 1376, 146
    s += circle(nx, ny, 30, .8, INK, .8, 20)
    s += f'<path d="M{nx},{ny - 40} L{nx + 9},{ny + 14} L{nx},{ny + 6} L{nx - 9},{ny + 14} Z" fill="{INK}" opacity=".85"/>'
    s += note(nx, ny - 48, "N", 15, 0, INK, "Cormorant", 500, anchor="middle")
    s += note(nx - 96, ny + 62, "low-income housing ·\n3–5 marla plots, brick", 11.5, 0)
    s += ax_ghost(A, P_)
    return s
