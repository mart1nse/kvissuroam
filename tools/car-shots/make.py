# tools/car-shots/make.py <id> [render.png]: the garage picker's two pictures of a car from a run.cjs render
# (run from the repo root): alpha bbox + 17 px, thumbnail 560x350 -> public/cars/<id>.webp, 288x180 -> public/cars/s/<id>.webp, webp q80
# [contrast]: the car's colours drawn towards its own mean (CONTRAST; 0.85 for the lilac look, Martin, 17 Dec 2026, of the glossy pictures:
# "reduce abit the contrast"; 1 since the grey studio, which he picked as rendered: "Actually prefer grey studio")
import sys
import numpy as np
from PIL import Image
CONTRAST = 1
cid = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/car-shots/{cid}.png'
k = float(sys.argv[3]) if len(sys.argv) > 3 else CONTRAST
im = Image.open(src).convert('RGBA')
if k != 1:
    a = np.asarray(im).astype(np.float32); w = a[..., 3:] / 255
    mean = (a[..., :3] * w).sum((0, 1)) / max(1e-6, w.sum())
    a[..., :3] = np.clip(mean + (a[..., :3] - mean) * k, 0, 255)
    im = Image.fromarray(a.round().astype(np.uint8), 'RGBA')
x0, y0, x1, y1 = im.getchannel('A').getbbox(); P = 17
im = im.crop((x0 - P, y0 - P, x1 + P, y1 + P))
for size, out in (((560, 350), f'public/cars/{cid}.webp'), ((288, 180), f'public/cars/s/{cid}.webp')):
    t = im.copy(); t.thumbnail(size, Image.LANCZOS); t.save(out, 'WEBP', quality=80); print(out, t.size)
