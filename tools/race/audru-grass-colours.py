#!/usr/bin/env python3
"""The colour of the ground round the Audru circuit, for the lit tall grass of the trial of the richer look there
(?rich=1 on a Pärnu page; src/world/rpl/tallgrass.js, as tools/race/rapla-grass-colours.py does it for Rapla).

Writes public/data/prn/audru-grass.jpg: the game's own ground pictures (public/data/prn/ortho) over the circuit at two
metres a dot (800 m from x -335, z -190: the frame is in src/world/prn/audru.js GRASS_PIC), the tarmac, its edge lines and
the kerbs taken out and filled in from the grass beside them, so a tuft at the edge is never grey or blue. Run it again
after a new ground photo or tone of those squares, or a change to the lap or to its kerbs (audru-dress.json).

  python3 tools/race/audru-grass-colours.py [--dry out.png]
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ORTHO = os.path.join(ROOT, 'public/data/prn/ortho')
META = json.load(open(os.path.join(ROOT, 'public/data/prn/meta.json')))
SIZE, G0 = META['sector']['size'], META['sector']['grid0']
PER = {(sx, sz): n for sx, sz, n in META['sector']['list']}
X0, Z0, SPAN, RES = -335.0, -190.0, 800.0, 2.0
L = json.load(open(os.path.join(ROOT, 'src/race/audru.json')))
P = np.array(L['pts'], float); HW = np.array(L['hw'], float); N = len(P)
# (each point's way across to the "L" side, +1, as src/world/prn/audru.js NX, NZ)
A, B = np.roll(P, 1, 0), np.roll(P, -1, 0); D = B - A; D /= np.linalg.norm(D, axis=1)[:, None]
NL = np.stack([D[:, 1], -D[:, 0]], 1)
DRESS = json.load(open(os.path.join(ROOT, 'src/world/prn/audru-dress.json')))

tiles = {}
def pixel(x, z):
    sx, sz = int((x - G0) // SIZE), int((z - G0) // SIZE); n = PER.get((sx, sz))
    if n is None: return (90, 110, 70)
    t = SIZE / n
    i, j = int((x - G0 - sx * SIZE) // t), int((z - G0 - sz * SIZE) // t)
    key = (sx, sz, i, j)
    if key not in tiles:
        f = os.path.join(ORTHO, '%d_%d_%d_%d.jpg' % key)
        tiles[key] = np.asarray(Image.open(f).convert('RGB')) if os.path.exists(f) else None
    im = tiles[key]
    if im is None: return (90, 110, 70)
    px = im.shape[0]
    return im[min(px - 1, int((z - G0 - sz * SIZE - j * t) / t * px)), min(px - 1, int((x - G0 - sx * SIZE - i * t) / t * px))]

W = H = int(SPAN / RES)
pic = np.zeros((H, W, 3), np.float32)
for r in range(H):
    for c in range(W): pic[r, c] = pixel(X0 + (c + 0.5) * RES, Z0 + (r + 0.5) * RES)
# what is not grass: the lap's ribbon with its edge lines, and each kerb out to 0.5 m past its far side
out = {1: np.full(N, 0.4), -1: np.full(N, 0.4)}
for k in DRESS['kerbs']:
    for j in range(k['n'] + 1): out[k['s']][(k['a'] + j) % N] = max(out[k['s']][(k['a'] + j) % N], k['w'] + 0.5)
mask = np.zeros((H, W), bool)
for q in range(N * 4):
    i = q // 4; f = (q % 4) / 4; j = (i + 1) % N
    c = P[i] * (1 - f) + P[j] * f; n = NL[i] * (1 - f) + NL[j] * f; hw = HW[i] * (1 - f) + HW[j] * f
    for d in np.arange(-(hw + out[-1][i]), hw + out[1][i] + 1e-9, 0.3):
        x, z = c + n * d; cc, rr = int((x - X0) / RES), int((z - Z0) / RES)
        if 0 <= rr < H and 0 <= cc < W: mask[rr, cc] = True
near = distance_transform_edt(mask, return_distances=False, return_indices=True)
pic = pic[near[0], near[1]]
pic = np.stack([gaussian_filter(pic[..., k], 0.4) for k in range(3)], -1)
im = Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8))
print(im.size, 'dots;', int(mask.sum()), 'of them filled in from the ground beside the track')
if '--dry' in sys.argv: im.save(sys.argv[sys.argv.index('--dry') + 1])
else: im.save(os.path.join(ROOT, 'public/data/prn/audru-grass.jpg'), quality=85)
