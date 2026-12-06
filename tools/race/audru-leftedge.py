#!/usr/bin/env python3
"""Stretches of the Audru lap's edges laid on the air photo's own white line (Martin 6 Dec 2026, on drone views of
the game: "small imperfections of the white line and/or halo before the last corner on the left and after the last corner
on the left (before approaching finish line)"; and "have a look at the inside line of the first corner ... review the
original aerophoto white line on the ground and adjust the race track edge accordingly").

  1. The inside of the first hairpin's way in (lap points 118 to 145): the photo's white line swings in an S, up to 1.1 m
     inside the lap's edge at 133 to 135, before it meets the kerb at 140; the edge ran straight over the grass there.
  2. The straight before the last corner (1360 to 1441): audru-edgefix.py's fitted curve over the link road's mouth left the
     edge up to 0.35 m inside the photo's line (its line showed beside the game's) and kinked 0.15 m either way at its ends.
     The right edge's own fitted curve over the link road's mouth there (1404 to 1424) bent 0.4 m at its start: smoothed
     into the photo's line before it.
  3. The run to the line after the link road's mouth (1486 to 1566): where audru-edgefix.py's tarmac edge joined the lap's
     own edge it stepped 0.2 m in and out.

On each stretch the inner side of the photo's paint (the step from tarmac up to white, a line's or a kerb's) is read across
the edge every lap point, followed along from the last reading (it moves at most 0.35 m from one point to the next); where
nothing is read (a link road's mouth, a kerb's soft start) the edge is joined across, then the whole is smoothed as one
curve (a cubic fitted over WIN points) and eased into the lap's edge over the last RAMP points at either end. The other
edge stays; the lap's middle is put half way between, as audru-edgefix.py does. The grass blades beside the left edge
(vergeL in src/world/prn/audru-dress.json) keep their far side.

  python3 tools/race/audru-leftedge.py <mosaic.npy> [check]

Run after audru-edgefix.py, before audru-dress.py (then the rest of the order in the circuit's notes: audru-walls.py,
audru-hand.py, audru-pitend.py, audru-ground.py, pace-geometric.mjs audru). Running it again moves the edge by a few cm at
most: it reads the photo afresh from where the edge now is.
"""
import gzip
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.signal import savgol_filter
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LAPF = os.path.join(ROOT, 'src/race/audru.json')
DRESS = os.path.join(ROOT, 'src/world/prn/audru-dress.json')
MX0, MZ0, MPX = -352.0, -232.0, 0.125
# side (1 the left, "L" as the other audru tools and audru.js have it; -1 the right), first and last lap point, the points
# read as nothing (no paint, a mouth, a kerb's soft start), points held where they are, WIN, RAMP
STRETCHES = [
    (1, 118, 145, range(138, 141), range(141, 146), 7, 4),
    (1, 1360, 1441, (), (), 15, 4),
    (-1, 1376, 1432, range(1397, 1426), range(1426, 1433), 21, 4),
    (1, 1486, 1566, range(1510, 1523), (), 31, 10),
]
STEP_MIN = 2.5                             # grey levels per 3 cm: a weaker step is no paint's side
FOLLOW = 0.35                              # m the paint's side may move from one lap point to the next

mos = sys.argv[1]
CHECK = len(sys.argv) > 2 and sys.argv[2] == 'check'
lap = json.load(open(LAPF))
P, HW = np.array(lap['pts'], float), np.array(lap['hw'], float)
N = len(P)


def normals(P):
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    return np.stack([t[:, 1], -t[:, 0]], 1)


NRM = normals(P)
cross = lambda p, q: p[0] * q[1] - p[1] * q[0]
E = {1: P + NRM * HW[:, None], -1: P - NRM * HW[:, None]}
before = {s: E[s].copy() for s in E}
M = np.load(mos, mmap_mode='r')
u = np.arange(-1.6, 1.6001, 1 / 32)

for SIDE, a, b, none, hold, win, ramp in STRETCHES:
    ii = np.arange(a, b + 1)
    X = E[SIDE][ii, 0, None] + NRM[ii, 0, None] * SIDE * u
    Z = E[SIDE][ii, 1, None] + NRM[ii, 1, None] * SIDE * u
    r, c = (Z - MZ0) / MPX - 0.5, (X - MX0) / MPX - 0.5
    sub = M[int(r.min()) - 2:int(r.max()) + 3, int(c.min()) - 2:int(c.max()) + 3]
    r0, c0 = int(r.min()) - 2, int(c.min()) - 2
    g = np.mean([ndimage.map_coordinates(np.asarray(sub[..., ch], float), [(r - r0).ravel(), (c - c0).ravel()], order=1)
                 for ch in range(3)], 0).reshape(X.shape)
    step = np.gradient(ndimage.gaussian_filter1d(g, 1.5, axis=1), axis=1)      # (outward: tarmac up to paint)
    off, ok, prev = np.zeros(len(ii)), np.zeros(len(ii), bool), 0.0
    for j, i in enumerate(ii):
        if i in hold:
            off[j], ok[j] = 0.0, True
            continue
        k = int(np.argmax(np.where(np.abs(u - prev) <= FOLLOW, step[j], -1e9)))
        if i in none or step[j, k] < STEP_MIN:
            continue
        off[j], ok[j] = u[k], True
        prev = 0.7 * u[k] + 0.3 * prev
    off = np.interp(np.arange(len(ii)), np.nonzero(ok)[0], off[ok])
    off = ndimage.median_filter(off, 5, mode='nearest')
    T = E[SIDE][ii] + NRM[ii] * SIDE * off[:, None]
    T = savgol_filter(T, win, 3, axis=0, mode='interp')
    w = np.clip(np.minimum(ii - a, b - ii) / ramp, 0, 1)
    w = (w * w * (3 - 2 * w))[:, None]
    E[SIDE][ii] = E[SIDE][ii] * (1 - w) + T * w
    mv = np.einsum('ij,ij->i', E[SIDE][ii] - before[SIDE][ii], NRM[ii] * SIDE)
    print(f'{"left" if SIDE == 1 else "right"} {a}-{b}: edge moved ' + ' '.join(f'{i}:{m:+.2f}' for i, m in zip(ii[::3], mv[::3])))

P2 = (E[1] + E[-1]) / 2
HW2 = np.hypot(*(E[1] - E[-1]).T) / 2
seg = np.hypot(*(np.roll(P2, -1, 0) - P2).T)
print(f'spacing {seg.min():.2f} to {seg.max():.2f} m; half width {HW2.min():.2f} to {HW2.max():.2f}')
N2 = normals(P2)
# (how far the left edge bends from a straight line through its neighbours 5 points either way, before and after)
for SIDE, a, b, *_ in STRETCHES:
    for name, L in (('before', before[SIDE]), ('after', P2 + N2 * SIDE * HW2[:, None])):
        dv = [abs(cross(L[i + 5] - L[i - 5], L[i] - L[i - 5])) / np.hypot(*(L[i + 5] - L[i - 5])) for i in range(a, b + 1)]
        jerk = np.abs(np.diff(dv, 2)).max()
        print(f'  {SIDE:+d} {a}-{b} {name}: bend jumps by at most {jerk * 100:.1f} cm from point to point')

dress = json.load(open(DRESS))
for SIDE, key in ((1, 'vergeL'), (-1, 'vergeR')):
    mv = np.einsum('ij,ij->i', P2 + N2 * SIDE * HW2[:, None] - before[SIDE], N2 * SIDE)
    V = np.array([v or 0 for v in dress[key]], float)
    ch = (np.abs(mv) > 0.02) & (V > 0)
    V[ch] = np.maximum(0.0, V[ch] - mv[ch])
    dress[key] = [round(float(v), 1) if (o or 0) or v else o for v, o in zip(V, dress[key])]
if not CHECK:
    json.dump(dress, open(DRESS, 'w'), separators=(',', ':'))
    lap['pts'] = [[round(float(x), 2), round(float(z), 2)] for x, z in P2]
    lap['hw'] = [round(float(v), 2) for v in HW2]
    open(LAPF, 'w').write(json.dumps(lap, separators=(',', ':')))
    print('written', LAPF)

# ---- the map's surface: where the edge came in (the hairpin's S), the strip it left is grass again (1 m cells; one is paved
# when its middle is within REACH of the edge, as audru-ground.py paves them, which runs after this)
REACH = 0.9
OUT = os.path.join(ROOT, 'public/data/prn')
meta = json.load(open(f'{OUT}/meta.json'))
HN, SN, SIZE, G0 = meta['height']['n'], meta['surface']['n'], meta['sector']['size'], meta['sector']['grid0']
SIDE = 1
after = P2 + N2 * HW2[:, None]
before = before[1]
came_in = np.nonzero(np.einsum('ij,ij->i', after - before, N2) < -0.3)[0]
turned = 0
if len(came_in):
    a, b = came_in.min() - 2, came_in.max() + 2
    Is = np.arange(a, b, 0.1)
    i0, f = np.floor(Is).astype(int), (Is - np.floor(Is))[:, None]
    Cn, Co = after[i0] * (1 - f) + after[i0 + 1] * f, before[i0] * (1 - f) + before[i0 + 1] * f
    Nn = N2[i0] * (1 - f) + N2[i0 + 1] * f
    tree = cKDTree(Cn)
    x0, z0 = np.minimum(Cn.min(0), Co.min(0)) - 3
    x1, z1 = np.maximum(Cn.max(0), Co.max(0)) + 3
    for sx in range(int(np.floor((x0 - G0) / SIZE)), int(np.floor((x1 - G0) / SIZE)) + 1):
        for sz in range(int(np.floor((z0 - G0) / SIZE)), int(np.floor((z1 - G0) / SIZE)) + 1):
            fn = f'{OUT}/sec/{sx}_{sz}.kvs'
            raw = gzip.open(fn).read()
            o = 32 + HN * HN * 2
            S = np.frombuffer(raw, 'uint8', SN * SN, o).reshape(SN, SN).copy()
            bx, bz = G0 + sx * SIZE, G0 + sz * SIZE
            cx, cz = np.meshgrid(bx + np.arange(SN) + 0.5, bz + np.arange(SN) + 0.5)
            box = (cx > x0) & (cx < x1) & (cz > z0) & (cz < z1)
            q = np.stack([cx[box], cz[box]], 1)
            dist, k = tree.query(q)
            e_new = np.einsum('ij,ij->i', q - Cn[k], Nn[k] * SIDE)          # (m past the new edge)
            e_old = np.einsum('ij,ij->i', q - Co[k], Nn[k] * SIDE)          # (... and past the old one)
            cells = S[box]
            flip = (dist < 3) & (e_new > REACH) & (e_old < REACH + 0.3) & (cells == 1)
            turned += int(flip.sum())
            cells[flip] = 0
            S[box] = cells
            if flip.any() and not CHECK:
                open(fn, 'wb').write(gzip.compress(raw[:o] + S.tobytes() + raw[o + SN * SN:], 6))
print(f'surface: {turned} cells of 1 m2 beside the edge that came in become grass')
