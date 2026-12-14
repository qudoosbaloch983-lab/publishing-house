"""Crop the cleaned D5 views (UI chrome removed) and derive line-sketch versions.
Crops only — no geometry is altered."""
import cv2, numpy as np, os
os.makedirs('assets', exist_ok=True)
# full-res crop boxes (x0,y0,x1,y1) on 1440x1080 cleaned views
CROPS = {
 'courtyard_overhead': (4, (0, 112, 1395, 1058)),   # Scene 2: jaali terraces + shared courtyard
 'roof_terrace':       (5, (30, 15, 1290, 1050)),  # Scene 4: roof, jaali screens, charpai
 'street':             (6, (0, 60, 1300, 1080)),   # Scene 5: pedestrian street
 'park_fountain':      (3, (0, 52, 1290, 1080)),   # fountain, swings, benches
 'courtyard_benches':  (8, (0, 52, 1358, 1080)),   # courtyard seating, tree, swings
 'plaza_canopy':       (2, (0, 0, 1440, 1080)),    # shaded seating plaza
 'site_top':           (7, (38, 0, 1440, 1058)),   # top view of the cluster
}
for name, (v, (x0, y0, x1, y1)) in CROPS.items():
    im = cv2.imread(f'src/clean{v}.jpg')[y0:y1, x0:x1]
    cv2.imwrite(f'assets/{name}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    g = cv2.bilateralFilter(g, 9, 40, 9)
    blur = cv2.GaussianBlur(255 - g, (0, 0), 6)
    sk = cv2.divide(g, 255 - blur, scale=256)
    sk = cv2.normalize(sk, None, 0, 255, cv2.NORM_MINMAX)
    sk = np.clip((sk.astype(np.float32) - 120) * 255 / 135, 0, 255).astype(np.uint8)  # strengthen lines
    # warm graphite tone on transparent background
    a = 255 - sk
    rgba = np.dstack([np.full_like(a, 60), np.full_like(a, 58), np.full_like(a, 56), a])  # BGR + A
    cv2.imwrite(f'assets/{name}_sketch.png', rgba)
# close crops for the six principle thumbnails (aspect ~1.73)
from PIL import Image
P = {
 'p1': ('plaza_canopy', (0, 290, 1440, 1120)),
 'p2': ('roof_terrace', (0, 300, 620, 660)),
 'p3': ('roof_terrace', (0, 0, 1260, 300)),
 'p4': ('roof_terrace', (200, 430, 1260, 1035)),
 'p5': ('courtyard_benches', (520, 0, 1358, 485)),
 'p6': ('street', (380, 120, 1300, 650)),
 'threshold': ('courtyard_overhead', (1010, 60, 1395, 600)),
 'jaali_parapet': ('courtyard_overhead', (0, 40, 560, 560)),
}
for k, (n, box) in P.items():
    im = Image.open(f'assets/{n}.jpg'); box = (box[0], box[1], min(box[2], im.width), min(box[3], im.height))
    im.crop(box).save(f'assets/{k}.jpg', quality=94)
print('ok')
