#!/usr/bin/env python3
"""Builds five independent A3 landscape sheets, one per section of METHODS OF DELIVERY.

Every sheet is drawn in a 212 x 124 "local" canvas with the same primitives as the
combined board and scaled by one common factor S, so line weights, type sizes and
graphic style are identical across all five sheets.

Run:  python3 build_sections.py   ->  sections/*.html
Then: node render_sections.js     ->  sections/<Section>.pdf  (one A3 page each)
"""
import os, base64
import build_sheet as bs
from build_sheet import *  # noqa: F401,F403  (palette, primitives, Iso, icons)

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "sections")
S = 1.85                     # common drawing scale for every sheet
PX, PY = 14, 48              # page position of the local canvas origin
LW, LH = 212, 124            # local canvas size (x S = 392 x 229 mm)


def capture(fn, *a, **k):
    n = len(bs.out)
    fn(*a, **k)
    segs = bs.out[n:]
    del bs.out[n:]
    return segs, n


def place(svg, src_x, src_y, dst_x, dst_y):
    """put content whose local point (src_x, src_y) lands on canvas point (dst_x, dst_y)"""
    tx = PX + S * (dst_x - src_x)
    ty = PY + S * (dst_y - src_y)
    return f'<g transform="translate({f(tx)},{f(ty)}) scale({S})">{svg}</g>'


def canvas(svg):
    return place(svg, 0, 0, 0, 0)


SECTIONS = [("A", "FUNDING ARRANGEMENT", "who could fund what · proposed roles, no shares assumed", "Funding Arrangement"),
            ("B", "ROLE OF KEY STAKEHOLDERS", "who does what around the housing community", "Role of Key Stakeholders"),
            ("C", "DECISION-MAKING", "user needs → design decisions", "Decision Making"),
            ("D", "SEQUENCE OF DELIVERY", "from empty land to a self-managed community", "Sequence of Delivery"),
            ("E", "SEQUENCE OF BASIC COMPONENTS", "people → land → infrastructure → built form → people → housing community", "Sequence of Basic Components")]
IDX_COL = [GREY_D, ROSE, TERRA, PEACH_D, ROSE_L]


def frame(i):
    letter, title, sub, _ = SECTIONS[i]
    g = [rect(0, 0, 420, 297, fill=BG, stroke="none", sw=0)]
    for gx in range(10, 411, 10):
        g.append(line(gx, 10, gx, 287, stroke=GREY, sw=0.05, op=0.18))
    for gy in range(10, 288, 10):
        g.append(line(10, gy, 410, gy, stroke=GREY, sw=0.05, op=0.18))
    g.append(rect(10, 10, 400, 277, fill="none", stroke=INK, sw=0.35))
    g.append(rect(11.2, 11.2, 397.6, 274.6, fill="none", stroke=INK, sw=0.1))
    # title block
    g.append(text(16, 20, "METHODS OF DELIVERY  ·  LOW-INCOME HOUSING", 2.3, 500, fill=TERRA, ls=0.7))
    g.append(circ(22.5, 31.2, 6.3, fill=TERRA, stroke="none", sw=0))
    g.append(text(22.5, 34.0, letter, 7.6, 400, "middle", BG))
    g.append(text(33, 35.2, title, 10.5, 300, ls=1.3))
    g.append(line(16, 40.5, 404, 40.5, stroke=INK, sw=0.25))
    g.append(line(16, 40.5, 60, 40.5, stroke=TERRA, sw=1.0))
    g.append(text(404, 35.2, sub, 2.5, 400, "end", INK2, ls=0.15))
    # section index (current highlighted)
    x = 404 - 4 * 22
    for j, (l, _, _, nm) in enumerate(SECTIONS):
        xx = x + j * 22
        cur = j == i
        g.append(circ(xx, 18.6, 2.6 if cur else 2.0, fill=TERRA if cur else "none", stroke=TERRA if cur else GREY, sw=0.25))
        g.append(text(xx, 19.5, l, 2.2 if cur else 1.8, 600, "middle", BG if cur else GREY_D))
        if j < 4:
            g.append(line(xx + 3.2, 18.6, xx + 18.8, 18.6, stroke=GREY, sw=0.15, dash="0.5,0.6"))
    # footer
    g.append(line(16, 280.5, 404, 280.5, stroke=GREY, sw=0.12))
    g.append(text(16, 284.3, "methods of delivery  ·  " + SECTIONS[i][3].lower(), 2.0, 400, fill=INK2, ls=0.2))
    g.append(text(404, 284.3, f"SHEET 0{i+1} / 05", 2.0, 600, "end", INK, ls=0.4))
    return "".join(g)


def panel(x, y, w, h, title=None, fill=PANEL):
    s = rect(x, y, w, h, rx=1.2, fill=fill, stroke="none", sw=0)
    if title:
        s += text(x + 3, y + 5, title, 1.7, 600, fill=TERRA, ls=0.4)
        s += line(x + 3, y + 6.6, x + w - 3, y + 6.6, stroke=GREY, sw=0.12)
    return s


# ---------------------------------------------------------------- shared mini drawings
def mini_land(cx, cy, k=0.45):
    iso = Iso(cx - 2 * C30 * k, cy - 10 * .5 * k, k)
    g = iso.ground(12, 8, 0.8)
    for t in range(1, 12, 2):
        g += iso.line((t, 0, 0), (t - 1.2, 8, 0), stroke=GREY_D, sw=0.08)
    g += iso.line((6, 0, 0), (6, 8, 0), stroke=INK, sw=0.12, dash="0.5,0.4")
    return g


def mini_infra(cx, cy, k=0.45):
    iso = Iso(cx - 2 * C30 * k, cy - 10 * .5 * k, k)
    g = iso.ground(12, 8, 0.8) + iso.rect(0, 5, 12, 3, fill=GREY, stroke=INK, sw=0.1)
    g += iso.line((0, 4.4, 0), (12, 4.4, 0), stroke=GREY_D, sw=0.25, dash="0.6,0.3")
    for px in (2, 10):
        g += iso.line((px, 4.6, 0), (px, 4.6, 4.2), stroke=INK, sw=0.18)
    return g


def mini_house(cx, cy, k=0.45, expand=False, dashed=False):
    iso = Iso(cx - 2 * C30 * k, cy - 10 * .5 * k + 1.0 * k, k)
    g = iso.ground(12, 8, 0.8) + iso.shadow(3, 1.5, 6, 4.5, 3.4) + iso.house(3, 1.5, 6, 4.5, 3.4)
    if expand:
        g += iso.box(3, 1.5, 3.4, 6, 4.5, 3.0, dashed=dashed) if dashed else iso.box(3, 1.5, 3.4, 6, 4.5, 3.0, H_EXP)
    return g


STAKE = {"gov": ("GOVERNMENT", ic_government, GREY_D), "fi": ("FINANCIAL INST.", ic_bank, ROSE),
         "dev": ("DEVELOPERS", ic_crane, TERRA), "res": ("RESIDENTS", ic_family, PEACH_D),
         "con": ("CONTRACTORS", ic_contractor, TERRA), "com": ("COMMUNITY ORG.", ic_community, PEACH_D),
         "arc": ("ARCHITECTS", ic_architect, ROSE)}


def chip(key, x, y, label=None, r=3.4):
    name, fn, col = STAKE[key]
    s = circ(x, y, r, fill=BG, stroke=col, sw=0.3) + fn(x, y + r * 0.22, r / 8.2)
    s += text(x, y + r + 2.0, (label or name), 1.15, 600, "middle", INK, ls=0.1)
    return s


# ---------------------------------------------------------------- A
def sheet_A():
    segs, _ = capture(sec_A, 0, 0, 134, 106)
    main = "".join(segs[1:])                     # drop the small header
    body = place(main, 0, 10, 0, 16)
    # side panel: who funds what, at a glance (the original table as a visual matrix)
    g = panel(142, 8, 70, 108, "WHO FUNDS WHAT · AT A GLANCE")
    cols = [("LAND", mini_land), ("INFRA-", mini_infra), ("BASIC", lambda x, y: mini_house(x, y)),
            ("FUTURE", lambda x, y: mini_house(x, y, expand=True, dashed=True))]
    col2 = ["", "STRUCTURE", "HOUSE", "EXPANSION"]
    cx = [167, 180.5, 194, 207.5]
    for (lab, fn), l2, x in zip(cols, col2, cx):
        g += fn(x, 22.5)
        g += text(x, 31.5, lab, 1.15, 600, "middle", INK, ls=0.1) + text(x, 33.2, l2, 1.15, 600, "middle", INK, ls=0.1)
    rows = ["gov", "fi", "dev", "res"]
    data = {"gov": [1, 1, 1, 0], "fi": [0, 0, 1, 1], "dev": [0, 1, 1, 0], "res": [0, 0, 1, 1]}
    lab = {"gov": ["public land", "trunk services", "subsidy", ""], "fi": ["", "", "housing loans", "small loans"],
           "dev": ["", "internal services", "builds units", ""], "res": ["", "", "down payment", "savings"]}
    ry = [46, 63, 80, 97]
    for k, y in zip(rows, ry):
        name, fn, col = STAKE[k]
        g += line(146, y + 7.6, 210, y + 7.6, stroke=GREY_L, sw=0.12)
        g += circ(151.5, y, 5.2, fill=BG, stroke=col, sw=0.3) + fn(151.5, y + 1.1, 0.6)
        g += text(151.5, y + 7.2, name.replace("FINANCIAL INST.", "FINANCIAL").replace("DEVELOPERS", "DEVELOPER"), 1.15, 600, "middle", INK, ls=0.1)
        for j, x in enumerate(cx):
            if data[k][j]:
                g += circ(x, y, 3.3, fill=col, stroke=BG, sw=0.35)
                g += coin(x, y, 1.35, PEACH_L)
                g += text(x, y + 5.6, lab[k][j], 1.05, 400, "middle", INK2)
            else:
                g += line(x - 1.2, y, x + 1.2, y, stroke=GREY, sw=0.25)
    g += circ(148, 112, 1.2, fill=TERRA, stroke="none", sw=0) + text(150.5, 112.5, "contributes", 1.2, 400, fill=INK2)
    g += line(170, 112, 172.4, 112, stroke=GREY, sw=0.25) + text(174, 112.5, "no role", 1.2, 400, fill=INK2)
    return frame(0) + body + canvas(g)


# ---------------------------------------------------------------- B
def sheet_B():
    segs, _ = capture(sec_B, 0, 0, 120, 106)
    body = place("".join(segs[1:]), 0, 12, 2, 16)
    g = panel(128, 2, 84, 120, "WHO LEADS EACH STAGE OF DELIVERY")
    stages = [("LAND", [("gov", None)]), ("INFRASTRUCTURE", [("gov", None), ("dev", "DEVELOPER")]),
              ("PLOT ALLOCATION", [("gov", "AUTHORITY"), ("dev", "DEVELOPER")]),
              ("BASIC HOUSE", [("dev", "DEVELOPER"), ("con", "CONTRACTOR")]), ("OCCUPANCY", [("res", None)]),
              ("INCREMENTAL EXPANSION", [("res", None), ("fi", "LOANS")]),
              ("COMMUNITY MANAGEMENT", [("com", None), ("res", None)])]
    for i, (nm, leads) in enumerate(stages):
        y = 17 + i * 15.2
        if i % 2 == 0:
            g += rect(130, y - 7.0, 80, 14.4, rx=0.8, fill=BG, stroke="none", sw=0, op=0.7)
        sc = 0.36
        g += f'<g transform="translate({f(140 - sc * 5 * C30 * 1.18)},{f(y + 0.4 - sc * 9.5 * 1.18)}) scale({sc})">{bs_stage(Iso(0, 0, 1.18), i + 1)}</g>'
        g += circ(155, y - 2.6, 2.0, fill=TERRA, stroke="none", sw=0) + text(155, y - 1.95, f"0{i+1}", 1.5, 600, "middle", BG)
        words = nm.split(" ")
        g += mtext(158.4, y - 2.0, [" ".join(words[:1]), " ".join(words[1:])] if len(words) > 1 else [nm], 1.4, lh=1.9, weight=600, ls=0.1)
        for j, (key, lb) in enumerate(leads):
            g += chip(key, 186 + j * 14, y - 1.6, lb)
        if i < 6:
            g += arrow(140, y + 5.0, 140, y + 8.0, GREY_D, 0.18, 0.7)
    return frame(1) + body + canvas(g)


def bs_stage(iso, st):
    return bs.stage_site(iso, st)


# ---------------------------------------------------------------- C
def sheet_C():
    segs, n0 = capture(sec_C, 0, 0, 126, 106)
    cut = bs.MARK["C_study"] - n0
    body = place("".join(segs[1:cut]), 0, 8, 0, 17)
    g = panel(134, 2, 78, 120, "FROM THE USER STUDY")
    # 1 — 5 to 13 people under one roof: house section packed with figures
    y = 34
    g += line(137, y, 209, y, stroke=INK, sw=0.35)
    for t in range(14):
        g += line(138 + t * 5, y + .25, 137 + t * 5, y + 1.2, stroke=INK, sw=0.08)
    g += rect(140, y - 15, 52, 15, fill=ROSE_L, stroke=INK, sw=0.4)
    g += rect(140.4, y - 14.6, 51.2, 14.6, fill="#EED7CF", stroke="none", sw=0)
    g += line(139.4, y - 15, 192.6, y - 15, stroke=INK, sw=0.6)
    g += line(166, y - 15, 166, y - 6, stroke=INK, sw=0.3)
    cols = [TERRA, PEACH, ROSE, GREY, PEACH, TERRA, ROSE, PEACH, GREY, TERRA, PEACH, ROSE, PEACH]
    hs = [4.6, 4.3, 3.2, 4.8, 4.2, 2.6, 2.2, 4.4, 4.0, 3.0, 4.5, 2.4, 3.6]
    for j in range(13):
        x = 143 + j * 3.7
        g += person(x, y, hs[j] * 1.25, cols[j], "f" if j % 2 else "m") if j < 5 else \
            f'<g opacity="{0.9 if j < 9 else 0.75}">{person(x, y, hs[j] * 1.25, cols[j], "f" if j % 2 else "m")}</g>'
    g += text(201, y - 8.5, "5–13", 4.0, 500, "middle", TERRA)
    g += text(201, y - 4.8, "people", 1.4, 400, "middle", INK2)
    g += text(137, y + 5.0, "people under one roof", 1.6, 500, fill=INK)
    # 2 — stitching done at home: room section with tailoring at home
    y = 72
    g += line(137, y, 209, y, stroke=INK, sw=0.35)
    g += rect(146, y - 17, 50, 17, fill=PEACH_L, stroke=INK, sw=0.4)
    g += line(145.4, y - 17, 196.6, y - 17, stroke=INK, sw=0.6)
    g += path(f"M150,{y-12} Q161,{y-10} 172,{y-12}", stroke=INK2, sw=0.12)
    for j, c in enumerate([ROSE, TERRA, PEACH, ROSE_L]):
        xx = 152 + j * 5
        g += poly([(xx, y - 11.6), (xx + 3.2, y - 11.6), (xx + 3.6, y - 7.0), (xx - .4, y - 7.0)], fill=c, stroke=INK, sw=0.1)
    g += rect(176, y - 5.2, 14, 0.8, fill=GREY_D, stroke=INK, sw=0.1)
    g += line(177.5, y - 4.4, 177.5, y, stroke=INK, sw=0.3) + line(188.5, y - 4.4, 188.5, y, stroke=INK, sw=0.3)
    g += ic_sewing(184, y - 5.6, 0.62)
    g += person(173, y, 6.2, PEACH, "f")
    g += person(160, y, 4.4, ROSE, "f")
    g += text(137, y + 5.0, "stitching done at home", 1.6, 500, fill=INK)
    # 3 — rent + monthly budget pressure
    y = 106
    for j in range(12):
        r, c = divmod(j, 6)
        g += rect(138 + c * 4.0, y - 15 + r * 4.0, 3.3, 3.3, rx=0.4, fill=TERRA if j < 12 else BG, stroke=INK, sw=0.1, op=1 if j % 3 else 0.8)
        g += coin(139.65 + c * 4.0, y - 13.35 + r * 4.0, 0.9, PEACH_L)
    g += text(149.5, y - 3.2, "monthly rent", 1.3, 400, "middle", INK2)
    for j, n in enumerate([5, 3, 1]):
        g += coin_stack(170 + j * 5, y - 6, n, 1.7)
    g += arrow(184.5, y - 8, 191.5, y - 8, TERRA, 0.3, 1.0)
    iso = Iso(198, y - 16, 0.6)
    g += iso.ground(10, 7, 0.6) + iso.house(2, 1.2, 6, 4.5, 3.4)
    g += text(201, y - 3.2, "budget", 1.3, 400, "middle", INK2)
    g += text(137, y + 5.0, "rent + monthly budget pressure", 1.6, 500, fill=INK)
    return frame(2) + body + canvas(g)


# ---------------------------------------------------------------- D
STAGES = [("LAND", [("gov", None)]), ("INFRASTRUCTURE", [("gov", None), ("dev", "DEVELOPER")]),
          ("PLOT ALLOCATION", [("gov", "AUTHORITY"), ("dev", "DEVELOPER")]),
          ("BASIC HOUSE", [("dev", "DEVELOPER"), ("con", "CONTRACTOR")]), ("OCCUPANCY", [("res", None)]),
          ("INCREMENTAL EXPANSION", [("res", None), ("fi", "LOANS")]),
          ("COMMUNITY MANAGEMENT", [("com", None), ("res", None)])]


def sheet_D():
    g = ""
    tw, th, gap = 50.0, 59.0, 4.0
    pos = [(i * (tw + gap), 1) for i in range(4)] + [(i * (tw + gap), 1 + th + 5) for i in range(4)]
    for i in range(7):
        x, y = pos[i]
        g += rect(x, y, tw, th, rx=1.2, fill=PANEL, stroke="none", sw=0)
        k = 1.12
        cx, cy = x + tw / 2, y + 22
        iso = Iso(cx - 5 * C30 * k, cy - 9.5 * k, k)
        g += bs.stage_site(iso, i + 1)
        g += line(x + 4, y + 38.5, x + tw - 4, y + 38.5, stroke=GREY, sw=0.12)
        g += circ(x + 6.5, y + 43.5, 3.0, fill=TERRA, stroke="none", sw=0)
        g += text(x + 6.5, y + 44.4, f"0{i+1}", 2.1, 600, "middle", BG)
        nm, leads = STAGES[i]
        g += text(x + 11, y + 44.4, nm, 1.75 if len(nm) < 18 else 1.55, 600, fill=INK, ls=0.2)
        g += text(x + 11, y + 50.6, "LEAD", 1.2, 600, fill=TERRA, ls=0.4)
        for j, (key, lb) in enumerate(leads):
            g += chip(key, x + 25 + j * 14, y + 50.5, lb, 3.0)
        if i in (0, 1, 2, 4, 5):
            g += chevron(x + tw + gap / 2, y + 22, 2.4, TERRA)
    # row change: 04 -> 05
    x4, y4 = pos[3]
    x5, y5 = pos[4]
    g += pline([(x4 + tw / 2, y4 + th + .6), (x4 + tw / 2, y4 + th + 2.5), (x5 + tw / 2, y4 + th + 2.5), (x5 + tw / 2, y5 - 1.6)],
               stroke=TERRA, sw=0.35)
    g += arrowhead(x5 + tw / 2, y5 - 0.3, 1.5708, TERRA, 1.4)
    # tile 8: outcome + key
    x, y = pos[7]
    g += rect(x, y, tw, th, rx=1.2, fill="none", stroke=TERRA, sw=0.3, dash="0.8,0.6")
    g += text(x + 4, y + 7, "OUTCOME", 1.7, 600, fill=TERRA, ls=0.4)
    g += mtext(x + 4, y + 11.5, ["from empty land to an", "occupied, growing and", "self-managed community"], 1.5, lh=2.1, fill=INK2)
    leg = [("line", GREY_D, "0.7,0.35", "water"), ("line", INK, "1.2,0.35,0.25,0.35", "sewerage"), ("line", TERRA, None, "electricity"),
           ("box", H_BASE[1], None, "basic house"), ("box", PEACH, None, "expansion"), ("dash", TERRA, None, "future expansion"),
           ("box", PEACH_L, None, "sehan"), ("box", ROSE_L, None, "allocated plot")]
    for j, (kind, col, dash, lb) in enumerate(leg):
        yy = y + 22 + (j % 4) * 3.4
        xx = x + 4 + (j // 4) * 23
        if kind == "line":
            g += line(xx, yy, xx + 4.5, yy, stroke=col, sw=0.3, dash=dash)
        elif kind == "box":
            g += rect(xx + .3, yy - 1.0, 4, 2.0, fill=col, stroke=INK, sw=0.1)
        else:
            g += rect(xx + .3, yy - 1.0, 4, 2.0, fill=PEACH_L, stroke=col, sw=0.18, dash="0.6,0.4")
        g += text(xx + 6, yy + 0.55, lb, 1.3, 400, fill=INK2)
    for j, (c, kd) in enumerate([(TERRA, "m"), (PEACH, "f"), (ROSE, "f"), (GREY, "m"), (PEACH, "f")]):
        g += person(x + 30 + j * 3.2, y + 54, 4.2 - (j % 2) * .6, c, kd)
    g += circ(x + 36.4, y + 51, 9.5, fill="none", stroke=TERRA, sw=0.2, dash="0.6,0.5", op=0.0)
    return frame(3) + canvas(g)


# ---------------------------------------------------------------- E
def sheet_E():
    segs, n0 = capture(sec_E, 0, 0, 392, 68)
    m = bs.MARK
    stack = "".join(segs[1:m["E_stack_end"] - n0])
    vig = "".join(segs[m["E_vig_start"] - n0:m["E_vig_end"] - n0])
    key = "".join(segs[m["E_key"] - n0:])
    body = place(stack, 0, 7, 2, 0) + place(vig, 146, 8, -5, 66)
    g = panel(150, 0, 62, 124, "THE SEQUENCE")
    steps = [("PEOPLE", "user needs", lambda x, y: ic_family(x + .3, y + 1.4, 0.62)),
             ("LAND", "gives the plots", lambda x, y: mini_land(x, y + .4, 0.38)),
             ("INFRASTRUCTURE", "roads · water · sewer · power", lambda x, y: mini_infra(x, y + .6, 0.38)),
             ("BUILT FORM", "houses · sehan · shops · tailoring centre", lambda x, y: mini_house(x, y + .4, 0.38)),
             ("PEOPLE", "occupy · expand · manage", lambda x, y: ic_community(x, y + .8, 0.6)),
             ("HOUSING COMMUNITY", "affordable + socially supportive", lambda x, y: bs.mini_cluster(x, y - .3, 0.27))]
    for i, (nm, sub, fn) in enumerate(steps):
        y = 15 + i * 13.6
        last = i == 5
        g += circ(160, y, 5.4, fill=BG, stroke=TERRA if last else GREY_D, sw=0.45 if last else 0.25)
        g += fn(160, y)
        g += text(167.5, y - 0.4, nm, 1.6 if not last else 1.7, 600, fill=TERRA if last else INK, ls=0.15)
        words = sub.split(" · ")
        lines_ = [" · ".join(words[:2]), " · ".join(words[2:])] if len(words) > 2 else [sub]
        g += mtext(167.5, y + 2.0, [l for l in lines_ if l], 1.25, lh=1.7, fill=INK2)
        if i < 5:
            g += arrow(160, y + 5.9, 160, y + 7.7, TERRA, 0.3, 0.9)
    # link: stack assembles into the community below
    g += arrow(60, 60.5, 60, 66.5, TERRA, 0.45, 1.5)
    g += text(62.5, 64.3, "assembled", 1.5, 400, fill=INK2, italic=True)
    return frame(4) + body + canvas(g) + place(key, 348, 9, 155, 95)


def font_css():
    css = ""
    for wgt in (300, 400, 500, 600):
        p = os.path.join(bs.FONT_DIR, f"jost{wgt}.ttf")
        b64 = base64.b64encode(open(p, "rb").read()).decode()
        css += f"@font-face{{font-family:'Jost';font-weight:{wgt};src:url(data:font/ttf;base64,{b64}) format('truetype');}}"
    return css


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    css = font_css()
    for i, fn in enumerate([sheet_A, sheet_B, sheet_C, sheet_D, sheet_E]):
        bs.out.clear()
        body = fn()
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
               f"<style>{css} text{{font-family:'Jost',sans-serif;}}</style>{body}</svg>")
        html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>" + SECTIONS[i][3] + "</title>"
                "<style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0;background:#F4F1ED}"
                "svg{display:block;width:420mm;height:297mm}</style></head><body>" + svg + "</body></html>")
        open(os.path.join(OUTDIR, f"{i+1}_{SECTIONS[i][3]}.html"), "w").write(html)


if __name__ == "__main__":
    main()
