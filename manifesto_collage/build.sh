#!/usr/bin/env bash
# Rebuild the A3 manifesto sheet (reference-style collage, v3)
set -e
cd "$(dirname "$0")"
mkdir -p build/fonts && cp fonts/*.woff2 build/fonts/
python3 src/textures.py build          # brick/jaali photo pieces
python3 src/v3_assets.py build         # house row, bazaar strip, ground plane, tree
python3 src/compose_v3.py build        # SVG/HTML sheet
node src/render.js build 2             # 2970 x 4200 px render
python3 - <<'PY'
from PIL import Image, ImageFilter
import numpy as np
im = Image.open("build/sheet_raw.png").convert("RGB")
a = np.asarray(im.filter(ImageFilter.GaussianBlur(.3))).astype(np.float32)
a += np.random.default_rng(1).normal(0, 1.6, a.shape[:2])[..., None]
out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
out.save("Manifesto_Interconnected_Yet_Private_A3.png", dpi=(254, 254), optimize=True)
out.save("Manifesto_Interconnected_Yet_Private_A3.jpg", quality=93, dpi=(254, 254))
out.save("Manifesto_Interconnected_Yet_Private_A3.pdf", resolution=254.0, quality=93)
PY
