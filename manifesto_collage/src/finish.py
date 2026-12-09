"""Unify the render like a scanned/printed collage: soft grain, tiny blur, slight warmth."""
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB").filter(ImageFilter.GaussianBlur(0.45))
a = np.asarray(im).astype(np.float32)
rng = np.random.default_rng(3)
a += rng.normal(0, 3.2, a.shape[:2])[..., None]
a = a * np.array([1.0, 0.995, 0.975]) + np.array([1.5, 1.0, 0])
out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
out.save(dst, quality=92, dpi=(254, 254)) if dst.endswith(".jpg") else out.save(dst, dpi=(254, 254), optimize=True)
