#!/usr/bin/env python3
"""The colour of the ground round the Ahvenisto circuit, for the lit tall grass of the look (src/world/rpl/tallgrass.js,
as tools/race/audru-grass-colours.py does it for Audru).

Writes public/data/hml/ahvenisto-grass.jpg: the game's own ground pictures (public/data/hml/ortho) over the circuit at two
metres a dot (the frame is GRASS_PIC in src/world/hml/ahvenisto.js), the tarmac with its painted lines and the kerbs
taken out and filled in from the ground beside them, and what is grey (a path, the paddock's tarmac, a roof) or under a
tree's dark crown pulled towards the grass round it, so a tuft is never grey, blue or black. Run it again after a new
bake of the circuit's squares, a new lap (ahvenisto-shape.json) or new kerbs (ahvenisto-rails.json).

  python3 tools/fin/ahvenisto-grass.py [--dry out.png]
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
META = json.load(open(os.path.join(HML, 'meta.json')))
SIZE, G0 = META['sector']['size'], META['sector']['grid0']
PER = {(sx, sz): n for sx, sz, n in META['sector']['list']}
X0, Z0, SW, SH, RES = -500.0, -110.0, 720.0, 540.0, 2.0
SHAPE = json.load(open(os.path.join(ROOT, 'src/world/hml/ahvenisto-shape.json')))
L, R = np.array(SHAPE['L'], float), np.array(SHAPE['R'], float)
N = len(L)
KERBS = json.load(open(os.path.join(ROOT, 'src/world/hml/ahvenisto-rails.json'))).get('kerbs', [])

tiles = {}
def tile(sx, sz, i, j):
    key = (sx, sz, i, j)
    if key not in tiles:
        f = os.path.join(HML, 'ortho', '%d_%d_%d_%d.jpg' % key)
        tiles[key] = np.asarray(Image.open(f).convert('RGB')) if os.path.exists(f) else None
    return tiles[key]

W, H = int(SW / RES), int(SH / RES)
pic = np.zeros((H, W, 3), np.float32)
for r in range(H):
    for c in range(W):
        x, z = X0 + (c + 0.5) * RES, Z0 + (r + 0.5) * RES
        sx, sz = int((x - G0) // SIZE), int((z - G0) // SIZE); n = PER.get((sx, sz))
        if n is None: pic[r, c] = (90, 110, 70); continue
        t = SIZE / n; i, j = int((x - G0 - sx * SIZE) // t), int((z - G0 - sz * SIZE) // t)
        im = tile(sx, sz, i, j)
        if im is None: pic[r, c] = (90, 110, 70); continue
        p = im.shape[0]
        # (the mean of the photo's dots inside this 2 m dot)
        y0, x0 = int((z - 1 - G0 - sz * SIZE - j * t) / t * p), int((x - 1 - G0 - sx * SIZE - i * t) / t * p)
        k = max(1, int(RES / t * p))
        pic[r, c] = im[max(0, y0):max(0, y0) + k, max(0, x0):max(0, x0) + k].reshape(-1, 3).mean(0)
# what is not grass: the lap's tarmac to 0.4 m past its painted line, each kerb to 0.5 m past its far side
out = {1: np.full(N, 0.55), -1: np.full(N, 0.55)}
for side, a, b in KERBS:
    for i in range(a, b + 1): out[side][i % N] = 1.0 + 0.15 + 0.5
mask = np.zeros((H, W), bool)
for q in range(N * 3):
    i = q // 3; f = (q % 3) / 3; j = (i + 1) % N
    l = L[i] * (1 - f) + L[j] * f; rr_ = R[i] * (1 - f) + R[j] * f
    w = np.linalg.norm(rr_ - l); u = (rr_ - l) / max(w, 1e-6)
    for d in np.arange(-out[-1][i], w + out[1][i] + 1e-9, 0.4):
        x, z = l + u * d; c_, r_ = int((x - X0) / RES), int((z - Z0) / RES)
        if 0 <= r_ < H and 0 <= c_ < W: mask[r_, c_] = True
# and the photo's own grey (paths, the paddock, roofs) and the crowns' deep shade: not a grass colour
mx, mn = pic.max(-1), pic.min(-1)
grey = (mx - mn < 0.12 * np.maximum(mx, 1)) & (mx > 95)
dark = mx < 45
# and bare sand, rock and gravel (bright, not green), and anything bluer than green: the realism run of 21 Dec 2026 found
# blades coloured from the banks' pale sand cuts, lit by the sky to a frosty cyan band beside the tarmac
sand = (mx > 115) & (pic[..., 1] < pic[..., 0] + 4)
blue = pic[..., 2] > pic[..., 1] + 12
bad = mask | grey | dark | sand | blue
near = distance_transform_edt(bad, return_distances=False, return_indices=True)
pic = pic[near[0], near[1]]
pic = np.stack([gaussian_filter(pic[..., k], 0.6) for k in range(3)], -1)
im = Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8))
print(im.size, 'dots;', int(mask.sum()), 'tarmac and kerb,', int((grey & ~mask).sum()), 'grey,', int((sand & ~mask).sum()), 'sand,', int((blue & ~mask).sum()), 'blue,', int((dark & ~mask).sum()), 'dark: filled from the grass beside')
if '--dry' in sys.argv: im.save(sys.argv[sys.argv.index('--dry') + 1])
else: im.save(os.path.join(HML, 'ahvenisto-grass.jpg'), quality=85)
