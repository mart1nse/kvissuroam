#!/usr/bin/env python3
"""Rapla's kart track: one season of grass on its infield (12 Dec 2026).

The air photo is two flights that meet on a straight line across the track (N 6543000, z = 0 in the game): north of
it a dry summer, the infield straw-coloured, south of it green grass. tools/bake/tone_blocks.py gives the two flights
one tone, and tarmac and woods then run on across the line, but straw stays straw: the infield's grass still changed
colour on the line. Here the straw-coloured grass of the track's clearing north of the line gets the colour of the
green grass south of it: each channel's mean and spread, measured on both sides' grass inside the clearing and off
the tarmac. What is changed is picked by colour (redder than green, and far from grey) and by place (inside the
clearing of src/world/rpl/kart.js, from 0.4 m off the track's edge on), softly on both counts, so the tarmac, the
photo's own kerbs and lines, the sand by the hairpin, tree shadows and the grass that was green already stay.

  python3 tools/race/rapla-grass.py [--dry out.jpg]

Run it after tone_blocks.py (it reads the toned tiles). A second run writes nothing: green grass is left as it is.
"""
import json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, JpegImagePlugin

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ORTHO = f'{ROOT}/public/data/rpl/ortho'
DRY = sys.argv[sys.argv.index('--dry') + 1] if '--dry' in sys.argv else None
M, PX = 160.0, 1024                      # the track's squares: tiles of 160 m, 1024 pixels
RES = M / PX
X0, Z0, NX, NZ = -160.0, -320.0, 2, 3    # the tiles read: x -160..160, z -320..160 (the line is at z = 0)

lap = json.load(open(f'{ROOT}/src/race/rapla.json'))
src = open(f'{ROOT}/src/world/rpl/kart.js').read()
OPEN = json.loads(re.search(r'const OPEN = (\[\[.*?\]\]);', src, re.S).group(1))


def name(i, j):
    """The tile at column i, row j of the part read (sector 1_0's bottom row, then sector 1_1's two top rows)."""
    x, z = X0 + i * M, Z0 + j * M
    sx, sz = int((x + 800) // 640), int((z + 800) // 640)
    return f'{ORTHO}/{sx}_{sz}_{int((x + 800 - sx * 640) // M)}_{int((z + 800 - sz * 640) // M)}.jpg'


W, H = NX * PX, NZ * PX
pic = np.zeros((H, W, 3), np.uint8)
for i in range(NX):
    for j in range(NZ):
        pic[j * PX:(j + 1) * PX, i * PX:(i + 1) * PX] = np.asarray(Image.open(name(i, j)).convert('RGB'))
to = lambda x, z: ((x - X0) / RES, (z - Z0) / RES)

# the clearing, its edge soft over 5 m; the tarmac out to 0.4 m past its edge, soft over the next 1.2 m
m = Image.new('L', (W, H), 0)
ImageDraw.Draw(m).polygon([to(x, z) for x, z in OPEN], fill=255)
clear = np.asarray(m.filter(ImageFilter.GaussianBlur(2.5 / RES)), np.float32) / 255
m = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(m)
P, HW = lap['pts'], lap['hw']
for k in range(len(P)):
    a, b = P[k], P[(k + 1) % len(P)]
    r = (HW[k] + 1.0) / RES
    d.line([to(a[0], a[1]), to(b[0], b[1])], fill=255, width=int(round(2 * r)))
    cx, cy = to(a[0], a[1])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
road = np.asarray(m.filter(ImageFilter.GaussianBlur(0.6 / RES)), np.float32) / 255
zs = (Z0 + (np.arange(H) + 0.5) * RES)[:, None]

c = pic.astype(np.float32)
R, G, B = c[..., 0], c[..., 1], c[..., 2]
step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
chroma = (R + G) / 2 - B
straw = step(R - G, -8, 4) * step(chroma, 28, 42)                 # redder than green, and far from grey
place = clear * (1 - road)
north = np.broadcast_to(zs < 0, (H, W))
w = place * straw * north
# both sides' grass: the straw north of the line, the green south of it (lit grass, not tree shadow)
fit_n = (w > 0.9) & (zs < -2)
fit_s = (place > 0.9) & (zs > 2) & (G - R > 4) & (chroma > 30) & (c.mean(-1) > 70)
mn, sn = c[fit_n].mean(0), c[fit_n].std(0)
ms, ss = c[fit_s].mean(0), c[fit_s].std(0)
k = np.clip(ss / sn, 0.5, 1.2)
print(f'straw north of the line: {fit_n.sum()} pixels, mean {mn.round(1)}, spread {sn.round(1)}')
print(f'green south of it:       {fit_s.sum()} pixels, mean {ms.round(1)}, spread {ss.round(1)}; spread kept x{k.round(2)}')
out = c + (ms + (c - mn) * k - c) * w[..., None]
out = out.round().clip(0, 255).astype(np.uint8)
area = int((w > 0.5).sum() * RES * RES)
print(f'{area} m2 of grass to change')
if area < 100:
    raise SystemExit('the infield is green already: nothing written')

if DRY:
    # the track's part before and after, side by side, at half size
    a, b = to(-60, -170), to(155, 60)
    box = (int(a[0]), int(a[1]), int(b[0]), int(b[1]))
    both = np.concatenate([pic[box[1]:box[3], box[0]:box[2]], out[box[1]:box[3], box[0]:box[2]]], 1)
    Image.fromarray(both).resize((both.shape[1] // 2, both.shape[0] // 2), Image.LANCZOS).save(DRY, quality=90)
    print('dry run:', DRY)
    raise SystemExit(0)

n = 0
for i in range(NX):
    for j in range(NZ):
        t = out[j * PX:(j + 1) * PX, i * PX:(i + 1) * PX]
        if (t != pic[j * PX:(j + 1) * PX, i * PX:(i + 1) * PX]).any():
            im = Image.open(name(i, j))
            Image.fromarray(t).save(name(i, j), 'JPEG', qtables=im.quantization, subsampling=JpegImagePlugin.get_sampling(im))
            n += 1
print(n, 'tiles written')
