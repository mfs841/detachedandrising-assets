# Grade a library frame into a slide-1 cover: crop to 1080x880, upscale, add contrast, warmth and film grain.
# Usage: python3 grade.py <in.jpg> <out.jpg> [focus_x 0-1] [zoom >=1]
import sys
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
fx = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
zoom = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
yb = float(sys.argv[5]) if len(sys.argv) > 5 else 0.35
W, H = 1080, 880
im = Image.open(src).convert("RGB")

# trim letterbox bars (near-black rows/cols at the edges)
a = np.asarray(im).mean(2)
rows = np.where(a.mean(1) > 12)[0]; cols = np.where(a.mean(0) > 12)[0]
if len(rows) and len(cols):
    im = im.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))

w, h = im.size
target = W / H
cw, ch = (h * target, h) if w / h > target else (w, w / target)
cw, ch = cw / zoom, ch / zoom
x0 = min(max(fx * w - cw / 2, 0), w - cw)
y0 = (h - ch) * yb
im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
im = ImageEnhance.Contrast(im).enhance(1.12)

a = np.asarray(im).astype(np.float32)
sat = (a.max(2) - a.min(2)).mean()
if sat > 12:  # color frame: warm the shadows slightly, keep it a touch desaturated
    a = a * [1.04, 1.0, 0.94]
    g = a.mean(2, keepdims=True)
    a = g + (a - g) * 0.85
rng = np.random.default_rng(7)
a += rng.normal(0, 7, a.shape[:2])[..., None]  # film grain
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst, quality=92)
