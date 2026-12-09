"""Raster textures for the manifesto collage: paper, brick photos, jaali photo, grain.
Everything is generated procedurally so the sheet has no stock-image dependencies."""
import numpy as np
from PIL import Image, ImageFilter
import os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "build"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)


def blur_noise(h, w, sigma, amp):
    n = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8))
    n = n.filter(ImageFilter.GaussianBlur(sigma))
    a = np.asarray(n).astype(np.float32)
    a = (a - a.mean()) / (a.std() + 1e-6)
    return a * amp


# ---------------------------------------------------------------- paper
def paper(w=2970, h=4200):
    base = np.zeros((h, w, 3), np.float32)
    base[:] = (240, 236, 226)
    low = blur_noise(h // 4, w // 4, 18, 3.2)
    low = np.asarray(Image.fromarray(low).resize((w, h), Image.BICUBIC))
    fine = rng.normal(0, 4.5, (h, w))
    img = base + (low + fine)[..., None]
    # sparse fibres
    fib = np.zeros((h, w), np.float32)
    for _ in range(2600):
        x, y = rng.integers(0, w), rng.integers(0, h)
        L = rng.integers(6, 26)
        ang = rng.uniform(0, np.pi)
        for t in range(L):
            xx = int(x + np.cos(ang) * t); yy = int(y + np.sin(ang) * t)
            if 0 <= xx < w and 0 <= yy < h:
                fib[yy, xx] -= rng.uniform(4, 10)
    fib = -np.asarray(Image.fromarray((-fib).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)
    img += fib[..., None]
    # slight warm vignette
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / w) ** 2 + ((yy - h / 2) / h) ** 2)
    img -= (d ** 2 * 22)[..., None] * np.array([1.0, 1.05, 1.25])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f"{OUT}/paper.jpg", quality=88)


# ---------------------------------------------------------------- bricks
TERRA = np.array([168, 92, 66], np.float32)


def brick_wall(wm=6.0, hm=4.0, ppm=160, color=True, jaali=False, name="brick"):
    """Running-bond (or honeycomb jaali) wall, Pakistani 9x4.5x3in bricks."""
    W, H = int(wm * ppm), int(hm * ppm)
    bl, bh, mj = 0.235 * ppm, 0.078 * ppm, 0.011 * ppm
    img = np.zeros((H, W, 3), np.float32)
    mortar = np.array([176, 166, 150], np.float32)
    img[:] = mortar
    img += rng.normal(0, 10, (H, W))[..., None]
    mask_hole = np.zeros((H, W), bool)
    row = 0
    y = 0.0
    while y < H:
        off = (bl + mj) / 2 * (row % 2)
        x = -off
        k = 0
        while x < W:
            x0, x1 = int(max(0, x)), int(min(W, x + bl))
            y0, y1 = int(y), int(min(H, y + bh))
            if jaali and k % 2 == 1:
                mask_hole[y0:y1, x0:x1] = True
            elif x1 > x0 and y1 > y0:
                c = TERRA * rng.uniform(0.78, 1.12) + rng.normal(0, 7, 3)
                if rng.random() < 0.08:
                    c = c * 0.72  # over-burnt brick
                if rng.random() < 0.06:
                    c = c * 1.18 + 10  # pale brick
                patch = np.ones((y1 - y0, x1 - x0, 3), np.float32) * c
                patch += rng.normal(0, 9, (y1 - y0, x1 - x0))[..., None]
                # darker edges
                e = np.ones((y1 - y0, x1 - x0), np.float32)
                e[:2, :] *= 0.86; e[-2:, :] *= 0.8; e[:, :2] *= 0.9; e[:, -2:] *= 0.85
                patch *= e[..., None]
                img[y0:y1, x0:x1] = patch
            x += bl + mj
            k += 1
        y += bh + mj
        row += 1
    if jaali:
        dark = np.array([28, 24, 22], np.float32)
        hole = mask_hole[..., None]
        light = blur_noise(H, W, 30, 18)[..., None]
        img = np.where(hole, dark + light.clip(0, 25) * 0.5, img)
    # lighting + stains
    img *= (1 + blur_noise(H, W, 60, 0.07))[..., None]
    img *= (1 + blur_noise(H, W, 6, 0.03))[..., None]
    yy = np.linspace(0, 1, H)[:, None]
    img *= (1.05 - 0.12 * yy)[..., None]
    img += rng.normal(0, 6, (H, W))[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(im).astype(np.float32)
    if color:
        g = a.mean(axis=2, keepdims=True)
        a = a * 0.62 + g * 0.38  # mute
    else:
        g = a @ np.array([0.3, 0.59, 0.11])
        g = g * 1.15 + 18
        a = np.repeat(g[..., None], 3, axis=2)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.jpg", quality=86)


def grain(w=1485, h=2100):
    n = rng.normal(128, 30, (h, w)).clip(0, 255).astype(np.uint8)
    Image.fromarray(n).save(f"{OUT}/grain.png")


paper()
brick_wall(name="brick_color", color=True)
brick_wall(name="brick_grey", color=False, wm=5, hm=3.2)
brick_wall(name="jaali_grey", color=False, jaali=True, wm=4, hm=3)
brick_wall(name="jaali_color", color=True, jaali=True, wm=3, hm=2.4)
brick_wall(name="brick_tex", color=True, wm=8, hm=6, ppm=60)
print("textures ok")


# ====================================================================== v2: hand-made look
def graphite(name="graphite", rgb=(38, 38, 40), lo=.35, hi=1.0, size=600, stretch=0):
    """RGBA grain used as stroke paint: pencil lines break up on the paper tooth."""
    n = rng.random((size, size)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.55))
    a = np.asarray(im).astype(np.float32) / 255
    a = (a - a.mean()) / (a.std() + 1e-6)
    a = np.clip(.5 + a * .32, 0, 1)
    a = lo + (hi - lo) * a
    # paper tooth: occasional skips
    a *= (rng.random((size, size)) > .06)
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = rgb
    out[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(f"{OUT}/{name}.png")


def marker(name, rgb, alpha=.55, size=600):
    """Alcohol-marker paint: mostly even with faint streaks and pooled edges."""
    n = rng.random((size, size // 8)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(im).astype(np.float32) / 255
    a = alpha * (0.82 + .3 * (a - .5)) + rng.normal(0, .025, (size, size))
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = rgb
    out[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(f"{OUT}/{name}.png")


def paper2(w=2970, h=4200):
    img = np.asarray(Image.open(f"{OUT}/paper.jpg")).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # photographed/scanned light fall-off from top-left
    light = 1.02 - 0.07 * (xx / w) - 0.06 * (yy / h)
    img *= light[..., None]
    # a soft fold across the sheet
    d = (yy - (0.47 * h + 0.03 * (xx - w / 2))) / 6.0
    img += (np.exp(-d ** 2) * 7 - np.exp(-((d - 2.2) ** 2)) * 5)[..., None]
    # eraser ghosts + graphite smudges
    sm = np.zeros((h, w), np.float32)
    for _ in range(14):
        cx, cy = rng.integers(0, w), rng.integers(0, h)
        rx, ry = rng.integers(60, 260), rng.integers(20, 90)
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        sm[m] += rng.uniform(3, 7)
    sm = np.asarray(Image.fromarray(sm.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(np.float32)
    img -= (sm * 1.6)[..., None] * np.array([1, 1, .96])
    # thumb smudge near lower left and a faint tea ring
    for (cx, cy, r, k) in ((260, 3460, 120, 9), (2700, 900, 90, 6)):
        m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
        img -= (m * k)[..., None]
    ring = np.abs(np.sqrt((xx - 2620) ** 2 + (yy - 3820) ** 2) - 150)
    img -= (np.exp(-(ring / 5) ** 2) * 9)[..., None] * np.array([.6, .9, 1.4])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f"{OUT}/paper2.jpg", quality=90)


def real_brick(name, wm=4.0, hm=2.8, ppm=180, plaster=True, photocopy=False, persp=True, jaali=False):
    W, H = int(wm * ppm), int(hm * ppm)
    img = np.zeros((H, W, 3), np.float32)
    img[:] = (150, 140, 126)
    img += blur_noise(H, W, 1.2, 14)[..., None]
    y = 0.0
    row = 0
    while y < H:
        bh = 0.076 * ppm * rng.uniform(.94, 1.06)
        x = (-(0.12 * ppm) if row % 2 else 0) if jaali else (-rng.uniform(0, .12) * ppm if row % 2 else 0)
        k = 0
        while x < W:
            bl = 0.228 * ppm * rng.uniform(.93, 1.05)
            if jaali and k % 2 == 1:
                x0, x1 = int(max(0, x)), int(min(W, x + bl))
                img[int(y):int(min(H, y + bh)), x0:x1] = (24, 21, 19)
                x += bl + .012 * ppm
                k += 1
                continue
            x0, x1 = int(max(0, x + rng.uniform(0, 2))), int(min(W, x + bl))
            y0, y1 = int(y + rng.uniform(0, 1.5)), int(min(H, y + bh))
            if x1 > x0 + 2 and y1 > y0 + 2:
                c = TERRA * rng.uniform(.74, 1.1) + rng.normal(0, 8, 3)
                if rng.random() < .1: c *= .65
                hh, ww = y1 - y0, x1 - x0
                p = np.ones((hh, ww, 3), np.float32) * c
                p += blur_noise(hh, ww, .8, 10)[..., None]
                p *= (1 + blur_noise(hh, ww, 4, .06))[..., None]
                p[:2] *= .82; p[-2:] *= 1.08
                if rng.random() < .15:  # chipped corner
                    cr = rng.integers(3, 9)
                    p[:cr, :cr] = (130, 122, 110)
                img[y0:y1, x0:x1] = p
                # mortar shadow under brick
                if y1 + 2 < H:
                    img[y1:y1 + 2, x0:x1] *= .7
            x += bl + .011 * ppm * rng.uniform(.7, 1.4)
            k += 1
        y += bh + .011 * ppm * rng.uniform(.7, 1.3)
        row += 1
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # vertical rain stains
    st = blur_noise(H // 8, W, 3, 1)
    st = np.asarray(Image.fromarray(st).resize((W, H), Image.BICUBIC))
    img *= (1 - .07 * np.clip(st, 0, 3))[..., None]
    if plaster:  # peeling lime plaster patch
        pn = blur_noise(H // 4, W // 4, 9, .55)
        pn = np.asarray(Image.fromarray(pn).resize((W, H), Image.BICUBIC)) + blur_noise(H, W, 3, .08) + (xx / W) * 2.2 - 1.75 - (yy / H) * .5
        m = pn > .55
        pl = np.ones((H, W, 3), np.float32) * (196, 188, 172) + blur_noise(H, W, 2, 9)[..., None]
        img = np.where(m[..., None], pl, img)
        edge = np.abs(pn - .55) < .05
        img[edge] *= .72
    img *= (1.08 - .25 * ((xx / W - .4) ** 2 + (yy / H - .35) ** 2))[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    if persp:  # photographed slightly from the side
        im = im.transform((W, H), Image.QUAD, (int(W * .04), 0, 0, H, W, int(H * .97), int(W * .97), int(H * .05)), Image.BICUBIC)
    a = np.asarray(im).astype(np.float32)
    if photocopy:
        g = a @ np.array([.3, .59, .11])
        g = np.clip((g - 95) * 1.9 + 120, 0, 255)
        g += rng.normal(0, 16, g.shape)
        g = np.where(rng.random(g.shape) < .004, 20, g)          # toner specks
        g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5))).astype(np.float32)
        a = np.repeat(g[..., None], 3, 2) * np.array([1, .99, .96])
    else:
        gr = a.mean(2, keepdims=True)
        a = a * .7 + gr * .3
        a += rng.normal(0, 5, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.jpg", quality=88)


graphite("graphite")
graphite("graphite_soft", rgb=(70, 68, 66), lo=.2, hi=.8)
marker("mk_terra", (190, 112, 82), .5)
marker("mk_terra_d", (128, 66, 46), .5)
marker("mk_olive", (128, 136, 92), .45)
marker("mk_grey", (120, 116, 110), .35)
marker("mk_cream", (214, 196, 160), .5)
marker("mk_dark", (48, 46, 44), .78)
marker("mk_grey2", (150, 146, 138), .42)
paper2()
real_brick("photo_brick_col", plaster=True)
real_brick("photo_brick_copy", plaster=True, photocopy=True, wm=3.2, hm=2.2)
real_brick("photo_jaali_copy", plaster=False, photocopy=True, jaali=True, wm=2.4, hm=1.8, persp=False)
real_brick("photo_jaali_col", plaster=False, jaali=True, wm=2.0, hm=1.5, persp=False)
print("v2 textures ok")
