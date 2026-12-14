"""Hero for v3: the project's Scene 5 street, high-contrast B&W, edges dissolving
into an ink-wash/dry-brush mask. Also builds the watercolour circle (with the
project's own courtyard tree inside) and the paper texture."""
import cv2, numpy as np
rng = np.random.default_rng(7)

def fbm(h, w, scales=(4, 8, 16, 32, 64), seed=0):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for s in scales:
        n = r.random((h // s + 2, w // s + 2)).astype(np.float32)
        acc += amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= .6
    acc /= tot; return (acc - acc.min()) / (acc.max() - acc.min())

# ---------------- hero
im = cv2.imread('src/clean6.jpg')[60:1080, 0:1440]
im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)       # 2880 x 2040
h, w = im.shape[:2]
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
g = cv2.createCLAHE(3.0, (8, 8)).apply(g.astype(np.uint8)).astype(np.float32)
g = np.clip((g - 128) * 1.35 + 118, 0, 255)                                 # punchy contrast
grit = fbm(h, w, (2, 3, 6), 3) * 40 - 20
g = np.clip(g + grit * (g < 150), 0, 255)                                   # gritty shadows
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
sky = ((hsv[..., 2] > 185) & (hsv[..., 1] < 40)).astype(np.float32)
sky[int(h * .62):] = 0
sky = cv2.GaussianBlur(cv2.morphologyEx(sky, cv2.MORPH_OPEN, np.ones((9, 9))), (0, 0), 14)
# edge mask: dissolve left, top and bottom; keep right edge fairly crisp
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
d = np.minimum.reduce([xx / (w * .16), (w - xx) / (w * .02), yy / (h * .10), (h - yy) / (h * .13)])
d = np.clip(d, 0, 1)
n = fbm(h, w, (8, 16, 32, 96), 11)
brush = fbm(h, w, (2, 4), 5)
a = d * (1 - sky * .97)
a = np.clip((a + (n - .5) * .55) * 1.25, 0, 1)
a = np.where(a < .35, a * (brush > .55), a)                                  # dry-brush speckle
a = cv2.GaussianBlur(a, (0, 0), .8)
out = np.dstack([g, g, g, a * 255]).astype(np.uint8)
cv2.imwrite('assets/hero_street.png', out)

# ---------------- watercolour circle with the courtyard tree
S = 1400
c = np.zeros((S, S), np.float32); cv2.circle(c, (S // 2, S // 2), int(S * .44), 1, -1)
c = cv2.GaussianBlur(c, (0, 0), 6)
n1 = fbm(S, S, (8, 16, 48, 128), 21); n2 = fbm(S, S, (2, 4, 8), 22)
edge = np.clip((c - .5 + (n1 - .5) * .35) * 6, 0, 1)
dens = .30 + .45 * n1 + .25 * n2
tree = cv2.cvtColor(cv2.imread('src/clean8.jpg')[0:620, 760:1300], cv2.COLOR_BGR2GRAY)
tree = cv2.resize(tree, (S, int(S * 620 / 540)))[:S]
tree = 1 - np.clip((tree.astype(np.float32) - 40) / 120, 0, 1)              # dark branches -> 1
alpha = edge * np.clip(dens * .62 + tree * .28, 0, .82)
col = np.array([118, 128, 226], np.float32)                                  # BGR salmon
dark = np.array([92, 92, 170], np.float32)
rgb = col * (1 - tree[..., None] * .55) + dark * tree[..., None] * .55
cv2.imwrite('assets/wc_circle.png', np.dstack([rgb, alpha * 255]).astype(np.uint8))

# ---------------- grey wash band (behind the second title line)
H, W = 260, 1500
wash = np.zeros((H, W), np.float32); wash[30:H - 30, 20:W - 60] = 1
wash = cv2.GaussianBlur(wash, (0, 0), 10)
nn = fbm(H, W, (4, 8, 24), 31)
wa = np.clip((wash - .45 + (nn - .5) * .5) * 3, 0, 1) * (.7 + .3 * nn)
cv2.imwrite('assets/wash.png', np.dstack([np.full((H, W, 3), 128, np.uint8), (wa * 200).astype(np.uint8)]))

# ---------------- paper
P = fbm(1600, 1130, (2, 4, 16, 64), 41)
paper = (232 + (P - .5) * 14).astype(np.uint8)
cv2.imwrite('assets/paper.jpg', cv2.merge([paper, paper, paper + 1]), [cv2.IMWRITE_JPEG_QUALITY, 90])
print('ok')
