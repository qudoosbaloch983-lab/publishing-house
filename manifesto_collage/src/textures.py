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
