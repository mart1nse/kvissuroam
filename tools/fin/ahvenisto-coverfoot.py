#!/usr/bin/env python3
"""An even foot for the two covered tyre walls of Ahvenisto's first corner, in the map square's heights.

Martin, 26 Dec 2026, of the covers round the first right hander beside his recording: "the upper parts seem a bit wavy. in the
video the upper part moves more evenly onwards". Each cover stands on the ground, so its top goes as the ground goes; and
these two walls stand in the toe of a bank, where the 2 m grid has the bank's foot half a metre high at one node and none
of it at the next: a joint stood up to 20 cm off the line of its neighbours. Two metres nearer the road the same ground runs as even as the road.

Here the ground under each wall is brought to one even line, FOOT: read off that even ground, more the bank's own rise to the
wall, both evened along the wall. The nodes round it (from BACK m behind the covers' face to FRONT m before it) are the ones
that, read between them as the game reads them, lie nearest to that line and to the slope from it down to the verge, and as
near to what they were as that allows. No node of a cell the lap has a part of, or the BESIDE metres past its edges, is touched.

  python3 tools/fin/ahvenisto-coverfoot.py [check]        (a second)

After bake.py, ahvenisto-aprons.py and ahvenisto-drift-ground.py; a second run finds it even and changes nothing. The walls are COVERS in
src/world/hml/seen.js (`taut`): their lines are repeated here, and a new line there wants its FOOT anew (`measure` prints it, on a fresh bake).
"""
import gzip, json, os, struct, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d as even
from shapely import contains_xy
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
SQ = (1, 1)                       # the map square that has both
BESIDE = 1.5                      # m past the lap's edges whose ground stays
BACK, FRONT = 3.2, 2.4            # m behind the covers' face and before it that may move
GOOD = 0.02                       # m: a foot this near its line on average is even already
S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json')); L_, R_ = np.array(S['L']), np.array(S['R']); N = len(L_)


def past(m, d):
    """m metres along the lap, d past its left edge"""
    i = int(m // 2) % N; j = (i + 1) % N; f = m / 2 - m // 2; e = L_[i] + (L_[j] - L_[i]) * f; n = e - (R_[i] + (R_[j] - R_[i]) * f)
    return e + n / np.hypot(*n) * d


# the walls' faces, the road on the left hand of the way they are drawn
BEND = [(216.5, 10.5), (217, 10.62), (219, 11.45), (221, 12), (223, 12.13), (225, 11.5), (227, 10.63), (229, 9.7), (231, 8.85), (233, 8.2), (235, 7.4), (237, 6.8), (239, 6.2), (241, 5.95), (243, 5.58),
        (245, 5.3), (247, 5.2), (249, 5.05), (251, 4.98), (253, 4.9), (255, 4.88), (258, 4.8)]
WALLS = {'before the bridge': np.array([(148.5, 139.5), (148.7, 146), (149.5, 150.6), (151.07, 156.65), (151.9, 160.86), (153.26, 166.05), (154.25, 170.21), (154.81, 173.41), (155.75, 176.42), (156.38, 178.43), (157.36, 180.97)]),
         'round the bend': np.array([past(m, d + 0.45) for m, d in BEND])}
# the even line under each, every STEP metres from the wall's start (m, the game's heights)
STEP = 4.0
FOOT = {'before the bridge': [2.76, 2.63, 2.48, 2.4, 2.35, 2.24, 2.09, 1.92, 1.78, 1.7, 1.68, 1.68],
        'round the bend': [5.24, 5.52, 5.87, 6.16, 6.43, 6.72, 7.02, 7.34, 7.71, 8.08, 8.45, 8.8, 9.12, 9.4, 9.49]}

meta = json.load(open(f'{HML}/meta.json')); G0, SIZE = meta['sector']['grid0'], meta['sector']['size']; Q, OFF = meta['height']['scale'], meta['height']['offset']
f = f'{HML}/sec/{SQ[0]}_{SQ[1]}.kvs'
raw = bytearray(gzip.decompress(open(f, 'rb').read())); hn, sn = struct.unpack('<2I', raw[4:12]); res = SIZE / (hn - 1); ox, oz = G0 + SQ[0] * SIZE, G0 + SQ[1] * SIZE
Y0 = np.frombuffer(raw, '<u2', hn * hn, 32).reshape(hn, hn).astype(float) * Q + OFF
nx, nz = np.meshgrid(ox + np.arange(hn) * res, oz + np.arange(hn) * res)


def shares(x, z):
    """the four nodes a height is read from and what each has of it: node numbers (4 a point), shares"""
    u, v = (np.asarray(x) - ox) / res, (np.asarray(z) - oz) / res; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    return np.stack([j * hn + i, j * hn + i + 1, (j + 1) * hn + i, (j + 1) * hn + i + 1], -1), np.stack([(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b], -1)


def read(Y, x, z):
    n, w = shares(x, z); return (Y.ravel()[n] * w).sum(-1)


def stations(line, step=0.5):
    """points every half metre along a wall, and the way to the road there"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]; s = np.arange(0, d[-1] + 1e-6, step); at = lambda s: np.c_[np.interp(s, d, line[:, 0]), np.interp(s, d, line[:, 1])]
    t = at(np.minimum(s + 1, d[-1])) - at(np.maximum(s - 1, 0)); t /= np.hypot(*t.T)[:, None]
    return s, at(s), np.c_[-t[:, 1], t[:, 0]]


lap = unary_union([Polygon([L_[i], L_[(i + 1) % N], R_[(i + 1) % N], R_[i]]).buffer(0.02) for i in range(N)]).buffer(BESIDE)
fine = (np.arange((hn - 1) * 8) + 0.5) * res / 8; cx, cz = np.meshgrid(ox + fine, oz + fine)
near = contains_xy(lap, cx, cz).reshape(hn - 1, 8, hn - 1, 8).any((1, 3)); still = np.zeros((hn, hn), bool)
for a in (0, 1):
    for b in (0, 1): still[a:hn - 1 + a, b:hn - 1 + b] |= near
still[[0, -1]] = still[:, [0, -1]] = True

Y1 = Y0.copy()
for name, line in WALLS.items():
    s, p, n = stations(line); h = lambda Y, v: read(Y, *(p + n * v).T)
    if 'measure' in sys.argv[1:]:
        verge = even(h(Y0, 2), 3 / 0.5, mode='nearest'); rise = even(h(Y0, 0) - h(Y0, 2), 8 / 0.5, mode='nearest'); foot = verge + rise
        print(f'{name!r}:', np.round(np.interp(np.arange(0, s[-1] + STEP, STEP), s, foot), 2).tolist()); FOOT[name] = np.interp(np.arange(0, s[-1] + STEP, STEP), s, foot).tolist()
    k = np.arange(len(FOOT[name])) * STEP; foot = even(np.interp(s, k, FOOT[name]), 1.5 / 0.5, mode='nearest')
    off = np.abs(h(Y0, 0) - foot); print(f'  {name}: the ground off the line, mean / most: {off.mean() * 100:.0f} / {off.max() * 100:.0f} cm', end='')
    if off.mean() < GOOD: print(', even already'); continue
    # the nodes that may move, and what each reading of the ground there is to be
    d = np.hypot(nx[..., None] - p[:, 0], nz[..., None] - p[:, 1]); q = d.argmin(-1); v = (nx - p[q, 0]) * n[q, 0] + (nz - p[q, 1]) * n[q, 1]
    free = (d.min(-1) < max(BACK, FRONT)) & (v > -BACK) & (v < FRONT) & ~still; idx = np.full(hn * hn, -1); idx[np.nonzero(free.ravel())[0]] = np.arange(free.sum())
    verge = even(h(Y0, 2), 2 / 0.5, mode='nearest'); A, B = [], []
    for v_, want, w in [(-0.8, foot + 0.05, 1), (-0.4, foot + 0.02, 2), (0, foot, 6), (0.6, foot + (verge - foot) * 0.3, 2), (1.2, foot + (verge - foot) * 0.6, 2), (2, verge, 2)]:
        nn, ww = shares(*(p + n * v_).T)
        for r in range(len(s)):
            row = np.zeros(free.sum()); b = want[r]
            for c, g in zip(nn[r], ww[r]):
                if idx[c] >= 0: row[idx[c]] += g
                else: b -= g * Y0.ravel()[c]
            A.append(row * w); B.append(b * w)
    A = np.r_[np.array(A), np.eye(free.sum()) * 0.35]; B = np.r_[np.array(B), Y0[free] * 0.35]
    Y1[free] = np.round((np.linalg.lstsq(A, B, rcond=None)[0] - OFF) / Q) * Q + OFF
    off = np.abs(h(Y1, 0) - foot); print(f', now {off.mean() * 100:.1f} / {off.max() * 100:.1f}; {int(free.sum())} nodes moved, {np.abs(Y1 - Y0)[free].mean() * 100:.0f} cm on average, {np.abs(Y1 - Y0)[free].max() * 100:.0f} at most')
    if 'show' in sys.argv[1:]:
        for r in range(0, len(s), 4): print(f'  {s[r]:5.0f}', *(f'{read(Y1, *(p[r] + n[r] * v_)):6.2f}' for v_ in (4, 3, 2, 1, .5, 0, -.5, -1, -2, -3)))
assert (Y1[still] == Y0[still]).all()
if {'check', 'measure'} & set(sys.argv[1:]) or (Y1 == Y0).all(): sys.exit()
raw[32:32 + hn * hn * 2] = np.round((Y1 - OFF) / Q).astype('<u2').tobytes()
# the trees there go up and down with it (x, height, z first of six values each)
nv, nt = struct.unpack('<2I', raw[16:24]); at = 32 + hn * hn * 2 + sn * sn + meta['sdf']['n'] ** 2 + nv * 15
T = np.frombuffer(bytes(raw[at:at + nt * 24]), '<f4').reshape(nt, 6).copy(); up = read(Y1, T[:, 0], T[:, 2]) - read(Y0, T[:, 0], T[:, 2]); up[np.abs(up) < 0.03] = 0
T[:, 1] += up; raw[at:at + nt * 24] = T.tobytes(); open(f, 'wb').write(gzip.compress(bytes(raw), 6)); print(f'  square written, {int((up != 0).sum())} trees follow it')
