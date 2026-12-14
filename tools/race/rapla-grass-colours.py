#!/usr/bin/env python3
"""The colour of the ground round the Rapla kart track, for the tall grass drawn there (Martin, 14 Dec 2026: "is there a
way to make the grass taller?"; src/world/rpl/tallgrass.js).

The blades stand on the ground photo, and its grass is straw in one place, deep green in the next and nearly black
in a tree's shadow: a blade of one green would stand out everywhere. This writes public/data/rpl/kart-grass.jpg, the
game's own ground pictures (public/data/rpl/ortho, the toned ones the player sees) of the track's clearing at half a
metre a dot, for each tuft to take the colour of the ground under it. The tarmac, its lines and the kerbs are taken
out first (the lap's ribbon and 0.5 m past a kerb's far side, filled in from the ground beside them), so a tuft at
the edge is never grey or orange. Run it again after any new ground photo or tone (tools/bake/tone_blocks.py,
tools/race/rapla-grass.py) and after a change to the lap or to kerbs.json; the frame's numbers are in tallgrass.js.

  python3 tools/race/rapla-grass-colours.py [--dry out.png]
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ORTHO = os.path.join(ROOT, 'public/data/rpl/ortho')
META = json.load(open(os.path.join(ROOT, 'public/data/rpl/meta.json')))
SIZE, G0 = META['sector']['size'], META['sector']['grid0']
PER = {(sx, sz): n for sx, sz, n in META['sector']['list']}
X0, Z0, X1, Z1, RES = -114.0, -172.0, 166.0, 132.0, 0.5      # (from x -114 since the supermoto loop's grass, 14 Dec)
L = json.load(open(os.path.join(ROOT, 'src/race/rapla.json')))
P = np.array(L['pts'], float); HW = np.array(L['hw'], float); N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; NR = np.stack([-T[:, 1], T[:, 0]], 1)
KERBS = json.load(open(os.path.join(ROOT, 'src/world/rpl/kerbs.json')))['runs']

tiles = {}
def pixel(x, z):
    sx, sz = int((x - G0) // SIZE), int((z - G0) // SIZE); n = PER[(sx, sz)]; t = SIZE / n
    i, j = int((x - G0 - sx * SIZE) // t), int((z - G0 - sz * SIZE) // t)
    key = (sx, sz, i, j)
    if key not in tiles: tiles[key] = np.asarray(Image.open(os.path.join(ORTHO, '%d_%d_%d_%d.jpg' % key)).convert('RGB'))
    im = tiles[key]; px = im.shape[0]
    return im[min(px - 1, int((z - G0 - sz * SIZE - j * t) / t * px)), min(px - 1, int((x - G0 - sx * SIZE - i * t) / t * px))]

W, H = int((X1 - X0) / RES), int((Z1 - Z0) / RES)
pic = np.zeros((H, W, 3), np.float32)
for r in range(H):
    for c in range(W): pic[r, c] = pixel(X0 + (c + 0.5) * RES, Z0 + (r + 0.5) * RES)
# what is not ground: the lap's ribbon, and each kerb out to 0.5 m past its far side
out = np.full((2, N * 4), 0.35)
for side, *knots in KERBS:
    kn = np.array(knots)
    for q in range(int(np.floor(kn[0, 0] * 4)) - 1, int(np.ceil(kn[-1, 0] * 4)) + 2):
        out[0 if side == 1 else 1, q % (N * 4)] = np.interp(np.clip(q / 4, kn[0, 0], kn[-1, 0]), kn[:, 0], kn[:, 2]) + 0.5
mask = np.zeros((H, W), bool)
for q in range(N * 4):
    i = q // 4; f = (q % 4) / 4; j = (i + 1) % N
    c = P[i] * (1 - f) + P[j] * f; n = NR[i] * (1 - f) + NR[j] * f; hw = HW[i] * (1 - f) + HW[j] * f
    for d in np.arange(-(hw + out[1, q]), hw + out[0, q] + 1e-9, 0.2):
        x, z = c + n * d; cc, rr = int((x - X0) / RES), int((z - Z0) / RES)
        if 0 <= rr < H and 0 <= cc < W: mask[rr, cc] = True
# and the supermoto loop's gravel with 0.8 m past its borders (src/race/raplasm.json), for the grass along it
SM = json.load(open(os.path.join(ROOT, 'src/race/raplasm.json')))
SL, SR = np.array(SM['L'], float)[:, :2], np.array(SM['R'], float)[:, :2]
for i in range(len(SL)):
    j = (i + 1) % len(SL)
    for f in np.arange(0, 1, 0.2):
        a, b = SL[i] * (1 - f) + SL[j] * f, SR[i] * (1 - f) + SR[j] * f
        w = np.hypot(*(b - a)); u = (b - a) / max(w, 1e-6)
        for d in np.arange(-0.8, w + 0.8 + 1e-9, 0.2):
            x, z = a + u * d; cc, rr = int((x - X0) / RES), int((z - Z0) / RES)
            if 0 <= rr < H and 0 <= cc < W: mask[rr, cc] = True
near = distance_transform_edt(mask, return_distances=False, return_indices=True)
pic = pic[near[0], near[1]]
pic = np.stack([gaussian_filter(pic[..., k], 0.6) for k in range(3)], -1)
im = Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8))
print(im.size, 'dots;', int(mask.sum()), 'of them filled in from the ground beside the track')
if '--dry' in sys.argv: im.save(sys.argv[sys.argv.index('--dry') + 1])
else: im.save(os.path.join(ROOT, 'public/data/rpl/kart-grass.jpg'), quality=88)
