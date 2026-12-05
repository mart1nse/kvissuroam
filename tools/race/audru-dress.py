#!/usr/bin/env python3
"""What the air photo shows of the Audru circuit's surface, for src/world/prn/audru.js to lay on the lap's own edges.

  python3 tools/race/audru-dress.py <mosaic.npy>     -> src/world/prn/audru-dress.json (its "walls" are kept)

The mosaic is the Land Board's air photo (WMS fotokaart, layer EESTIFOTO) of world x -352..416, z -232..664 at
0.125 m a pixel (Pärnu's frame: x = E - 526300, z = 6473800 - N), as a numpy array of rows from the north.
The lap (src/race/audru.json, built by tools/race/build-audru.py from the same photo) already has smooth edges at
the white lines, the same width either side. Read here for every lap point:
  tone  how light the tarmac is at COLS places across the track (0..255 round 128: the photo's darker stretches,
        the rubbered line, the patches), smoothed a little so no pixel noise is laid
  open  per side, 1 where the asphalt goes on past the edge (a link road's mouth, the pit straight): no edge line
  kerbs runs of blue and white kerb outside an edge: side, first lap point, count, width
"""
import json, sys, os
import numpy as np
from scipy import ndimage

X0, Z0, RES = -352.0, -232.0, 0.125
COLS = 9
HERE = os.path.dirname(os.path.abspath(__file__))
m = np.load(sys.argv[1]).astype(np.int16)
H, W = m.shape[:2]
lap = json.load(open(os.path.join(HERE, '../../src/race/audru.json')))
P = np.array(lap['pts'], float)[:, :2]; HW = np.array(lap['hw'], float)
N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
T /= np.linalg.norm(T, axis=1)[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)

def px(q):
    return m[np.clip(((q[..., 1] - Z0) / RES).astype(int), 0, H - 1), np.clip(((q[..., 0] - X0) / RES).astype(int), 0, W - 1)]

# ---- the tarmac's tone
tone = np.zeros((N, COLS))
al = np.linspace(-1, 1, 9)
for c in range(COLS):
    f = -1 + 2 * c / (COLS - 1)
    off = f * (HW - 0.7)                                        # (inside the white lines)
    q = P[:, None, :] + NL[:, None, :] * off[:, None, None] + T[:, None, :] * al[None, :, None]
    tone[:, c] = np.median(px(q).mean(-1), axis=1)
ring = np.concatenate([tone[-6:], tone, tone[:6]])
tone = ndimage.gaussian_filter(ring, (1.5, 0.6))[6:-6]
tone = np.clip(128 + (tone - np.median(tone)) * 1.0, 0, 255).round().astype(int)

# ---- past each edge: grass, paint (a kerb) or more asphalt
D = np.arange(-0.3, 4.0, 0.125)
ALONG = np.array([-0.5, -0.25, 0, 0.25, 0.5])
open_, wide, blue = {}, {}, {}
for s in (1, -1):
    op = np.zeros(N, int); wd = np.zeros(N); bl = np.zeros(N, bool)
    for i in range(N):
        q = P[i][None, None, :] + (s * NL[i])[None, None, :] * (HW[i] + D)[:, None, None] + T[i][None, None, :] * ALONG[None, :, None]
        c = np.median(px(q), axis=1)
        r, g, b = c[:, 0], c[:, 1], c[:, 2]
        lum = (r + g + b) / 3
        inner = px(P[i][None, :] + (s * NL[i])[None, :] * (HW[i] - np.arange(1.0, 3.0, 0.125))[:, None]).astype(float)   # the tarmac just inside
        tint = np.median(inner[:, 2] - inner[:, 0]); b0 = np.median(inner.mean(1))
        grass = ((r - g) > 7) & ((r - b) > 30)
        white = (~grass) & (lum - b0 > 28)
        blu = (~grass) & (~white) & ((b - r) - tint > 9) & (lum > b0 - 25)
        paint = white | blu
        op[i] = int(grass[8:].mean() < 0.3 and paint[8:].mean() < 0.3)      # asphalt on from 0.7 m past the edge
        k = 0
        while k < len(D) and (paint[k] or (k + 1 < len(D) and paint[k + 1])): k += 1
        wd[i] = max(0.0, D[min(k, len(D) - 1)])
        bl[i] = blu[:max(k, 1)].sum() >= 1
    open_[s], wide[s], blue[s] = op, wd, bl

def runs(mask, least):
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

kerbs = []
for s in (1, -1):
    w = wide[s] >= 0.4
    kerb = np.array([w[[(i + d) % N for d in range(-4, 5)]].mean() >= 0.45 and blue[s][[(i + d) % N for d in range(-4, 5)]].sum() >= 2 for i in range(N)])
    # (a kerb does not stop and start every few metres: gaps under 6 m closed, runs under 8 m dropped)
    kerb = ndimage.binary_closing(np.concatenate([kerb[-4:], kerb, kerb[:4]]), np.ones(4))[4:-4]
    for a, n in runs(kerb, 4):
        ws = wide[s][[(a + d) % N for d in range(n)]]
        kerbs.append({'s': s, 'a': int(a), 'n': int(n), 'w': round(float(np.clip(np.median(ws[ws > 0.3]) if (ws > 0.3).any() else 0.9, 0.8, 1.5)), 2)})
    op = ndimage.binary_opening(np.concatenate([open_[s][-4:], open_[s], open_[s][:4]]).astype(bool), np.ones(3))[4:-4]
    open_[s] = op.astype(int)

# ---- the verge: how far the grass goes on from each edge (m, at most VERGE), for the mown grass laid beside the track
VERGE = 16.0
D2 = np.arange(0.2, VERGE + 1.0, 0.25)
verge = {}
for s in (1, -1):
    v = np.zeros(N)
    for i in range(N):
        c = px(P[i][None, :] + (s * NL[i])[None, :] * (HW[i] + D2)[:, None]).astype(int)
        r, g, b = c[:, 0], c[:, 1], c[:, 2]
        grass = ((r - g) > 4) & ((r - b) > 24) & ((r + g + b) > 240)       # (not tarmac, not a shadowed ditch or a tyre wall)
        k = 6                                                               # (the first metre and a half may be paint or dirt)
        while k + 4 <= len(D2) and grass[k:k + 4].mean() >= 0.5: k += 1
        v[i] = 0.0 if k <= 8 else min(VERGE, D2[k - 1])
    ringv = np.concatenate([v[-6:], v, v[:6]])
    v = ndimage.uniform_filter(ndimage.minimum_filter(ringv, 7), 5)[6:-6]
    verge[s] = np.where(v < 2.0, 0, v).round(1)

dst = os.path.join(HERE, '../../src/world/prn/audru-dress.json')
old = json.load(open(dst)) if os.path.exists(dst) else {}
res = {'cols': COLS, 'tone': tone.flatten().tolist(), 'openL': open_[1].tolist(), 'openR': open_[-1].tolist(), 'vergeL': verge[1].tolist(), 'vergeR': verge[-1].tolist(), 'kerbs': kerbs, 'walls': old.get('walls', [])}
json.dump(res, open(dst, 'w'), separators=(',', ':'))
print('verge m2', int((verge[1].sum() + verge[-1].sum()) * 2), 'kerbs', len(kerbs), 'm', sum(k['n'] for k in kerbs) * 2, '· open', int(open_[1].sum() * 2), int(open_[-1].sum() * 2), 'm · tone', tone.min(), tone.max(), '·', os.path.getsize(dst) // 1024, 'KB')
