#!/usr/bin/env python3
"""The Audru circuit's walls from the Land Board's low-flight lidar (2024): the pit wall and the tyre walls.

  python3 tools/race/audru-walls.py <mosaic.npy> <tile.laz> [<tile.laz> ...]   -> "walls" in src/world/prn/audru-dress.json

Tiles: the 1 km sheets 473526, 473525, 474526, 474525 (lidar_laz_tava, 2024 madal). The mosaic is the air photo
tools/race/audru-dress.py reads. Points 0.3 to 1.9 m over the ground with nothing tall near them are laid along the
lap (the nearest lap point and the distance out from it); where they gather at one distance over 16 m or more of
lap, that is a wall. Only the ones the photo shows dark are kept (the pit wall and the black tyre walls); the pale
ones are fences, banks' edges or bushes that the lidar alone cannot tell apart (they wait for photos).
"""
import json, os, sys
import numpy as np, laspy
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

E0, N0 = 526300, 6473800
X0, X1, Z0, Z1, RES = -352, 416, -232, 664, 0.5
HERE = os.path.dirname(os.path.abspath(__file__))
W = int((X1 - X0) / RES); H = int((Z1 - Z0) / RES)
pts = []
for f in sys.argv[2:]:
    las = laspy.read(f)
    x = np.asarray(las.x) - E0; z = N0 - np.asarray(las.y)
    k = (x >= X0) & (x < X1) & (z >= Z0) & (z < Z1)
    if k.any(): pts.append(np.stack([x[k], z[k], np.asarray(las.z)[k], np.asarray(las.classification)[k]], 1).astype(np.float32))
P = np.concatenate(pts)
ci = ((P[:, 0] - X0) / RES).astype(int); ri = ((P[:, 1] - Z0) / RES).astype(int)
# the ground under everything: the lowest ground point of each half metre, holes filled, smoothed
gmin = np.full((H, W), np.inf, np.float32)
gr = P[:, 3] == 2
np.minimum.at(gmin, (ri[gr], ci[gr]), P[gr, 2])
g = np.where(np.isfinite(gmin), gmin, np.nan)
g = g[tuple(ndi.distance_transform_edt(np.isnan(g), return_distances=False, return_indices=True))]
g = ndi.uniform_filter(ndi.minimum_filter(g, size=5), size=5)
hag = P[:, 2] - g[ri, ci]
nt = np.zeros((H, W), np.int32); tall = hag >= 2.3
np.add.at(nt, (ri[tall], ci[tall]), 1)
keep = (~gr) & (hag > 0.3) & (hag < 1.9) & ~ndi.binary_dilation(nt > 0, iterations=3)[ri, ci]
Q = P[keep][:, :2].astype(float); QH = hag[keep]

lap = json.load(open(os.path.join(HERE, '../../src/race/audru.json')))
L = np.array(lap['pts'], float)[:, :2]; N = len(L)
T = np.roll(L, -1, 0) - np.roll(L, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)
_, i = cKDTree(L).query(Q)
off = np.einsum('ij,ij->i', Q - L[i], NL[i])
ok = (np.abs(off) < 36) & (np.abs(off) > 4)       # (farther out the lidar's low things are fences and yard clutter)
i, off, QH = i[ok], off[ok], QH[ok]
BINS = np.arange(-45, 45.01, 0.5)
hist = np.zeros((N, len(BINS) - 1), np.int32); top = np.zeros(hist.shape, np.float32)
bi = np.clip(((off + 45) / 0.5).astype(int), 0, hist.shape[1] - 1)
np.add.at(hist, (i, bi), 1); np.maximum.at(top, (i, bi), QH)
sm = hist + np.roll(hist, 1, 0) + np.roll(hist, -1, 0)
peak = (sm >= 4) & (sm >= np.roll(sm, 1, 1)) & (sm >= np.roll(sm, -1, 1))
lab, n = ndi.label(peak | np.roll(peak, 1, 1), structure=np.ones((3, 3)))
m = np.load(sys.argv[1])
walls = []
for k in range(1, n + 1):
    rr, cc = np.nonzero(lab == k)
    if rr.max() - rr.min() < 8 or len(set(rr)) < (rr.max() - rr.min() + 1) * 0.6: continue
    q, hs = [], []
    for r in range(rr.min(), rr.max() + 1):
        c = cc[rr == r]
        if not len(c) or c.max() - c.min() > 6: continue
        q.append(L[r] + NL[r] * (BINS[int(np.median(c))] + 0.25)); hs.append(top[r, c].max())
    if len(q) < 10: continue
    q = np.array(q)
    # (a little smoothing along the wall: the half metre bins leave steps)
    s = q.copy(); s[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    px = np.clip(((s[:, 0] - X0) / 0.125).astype(int), 0, m.shape[1] - 1); pz = np.clip(((s[:, 1] - Z0) / 0.125).astype(int), 0, m.shape[0] - 1)
    if np.median(m[pz, px].mean(1)) >= 85: continue           # pale on the photo: not told apart, left out
    pit = 195 < np.median(s[:, 1] - s[:, 0]) < 290 and -230 < np.median(s[:, 0]) < 90 and len(s) > 12     # along the pit straight
    walls.append({'k': 'p' if pit else 't', 'h': 1.0 if pit else round(float(np.clip(np.median(hs), 0.8, 1.3)), 2), 'pts': [[round(float(a), 2), round(float(b), 2)] for a, b in s]})
dst = os.path.join(HERE, '../../src/world/prn/audru-dress.json')
d = json.load(open(dst)); d['walls'] = walls
json.dump(d, open(dst, 'w'), separators=(',', ':'))
print(len(walls), 'walls', [(w['k'], len(w['pts']) * 2, w['h']) for w in walls], os.path.getsize(dst) // 1024, 'KB')
