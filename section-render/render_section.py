import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

S = 4                       # upscale factor
X0, X1, Y0, Y1 = 0, 1500, 150, 410
W, H = (X1 - X0) * S, (Y1 - Y0) * S
PXM = 13.0 * S              # pixels per metre (storey ~3 m = ~40 px in source)

# ---------------- source ----------------
im = Image.open(SRC).convert('RGBA')
flat = Image.new('RGBA', im.size, (255, 255, 255, 255)); flat.alpha_composite(im)
flat = flat.convert('L').crop((X0, Y0, X1, Y1))
g = np.array(flat).astype(float)
G = np.array(flat.resize((W, H), Image.LANCZOS)).astype(float)

def up(mask):  # orig-res bool/float -> canvas float, smooth edges
    m = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
    return np.array(m.resize((W, H), Image.BILINEAR)).astype(float) / 255

def oy(y): return (y - Y0) * S
def ox(x): return (x - X0) * S

# section cut (poche)
poche = nd.binary_opening(G < 95, np.ones((7, 7)))
poche_a = np.clip(nd.gaussian_filter(poche.astype(float), 0.8) * 1.15, 0, 1)

# sky / page (open area connected to top-left)
free = g >= 245
lab, _ = nd.label(free)
sky = lab == lab[2, 2]
GROUND_Y = 341                       # bottom of ground slab line (source px)
yy_o = np.arange(g.shape[0])[:, None] + Y0
building_o = (~sky) & (yy_o <= GROUND_Y + 1)
building_o = nd.binary_closing(building_o, np.ones((3, 3)))
building = up(building_o.astype(float)) > 0.5
building_a = np.clip(nd.gaussian_filter(building.astype(float), 0.7), 0, 1)

# zones (source x)
CUT = [(86, 258), (418, 509), (838, 1120), (1147, 1232), (1310, 1429)]
xx = np.arange(W)[None, :] / S + X0
yy = np.arange(H)[:, None] / S + Y0
cutzone = np.zeros((H, W), bool)
for a, b in CUT:
    cutzone |= (xx >= a) & (xx <= b) & (yy >= 236) & (yy <= GROUND_Y)
endwall = (xx < 86) | (xx > 1429)

# windows: small, compact white enclosed regions not part of sky
glass_o = np.zeros_like(free)
for i, sl in enumerate(nd.find_objects(lab), 1):
    if i == lab[2, 2] or sl is None: continue
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    area = (lab[sl] == i).sum()
    if 3 <= w <= 14 and 4 <= h <= 16 and area / (w * h) > 0.7 and 0.35 < w / h < 2.2:
        glass_o[sl] |= lab[sl] == i
glass = up(glass_o.astype(float))

# ---------------- helpers ----------------
def noise(sigma, amp, scale=1.0):
    n = rng.standard_normal((H, W))
    if sigma: n = nd.gaussian_filter(n, sigma); n /= n.std() + 1e-9
    return n * amp

def rgba(rgb, a):
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255)
    out[..., 3] = np.clip(a * 255, 0, 255)
    return Image.fromarray(out, 'RGBA')

def solid(c): return np.broadcast_to(np.array(c, float), (H, W, 3)).copy()

layers = {}

# ---------------- 08 background ----------------
t = (np.arange(H)[:, None] / H)
bg = solid((241, 237, 230)) * (1 - t[..., None] * 0) + 0
bg += (t[..., None] * np.array([6, 6, 6]))
bg += noise(0, 1.6)[..., None]
layers['bg'] = rgba(bg, np.ones((H, W)))

# ---------------- materials ----------------
# lime plaster (interior back walls)
plaster = solid((238, 231, 220)) + noise(18, 3.0)[..., None] + noise(0, 2.0)[..., None]
# exposed brick (facades beyond the cut)
brick = solid((216, 188, 162))
CH, BL = 5, 17   # course height / brick length in px (~75 mm / ~230 mm + joints at this scale)
yi = np.arange(H)[:, None]; xi = np.arange(W)[None, :]
course = yi // CH
off = (course % 2) * (BL // 2)
bid = course * 10007 + (xi + off) // BL
var = rng.standard_normal(int(bid.max()) + 1)
brick += (var[bid] * 7)[..., None] * np.array([1.0, 0.8, 0.7])
mortar = ((yi % CH) == 0) | (((xi + off) % BL) == 0)
brick[mortar] = brick[mortar] * 0.35 + np.array([236, 228, 216]) * 0.65
brick += noise(0, 3.0)[..., None]
# fair-faced concrete (boundary walls)
conc = solid((210, 206, 199)) + noise(10, 3.5)[..., None] + noise(0, 3)[..., None]
form = ((yi % int(1.2 * PXM)) == 0)
conc[np.broadcast_to(form, (H, W))] -= 10
tie = ((yi % int(0.6 * PXM)) == int(0.3 * PXM)) & ((xi % int(0.6 * PXM)) == int(0.3 * PXM))
tie = nd.binary_dilation(tie, iterations=1)
conc[tie] -= 25
# glass
glassc = solid((196, 210, 213)) + (t[..., None] * 0)
streak = (((xi + yi * 1.0) % 60) < 9)
glassc[np.broadcast_to(streak, (H, W))] += 18

mat = np.where(cutzone[..., None], plaster, np.where(endwall[..., None], conc, brick))
mat = mat * (1 - glass[..., None]) + glassc * glass[..., None]

# timber floor finish on top of slabs inside cut rooms
hslab = nd.binary_opening(poche, np.ones((1, 61)))
floorband = np.zeros((H, W), bool)
for k in range(1, 6):
    floorband |= np.roll(hslab, -k, axis=0)
floorband &= ~poche & cutzone
oak = solid((178, 136, 98)) + noise(0, 4)[..., None]
mat[floorband] = oak[floorband]
layers['mat'] = rgba(mat, building_a)

# ---------------- shadows & lighting ----------------
g_clean = nd.grey_closing(g, size=(3, 3))           # remove thin lines, keep shadow fills
shade_o = np.clip((247 - g_clean) / 55, 0, 1) * building_o
shade = np.array(Image.fromarray((shade_o * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
shade = nd.gaussian_filter(shade, 1.2) * (~poche)
# ambient occlusion from the section cut into interiors
dist = nd.distance_transform_edt(~poche)
ao = np.exp(-dist / 22.0) * 0.30 * cutzone * (~poche)
# drop shadow of poche
ds = nd.gaussian_filter(np.roll(np.roll(poche.astype(float), 5, 0), 5, 1), 4) * 0.25 * (~poche) * building
dark = np.clip(shade * 0.48 + ao * 0.7 + ds, 0, 0.75)
# soft light falloff toward ground inside cut rooms
layers['shadow'] = (dark * building_a)  # stored as alpha of a multiply colour

# ---------------- linework ----------------
lm = nd.grey_dilation(G, size=(7, 7))
lw = np.clip((lm - G) / 255 * 1.9, 0, 1)
lw = np.where(lw > 0.04, lw, 0)
lw *= (1 - np.clip(nd.gaussian_filter(poche.astype(float), 2) * 1.5, 0, 1))
layers['line'] = rgba(solid((44, 40, 36)), lw)

# ---------------- poche ----------------
layers['poche'] = rgba(solid((28, 26, 24)), poche_a)

# ---------------- rooms (for furniture & people) ----------------
raw_o = g < 80
def slab(a, b, lo, hi):
    rows = raw_o[lo - Y0:hi - Y0, a - X0:b - X0].mean(1)
    ys = [lo + i for i in range(len(rows)) if rows[i] > 0.31]
    return (ys[0], ys[-1]) if ys else None

def partitions(a, b, y0, y1):
    band = raw_o[y0 - Y0 + 3:y1 - Y0 - 3, a - X0 - 2:b - X0 + 3]
    cols = np.where(band.mean(0) > 0.7)[0] + a - 2
    walls = []
    for x in cols:
        if walls and x - walls[-1][1] <= 1: walls[-1][1] = x
        else: walls.append([x, x])
    return walls

rooms = []   # (building, floor_index, x_left, x_right, ceil_y, floor_y) source px
for bi, (a, b) in enumerate(CUT):
    s1 = slab(a, b, 286, 300) or (292, 295)
    s2 = slab(a, b, 246, 262) or (252, 256)
    for fi, (c, f) in enumerate([(s1[1] + 1, 332), (s2[1] + 1, s1[0])]):
        ws = partitions(a, b, c, f)
        for (l0, l1), (r0, r1) in zip(ws[:-1], ws[1:]):
            if r0 - l1 > 12:
                rooms.append((bi, fi, l1 + 1, r0 - 1, c, f))
print('rooms', len(rooms))
for r in rooms: print(r)

# ---------------- vector drawing (supersampled) ----------------
SS = 2
def canvas(): return Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
def P(x, y): return (x * SS, y * SS)   # canvas px -> supersampled px
def finish(img): return img.resize((W, H), Image.LANCZOS)

furn = canvas(); fd = ImageDraw.Draw(furn)
ppl = canvas(); pd = ImageDraw.Draw(ppl)
csh = canvas(); cd = ImageDraw.Draw(csh)
OUTL = (92, 80, 68, 255)
WOOD = (176, 134, 96, 255); WOOD2 = (150, 112, 80, 255)
FAB = (205, 194, 176, 255); FAB2 = (176, 162, 140, 255)
GREEN = (122, 140, 104, 255)

def rect(d, x0, y0, x1, y1, fill, ol=OUTL, w=1.2):
    d.rectangle([P(x0, y0), P(x1, y1)], fill=fill, outline=ol, width=max(1, int(w * SS)))

def contact(x0, x1, y, depth=0.08):
    h = depth * PXM
    cd.ellipse([P(x0 - 4, y - h * 0.5), P(x1 + 4, y + h * 0.5)], fill=(60, 50, 45, 90))

m = PXM
def table(x, y, w=1.6):
    rect(fd, x, y - 0.75 * m, x + w * m, y - 0.70 * m, WOOD)
    for lx in (x + 0.06 * m, x + w * m - 0.10 * m):
        rect(fd, lx, y - 0.70 * m, lx + 0.05 * m, y, WOOD2, w=0.8)
    contact(x, x + w * m, y)
def chair(x, y, face=1):
    rect(fd, x, y - 0.46 * m, x + 0.45 * m, y - 0.42 * m, WOOD)
    bx = x if face > 0 else x + 0.40 * m
    rect(fd, bx, y - 0.95 * m, bx + 0.05 * m, y, WOOD2, w=0.8)
    fx = x + 0.40 * m if face > 0 else x
    rect(fd, fx, y - 0.42 * m, fx + 0.05 * m, y, WOOD2, w=0.8)
    contact(x, x + 0.45 * m, y)
def sofa(x, y, w=2.0):
    rect(fd, x, y - 0.42 * m, x + w * m, y - 0.12 * m, FAB)
    rect(fd, x, y - 0.80 * m, x + 0.18 * m, y - 0.12 * m, FAB2)
    rect(fd, x + w * m - 0.18 * m, y - 0.62 * m, x + w * m, y - 0.12 * m, FAB2)
    rect(fd, x + 0.18 * m, y - 0.75 * m, x + w * m - 0.18 * m, y - 0.42 * m, FAB2)
    for lx in (x + 0.1 * m, x + w * m - 0.15 * m):
        rect(fd, lx, y - 0.12 * m, lx + 0.05 * m, y, WOOD2, w=0.8)
    contact(x, x + w * m, y)
def bed(x, y, w=2.0):
    rect(fd, x, y - 1.0 * m, x + 0.07 * m, y, WOOD2)
    rect(fd, x + 0.07 * m, y - 0.32 * m, x + w * m, y - 0.10 * m, WOOD)
    rect(fd, x + 0.07 * m, y - 0.52 * m, x + w * m, y - 0.32 * m, FAB)
    rect(fd, x + 0.10 * m, y - 0.64 * m, x + 0.55 * m, y - 0.50 * m, (230, 224, 212, 255))
    rect(fd, x + w * m - 0.06 * m, y - 0.10 * m, x + w * m, y, WOOD2, w=0.8)
    contact(x, x + w * m, y)
def desk(x, y, w=1.2):
    rect(fd, x, y - 0.75 * m, x + w * m, y - 0.71 * m, WOOD)
    rect(fd, x + w * m - 0.45 * m, y - 0.71 * m, x + w * m, y, WOOD2)
    rect(fd, x + 0.03 * m, y - 0.71 * m, x + 0.08 * m, y, WOOD2, w=0.8)
    # lamp
    fd.line([P(x + 0.25 * m, y - 0.75 * m), P(x + 0.25 * m, y - 1.15 * m)], fill=OUTL, width=SS)
    fd.polygon([P(x + 0.12 * m, y - 1.15 * m), P(x + 0.38 * m, y - 1.15 * m), P(x + 0.30 * m, y - 1.30 * m), P(x + 0.20 * m, y - 1.30 * m)], fill=FAB, outline=OUTL)
    contact(x, x + w * m, y)
def shelf(x, y, w=0.9, h=1.8):
    rect(fd, x, y - h * m, x + w * m, y, WOOD)
    for k in range(1, 5):
        yy_ = y - h * m * k / 5
        fd.line([P(x, yy_), P(x + w * m, yy_)], fill=OUTL, width=SS)
        for bk in range(5):
            bx = x + (0.08 + bk * 0.15) * w * m
            hh = (0.18 + 0.06 * ((bk * 7 + k) % 3)) * m
            fd.rectangle([P(bx, yy_ - hh), P(bx + 0.08 * m, yy_ - 2)], fill=[FAB2, (160, 120, 92, 255), (140, 146, 128, 255)][(bk + k) % 3])
    contact(x, x + w * m, y)
def plant(x, y, h=1.1):
    rect(fd, x, y - 0.35 * m, x + 0.35 * m, y, (190, 150, 118, 255))
    cx = x + 0.175 * m
    for k in range(9):
        ang = -2.6 + k * 0.33
        L = (h - 0.35) * m * (0.7 + 0.3 * np.sin(k * 1.7))
        ex, ey = cx + np.cos(ang) * L * 0.5, y - 0.35 * m + np.sin(ang) * L
        fd.line([P(cx, y - 0.35 * m), P(ex, ey)], fill=(104, 122, 92, 255), width=int(1.2 * SS))
        fd.ellipse([P(ex - 0.08 * m, ey - 0.05 * m), P(ex + 0.08 * m, ey + 0.05 * m)], fill=GREEN)
    contact(x, x + 0.35 * m, y)

TONES = [(150, 142, 134), (166, 156, 144), (138, 130, 124), (176, 162, 146), (156, 140, 122)]
def person(x, y, h=1.72, pose='stand', tone=0, face=1):
    c = TONES[tone % len(TONES)] + (235,)
    c2 = tuple(int(v * 0.86) for v in TONES[tone % len(TONES)]) + (235,)
    H_ = h * m
    hr = H_ * 0.062
    cx = x
    head_c = (cx, y - H_ + hr)
    sh_y = y - H_ * 0.82; hip_y = y - H_ * 0.50
    sw = H_ * 0.115; hw = H_ * 0.09
    if pose == 'sit':
        hip_y = y - 0.46 * m; sh_y = hip_y - H_ * 0.32; head_c = (cx, sh_y - H_ * 0.10)
    pd.ellipse([P(head_c[0] - hr, head_c[1] - hr * 1.1), P(head_c[0] + hr, head_c[1] + hr * 1.1)], fill=c)
    pd.polygon([P(cx - hr * 0.35, head_c[1] + hr), P(cx + hr * 0.35, head_c[1] + hr), P(cx + hr * 0.4, sh_y), P(cx - hr * 0.4, sh_y)], fill=c)
    pd.polygon([P(cx - sw, sh_y + 2), P(cx + sw, sh_y + 2), P(cx + hw, hip_y), P(cx - hw, hip_y)], fill=c)
    pd.ellipse([P(cx - sw, sh_y - H_ * 0.02), P(cx + sw, sh_y + H_ * 0.06)], fill=c)
    lw_ = H_ * 0.045
    if pose == 'sit':
        kx = cx + face * 0.45 * m
        pd.line([P(cx, hip_y), P(kx, hip_y)], fill=c2, width=int(lw_ * 2 * SS))
        pd.line([P(kx, hip_y), P(kx, y)], fill=c2, width=int(lw_ * 1.8 * SS))
        pd.line([P(cx + face * sw * 0.6, sh_y + H_ * 0.05), P(cx + face * 0.35 * m, hip_y - 0.18 * m)], fill=c, width=int(lw_ * 1.4 * SS))
        return
    if pose == 'walk':
        st = H_ * 0.16
        pd.line([P(cx - hw * 0.4, hip_y), P(cx - st, y)], fill=c2, width=int(lw_ * 2 * SS))
        pd.line([P(cx + hw * 0.4, hip_y), P(cx + st * 0.9, y)], fill=c2, width=int(lw_ * 2 * SS))
        pd.line([P(cx - sw * 0.8, sh_y + H_ * 0.04), P(cx - sw * 1.5, hip_y + H_ * 0.03)], fill=c, width=int(lw_ * 1.4 * SS))
        pd.line([P(cx + sw * 0.8, sh_y + H_ * 0.04), P(cx + sw * 1.6, hip_y - H_ * 0.02)], fill=c, width=int(lw_ * 1.4 * SS))
    else:
        pd.polygon([P(cx - hw, hip_y), P(cx - 1, hip_y), P(cx - hw * 0.2, y), P(cx - hw * 0.95, y)], fill=c2)
        pd.polygon([P(cx + 1, hip_y), P(cx + hw, hip_y), P(cx + hw * 0.95, y), P(cx + hw * 0.2, y)], fill=c2)
        pd.line([P(cx - sw * 0.9, sh_y + H_ * 0.04), P(cx - sw * 1.05, hip_y + H_ * 0.05)], fill=c, width=int(lw_ * 1.4 * SS))
        pd.line([P(cx + sw * 0.9, sh_y + H_ * 0.04), P(cx + sw * 1.05, hip_y + H_ * 0.05)], fill=c, width=int(lw_ * 1.4 * SS))
    cd.ellipse([P(cx - H_ * 0.2, y - 3), P(cx + H_ * 0.2, y + 4)], fill=(60, 50, 45, 80))

# layout furniture/people per room
for i, (bi, fi, xl, xr, c, f) in enumerate(rooms):
    L, R, F = ox(xl) + 6, ox(xr) - 6, oy(f)
    wm = (R - L) / m
    k = i % 4
    if fi == 0:   # ground floor: living / dining
        if wm > 5.0:
            sofa(L + 0.3 * m, F)
            table(L + 3.0 * m, F, 1.4); chair(L + 2.5 * m, F, 1); chair(L + 4.5 * m, F, -1)
            person(R - 0.9 * m, F, tone=i, pose='walk' if k % 2 else 'stand')
        elif wm > 3.2:
            if k % 2:
                table(L + 0.6 * m, F, 1.2); chair(L + 0.1 * m, F, 1)
                person(L + 0.32 * m, F, pose='sit', tone=i, face=1)
                plant(R - 0.6 * m, F)
            else:
                sofa(L + 0.3 * m, F, 1.8)
                person(R - 0.8 * m, F, tone=i)
        elif wm > 1.8:
            plant(L + 0.3 * m, F)
    else:         # upper floor: bedrooms / study
        if wm > 4.5:
            bed(L + 0.1 * m, F); shelf(R - 1.1 * m, F)
            person(L + 3.0 * m, F, tone=i + 1)
        elif wm > 3.0:
            if k % 2:
                desk(L + 0.2 * m, F); chair(L + 0.55 * m, F, -1)
                person(L + 0.75 * m, F, pose='sit', tone=i + 2, face=-1)
            else:
                bed(L + 0.1 * m, F, 1.9)
        elif wm > 1.8:
            shelf(L + 0.2 * m, F, 0.8)

# exterior figures at ground level (between buildings, on the ground line)
GY = oy(332)
for x, pose, tone in [(50, 'stand', 0), (62, 'walk', 3), (340, 'walk', 1), (600, 'stand', 2), (612, 'stand', 4),
                      (720, 'walk', 0), (790, 'stand', 3), (1265, 'walk', 2), (1455, 'stand', 1)]:
    person(ox(x), GY, pose=pose, tone=tone)

layers['furn'] = finish(furn)
layers['ppl'] = finish(ppl)
cs = finish(csh)
cs.putalpha(cs.getchannel('A').filter(ImageFilter.GaussianBlur(3)))
layers['csh'] = cs

# ---------------- landscape ----------------
trees = canvas(); td = ImageDraw.Draw(trees)
TG = [(120, 138, 104), (138, 152, 116), (104, 122, 94), (152, 164, 128), (128, 144, 108)]
def tree(x, base, hgt, spread, seed, alpha=225):
    r = np.random.default_rng(seed)
    td.line([P(x, base), P(x, base - hgt * 0.55)], fill=(110, 96, 82, alpha), width=int(0.18 * m * SS))
    for bx in (-1, 1):
        td.line([P(x, base - hgt * 0.42), P(x + bx * spread * 0.3, base - hgt * 0.68)], fill=(110, 96, 82, alpha), width=int(0.08 * m * SS))
    cy = base - hgt * 0.68
    for k in range(240):
        a_ = r.uniform(0, 2 * np.pi); rr = np.sqrt(r.uniform())
        px = x + np.cos(a_) * rr * spread * 0.5
        py = cy + np.sin(a_) * rr * hgt * 0.30
        cr = r.uniform(0.04, 0.10) * spread
        col = TG[int(r.integers(len(TG)))]
        light = 1.0 + 0.10 * (cy - py) / (hgt * 0.3)
        col = tuple(int(np.clip(v * light, 0, 255)) for v in col)
        td.ellipse([P(px - cr, py - cr), P(px + cr, py + cr)], fill=col + (int(alpha * (0.75 + 0.25 * (1 - rr))),))
for i, (x, hgt, sp) in enumerate([(30, 7.5, 5.0), (300, 9.0, 6.0), (395, 8.0, 5.0), (560, 8.5, 6.0), (665, 9.5, 6.5),
                                   (775, 8.0, 5.5), (1135, 9.0, 4.5), (1270, 8.5, 5.0), (1455, 7.0, 4.5)]):
    tree(ox(x), oy(334), hgt * m, sp * m, i + 11)
tr = finish(trees); tr = tr.filter(ImageFilter.GaussianBlur(0.8))
layers['trees'] = tr

# ground: earth in section below the ground line + grass and shrubs at open courts
earth_top = oy(GROUND_Y) + 1
eh = int(1.8 * m)
ea = np.zeros((H, W)); er = solid((205, 188, 164))
rows = np.arange(H)
fade = np.clip(1 - (rows - earth_top) / eh, 0, 1) ** 0.8
ea[(rows >= earth_top)] = 1
ea *= fade[:, None]
hatch = (((xi - yi) % 22) < 2) & (yi >= earth_top)
er[hatch] -= 22
dots = (rng.random((H, W)) < 0.012) & (yi >= earth_top)
er[dots] -= 45
er += noise(0, 3)[..., None]
earth = rgba(er, ea * 0.85)
shrubs = canvas(); sd = ImageDraw.Draw(shrubs)
r2 = np.random.default_rng(3)
for (a, b) in [(16, 84), (1431, 1477), (515, 575), (760, 835)]:
    for k in range(int((b - a) * 1.6)):
        x = ox(r2.uniform(a, b)); hh = r2.uniform(0.15, 0.55) * m
        col = TG[int(r2.integers(len(TG)))]
        sd.ellipse([P(x - hh * 0.7, oy(332) - hh), P(x + hh * 0.7, oy(332) + 2)], fill=col + (235,))
sh = finish(shrubs)
land = Image.alpha_composite(earth, sh)
layers['ground'] = land

# ---------------- assemble ----------------
def multiply_layer(alpha, colour=(118, 106, 98)):
    return rgba(solid(colour), alpha)
shadow_img = multiply_layer(layers['shadow'])

order = [  # (file name, PSD layer name, image, blend)
    ('08_background', '8 Background', layers['bg'], 'normal'),
    ('06a_landscape_trees', '6a Landscape - trees (behind)', layers['trees'], 'normal'),
    ('03_interior_materials', '3 Interior materials & textures', layers['mat'], 'normal'),
    ('07_shadows_lighting', '7 Shadows & lighting (Multiply)', shadow_img, 'multiply'),
    ('01_original_linework', '1 Original section linework (Multiply)', layers['line'], 'multiply'),
    ('07b_contact_shadows', '7b Contact shadows (Multiply)', layers['csh'], 'multiply'),
    ('04_furniture', '4 Furniture & interior details', layers['furn'], 'normal'),
    ('05_human_figures', '5 Human figures', layers['ppl'], 'normal'),
    ('06b_landscape_ground', '6b Landscape - ground & planting', layers['ground'], 'normal'),
    ('02_section_cut', '2 Section cut walls & structure', layers['poche'], 'normal'),
]

def comp(base, top, mode):
    b = base.astype(float) / 255; t_ = np.array(top).astype(float) / 255
    a = t_[..., 3:4]
    if mode == 'multiply': mix = b * t_[..., :3]
    else: mix = t_[..., :3]
    return ((b * (1 - a) + mix * a) * 255)

acc = np.zeros((H, W, 3))
for i, (fn, nm, img, mode) in enumerate(order):
    if i == 0: acc = np.array(img)[..., :3].astype(float)
    else: acc = comp(acc, img, mode)
    img.save(f'{OUT}/layers/{fn}.png') if os.path.isdir(f'{OUT}/layers') else (os.makedirs(f'{OUT}/layers'), img.save(f'{OUT}/layers/{fn}.png'))
final = Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))
final.save(f'{OUT}/section_render_preview.png')

# PSD
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode
psd = PSDImage.new('RGB', (W, H))
for fn, nm, img, mode in order:
    L = PixelLayer.frompil(img, psd, nm, 0, 0)
    if mode == 'multiply': L.blend_mode = BlendMode.MULTIPLY
    psd.append(L)
psd.save(f'{OUT}/section_render_layered.psd')
print('done', W, H)
