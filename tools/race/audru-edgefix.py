#!/usr/bin/env python3
"""Two stretches of the Audru lap's edges put straight by hand (Martin 5 Dec 2026, on drone views of the game: "before last
corner left hand side white line not straight (and halo too)" and "before start line the white line on the left comes
into the track for some bit").

tools/race/build-audru.py follows each side's white line through the photo and puts the lap's middle half way between
them. Where a link road meets the track on one side, that side's search leans into the road's mouth, and the middle
leans with it: the other side's edge, a lap's half width away, kinks too.

  1. The straight before the last corner (lap points 1395 to 1430): the right side leaned into the mouth of the link road
     at 1405 to 1422 and pulled the left edge in by up to 0.7 m. Both edges are laid on a smooth curve fitted to the
     edge on either side of the bend (15 lap points each way).
  2. The pit straight before the line (1526 to 1576): the left edge ran on a painted line 1.2 m inside the tarmac's edge
     and stepped out 1.5 m to the tarmac's edge 10 m before the line. It now runs on the tarmac's edge all the way, as it
     does from there on, read off the photo (the step from dark tarmac to the light, warm grass), smoothed.
The grass's blades beside a moved edge (vergeL/R in src/world/prn/audru-dress.json) keep their far side.

  python3 tools/race/audru-edgefix.py <mosaic.npy> [check]

Run after build-audru.py (which writes the lap afresh), then audru-dress.py, audru-walls.py, audru-pitexit.py and
pace-geometric.mjs audru, as after any change of the lap. The number of lap points and their spacing stay.
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LAPF = os.path.join(ROOT, 'src/race/audru.json')
MX0, MZ0, MPX = -352.0, -232.0, 0.125
BRIDGE = [(1, 1402, 1421), (-1, 1404, 1424)]           # side, first and last lap point laid on the fitted curve
TO_TARMAC = (1, 1524, 1584)                           # side, lap points that follow the tarmac's edge
FIT = 15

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
E = {1: P + NRM * HW[:, None], -1: P - NRM * HW[:, None]}
before = {s: E[s].copy() for s in E}

# ---- 1. across the mouth: both edges on a curve fitted to each side's edge beyond it
for s, a, b in BRIDGE:
    ref = np.r_[a - FIT:a, b + 1:b + 1 + FIT]
    c = P[a] ; d = P[b] - P[a]
    d /= np.hypot(*d)
    nn = np.array([-d[1], d[0]])
    along, lat = (E[s][ref] - c) @ d, (E[s][ref] - c) @ nn
    k = np.polyfit(along, lat, 3)
    ins = np.arange(a, b + 1)
    al = (E[s][ins] - c) @ d
    E[s][ins] = c + d * al[:, None] + nn * np.polyval(k, al)[:, None]

# ---- 2. the pit straight's left edge on the tarmac's edge
M = np.load(mos, mmap_mode='r')
s, a, b = TO_TARMAC
ins = np.arange(a, b + 1)
u = np.arange(-1.0, 2.0, 0.0625)
X = E[s][ins, 0, None] + NRM[ins, 0, None] * s * u
Z = E[s][ins, 1, None] + NRM[ins, 1, None] * s * u
I = np.asarray(M[((Z - MZ0) / MPX).astype(int), ((X - MX0) / MPX).astype(int)]).astype(float)[..., :3]
L = ndimage.gaussian_filter(I.mean(-1), (1.5, 1.5))
warm = ndimage.gaussian_filter(I[..., 0] - I[..., 2], (1.5, 1.5))
g = np.gradient(L, axis=1) + 1.5 * np.gradient(warm, axis=1)
off = u[g.argmax(1)]
off = ndimage.median_filter(off, 9, mode='nearest')
off = ndimage.gaussian_filter1d(off, 3, mode="nearest")
w = np.clip(np.minimum(ins - a, b - ins) / 4.0, 0, 1)
moved = E[s][ins] + NRM[ins] * s * (off * w)[:, None]
# (the tarmac's edge of a straight is a smooth line: a curve fitted to the edge read off the photo along the straight and
# to the lap's own edge past the line, where the two agree; the grid's paint near the line reads as a bulge)
ref_i = np.r_[ins[6:-20], np.arange(b + 1, b + 12) % N]
ref_p = np.r_[moved[6:-20], E[s][np.arange(b + 1, b + 12) % N]]
wt = np.r_[np.ones(len(ins[6:-20])), np.full(11, 3.0)]
c0 = E[s][a]
d = E[s][(b + 11) % N] - c0
d /= np.hypot(*d)
nn = np.array([-d[1], d[0]])
k = np.polyfit((ref_p - c0) @ d, (ref_p - c0) @ nn, 2, w=wt)
al = (moved - c0) @ d
fit = c0 + d * al[:, None] + nn * np.polyval(k, al)[:, None]
wf = np.clip((ins - a - 2) / 4.0, 0, 1)[:, None]
E[s][ins] = moved * (1 - wf) + fit * wf
print('pit straight left edge moved out by ' + ' '.join(f'{i}:{o * ww:+.2f}' for i, o, ww in zip(ins[::2], off[::2], w[::2])))

for s in (1, -1):
    dm = np.hypot(*(E[s] - before[s]).T)
    print(f'side {s:+d}: {int((dm > 0.02).sum())} lap points moved, most {dm.max():.2f} m at {int(dm.argmax())}')
P2 = (E[1] + E[-1]) / 2
HW2 = np.hypot(*(E[1] - E[-1]).T) / 2
# (the middle line's own spacing barely changes: a few cm here and there)
seg = np.hypot(*(np.roll(P2, -1, 0) - P2).T)
print(f'spacing {seg.min():.2f} to {seg.max():.2f} m; half width {HW2.min():.2f} to {HW2.max():.2f}')
# (the grass's blades reach as far past the edge as before from where the edge was: src/world/prn/audru-dress.json)
DRESS = os.path.join(ROOT, 'src/world/prn/audru-dress.json')
dress = json.load(open(DRESS))
N2 = normals(P2)
for s, key in ((1, 'vergeL'), (-1, 'vergeR')):
    mv = np.einsum('ij,ij->i', E[s] - before[s], N2 * s)
    V = np.array([v or 0 for v in dress[key]], float)
    ch = (np.abs(mv) > 0.02) & (V > 0)
    V[ch] = np.maximum(0.0, V[ch] - mv[ch])
    dress[key] = [round(float(v), 1) if (o or 0) or v else o for v, o in zip(V, dress[key])]
if not CHECK:
    json.dump(dress, open(DRESS, 'w'), separators=(',', ':'))
    lap['pts'] = [[round(float(x), 2), round(float(z), 2)] for x, z in P2]
    lap['hw'] = [round(float(v), 2) for v in HW2]
    txt = json.dumps(lap, separators=(',', ':'))
    open(LAPF, 'w').write(txt)
    print('written', LAPF)
