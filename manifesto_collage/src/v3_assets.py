"""Greyscale 'photographic' cut-outs for the reference-style manifesto (v3):
house-row elevation, bazaar strip, perspective paving ground, tree."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "build"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(5)


def bn(h, w, sigma, amp=1.0):
    a = (rng.random((h, w)) * 255).astype(np.uint8)
    a = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(sigma))).astype(np.float32)
    return (a - a.mean()) / (a.std() + 1e-6) * amp


def brick_field(W, H, ppm, base=118, var=26, jaali=False, mortar=168):
    """greyscale brick wall, running bond, values 0-255."""
    img = np.full((H, W), float(mortar)) + bn(H, W, 1, 8)
    y, row = 0.0, 0
    while y < H:
        bh = 0.076 * ppm * rng.uniform(.95, 1.05)
        x = -(0.12 * ppm) * (row % 2)
        k = 0
        while x < W:
            bl = 0.228 * ppm * rng.uniform(.95, 1.04)
            x0, x1 = int(max(0, x + rng.uniform(0, 1))), int(min(W, x + bl))
            y0, y1 = int(y), int(min(H, y + bh))
            if x1 > x0 + 1 and y1 > y0 + 1:
                if jaali and k % 2:
                    img[y0:y1, x0:x1] = 18 + rng.uniform(0, 10)
                else:
                    v = base + rng.normal(0, var)
                    if rng.random() < .08:
                        v -= 35
                    p = np.full((y1 - y0, x1 - x0), v) + rng.normal(0, 7, (y1 - y0, x1 - x0))
                    p[0, :] -= 12
                    p[-1, :] += 6
                    img[y0:y1, x0:x1] = p
                    if y1 + 1 < H:
                        img[y1:y1 + 1, x0:x1] -= 30
            x += bl + .011 * ppm
            k += 1
        y += bh + .011 * ppm
        row += 1
    img *= 1 + bn(H, W, 25, .06)
    return img


def plaster(H, W, v=196):
    return np.full((H, W), float(v)) + bn(H, W, .8, 6) + bn(H, W, 12, 9)


# ------------------------------------------------------------------ house row
def houses(ppm=90):
    houses = [  # x0, x1, height, finish, extras
        (0.0, 5.0, 7.2, "plaster", {"mumty": False, "tank": True}),
        (5.0, 10.2, 10.3, "brick", {"mumty": True}),
        (10.2, 14.2, 3.6, "gate", {}),
        (14.2, 19.4, 7.2, "brick", {"mumty": True}),
        (19.4, 24.6, 10.3, "mixed", {"tank": True}),
    ]
    Wm, Hm = 24.6, 13.2
    W, H = int(Wm * ppm), int(Hm * ppm)
    L = np.zeros((H, W), np.float32)
    A = np.zeros((H, W), np.float32)
    g0 = H  # ground line
    def Y(z): return int(g0 - z * ppm)
    def X(x): return int(x * ppm)

    for (x0, x1, h, fin, ex) in houses:
        xa, xb, yt = X(x0), X(x1), Y(h)
        w_, h_ = xb - xa, g0 - yt
        if fin == "brick":
            tex = brick_field(w_, h_, ppm, base=rng.uniform(105, 125))
        elif fin == "plaster":
            tex = plaster(h_, w_, rng.uniform(188, 205))
            tex[: int(h_ * .12)] -= 10
        elif fin == "mixed":
            tex = brick_field(w_, h_, ppm, base=112)
            pm = (bn(h_, w_, 30, 1) + np.linspace(1.4, -1.2, h_)[:, None]) > .2
            tex = np.where(pm, plaster(h_, w_, 182), tex)
            edge = np.abs((bn(h_, w_, 30, 1) + np.linspace(1.4, -1.2, h_)[:, None]) - .2) < .04
        else:  # boundary wall with gateway
            tex = brick_field(w_, h_, ppm, base=120)
        # rain streaks from the parapet
        st = np.asarray(Image.fromarray((rng.random((max(2, h_ // 10), w_)) * 255).astype(np.uint8)).resize((w_, h_), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)
        tex -= np.clip(st - 150, 0, None) * .25 * np.linspace(1, .2, h_)[:, None]
        L[yt:g0, xa:xb] = tex
        A[yt:g0, xa:xb] = 255
        # parapet coping
        L[yt:yt + 6, xa:xb] = 150 + bn(6, w_, .5, 5)
        L[yt + 6:yt + 9, xa:xb] -= 40
        if fin == "gate":
            # arched opening (transparent: courtyard visible behind)
            ga, gb = X(x0 + 1.05), X(x1 - 1.05)
            top = Y(2.0)
            yy, xx = np.mgrid[0:H, 0:W]
            cx, r = (ga + gb) / 2, (gb - ga) / 2
            arch = ((xx >= ga) & (xx < gb) & (yy > top) & (yy < g0)) | (((xx - cx) ** 2 + (yy - top) ** 2) < r * r) & (yy <= top)
            arch &= (xx >= xa) & (xx < xb) & (yy >= yt)
            A[arch] = 0
            continue
        floors = int(round((h - .9) / 3.1))
        for fl in range(floors):
            zb = fl * 3.1
            # slab band
            L[Y(zb + 3.1) - 3:Y(zb + 3.1) + 3, xa:xb] -= 18
            if fl == 0:
                # door (wood) + window
                da, db = X(x0 + .7), X(x0 + 1.75)
                L[Y(2.25):Y(0.45), da:db] = 52 + bn(Y(.45) - Y(2.25), db - da, .7, 6)
                for k in range(da + 4, db, 9):
                    L[Y(2.25):Y(.45), k:k + 1] -= 18
                L[Y(2.25) - 5:Y(2.25), da - 6:db + 6] = 205  # lintel
                wa, wb = X(x0 + 2.6), X(min(x1 - .6, x0 + 4.0))
                L[Y(2.1):Y(.95), wa:wb] = 38
                for k in range(wa + 3, wb, 7):
                    L[Y(2.1):Y(.95), k:k + 2] = 120
                # thara (raised step) in front
                L[Y(.45):g0, X(x0 + .3):X(x0 + 2.3)] = 170 + bn(g0 - Y(.45), X(x0 + 2.3) - X(x0 + .3), .7, 8)
                L[Y(.45):Y(.45) + 3, X(x0 + .3):X(x0 + 2.3)] = 215
            else:
                jaali = (fl == 1 and rng.random() < .7)
                wa, wb = X(x0 + 1.4), X(x1 - 1.4)
                za, zb2 = Y(zb + 2.3), Y(zb + .9)
                if jaali:
                    L[za:zb2, wa:wb] = brick_field(wb - wa, zb2 - za, ppm, base=130, jaali=True)
                else:
                    L[za:zb2, wa:wb] = 34 + bn(zb2 - za, wb - wa, 3, 8)
                    for k in range(wa + 3, wb, 8):
                        L[za:zb2, k:k + 2] = 130
                    L[za + (zb2 - za) // 2:za + (zb2 - za) // 2 + 2, wa:wb] = 130
                # chajja (sunshade) with shadow
                L[za - 7:za - 2, wa - 14:wb + 14] = 214
                L[za - 2:za + 10, wa - 10:wb + 10] -= np.linspace(45, 0, 12)[:, None]
        # roof extras
        if ex.get("mumty"):
            ma, mb, mt = X(x0 + .4), X(x0 + 2.8), Y(h + 2.5)
            L[mt:Y(h), ma:mb] = plaster(Y(h) - mt, mb - ma, 178)
            L[mt:mt + 5, ma:mb] = 150
            L[Y(h + 2.1):Y(h), ma + 18:ma + 52] = 60
            A[mt:Y(h), ma:mb] = 255
        if ex.get("tank"):
            ta, tb, tt = X(x1 - 1.9), X(x1 - .5), Y(h + 1.4)
            col = np.linspace(70, 150, tb - ta)[None, :] + bn(Y(h) - tt, tb - ta, 1, 6)
            L[tt:Y(h), ta:tb] = col
            for k in range(tt + 6, Y(h), 11):
                L[k:k + 2, ta:tb] -= 25
            A[tt:Y(h), ta:tb] = 255
    # sunlight from the left, ground bounce
    L *= np.linspace(1.06, .9, W)[None, :]
    L[g0 - 25:g0] *= np.linspace(1, .85, 25)[:, None]
    L += rng.normal(0, 5, L.shape)
    img = Image.fromarray(np.clip(L, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))
    out = Image.merge("LA", (img, Image.fromarray(A.astype(np.uint8))))
    out.save(f"{OUT}/v3_houses.png")
    return out.size


# ------------------------------------------------------------------ bazaar strip
def bazaar(ppm=70):
    Wm, Hm = 22.0, 6.0
    W, H = int(Wm * ppm), int(Hm * ppm)
    L = brick_field(W, H, ppm, base=115)
    L[: int(H * .18)] = plaster(int(H * .18), W, 176)
    bay = 3.6
    n = int(Wm / bay)
    for i in range(n + 1):
        xa, xb = int((i * bay + .25) * ppm), int(((i + 1) * bay - .25) * ppm)
        xb = min(W, xb)
        if xb <= xa:
            continue
        top = int(H - 3.0 * ppm)
        # signboard
        sa, sb = top - int(.8 * ppm), top - int(.15 * ppm)
        L[sa:sb, xa:xb] = rng.uniform(200, 225) + bn(sb - sa, xb - xa, 1, 4)
        for k in range(rng.integers(2, 4)):  # illegible lettering
            yy = top - int(.62 * ppm) + k * int(.16 * ppm)
            x = xa + 10
            while x < xb - 20:
                wl = rng.integers(8, 26)
                L[yy:yy + 6, x:x + wl] = rng.uniform(40, 90)
                x += wl + rng.integers(4, 10)
        # shop opening: half-open shutter above, goods below
        so = top + int(rng.uniform(.6, 1.4) * ppm)
        L[top:so, xa:xb] = 150 + bn(so - top, xb - xa, .5, 4)
        for k in range(top, so, 6):
            L[k:k + 2, xa:xb] -= 35
        L[so:H, xa:xb] = 30 + bn(H - so, xb - xa, 2, 10)
        for _ in range(22):  # goods on shelves
            gx, gy = rng.integers(xa, xb - 10), rng.integers(so + 5, H - 8)
            gw, gh = rng.integers(8, 22), rng.integers(6, 16)
            L[gy:gy + gh, gx:gx + gw] = rng.uniform(50, 150)
        # awning shadow
        L[top:top + 14, xa:xb] -= np.linspace(60, 0, 14)[:, None]
        # upper windows
        wa, wb = xa + int(.9 * ppm), xb - int(.9 * ppm)
        L[int(H * .25):int(H * .43), wa:wb] = 40
        for k in range(wa, wb, 7):
            L[int(H * .25):int(H * .43), k:k + 2] = 140
    L *= np.linspace(1.05, .92, W)[None, :]
    L += rng.normal(0, 7, L.shape)
    im = Image.fromarray(np.clip(L, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    im = im.transform(im.size, Image.QUAD, (0, int(H * .03), 0, H, W, int(H * .97), W, 0), Image.BICUBIC)
    im.save(f"{OUT}/v3_bazaar.jpg", quality=90)


# ------------------------------------------------------------------ ground plane
def coeffs(src, dst):
    m = []
    for (x, y), (X, Y_) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -X * x, -X * y])
        m.append([0, 0, 0, x, y, 1, -Y_ * x, -Y_ * y])
    A = np.array(m, float)
    b = np.array([c for p in src for c in p], float)
    return np.linalg.solve(A, b)


def ground():
    tw, th = 2400, 1500
    T = np.full((th, tw), 150.0) + bn(th, tw, 1, 10)
    bw, bh = 54, 24
    for r in range(0, th, bh):
        off = (r // bh % 2) * bw // 2
        for c in range(-bw, tw, bw):
            x0, x1 = max(0, c + off + 2), min(tw, c + off + bw - 1)
            y0, y1 = r + 2, min(th, r + bh - 1)
            if x1 > x0:
                T[y0:y1, x0:x1] = rng.normal(146, 16) + rng.normal(0, 8, (y1 - y0, x1 - x0))
    T += bn(th, tw, 40, 14) + bn(th, tw, 6, 6)
    for _ in range(900):   # grit, dark stains
        x, y = rng.integers(0, tw), rng.integers(0, th)
        T[y:y + 3, x:x + 3] -= 60
    im = Image.fromarray(np.clip(T, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))
    OW, OH = 2600, 760
    dst = [(760, 0), (OW - 760, 0), (OW, OH), (0, OH)]
    src = [(0, 0), (tw, 0), (tw, th), (0, th)]
    im2 = im.transform((OW, OH), Image.PERSPECTIVE, coeffs(src, dst), Image.BICUBIC)
    g = np.asarray(im2).astype(np.float32)
    yy = np.linspace(0, 1, OH)[:, None]
    g = (g - 140) * .72 + 172
    g = g * (.86 + .14 * yy) + (1 - yy) * 48          # haze toward the back
    mask = Image.new("L", (OW, OH), 0)
    ImageDraw.Draw(mask).polygon(dst, fill=255)
    m = np.asarray(mask).astype(np.float32)
    m *= np.clip(yy * 2.2, 0, 1)                       # fade far edge
    out = Image.merge("LA", (Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), Image.fromarray(m.astype(np.uint8))))
    out.save(f"{OUT}/v3_ground.png")


# ------------------------------------------------------------------ tree
def tree(W=900, H=1500):
    im = Image.new("LA", (W, H), (0, 0))
    d = ImageDraw.Draw(im)
    tips = []

    def branch(x, y, ang, length, width, depth):
        x2 = x + math.cos(ang) * length
        y2 = y - math.sin(ang) * length
        d.line([(x, y), (x2, y2)], fill=(int(48 + depth * 4), 255), width=max(1, int(width)))
        if depth == 0 or length < 14:
            tips.append((x2, y2))
            return
        for k in range(rng.integers(2, 4)):
            branch(x2, y2, ang + rng.uniform(-.75, .75) + (k - 1) * .2, length * rng.uniform(.62, .78),
                   width * .66, depth - 1)
    branch(W / 2, H - 4, math.pi / 2 + .04, 250, 30, 8)
    for (x, y) in tips:
        for _ in range(40):
            r = rng.uniform(2, 5.5)
            px, py = x + rng.normal(0, 24), y + rng.normal(0, 18)
            v = int(rng.uniform(35, 160) if py > y else rng.uniform(80, 190))
            d.ellipse([px - r, py - r * .7, px + r, py + r * .7], fill=(v, int(rng.uniform(180, 255))))
    im = im.filter(ImageFilter.GaussianBlur(.6))
    im.save(f"{OUT}/v3_tree.png")


print("houses", houses())
bazaar()
ground()
tree()
print("v3 assets ok")
