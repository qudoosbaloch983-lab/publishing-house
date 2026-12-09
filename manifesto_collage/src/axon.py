"""Main collage: hand-sketched axonometric of two brick housing clusters around
shared courtyards, pedestrian spine, community shade, bazaar street with shops."""
import math
from sketch import *

C, S = 0.866, 0.5
FL = 3.1  # floor height (m)


class Axon:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s
        self.items = []      # (depth, svg)
        self.ground = []     # drawn first
        self.shadows = []
        self.top = []        # drawn last (annotations in axon space)

    def P(self, x, y, z=0.0):
        return (self.ox + (x * C - y * S) * self.s, self.oy + (x * S + y * C) * self.s - z * self.s)

    def Q(self, pts3):
        return [self.P(*p) for p in pts3]

    def add(self, depth, svg):
        self.items.append((depth, svg))

    @staticmethod
    def depth(x, y):
        return x * S + y * C

    # ---------------------------------------------------------- patterns
    def defs(self):
        s = self.s
        ox, oy = self.ox, self.oy
        return (
            f'<pattern id="brickY" patternUnits="userSpaceOnUse" width="8" height="6" '
            f'patternTransform="matrix({C * s:.3f} {S * s:.3f} 0 {s:.3f} {ox:.1f} {oy:.1f})">'
            f'<image href="brick_tex.jpg" width="8" height="6" preserveAspectRatio="none"/></pattern>'
            f'<pattern id="brickX" patternUnits="userSpaceOnUse" width="8" height="6" '
            f'patternTransform="matrix({-S * s:.3f} {C * s:.3f} 0 {s:.3f} {ox:.1f} {oy:.1f})">'
            f'<image href="brick_tex.jpg" width="8" height="6" preserveAspectRatio="none"/></pattern>'
        )

    # ---------------------------------------------------------- faces
    def fq(self, face, u0, u1, z0, z1):
        k, v = face
        if k == "y":
            return self.Q([(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)])
        return self.Q([(v, u0, z0), (v, u1, z0), (v, u1, z1), (v, u0, z1)])

    def window(self, face, u0, u1, z0, z1, jaali=False, op=1.0):
        q = self.fq(face, u0, u1, z0, z1)
        s = fill(q, "#2a2725", .78 * op)
        if jaali:
            s += fill(q, "url(#jaaliDots)", .9 * op)
        s += poly(q, w=.55, op=.75 * op, over=1.2, wob=.3)
        # sill line
        a, b = q[0], q[1]
        s += line(a[0] - 1, a[1] + 1.2, b[0] + 1, b[1] + 1.2, .6, INK, .6 * op, over=1)
        return s

    def box(self, x0, y0, x1, y1, z0, h, style="wash", op=1.0, outline=True, top_col=None):
        z1 = z0 + h
        Fy = self.Q([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)])
        Fx = self.Q([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])
        T = self.Q([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        s = ""
        for q in (Fy, Fx, T):
            s += fill(q, PAPER, op)
        if style == "wash":
            s += fill(Fy, TERRA_L, .78 * op, 'filter="url(#wash)" style="mix-blend-mode:multiply"', jit=1.2)
            s += fill(Fx, TERRA_D, .72 * op, 'filter="url(#wash)" style="mix-blend-mode:multiply"', jit=1.2)
        elif style == "photo":
            s += fill(Fy, "url(#brickY)", .92 * op)
            s += fill(Fx, "url(#brickX)", .92 * op)
            s += fill(Fx, "#1c1410", .30 * op)
        elif style == "grey":
            s += fill(Fy, "#cfc9bd", .7 * op)
            s += fill(Fx, "#9c958a", .7 * op)
        elif style == "line":
            s += hatch(Fx, angle=R.choice([62, 70]), gap=4.2, w=.45, op=.45 * op)
        s += fill(T, top_col or "#e3dccd", .55 * op)
        if outline:
            kw = dict(w=.95, op=.85 * op, over=3, wob=.7)
            s += poly(Fy, **kw) + poly(Fx, closed=False, **kw)
            s += poly(T, **kw)
            # parapet inset
            ins = .28
            Ti = self.Q([(x0 + ins, y0 + ins, z1), (x1 - ins, y0 + ins, z1), (x1 - ins, y1 - ins, z1), (x0 + ins, y1 - ins, z1)])
            s += poly(Ti, w=.45, op=.5 * op, over=1, wob=.3)
        return s

    def courses(self, face, u0, u1, z0, z1, step=0.6, op=.35):
        """brick-course hatch patch."""
        s = ""
        z = z0 + step
        while z < z1:
            if R.random() < .75:
                a = u0 + R.uniform(0, (u1 - u0) * .3)
                b = u1 - R.uniform(0, (u1 - u0) * .5)
                p1, p2 = self.fq(face, a, b, z, z)[0:2]
                s += line(p1[0], p1[1], p2[0], p2[1], .4, TERRA_D, op, over=0, wob=.2)
            z += step
        return s

    # ---------------------------------------------------------- house
    def house(self, x0, y0, x1, y1, floors, style="wash", court=None, shop=False, jaali_face=None,
              future=False, mumty=False, tank=False, line_only=False, op=1.0, out_windows=True, cut=None):
        """court = 'y' | 'x' : which visible face looks onto the shared courtyard.
        cut = height (m) of a cut-away: draw only up to it with poché on the cut plane."""
        if cut is not None:
            return self.cutaway(x0, y0, x1, y1, cut, shop)
        h = floors * FL + .9
        st = "line" if line_only else style
        s = self.box(x0, y0, x1, y1, 0, h, st, op)
        fy, fx = ("y", y1), ("x", x1)
        wy, wx = x1 - x0, y1 - y0
        for face, L, u0 in ((fy, wy, x0), (fx, wx, y0)):
            is_court = (court == face[0])
            if face[0] == "y" and shop:
                # ground-floor shop front + awning
                q = self.fq(face, u0 + .35, u0 + L - .35, 0, 2.7)
                s += fill(q, "#262321", .82 * op)
                for k in range(1, 9):
                    zz = 2.7 * k / 9
                    a, b = self.fq(face, u0 + .4, u0 + L - .4, zz, zz)[0:2]
                    s += line(a[0], a[1], b[0], b[1], .35, "#8b867d", .7 * op, over=0, wob=.1)
                aw = self.Q([(u0 + .2, face[1], 2.95), (u0 + L - .2, face[1], 2.95),
                             (u0 + L - .2, face[1] + 1.4, 2.35), (u0 + .2, face[1] + 1.4, 2.35)])
                s += fill(aw, R.choice([TERRA, "#d9d2c3", OLIVE_L]), .8 * op, 'filter="url(#wash)"')
                s += poly(aw, w=.6, op=.8 * op, over=1.5, wob=.3)
                start = 1
            else:
                start = 0
            for fl in range(start, floors):
                zb = fl * FL
                if fl == 0 and is_court:
                    # private entrance: door + thara step
                    du = u0 + L * .3
                    s += self.window(face, du, du + 1.0, 0, 2.2, op=op)
                elif is_court or (out_windows and R.random() < .8):
                    jj = (jaali_face == face[0]) or (not is_court and fl > 0 and R.random() < .5)
                    c = u0 + L * R.choice([.5, .55, .62])
                    ww = 1.3 if is_court else .9
                    s += self.window(face, c - ww / 2, c + ww / 2, zb + .9, zb + 2.2, jaali=jj, op=op)
            if style != "photo" and not line_only and R.random() < .7:
                s += self.courses(face, u0, u0 + L, 0, h, op=.3 * op)
        # floor lines
        for fl in range(1, floors):
            for face, L, u0 in ((fy, wy, x0), (fx, wx, y0)):
                a, b = self.fq(face, u0, u0 + L, fl * FL, fl * FL)[0:2]
                s += line(a[0], a[1], b[0], b[1], .5, INK, .45 * op, over=1.5)
        if mumty:
            s += self.box(x0 + .4, y0 + .4, x0 + 2.6, y0 + 3.2, h, 2.4, "grey" if not line_only else "line", op)
        if tank:
            s += self.box(x1 - 1.6, y0 + .6, x1 - .6, y0 + 1.6, h, 1.0, "grey", op)
        if future:
            z = h
            q3 = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
            q4 = [(a, b, z + FL) for a, b, _ in q3]
            for a3, b3 in zip(q3, q4):
                p, q = self.P(*a3), self.P(*b3)
                s += line(p[0], p[1], q[0], q[1], .7, TERRA_D, .85, over=2, dash="3 3")
            s += poly(self.Q(q4), w=.7, col=TERRA_D, op=.85, over=2, dash="3 3")
        return s

    def cutaway(self, x0, y0, x1, y1, h, shop):
        s = self.box(x0, y0, x1, y1, 0, h, "wash", outline=False, top_col="#ebe3d3")
        T = self.Q([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)])
        s += fill(T, "#e8dfcc", 1)
        # floor tiles seen from above through the cut
        s += hatch(T, -30, 4.5, .3, TERRA_D, .35)
        t = .24
        rim = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        inner = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
        for i in range(4):
            a, b = rim[i], rim[(i + 1) % 4]
            c, d = inner[(i + 1) % 4], inner[i]
            q = self.Q([(a[0], a[1], h), (b[0], b[1], h), (c[0], c[1], h), (d[0], d[1], h)])
            s += fill(q, INK, .9)
        # door gap in the courtyard-side wall (back entrance to the home above)
        g = self.Q([(x0 + 1.4, y0, h), (x0 + 2.4, y0, h), (x0 + 2.4, y0 + t, h), (x0 + 1.4, y0 + t, h)])
        s += fill(g, "#e8dfcc", 1)
        # stair in the cut
        for k in range(6):
            p1, p2 = self.P(x1 - 1.3, y0 + .6 + k * .45, h), self.P(x1 - .3, y0 + .6 + k * .45, h)
            s += line(p1[0], p1[1], p2[0], p2[1], .4, INK, .7, over=0)
        kw = dict(w=.95, op=.85, over=3, wob=.7)
        Fy = self.Q([(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)])
        Fx = self.Q([(x1, y0, 0), (x1, y1, 0), (x1, y1, h), (x1, y0, h)])
        s += poly(Fy, **kw) + poly(Fx, closed=False, **kw)
        if shop:
            q = self.fq(("y", y1), x0 + .35, x1 - .35, 0, min(2.6, h - .3))
            s += fill(q, "#262321", .82)
            for k in range(1, 7):
                zz = 2.6 * k / 7
                a_, b_ = self.fq(("y", y1), x0 + .4, x1 - .4, zz, zz)[0:2]
                s += line(a_[0], a_[1], b_[0], b_[1], .35, "#8b867d", .7, over=0, wob=.1)
        return s

    def thara(self, face, u0, u1, d=1.1):
        """raised platform (thara) in front of a door – semi-private threshold."""
        k, v = face
        if k == "y":
            return self.box(u0, v, u1, v + d, 0, .45, "grey")
        return self.box(v, u0, v + d, u1, 0, .45, "grey")

    def low_wall(self, x0, y0, x1, y1, h=1.0):
        return self.box(x0, y0, x1, y1, 0, h, "wash")

    def tree(self, x, y, r=2.2, hgt=5.2):
        bx, by = self.P(x, y, 0)
        tx, ty = self.P(x, y, hgt)
        rr = r * self.s
        s = line(bx, by, tx, ty + rr * .3, 1.2, INK, .85, over=0)
        s += f'<ellipse cx="{f(tx)}" cy="{f(ty)}" rx="{f(rr)}" ry="{f(rr * .85)}" fill="{OLIVE}" opacity=".42" filter="url(#wash)" style="mix-blend-mode:multiply"/>'
        s += scribble_crown(tx, ty, rr, rr * .85, w=.6, op=.6)
        return s

    def tree_shadow(self, x, y, r=2.2):
        cx, cy = self.P(x - 1.6, y + 1.0, 0)
        rr = r * self.s
        return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rr * 1.05)}" ry="{f(rr * .55)}" fill="#3b3833" opacity=".16" filter="url(#wash)"/>'

    def shadow(self, x0, y0, x1, y1, h):
        dx, dy = -0.42 * h, 0.22 * h
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        allp = pts + [(a + dx, b + dy) for a, b in pts]
        hull = convex_hull([self.P(a, b, 0) for a, b in allp])
        return fill(hull, "#3a3732", .17, 'filter="url(#wash)" style="mix-blend-mode:multiply"')

    def person(self, x, y, kind=None, h=1.7, tone=.2, flip=None):
        px, py = self.P(x, y, 0)
        return tiny_person(px, py, h * self.s, tone, kind, flip)

    def charpai(self, x, y, w=1.0, l=1.9, z=.5):
        q = self.Q([(x, y, z), (x + l, y, z), (x + l, y + w, z), (x, y + w, z)])
        s = fill(q, "#d8cfbb", .9)
        s += hatch(q, 30, 2.2, .3, INK, .5)
        s += poly(q, w=.6, op=.8, over=1)
        for a, b in ((x, y + w), (x + l, y + w), (x + l, y)):
            p1, p2 = self.P(a, b, z), self.P(a, b, 0)
            s += line(p1[0], p1[1], p2[0], p2[1], .7, INK, .8, over=0)
        return s

    def pergola(self, x0, y0, x1, y1, h=3.2):
        s = ""
        for a, b in ((x0, y1), (x1, y1), (x1, y0), (x0, y0)):
            p1, p2 = self.P(a, b, 0), self.P(a, b, h)
            s += line(p1[0], p1[1], p2[0], p2[1], 1.1, INK, .85, over=0.5)
        top = self.Q([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)])
        s += fill(top, TERRA_L, .35, 'filter="url(#wash)" style="mix-blend-mode:multiply"')
        s += poly(top, w=.8, op=.85)
        n = 9
        for i in range(1, n):
            xx = x0 + (x1 - x0) * i / n
            p1, p2 = self.P(xx, y0, h), self.P(xx, y1, h)
            s += line(p1[0], p1[1], p2[0], p2[1], .5, INK, .65, over=1)
        return s


def convex_hull(points):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


# ====================================================================== scene
def main_axon(ox, oy, s):
    A = Axon(ox, oy, s)
    D, W3 = 6.5, 4.5           # house depth, plot width
    CW = 3 * W3                # courtyard 13.5 m
    SPAN = CW + 2 * D          # 26.5 m
    GAP = 5.0                  # pedestrian spine
    clusters = [(0.0, 0.0), (SPAN + GAP, 0.0)]
    ROAD0, ROAD1 = SPAN + .5, SPAN + 7.0

    g = A.ground
    # ---- ground: courtyards, spine, bazaar road
    for ci, (cx, cy) in enumerate(clusters):
        q = A.Q([(cx + D, cy + D, 0), (cx + D + CW, cy + D, 0), (cx + D + CW, cy + D + CW, 0), (cx + D, cy + D + CW, 0)])
        g.append(fill(q, TERRA_L, .22, 'filter="url(#wash)" style="mix-blend-mode:multiply"'))
        for k in range(1, 14):
            a, b = A.P(cx + D + k, cy + D, 0), A.P(cx + D + k, cy + D + CW, 0)
            g.append(line(a[0], a[1], b[0], b[1], .3, INK, .22, over=0))
            a, b = A.P(cx + D, cy + D + k, 0), A.P(cx + D + CW, cy + D + k, 0)
            g.append(line(a[0], a[1], b[0], b[1], .3, INK, .22, over=0))
        g.append(poly(q, w=.6, op=.5, over=4))
        # grass patch
        gq = A.Q([(cx + D + 2, cy + D + 2.2, 0), (cx + D + 6, cy + D + 2, 0), (cx + D + 6.5, cy + D + 5.5, 0), (cx + D + 2.4, cy + D + 6, 0)])
        g.append(fill(gq, OLIVE, .25, 'filter="url(#wash)" style="mix-blend-mode:multiply"'))
        # semi-private front yards (low wall lines) – plan marks
    # spine
    sx0 = SPAN
    sx1 = SPAN + GAP
    for xx in (sx0 + .4, sx1 - .4):
        a, b = A.P(xx, -6, 0), A.P(xx, ROAD0, 0)
        g.append(line(a[0], a[1], b[0], b[1], .7, INK, .6, over=10, dash="6 3"))
    for k in range(-5, int(ROAD0)):
        a, b = A.P(sx0 + .4, k, 0), A.P(sx1 - .4, k + .6, 0)
        if k % 2 == 0:
            g.append(line(a[0], a[1], b[0], b[1], .35, INK, .3, over=0))
    # road
    for yy in (ROAD0, ROAD1):
        a, b = A.P(-5, yy, 0), A.P(2 * SPAN + GAP + 4, yy, 0)
        g.append(line(a[0], a[1], b[0], b[1], .8, INK, .65, over=20))
    a, b = A.P(-3, (ROAD0 + ROAD1) / 2 + .5, 0), A.P(2 * SPAN + GAP + 2, (ROAD0 + ROAD1) / 2 + .5, 0)
    g.append(line(a[0], a[1], b[0], b[1], .6, INK, .4, over=0, dash="10 8"))
    # corner gateways – arrows of movement through clusters
    # long construction lines extending past the drawing (student sketch habit)
    for (x1, y1, x2, y2) in ((-10, 0, 2 * SPAN + GAP + 10, 0), (0, -8, 0, ROAD1 + 3),
                             (2 * SPAN + GAP, -8, 2 * SPAN + GAP, ROAD1 + 1)):
        a, b = A.P(x1, y1, 0), A.P(x2, y2, 0)
        g.append(line(a[0], a[1], b[0], b[1], .35, INK, .35, over=0))

    # ---- buildings
    plans = []
    for ci, (cx, cy) in enumerate(clusters):
        rows = []
        # north row (court face = +y)
        for i in range(3):
            x0 = cx + D + i * W3
            rows.append(dict(b=(x0, cy, x0 + W3, cy + D), floors=R.choice([2, 2, 3]), court="y",
                             future=(i == 1 and ci == 0) or (i == 2 and ci == 1), mumty=R.random() < .5, tank=R.random() < .4))
        # west column (court face = +x)
        for i in range(3):
            y0 = cy + D + i * W3
            rows.append(dict(b=(cx, y0, cx + D, y0 + W3), floors=R.choice([2, 3]), court="x",
                             mumty=R.random() < .4, future=(ci == 1 and i == 0)))
        # east column (outer face = +x, faces the spine / outside)
        for i in range(3):
            y0 = cy + D + i * W3
            rows.append(dict(b=(cx + D + CW, y0, cx + SPAN, y0 + W3), floors=R.choice([2, 3]), court=None,
                             jaali_face="x", tank=R.random() < .5))
        # south row: shops on the bazaar, homes above
        for i in range(3):
            x0 = cx + D + i * W3
            rows.append(dict(b=(x0, cy + D + CW, x0 + W3, cy + SPAN), floors=3, court=None, shop=True,
                             mumty=R.random() < .3, tank=R.random() < .5, cut=(3.1 if ci == 0 else None)))
        plans += [(ci, r) for r in rows]

    styles = ["wash", "photo", "wash", "photo", "line", "wash"]
    for idx, (ci, r) in enumerate(plans):
        x0, y0, x1, y1 = r.pop("b")
        st = styles[(idx * 7 + ci) % len(styles)]
        lo = r.pop("line_only", False)
        A.shadows.append(A.shadow(x0, y0, x1, y1, r["cut"] if r.get("cut") else r["floors"] * FL + .9))
        A.add(A.depth((x0 + x1) / 2, (y0 + y1) / 2), A.house(x0, y0, x1, y1, style=st, line_only=lo, **r))
        if r.get("court") == "y":
            A.add(A.depth(x0 + 1.5, y1 + .5), A.thara(("y", y1), x0 + W3 * .3 - .3, x0 + W3 * .3 + 1.4))
        if r.get("court") == "x":
            A.add(A.depth(x1 + .5, y0 + 1.5), A.thara(("x", x1), y0 + W3 * .3 - .3, y0 + W3 * .3 + 1.4))

    # ---- ghosted neighbouring cluster behind (network continues)
    for i in range(3):
        x0 = SPAN + GAP + 7 + i * 5.2
        A.add(A.depth(x0, -10), A.house(x0, -12.5, x0 + 4.5, -6.5, 2, line_only=True, op=.3, out_windows=False))

    # ---- community shade on the spine + trees
    px = SPAN + .7
    A.add(A.depth(px + 2, 10), A.pergola(px, 8.5, px + GAP - 1.4, 14.5))
    for (tx, ty, r) in [(SPAN + GAP / 2, 3, 2.0), (SPAN + GAP / 2, 19.5, 2.3), (13.2, 13.3, 2.8),
                        (SPAN + GAP + 13.5, 12.8, 2.6), (-2.5, 24, 2.0), (2 * SPAN + GAP + 2.6, 23.5, 2.1),
                        (SPAN + GAP / 2, -4, 1.8), (3.2, 3.2, 1.7)]:
        A.shadows.append(A.tree_shadow(tx, ty, r))
        A.add(A.depth(tx, ty) + .3, A.tree(tx, ty, r))

    # ---- life in the courtyards
    cxA, cxB = 0, SPAN + GAP
    A.add(A.depth(cxA + 9, 15), A.charpai(cxA + 8.2, 14.6))
    A.add(A.depth(cxB + 15, 9), A.charpai(cxB + 15.5, 8.8, w=1, l=1.9))
    people = [
        (cxA + 9.0, 16.3, "woman_walk", 1.65), (cxA + 10.2, 16.6, "man_stand", 1.7),
        (cxA + 15.5, 10.5, "child_run", 1.1), (cxA + 17.2, 11.8, "child_jump", 1.05),
        (cxA + 14.5, 17.5, "child_run", 1.0), (cxA + 8.5, 8.6, "woman_basket", 1.6),
        (cxB + 9.2, 12.0, "child_jump", 1.05), (cxB + 11.0, 13.2, "child_run", 1.0),
        (cxB + 16.5, 10.3, "elder_sit", 1.5), (cxB + 15.2, 17.4, "woman_walk", 1.65),
        (cxB + 8.0, 8.1, "woman_sit_sew", 1.25),
        (SPAN + 1.5, 10.5, "man_stand", 1.7), (SPAN + 3.2, 12.8, "elder_sit", 1.5),
        (SPAN + 2.3, 5.5, "woman_walk", 1.65), (SPAN + 2.6, 21.0, "child_run", 1.0),
        (4, ROAD0 + 2.4, "man_stand", 1.7), (9, ROAD0 + 3.6, "woman_basket", 1.6),
        (17, ROAD0 + 2.2, "woman_walk", 1.65), (24, ROAD0 + 4.4, "man_stand", 1.7),
        (SPAN + GAP + 5, ROAD0 + 2.8, "woman_walk", 1.65), (SPAN + GAP + 12, ROAD0 + 2.0, "man_stand", 1.7),
        (SPAN + GAP + 20, ROAD0 + 3.8, "woman_basket", 1.6), (SPAN + GAP + 23, ROAD0 + 2.4, "child_run", 1.0),
    ]
    for (x, y, k, h) in people:
        A.add(A.depth(x, y) + .05, A.person(x, y, k, h, tone=R.choice([.12, .2, .3])))
    # hand-cart on the bazaar
    cx0, cy0 = 30.5, ROAD0 + 3.2
    A.add(A.depth(cx0, cy0), A.box(cx0, cy0, cx0 + 2.2, cy0 + 1.1, .7, .5, "wash"))

    # ---- assemble
    out = ['<g filter="url(#rough)">']
    out += A.ground
    out += A.shadows
    for _, sv in sorted(A.items, key=lambda t: t[0]):
        out.append(sv)
    out.append("</g>")
    return A, "".join(out), dict(D=D, CW=CW, SPAN=SPAN, GAP=GAP, ROAD0=ROAD0, ROAD1=ROAD1)
