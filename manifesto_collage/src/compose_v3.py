"""v3 — minimal collage manifesto in the spirit of the student reference:
white sheet, one central stack of greyscale cut-outs inside a thin circle,
flat brick-red blocks, thin construction lines, title + paragraph below,
then a quiet privacy-gradient strip and seven small keyword diagrams."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(__file__))
from sketch import FIG, _fig_shapes, smooth, path_d

OUT = sys.argv[1] if len(sys.argv) > 1 else "build"
W, H = 1485, 2100
R = random.Random(4)
RED = "#c25a3c"       # muted brick / terracotta accent
INK = "#2b2b2b"
GREY = "#8c8c8c"
LG = "#c9c9c9"
OLV = "#8d9270"

_u = [0]


def uid(p):
    _u[0] += 1
    return f"{p}{_u[0]}"


def f(v):
    return f"{v:.1f}"


def ln(x1, y1, x2, y2, w=.8, c=INK, op=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{c}" stroke-width="{w}" opacity="{op}"{d}/>'


def rect(x, y, w, h, fill="none", stroke=None, sw=.8, op=1, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}" opacity="{op}"{st} {extra}/>'


def pl(pts, w=.8, c=INK, closed=False, fill="none", op=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{path_d(pts, closed)}" fill="{fill}" stroke="{c}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round"{d}/>'


def txt(x, y, s, size=13, weight=400, c=INK, anchor="start", ls=0, family="Inter"):
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{c}" text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')


def img(href, x, y, w, h, extra=""):
    return f'<image href="{href}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" preserveAspectRatio="none" {extra}/>'


# ------------------------------------------------------------------ figures (greyscale photo cut-outs)
FACE = {"woman_walk": (0.5, 8, 5.4), "man_stand": (0, 8, 5.6), "woman_basket": (0.5, 14, 5.2), "child_run": (7, 10, 7),
        "child_jump": (0, 12, 7), "woman_sit_sew": (0.5, 30, 5.2), "elder_sit": (0, 40, 5.4)}
FOLDS = {"woman_walk": [[(-13, 63), (0, 65.5), (15, 63)], [(-10, 17), (-15, 30), (-19, 52)], [(1, 66), (0.5, 82)]],
         "man_stand": [[(-13, 61), (0, 62.5), (13, 61)], [(-3, 15), (0, 21), (3, 15)], [(0, 21), (0, 34)], [(0, 64), (0, 95)]],
         "woman_basket": [[(-13, 66), (0, 67.5), (14, 66)], [(9, 23), (16, 40), (17, 56)]],
         "woman_sit_sew": [[(-9, 62), (9, 63)]], "elder_sit": [], "child_run": [], "child_jump": []}


def person(kind, x, y, h, flip=False, tone="M", shadow=True):
    k = h / 100
    sx = -k if flip else k
    tr = f'translate({f(x)},{f(y - h)}) scale({sx:.3f},{k:.3f})'
    s = ""
    if shadow:
        s += f'<ellipse cx="{f(x + 4 * k)}" cy="{f(y)}" rx="{f(22 * k)}" ry="{f(3.2 * k + 1)}" fill="#000" opacity=".16" filter="url(#soft)"/>'
    g = f"url(#fig{tone})"
    body = _fig_shapes(kind, g)
    hx, hy, hr = FACE[kind]
    det = f'<circle cx="{hx + .8}" cy="{hy + .6}" r="{hr * .78}" fill="#a39d96" opacity=".32"/>'
    det += f'<path d="M{hx - hr},{hy} q{hr * .2},{-hr * 1.3} {hr * 1.5},{-hr * .8} q{-hr * .8},{hr * .3} {-hr * 1.2},{hr * 1.5} z" fill="#1b1a19" opacity=".9"/>'
    for fl in FOLDS.get(kind, []):
        det += f'<path d="{smooth(fl, False)}" fill="none" stroke="#9a958e" stroke-width="1.1" opacity=".55" vector-effect="non-scaling-stroke"/>'
    return s + f'<g filter="url(#photo)"><g transform="{tr}">{body}{det}</g></g>'


def mini(kind, x, y, h, flip=False, c="#555"):
    k = h / 100
    sx = -k if flip else k
    return f'<g transform="translate({f(x)},{f(y - h)}) scale({sx:.3f},{k:.3f})">{_fig_shapes(kind, c)}</g>'


# ------------------------------------------------------------------ main collage
def collage():
    s = ""
    cx, cy, r = 742, 712, 498
    # construction geometry
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#bdbdbd" stroke-width="1"/>'
    s += ln(300, 520, 1250, 520, .7, "#bdbdbd")
    s += ln(612, 160, 612, 660, 1.2, RED)
    s += ln(250, 905, 742, 905, 1, RED, .9)
    s += rect(1040, 452, 150, 96, stroke=RED, sw=1.2)
    s += ln(1170, 190, 1170, 980, .6, "#cfcfcf")

    # bazaar strip at the top, breaking out of the circle
    s += img("v3_bazaar.jpg", 462, 176, 560, 153)
    s += rect(900, 286, 92, 64, fill=RED, op=.95)
    # tree behind the houses
    # jaali photo with brick-red block (left)
    s += img("photo_jaali_copy.jpg", 262, 372, 280, 160, 'style="filter:grayscale(1) contrast(1.1)"')
    s += rect(470, 446, 120, 86, fill=RED, op=.95)
    s += person("man_stand", 400, 532, 140, flip=True, tone="M", shadow=False)

    # courtyard glimpse behind the gateway (seen through the arch)
    hx, hy, hw = 352, 982, 784          # house row placement
    sc = hw / 2214
    s += '<clipPath id="treeclip"><rect x="0" y="0" width="1485" height="900"/></clipPath>'
    s += img("v3_tree.png", 548, 500, 400, 600, 'clip-path="url(#treeclip)"')
    s += rect(hx + 10.2 * 90 * sc, hy - 120, 4.0 * 90 * sc, 120, fill="#e8e6e1")
    s += mini("child_jump", hx + 11.6 * 90 * sc, hy - 18, 48, c="#6b6b6b")
    s += mini("child_run", hx + 12.8 * 90 * sc, hy - 16, 44, c="#4d4d4d")
    s += img("v3_houses.png", hx, hy - 1188 * sc, hw, 1188 * sc)
    # woman on the private roof terrace, laundry line
    roof = hy - 7.2 * 90 * sc
    s += ln(hx + 30, roof - 34, hx + 150, roof - 40, .7, "#555")
    for i, c in enumerate(["#d9d9d9", RED, "#9a9a9a", "#e6e6e6"]):
        s += rect(hx + 44 + i * 26, roof - 38 - i * 1.2, 14, 20 + (i % 2) * 6, fill=c)
    s += person("woman_basket", hx + 140, roof, 74, tone="D", shadow=False)

    # ground plane
    s += img("v3_ground.png", 130, 952, 1226, 358)
    # brick-red blocks: the thara bench, the shared court rug, the work table
    s += rect(306, 1078, 226, 46, fill=RED, op=.96)
    s += rect(306, 1124, 226, 12, fill="#000", op=.12, extra='filter="url(#soft)"')
    s += rect(984, 1046, 150, 70, fill=RED, op=.96)
    s += rect(640, 1196, 240, 14, fill=RED, op=.9)
    # people
    s += person("elder_sit", 360, 1124, 150, tone="D")
    s += person("elder_sit", 478, 1124, 146, flip=True, tone="L")
    s += person("child_run", 700, 1190, 92, tone="D")
    s += person("child_jump", 800, 1186, 96, tone="L")
    s += person("man_stand", 896, 1160, 172, flip=True, tone="M")
    s += person("woman_sit_sew", 1040, 1116, 128, tone="M")
    s += person("woman_walk", 610, 1240, 176, tone="L")
    s += person("child_run", 1210, 1234, 70, flip=True, tone="M")
    # small annotations
    def lab(tx, ty, t, px, py, anchor="start"):
        o = ln(tx + (-6 if anchor == "end" else 0) + (0 if anchor == "end" else -6), ty - 4, px, py, .6, "#9a9a9a")
        o += f'<circle cx="{f(px)}" cy="{f(py)}" r="2" fill="{RED}"/>'
        for k, l2 in enumerate(t.split("\n")):
            o += txt(tx, ty + k * 14, l2, 11, 400, "#666", anchor)
        return o
    s += lab(1018, 162, "bazaar edge: shop below, home above", 990, 230)
    s += lab(262, 360, "jaali: light and air in, no direct view", 330, 400)
    s += lab(240, 690, "private roof terrace", hx + 70, roof - 30, "end")
    s += lab(1210, 640, "gateway to the\nshared courtyard", hx + 12.2 * 90 * sc, hy - 60)
    s += lab(240, 1040, "thara: the raised step\nwhere neighbours sit", 320, 1090, "end")
    s += lab(1250, 1000, "home-based work", 1120, 1060)
    return s


# ------------------------------------------------------------------ text block
def text_block():
    s = txt(90, 1398, "Interconnected yet Private", 34, 700, INK, ls=-.5)
    para = ("“Creating an interconnected living environment where homes, people and shared spaces come together, "
            "while preserving the privacy and individuality of every household.” A low-income brick housing "
            "proposal for Khokar Town, Lahore, organised as small clusters of two- and three-storey homes around shared "
            "courtyards. Every house keeps its own entrance, raised thara step and roof terrace, and jaali screens let in "
            "light and air without exposing family life. The courtyards are where children play and neighbours sit "
            "together; pedestrian lanes stitch the clusters into a neighbourhood, and ground floors facing the bazaar open "
            "up for shops and home-based work. Homes are designed to grow floor by floor as each family can afford it.")
    s += (f'<foreignObject x="90" y="1414" width="1305" height="130"><div xmlns="http://www.w3.org/1999/xhtml" '
          f'style="font-family:Inter;font-size:14.2px;line-height:20.5px;color:#333;text-align:justify">{para}</div></foreignObject>')
    return s


# ------------------------------------------------------------------ privacy strip
def privacy():
    s = txt(90, 1572, "PRIVATE  →  SEMI-PRIVATE  →  SEMI-PUBLIC  →  PUBLIC", 12, 700, INK, ls=1.2)
    s += txt(560, 1572, "spatial transitions from the home to the city", 12, 400, GREY)
    G = 1712
    xs = [90, 425, 760, 1095]
    w = 300
    lab = [("PRIVATE", "individual house + private entrance"), ("SEMI-PRIVATE", "shared cluster courtyard"),
           ("SEMI-PUBLIC", "neighbourhood community space"), ("PUBLIC", "commercial market + public gathering")]
    for i, x in enumerate(xs):
        s += ln(x, G, x + w, G, 1, INK)
        if i == 0:   # house section with private entrance
            s += pl([(x + 40, G), (x + 40, G - 104), (x + 180, G - 104), (x + 180, G)], 1)
            s += ln(x + 40, G - 52, x + 180, G - 52, 1)
            s += rect(x + 41, G - 103, 138, 50, fill=RED, op=.9)
            s += pl([(x + 180, G - 30), (x + 180, G - 2)], 3, "#fff")
            s += rect(x + 182, G - 8, 34, 8, fill="#9a9a9a")
            s += mini("woman_sit_sew", x + 76, G, 40, c="#444")
            s += mini("man_stand", x + 120, G - 53, 42, c="#f2f2f2") + mini("child_jump", x + 148, G - 53, 26, c="#f2f2f2")
            s += pl([(x + 40, G - 104), (x + 40, G - 128), (x + 180, G - 128), (x + 180, G - 104)], .8, GREY, dash="4 3")
        elif i == 1:  # courtyard between two houses
            s += pl([(x + 20, G), (x + 20, G - 92), (x + 70, G - 92), (x + 70, G)], 1)
            s += pl([(x + 230, G), (x + 230, G - 92), (x + 280, G - 92), (x + 280, G)], 1)
            s += rect(x + 70, G - 6, 160, 6, fill=RED)
            s += ln(x + 150, G, x + 150, G - 58, 1.2, "#555")
            s += f'<circle cx="{x + 150}" cy="{G - 76}" r="30" fill="{OLV}" opacity=".55"/>'
            s += mini("child_run", x + 104, G - 6, 30, c="#444") + mini("child_jump", x + 186, G - 6, 30, c="#666")
        elif i == 2:  # community shade
            s += rect(x + 50, G - 82, 200, 9, fill=RED)
            for xx in (x + 60, x + 240):
                s += ln(xx, G, xx, G - 73, 1.5)
            s += ln(x + 90, G - 16, x + 210, G - 16, 2)
            s += mini("elder_sit", x + 110, G, 44, c="#444") + mini("man_stand", x + 170, G, 50, True, "#666")
            s += mini("woman_walk", x + 220, G, 48, c="#555")
        else:  # bazaar
            s += pl([(x + 150, G), (x + 150, G - 120), (x + 290, G - 120), (x + 290, G)], 1)
            s += rect(x + 156, G - 52, 128, 52, fill="#3d3d3d")
            s += pl([(x + 100, G - 52), (x + 150, G - 64)], 4, RED)
            s += mini("man_stand", x + 40, G, 50, c="#444") + mini("woman_basket", x + 76, G, 48, True, "#666")
            s += mini("woman_walk", x + 116, G, 48, c="#555")
            s += ln(x + 170, G - 98, x + 270, G - 98, 1) + ln(x + 170, G - 78, x + 270, G - 78, 1)
        s += txt(x, G + 22, lab[i][0], 11.5, 700, RED if i == 1 else INK, ls=1)
        s += txt(x, G + 38, lab[i][1], 11, 400, GREY)
        if i < 3:
            s += txt(x + w + 18, G - 50, "→", 20, 400, RED)
    return s


# ------------------------------------------------------------------ seven keywords
def keywords():
    s = txt(90, 1800, "SEVEN SPATIAL IDEAS", 12, 700, INK, ls=1.2)
    y0 = 1826
    bw, gap = 165, 25
    items = [
        ("Interconnected Living", "clusters stitched by\nwalkable links"),
        ("Privacy & Individuality", "offset door + baffle wall:\nno direct view in"),
        ("Shared Spaces", "the courtyard as a\ncommon room"),
        ("Spatial Continuity", "one ground, many\nsoft thresholds"),
        ("Social Interaction", "the thara: where\nneighbours stop and talk"),
        ("Productive Housing", "work below,\nfamily life above"),
        ("Incremental Growth", "a frame that grows\nwith the family"),
    ]
    for i, (t, c) in enumerate(items):
        x = 90 + i * (bw + gap)
        y = y0
        B = y + 112
        if i == 0:
            cs = [(x + 34, y + 30), (x + 128, y + 26), (x + 82, y + 88)]
            for (a, b) in ((0, 1), (1, 2), (2, 0)):
                s += ln(*cs[a], *cs[b], 1, RED)
            for (px, py) in cs:
                for kk in range(8):
                    an = kk / 8 * 6.283
                    s += rect(px + 17 * math.cos(an) - 4, py + 17 * math.sin(an) - 4, 8, 8, fill="#fff", stroke=INK, sw=.8)
                s += f'<circle cx="{px}" cy="{py}" r="5" fill="{RED}"/>'
        elif i == 1:
            s += pl([(x + 20, y + 84), (x + 20, y + 10), (x + 145, y + 10), (x + 145, y + 84), (x + 92, y + 84)], 3)
            s += ln(x + 20, y + 84, x + 58, y + 84, 3)
            s += rect(x + 48, y + 50, 64, 6, fill=RED)
            s += ln(x + 75, y + 112, x + 75, y + 60, 1, GREY, dash="3 3")
            s += txt(x + 75, y + 62, "×", 16, 700, RED, "middle")
        elif i == 2:
            s += rect(x + 50, y + 24, 66, 66, fill=RED, op=.9)
            for kk in range(3):
                s += rect(x + 50 + kk * 22, y + 4, 22, 20, stroke=INK, sw=.9)
                s += rect(x + 50 + kk * 22, y + 90, 22, 20, stroke=INK, sw=.9)
                s += rect(x + 30, y + 24 + kk * 22, 20, 22, stroke=INK, sw=.9)
                s += rect(x + 116, y + 24 + kk * 22, 20, 22, stroke=INK, sw=.9)
            s += f'<circle cx="{x + 83}" cy="{y + 57}" r="14" fill="{OLV}" opacity=".8"/>'
        elif i == 3:
            s += ln(x, B, x + bw, B, 1)
            for kk, (hh, ww) in enumerate(((86, 3), (70, 2.2), (54, 1.6), (38, 1))):
                xx = x + 18 + kk * 42
                s += pl([(xx - 12, B), (xx - 12, B - hh), (xx + 12, B - hh), (xx + 12, B)], ww)
            s += rect(x, B - 5, bw, 5, fill=RED)
            s += mini("woman_walk", x + 62, B - 5, 32, c="#555")
        elif i == 4:
            s += ln(x, B, x + bw, B, 1)
            for xx in (x + 6, x + 104):
                s += pl([(xx, B), (xx, B - 96), (xx + 55, B - 96), (xx + 55, B)], 1)
            s += rect(x + 50, B - 12, 30, 12, fill=RED) + rect(x + 86, B - 12, 30, 12, fill=RED)
            s += mini("elder_sit", x + 66, B - 12, 40, c="#444") + mini("woman_sit_sew", x + 98, B - 12, 38, True, "#666")
            for rr in (14, 22):
                s += f'<path d="M{x + 83 - rr},{B - 50} A{rr},{rr} 0 0 1 {x + 83 + rr},{B - 50}" fill="none" stroke="{RED}" stroke-width="1" stroke-dasharray="2 3"/>'
        elif i == 5:
            s += ln(x, B, x + bw, B, 1)
            s += pl([(x + 40, B), (x + 40, B - 104), (x + 150, B - 104), (x + 150, B)], 1)
            s += ln(x + 40, B - 52, x + 150, B - 52, 1)
            s += rect(x + 41, B - 51, 108, 51, fill=RED, op=.9)
            s += mini("woman_sit_sew", x + 76, B, 42, c="#f2f2f2")
            s += mini("man_stand", x + 112, B - 53, 44, c="#444") + mini("man_stand", x + 18, B, 44, c="#777")
        else:
            s += ln(x, B, x + bw, B, 1)
            for kk in range(3):
                xx = x + 8 + kk * 54
                for fl in range(kk + 1):
                    yy = B - (fl + 1) * 30
                    s += rect(xx, yy, 42, 30, fill=RED if fl == kk and kk > 0 else "#fff", stroke=INK, sw=1)
                s += txt(xx + 21, B + 0 - (kk + 1) * 30 - 6, ["yr 0", "yr 5", "yr 12"][kk], 9.5, 400, GREY, "middle")
        s += txt(x, y + 140, f"0{i + 1}", 12, 700, RED)
        s += txt(x + 24, y + 140, t, 12, 700, INK)
        for k2, l2 in enumerate(c.split("\n")):
            s += txt(x, y + 158 + k2 * 14, l2, 10.8, 400, GREY)
    return s


DEFS = """
<linearGradient id="figL" gradientUnits="userSpaceOnUse" x1="-25" y1="0" x2="25" y2="100"><stop offset="0" stop-color="#9c9893"/><stop offset=".55" stop-color="#6e6a65"/><stop offset="1" stop-color="#4b4844"/></linearGradient>
<linearGradient id="figM" gradientUnits="userSpaceOnUse" x1="-25" y1="0" x2="25" y2="100"><stop offset="0" stop-color="#6a6661"/><stop offset=".6" stop-color="#3d3a37"/><stop offset="1" stop-color="#262422"/></linearGradient>
<linearGradient id="figD" gradientUnits="userSpaceOnUse" x1="25" y1="0" x2="-25" y2="100"><stop offset="0" stop-color="#4a4743"/><stop offset=".5" stop-color="#232120"/><stop offset="1" stop-color="#141312"/></linearGradient>
<filter id="photo" x="-10%" y="-5%" width="120%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="1" seed="5" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.18 0 0 0 -0.07" result="g2"/>
  <feComposite in="g2" in2="SourceAlpha" operator="in" result="speck"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="2" seed="9" result="lo"/>
  <feColorMatrix in="lo" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.5 0 0 0 -0.2" result="lo2"/>
  <feComposite in="lo2" in2="SourceAlpha" operator="in" result="folds"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="speck"/></feMerge>
</filter>
<filter id="soft" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="2.5"/></filter>
"""


def build():
    body = rect(0, 0, W, H, fill="#ffffff")
    body += txt(90, 96, "CONCEPT MANIFESTO", 21, 700, INK, ls=.3)
    body += txt(1395, 96, "low-income housing · khokar town, lahore", 12, 400, GREY, "end")
    body += collage()
    body += text_block()
    body += privacy()
    body += keywords()
    body += ln(90, 2032, 1395, 2032, .6, "#cfcfcf")
    body += txt(90, 2054, "People can live together, share spaces and build a community without losing their personal privacy.", 11.5, 700, INK)
    body += txt(1395, 2054, "A3 · concept sheet 01", 11, 400, GREY, "end")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'<defs>{DEFS}</defs>{body}</svg>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Interconnected yet Private</title>'
            f'<style>html,body{{margin:0;background:#fff}} svg{{display:block}}</style></head><body>{svg}</body></html>')
    open(f"{OUT}/sheet.html", "w").write(html)
    print("v3 html", len(html) // 1024, "KB")


build()
