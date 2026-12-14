"""Cut real elements out of the cleaned D5 views (background removal only)."""
from rembg import remove, new_session
from PIL import Image
S = new_session('isnet-general-use')
CUTS = {  # name: (view, full-res box)
 'fountain':   (3, (955, 570, 1170, 912)),
 'swings':     (3, (430, 400, 808, 702)),
 'benches3':   (3, (722, 520, 1172, 665)),
 'tree':       (8, (800, 0, 1285, 600)),
 'lamp':       (4, (845, 570, 1045, 1080)),
 'charpai':    (5, (350, 720, 1440, 1052)),
 'bench':      (8, (580, 820, 1040, 1080)),
 'rickshaw':   (3, (1288, 505, 1440, 625)),
}
for n, (v, b) in CUTS.items():
    im = Image.open(f'src/clean{v}.jpg').crop(b)
    out = remove(im, session=S)
    out = out.crop(out.getbbox())
    out.save(f'assets/cut/{n}.png')
    print(n, out.size)
