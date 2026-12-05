#!/usr/bin/env python3
"""The Audru circuit's walls: where the air photo shows a thin black line and the 2024 lidar finds something low there.

  python3 tools/race/audru-walls.py <mosaic.npy> <tile.laz> [<tile.laz> ...]   -> "walls" in src/world/prn/audru-dress.json
  (or one <points.npy> in place of the tiles: x, z, height, class of each point in the photo's box, as this script
  keeps them)

Tiles: the 1 km sheets 473526, 473525, 474526, 474525 (lidar_laz_tava, 2024 madal). The mosaic is the air photo
tools/race/audru-dress.py reads. Martin's 2024 oblique photos (5 Dec 2026) show what the black lines are: long
barriers of black conveyor belt on posts well back from the track, stacks of black tyres at the ends of the fast
parts, and a steel rail beside the start. So:
  - every thin black line of the photo within 90 m of the lap is followed along its middle (a skeleton), and kept
    when the lidar has low points (0.3 to 1.9 m over the ground) along at least half of it and no trees stand over it
    (a ditch or a shadow has none), or along a good part of a long one;
  - many lidar points a metre means stacked tyres ('t', as high as the lidar found them), few a belt ('b');
  - the one within 8 m of the track is the steel rail by the start line ('r');
  - the pit wall ('p') is read off the photo beside the lap's edge (Martin 5 Dec 2026: "make the start finish
    straight right hand side barrier also follow the nice smooth arc of that bend and the white line of it"; the
    wall first found from the lidar's points zigzagged from one half metre to the next). The photo shows the wall as a
    light foot and a black band behind it (the wall's and its fence's shadow) some 2 m past the edge line: where that
    band begins is read every half metre along the pit side, smoothed over some 12 m as a distance from the edge line
    (which is itself a smooth curve on the photo's white line), and the wall is laid there, as long as the band goes.
"""
import json, os, sys
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

E0, N0 = 526300, 6473800
X0, X1, Z0, Z1, RES = -352, 416, -232, 664, 0.5
HERE = os.path.dirname(os.path.abspath(__file__))
if sys.argv[2].endswith('.npy'):
    P = np.load(sys.argv[2])
else:
    import laspy
    pts = []
    for f in sys.argv[2:]:
        las = laspy.read(f)
        x = np.asarray(las.x) - E0; z = N0 - np.asarray(las.y)
        k = (x >= X0) & (x < X1) & (z >= Z0) & (z < Z1)
        if k.any(): pts.append(np.stack([x[k], z[k], np.asarray(las.z)[k], np.asarray(las.classification)[k]], 1).astype(np.float32))
    P = np.concatenate(pts)
W = int((X1 - X0) / RES); H = int((Z1 - Z0) / RES)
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
tallm = ndi.binary_dilation(nt > 0, iterations=3)
low = (~gr) & (hag > 0.3) & (hag < 1.9)
Q = P[low][:, :2].astype(float); QH = hag[low]; QT = cKDTree(Q)

lap = json.load(open(os.path.join(HERE, '../../src/race/audru.json')))
L = np.array(lap['pts'], float)[:, :2]; HW = np.array(lap['hw'], float); LT = cKDTree(L)
dst = os.path.join(HERE, '../../src/world/prn/audru-dress.json')
d = json.load(open(dst))

def pit_wall():
    full = np.load(sys.argv[1]); lumf = full.astype(np.float32).mean(-1)
    n = len(L); SUB = 4
    T = np.roll(L, -1, 0) - np.roll(L, 1, 0); T /= np.hypot(*T.T)[:, None]
    NL = np.stack([T[:, 1], -T[:, 0]], 1)
    a = np.arange(n * SUB) / SUB; i0 = a.astype(int); i1 = (i0 + 1) % n; f = (a - i0)[:, None]
    pc = L[i0] * (1 - f) + L[i1] * f; nn = NL[i0] * (1 - f) + NL[i1] * f; hw = HW[i0] * (1 - f[:, 0]) + HW[i1] * f[:, 0]
    ds = np.arange(-3.0, 4.0, 0.1); k0 = int(round((1.2 + 3.0) / 0.1))                    # the band is looked for from 1.2 m past the edge
    best = None
    for s in (1, -1):
        q = pc[:, None, :] + s * nn[:, None, :] * (hw[:, None] + ds[None, :])[:, :, None]
        v = ndi.map_coordinates(lumf, [(q[..., 1] - Z0) / 0.125, (q[..., 0] - X0) / 0.125], order=1, mode='nearest')
        dark = v < np.median(v[:, :20], axis=1)[:, None] - 55
        run = ndi.uniform_filter1d(dark.astype(np.float32), 5, axis=1, origin=-2) >= 0.8    # 4 of the next 5 (0.5 m)
        off = np.where(run[:, k0:].any(1), ds[k0 + np.argmax(run[:, k0:], axis=1)], np.nan)
        if best is None or np.isfinite(off).sum() > np.isfinite(best[1]).sum(): best = (s, off)
    s, off = best
    has = np.isfinite(off)
    has = ndi.binary_opening(ndi.binary_closing(np.concatenate([has[-80:], has, has[:80]]), np.ones(31)), np.ones(61))[80:-80]    # gaps under 15 m closed, under 30 m of band is no wall
    # the longest run (the ring opened where there is no band)
    st = int(np.argmin(has)); idx = (st + np.arange(len(has))) % len(has); hh = has[idx]
    runs = []; j = 0
    while j < len(hh):
        if hh[j]:
            a0 = j
            while j < len(hh) and hh[j]: j += 1
            runs.append((a0, j))
        else: j += 1
    a0, a1 = max(runs, key=lambda r: r[1] - r[0]); rows = idx[a0:a1]
    v = off[rows]; w = np.isfinite(v).astype(float); v = np.where(w > 0, v, 0)
    g = lambda x: ndi.gaussian_filter1d(x, 24, mode='nearest')
    for it in range(4):
        sm = g(v * w) / np.maximum(g(w), 1e-6)
        w = np.where(np.abs(v - sm) > 0.35, 0, w)
    sm = g(v * w) / np.maximum(g(w), 1e-6) + 0.05                                        # (the wall's middle, just inside where its shadow begins)
    pts = (pc[rows] + s * nn[rows] * (hw[rows] + sm)[:, None])[::SUB]
    return [{'k': 'p', 'h': 1.0, 'pts': [[round(float(x), 2), round(float(z), 2)] for x, z in pts]}], float(np.median(sm))

pit, pit_off = pit_wall()
PT = cKDTree(np.concatenate([np.array(w['pts']) for w in pit])) if pit else None

# the photo's thin black lines, at 0.25 m
M = 0.25
m = np.load(sys.argv[1])[::2, ::2].astype(np.int16)
lum = m.mean(-1); sat = m.max(-1) - m.min(-1)
dark = (lum < 64) & (sat < 30)
wide = ndi.binary_dilation(ndi.binary_opening(dark, np.ones((13, 13))), iterations=6)      # over 3 m both ways: a building's shadow, water
thin = ndi.binary_closing(dark & ~wide, np.ones((3, 3)))
lab, n = ndi.label(thin, structure=np.ones((3, 3)))
walls = []
for k, sl in enumerate(ndi.find_objects(lab)):
    if np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) * M < 12: continue
    comp = lab[sl] == k + 1
    ys, xs = np.nonzero(skeletonize(comp))
    if len(ys) < 30: continue
    # the longest way along the skeleton: the farthest point from any point, then the farthest from that
    idx = {(y, x): i for i, (y, x) in enumerate(zip(ys, xs))}
    def bfs(s):
        dd = np.full(len(ys), -1); dd[s] = 0; prev = np.full(len(ys), -1); q = [s]
        for u in q:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    v = idx.get((ys[u] + dy, xs[u] + dx))
                    if v is not None and dd[v] < 0: dd[v] = dd[u] + 1; prev[v] = u; q.append(v)
        return dd, prev
    a = int(np.argmax(bfs(0)[0])); dd, prev = bfs(a); b = int(np.argmax(dd))
    path = [b]
    while path[-1] != a: path.append(prev[path[-1]])
    p = np.array([[(xs[i] + sl[1].start + 0.5) * M + X0, (ys[i] + sl[0].start + 0.5) * M + Z0] for i in path])
    seg = np.hypot(*np.diff(p, axis=0).T); ln = seg.sum()
    if ln < 12: continue
    s = np.concatenate([[0], np.cumsum(seg)]); t = np.linspace(0, ln, max(2, int(round(ln / 2)) + 1))
    p = np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
    dl, li = LT.query(p); off = float(np.median(dl - HW[li]))
    if np.median(dl) > 90 or off < 1.5: continue
    if PT is not None and np.median(PT.query(p)[0]) < 3: continue                       # the pit wall itself
    tm = tallm[np.clip(((p[:, 1] - Z0) / RES).astype(int), 0, H - 1), np.clip(((p[:, 0] - X0) / RES).astype(int), 0, W - 1)].mean()
    nb = QT.query_ball_point(p, 1.3)
    cnt = np.array([len(v) for v in nb]); cov = (cnt >= 2).mean(); width = comp.sum() * M * M / ln
    hs = np.array([np.percentile(QH[v], 90) for v in nb if len(v)])
    hh = float(np.median(hs)) if len(hs) else 0
    if tm >= 0.4 or not (cov >= 0.5 or (ln >= 40 and cov >= 0.15 and width <= 1.7 and hh >= 0.7)): continue
    # onto the lidar's own points where there are some (the photo's line is the thing and its shadow), then smoothed
    q = np.array([Q[v].mean(0) if len(v) >= 3 else p[i] for i, v in enumerate(nb)])
    q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    kind = 'r' if off < 8 else 't' if np.median(cnt) >= 8 else 'b'
    h = 0.8 if kind == 'r' else round(float(np.clip(hh, 0.8, 1.3)), 2) if kind == 't' else 1.0
    walls.append({'k': kind, 'h': h, 'pts': [[round(float(a_), 2), round(float(b_), 2)] for a_, b_ in q]})
d['walls'] = pit + walls
json.dump(d, open(dst, 'w'), separators=(',', ':'))
ln = lambda kk: int(sum(len(w['pts']) * 2 for w in d['walls'] if w['k'] == kk))
print('the pit wall', round(pit_off, 2), 'm past the edge line')
print(len(d['walls']), 'walls · pit', ln('p'), 'm · tyres', ln('t'), 'm · belt', ln('b'), 'm · rail', ln('r'), 'm ·', os.path.getsize(dst) // 1024, 'KB')
print([(w['k'], len(w['pts']) * 2) for w in walls])
