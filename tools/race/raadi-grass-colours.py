#!/usr/bin/env python3
"""The colour of the ground along the Majoraadi stage, for the tall grass drawn beside it (Martin, 16 Dec 2026: "add
the nice grass to majoraadi, color so it blends in"; src/world/rpl/tallgrass.js, src/race/raadi.js).

The park's grass in the ground photo is mown green on one side of a path, straw and shade on the other: a blade of one
green would stand out. This writes public/data/raadi-grass.jpg, Tartu's own ground pictures (public/data/ortho, the
JPGs the player's KTX2 are made from) round the stage at half a metre a dot, for each tuft to take the colour of the
ground under it. The stage's gravel and 0.6 m past its edges are taken out first and filled in from the ground beside
them, so a tuft at the edge is never gravel-beige. Past BAND metres from the stage nothing grows: those dots are left
one flat colour, which a JPEG keeps in next to nothing. Run it again after a new ortho bake of the park or a change to
src/race/raadi.json; the frame's numbers are GRASS_PIC in src/race/raadi.js.

The same for the drag strip at Ülenurme (Martin, the same hour: "perhaps also the edges and ends of the drag strip
should get the sophisticated grass?"): public/data/drag-grass.jpg, the ground beside the runway from 150 m behind the
start line to 250 m past the finish, the runway's asphalt filled in from the grass beside it (GRASS_PIC in
src/race/dragstrip.js).

  python3 tools/race/raadi-grass-colours.py [--dry out.png out2.png]
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ORTHO = os.path.join(ROOT, 'public/data/ortho')
META = json.load(open(os.path.join(ROOT, 'public/data/meta.json')))
SIZE, G0 = META['sector']['size'], META['sector']['grid0']
PER = {(sx, sz): n for sx, sz, n in META['sector']['list']}
RES = 0.5
BAND = 12.0                                  # m past the gravel's edge: as far as tallgrass.js lays blades (0.6 + 7) and more
L = json.load(open(os.path.join(ROOT, 'src/race/raadi.json')))
P = np.array(L['pts'], float); HW = np.array(L['hw'], float); N = len(P)
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; NR = np.stack([-T[:, 1], T[:, 0]], 1)

tiles = {}
def pixel(x, z):
    sx, sz = int((x - G0) // SIZE), int((z - G0) // SIZE); n = PER[(sx, sz)]; t = SIZE / n
    i, j = int((x - G0 - sx * SIZE) // t), int((z - G0 - sz * SIZE) // t)
    key = (sx, sz, i, j)
    if key not in tiles: tiles[key] = np.asarray(Image.open(os.path.join(ORTHO, '%d_%d_%d_%d.jpg' % key)).convert('RGB'))
    im = tiles[key]; px = im.shape[0]
    return im[min(px - 1, int((z - G0 - sz * SIZE - j * t) / t * px)), min(px - 1, int((x - G0 - sx * SIZE - i * t) / t * px))]

def bake(X0, Z0, X1, Z1, gravel_of, out, dry):
    W, H = int((X1 - X0) / RES), int((Z1 - Z0) / RES)
    gravel = gravel_of(X0, Z0, W, H)
    far = distance_transform_edt(~gravel) * RES > BAND + 1
    pic = np.zeros((H, W, 3), np.float32)
    for r in range(H):
        for c in range(W):
            if not far[r, c]: pic[r, c] = pixel(X0 + (c + 0.5) * RES, Z0 + (r + 0.5) * RES)
    near = distance_transform_edt(gravel, return_distances=False, return_indices=True)
    pic = pic[near[0], near[1]]
    pic = np.stack([gaussian_filter(pic[..., k], 0.6) for k in range(3)], -1)
    pic[far] = pic[~far & ~gravel].mean(0)
    im = Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8))
    print(out, im.size, 'dots;', int(gravel.sum()), 'of them filled in from the ground beside;', int((~far).sum()), 'read')
    im.save(dry if dry else os.path.join(ROOT, 'public/data', out), quality=85)

# the stage: its gravel with 0.6 m past its edge
def stage_gravel(X0, Z0, W, H):
    gravel = np.zeros((H, W), bool)
    for q in range(N * 4 - 3):
        i = q // 4; f = (q % 4) / 4; j = min(N - 1, i + 1)
        c = P[i] * (1 - f) + P[j] * f; n = NR[i] * (1 - f) + NR[j] * f; hw = HW[i] * (1 - f) + HW[j] * f + 0.6
        for d in np.arange(-hw, hw + 1e-9, 0.2):
            x, z = c + n * d; cc, rr = int((x - X0) / RES), int((z - Z0) / RES)
            if 0 <= rr < H and 0 <= cc < W: gravel[rr, cc] = True
    return gravel

# the drag strip: the runway (src/world/lennujaam.js RW, RH) and the strip's frame on it (src/race/dragstrip.js D)
RW_O = np.array([-1231.9, 11083.2]); RW_U = np.array([558.3 + 1231.9, 10962.2 - 11083.2]); RW_U /= np.linalg.norm(RW_U)
RH, S_LINE, QUARTER = 15.5, 1110, 402.336
D_O = RW_O + RW_U * S_LINE; D_U = -RW_U; D_V = np.array([-D_U[1], D_U[0]])
DRAG_D0, DRAG_D1, DRAG_W = -150.0, QUARTER + 250, RH + BAND + 2
def runway(X0, Z0, W, H):
    xs = X0 + (np.arange(W) + 0.5) * RES; zs = Z0 + (np.arange(H) + 0.5) * RES
    X, Z = np.meshgrid(xs, zs)
    w = (X - D_O[0]) * D_V[0] + (Z - D_O[1]) * D_V[1]
    d = (X - D_O[0]) * D_U[0] + (Z - D_O[1]) * D_U[1]
    return (np.abs(w) < RH + 0.6) | (d < DRAG_D0) | (d > DRAG_D1) | (np.abs(w) > DRAG_W)

dry = sys.argv[sys.argv.index('--dry') + 1:] if '--dry' in sys.argv else [None, None]
bake(2362.0, 300.0, 2932.0, 728.0, stage_gravel, 'raadi-grass.jpg', dry[0])     # (under a megapixel: read on the page once, never sent to the card)
corners = np.array([D_O + D_U * d + D_V * w for d in (DRAG_D0, DRAG_D1) for w in (-DRAG_W, DRAG_W)])
lo, hi = np.floor(corners.min(0)), np.ceil(corners.max(0))
print('drag frame', lo, hi)
bake(lo[0], lo[1], hi[0], hi[1], runway, 'drag-grass.jpg', dry[1])
