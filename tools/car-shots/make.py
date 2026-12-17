# tools/car-shots/make.py <id> [render.png]: the garage picker's two pictures of a car from a run.cjs render
# (run from the repo root): alpha bbox + 17 px, thumbnail 560x350 -> public/cars/<id>.webp, 288x180 -> public/cars/s/<id>.webp, webp q80
import sys
from PIL import Image
cid = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/car-shots/{cid}.png'
im = Image.open(src).convert('RGBA'); x0, y0, x1, y1 = im.getchannel('A').getbbox(); P = 17
im = im.crop((x0 - P, y0 - P, x1 + P, y1 + P))
for size, out in (((560, 350), f'public/cars/{cid}.webp'), ((288, 180), f'public/cars/s/{cid}.webp')):
    t = im.copy(); t.thumbnail(size, Image.LANCZOS); t.save(out, 'WEBP', quality=80); print(out, t.size)
