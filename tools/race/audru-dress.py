#!/usr/bin/env python3
"""The Audru circuit's painted edge: its white edge lines and its blue and white kerbs, read off the air photo.

  python3 tools/race/audru-dress.py <mosaic.npy>     -> src/world/prn/audru-dress.json

The mosaic is the Land Board's air photo (WMS fotokaart, layer EESTIFOTO) of world x -352..416, z -232..664 at
0.125 m a pixel (Pärnu's frame: x = E - 526300, z = 6473800 - N), as a numpy array of rows from the north.
For every point of the lap (src/race/audru.json, 2 m apart) and both sides, the photo is read across the track:
where the asphalt ends, the white line just inside that, and a band of blue and white wider than a line (a kerb).
Runs of kerb shorter than 8 m and lines shorter than 10 m are dropped; link roads' mouths are gaps.
"""
import json, sys, os
import numpy as np

X0, Z0, RES = -352.0, -232.0, 0.125
HERE = os.path.dirname(os.path.abspath(__file__))
m = np.load(sys.argv[1]).astype(np.int16)
H, W = m.shape[:2]
lap = json.load(open(os.path.join(HERE, '../../src/race/audru.json')))
P = np.array(lap['pts'], float)[:, :2]
N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
T /= np.linalg.norm(T, axis=1)[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)          # one side's normal; the other is its opposite

def px(x, z):
    c = np.clip(((x - X0) / RES).astype(int), 0, W - 1); r = np.clip(((z - Z0) / RES).astype(int), 0, H - 1)
    return m[r, c]

D = np.arange(1.5, 15.0, 0.125)
ALONG = np.array([-0.5, -0.25, 0, 0.25, 0.5])

def profile(i, s):
    # the photo across the track from the lap line outward, each sample the middle one of five along the track
    q = P[i][None, None, :] + (s * NL[i])[None, None, :] * D[:, None, None] + T[i][None, None, :] * ALONG[None, :, None]
    c = px(q[..., 0], q[..., 1])                 # (D, 5, 3)
    return np.median(c, axis=1)

def classify(c):
    # (the photo's asphalt is a little yellow, its blue lower than its red by some 24: paint is told from it by that
    # tint going, grass by red over green)
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    lum = (r + g + b) / 3
    base = np.median(lum[:16]); tint = np.median((b - r)[:16])
    grass = ((r - g) > 7) & ((r - b) > 30)
    white = (~grass) & (lum - base > 28)
    blue = (~grass) & (~white) & ((b - r) - tint > 12) & (lum > base - 25)
    asphalt = (~grass) & (~blue) & (~white)
    return grass, blue, white, asphalt, lum

out = {s: {'edge': np.full(N, np.nan), 'line': np.full(N, np.nan), 'k0': np.full(N, np.nan), 'k1': np.full(N, np.nan), 'blue': np.zeros(N, bool)} for s in (1, -1)}
for s in (1, -1):
    o = out[s]
    for i in range(N):
        grass, blue, white, asphalt, lum = classify(profile(i, s))
        # the asphalt's end: the first place from which the next 1.5 m is mostly grass
        e = -1
        for k in range(len(D) - 12):
            if grass[k:k + 12].mean() > 0.75: e = k; break
        if e < 0: continue
        o['edge'][i] = D[e]
        # the band of paint nearest the asphalt's end (a strip of dark dirt often lies between the two): from
        # half a metre past the end back over 3 m, the first paint met, then on inward while it lasts (one gap let by)
        paint = white | blue
        k1 = -1
        for k in range(min(e + 4, len(D) - 1), max(e - 24, 0), -1):
            if paint[k]: k1 = k + 1; break
        if k1 < 0: continue
        k0 = k1 - 1
        while k0 - 1 >= 0 and (paint[k0 - 1] or (k0 - 2 >= 0 and paint[k0 - 2])): k0 -= 1
        o['k0'][i], o['k1'][i] = D[k0], D[k1 - 1] + 0.125
        o['blue'][i] = bool(blue[k0:k1].sum() >= 1)
        o['line'][i] = (D[k0] + D[k1 - 1]) / 2 + 0.06 if k1 - k0 <= 3 else D[k0] + 0.08

def runs(mask, least):
    # the stretches of True round the closed lap, as (first index, count)
    n = len(mask)
    if mask.all(): return [(0, n)]
    k = int(np.argmin(mask)); res = []; j = 0
    while j < n:
        if mask[(k + j) % n]:
            a = j
            while j < n and mask[(k + j) % n]: j += 1
            if j - a >= least: res.append(((k + a) % n, j - a))
        else: j += 1
    return res

def medfilt(a, w):
    b = a.copy(); n = len(a)
    for i in range(n):
        v = a[[(i + d) % n for d in range(-w, w + 1)]]
        v = v[~np.isnan(v)]
        b[i] = np.median(v) if len(v) > w else np.nan
    return b

res = {'lines': [], 'kerbs': []}
for s in (1, -1):
    o = out[s]
    width = o['k1'] - o['k0']
    wide = np.nan_to_num(width) >= 0.5
    # a kerb: wide paint over most of 12 m, with blue in it somewhere near (a white line alone is narrow and never blue)
    kerb = np.zeros(N, bool)
    for i in range(N):
        w = [(i + d) % N for d in range(-3, 4)]
        kerb[i] = wide[w].mean() >= 0.55 and o['blue'][w].sum() >= 2
    for a, n in runs(kerb, 4):
        idx = [(a + d) % N for d in range(n)]
        k0 = medfilt(o['k0'], 3)[idx]; k1 = medfilt(o['k1'], 3)[idx]
        ok = ~np.isnan(k0) & ~np.isnan(k1)
        if ok.sum() < 4: continue
        w = float(np.clip(np.nanmedian(k1 - k0), 0.7, 1.6))
        pts = []
        for j, i in enumerate(idx):
            if not ok[j]: continue
            d0 = k1[j] - w                      # the kerb's inner edge: its outer edge (the grass) less its width
            q = P[i] + s * NL[i] * d0
            pts.append([round(float(q[0]), 2), round(float(q[1]), 2), round(float(s * NL[i][0]), 3), round(float(s * NL[i][1]), 3)])
        res['kerbs'].append({'w': round(w, 2), 'pts': pts})
    # the white line where there is paint and no kerb
    line = medfilt(o['line'], 4)
    has = ~np.isnan(line) & ~kerb
    for a, n in runs(has, 5):
        idx = [(a + d) % N for d in range(n)]
        pts = []
        for i in idx:
            q = P[i] + s * NL[i] * line[i]
            pts.append([round(float(q[0]), 2), round(float(q[1]), 2)])
        res['lines'].append(pts)

dst = os.path.join(HERE, '../../src/world/prn/audru-dress.json')
os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(res, open(dst, 'w'), separators=(',', ':'))
print('kerbs', len(res['kerbs']), 'm', sum(len(k['pts']) for k in res['kerbs']) * 2, '· lines', len(res['lines']), 'm', sum(len(l) for l in res['lines']) * 2, '·', os.path.getsize(dst) // 1024, 'KB')
