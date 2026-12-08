#!/usr/bin/env python3
"""Grass behind the Audru kerbs (Martin 8 Dec 2026, on the hairpin's inside kerb: "would it be possible to add a bit of
grass behind the kerbs where the asphpalt shows?").

  python3 tools/race/audru-kerbgrass.py [check]      -> public/data/prn/sec/*.kvs (the surface grid only)

The grey strip behind a kerb was not the photo: the photo there is grass. It was the map's 1 m surface grid, which
tools/race/audru-ground.py and audru-hand.py pave under every kerb and a little past it (hand kerbs to 0.8 m past their
grass side, and hard ground past the edge as the photo showed it before the grass was greened), and the ground's shader
lays asphalt on paved cells. Here every paved cell behind a kerb, its middle more than PAST m beyond the kerb's grass side
and less than FAR m, along the kerb's own stretch of the lap, goes back to grass where the photo shows grass or dry ground there (not across a link road's mouth).
Since 8 Dec (Martin: "in many places the kerb to grass transition is not that good ... fill the area right after the
kerbs with grass ... go around the track") the cells under the kerb go to grass as well, every cell whose middle is past
the track's edge: a paved cell there reached up to 0.7 m past the kerb's grass side, its corner a grey tooth of asphalt
on the grass. Under the wheels the kerb is still hard ground: src/world/prn/audru.js paves the kerb's band from 0.8 m
inside the edge (the reach of the last paved cells, whose middles are inside) to just past its grass side (`hard`, the
"bumping on what is shown as tarmac" of 5 Dec). Run after audru-ground.py, audru-kerbflag.py and audru-kerbfill.py (the
photo's grass behind the kerbs), and again after any of them.
"""
import gzip, json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/prn')
CHECK = len(sys.argv) > 1 and sys.argv[1] == 'check'
PAST, FAR = 0.2, 4.0            # m past a kerb's grass side: the cells whose middles lie between go to grass where the photo is
UNDER = 0.0                     # m past the track's edge: cells whose middles lie further out, under the kerb, go to grass too
lap = json.load(open(os.path.join(ROOT, 'src/race/audru.json')))
D = json.load(open(os.path.join(ROOT, 'src/world/prn/audru-dress.json')))
P, HW = np.array(lap['pts'], float)[:, :2], np.array(lap['hw'], float)
N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)
meta = json.load(open(f'{OUT}/meta.json'))
HN, SN, SIZE, G0 = meta['height']['n'], meta['surface']['n'], meta['sector']['size'], meta['sector']['grid0']
lists = {(a, b): n for a, b, n in meta['sector']['list']}

# the lap every 10 cm, each station knowing its kerb on either side (width, or 0)
I = np.arange(0, N, 0.1)
a0 = np.floor(I).astype(int) % N; a1 = (a0 + 1) % N; f = (I - np.floor(I))[:, None]
C = P[a0] * (1 - f) + P[a1] * f
NN = NL[a0] * (1 - f) + NL[a1] * f; NN /= np.hypot(NN[:, 0], NN[:, 1])[:, None]
H = HW[a0] * (1 - f[:, 0]) + HW[a1] * f[:, 0]
KW = {1: np.zeros(len(I)), -1: np.zeros(len(I))}
for k in D['kerbs']:
    for j in range(k['n'] * 10 + 1):
        KW[k['s']][(k['a'] * 10 + j) % len(I)] = k['w']
OPEN = {1: np.array(D['openL']), -1: np.array(D['openR'])}
# (and END lap points past each end of a kerb, as a kerb of no width: Martin 8 Dec 2026, on a grey square just past the
# end of the kerb at 476, "fill this square w grass too". audru.js paves the edge's band there too, `hard`)
END = 4
for k in D['kerbs']:
    for j in list(range(-END * 10, 0)) + list(range(k['n'] * 10 + 1, (k['n'] + END) * 10 + 1)):
        jj = (k['a'] * 10 + j) % len(I)
        if KW[k['s']][jj] == 0: KW[k['s']][jj] = 0.01
for s_ in (1, -1):     # (the ends not within 6 m of a link road's mouth: its tarmac curves out of the edge there)
    near = np.convolve((OPEN[s_] > 0).astype(float), np.ones(7), 'same') > 0
    KW[s_][(KW[s_] == 0.01) & np.repeat(near, 10)[:len(I)]] = 0
tree = cKDTree(C)

photos = {}
def photo_rgb(x, z):
    """the game's ground photo (public/data/prn/ortho) at world points, 3 x 3 samples over each 1 m cell averaged"""
    out = np.zeros((len(x), 3))
    for dx in (-0.33, 0, 0.33):
        for dz in (-0.33, 0, 0.33):
            px_, pz_ = x + dx, z + dz
            sx = np.floor((px_ - G0) / SIZE).astype(int); sz = np.floor((pz_ - G0) / SIZE).astype(int)
            for key in set(zip(sx.tolist(), sz.tolist())):
                n = lists.get(key, 1); tile = SIZE / n
                m = (sx == key[0]) & (sz == key[1])
                ti = ((px_[m] - G0 - key[0] * SIZE) // tile).astype(int); tj = ((pz_[m] - G0 - key[1] * SIZE) // tile).astype(int)
                vals = np.zeros((m.sum(), 3))
                for t in set(zip(ti.tolist(), tj.tolist())):
                    fn = f'{OUT}/ortho/{key[0]}_{key[1]}_{t[0]}_{t[1]}.jpg'
                    if fn not in photos: photos[fn] = np.asarray(Image.open(fn).convert('RGB')).astype(float) if os.path.exists(fn) else None
                    im = photos[fn]; mm = (ti == t[0]) & (tj == t[1])
                    if im is None: continue
                    px = im.shape[0] / tile
                    cx = ((px_[m][mm] - G0 - key[0] * SIZE - t[0] * tile) * px).astype(int).clip(0, im.shape[1] - 1)
                    cz = ((pz_[m][mm] - G0 - key[1] * SIZE - t[1] * tile) * px).astype(int).clip(0, im.shape[0] - 1)
                    vals[mm] = im[cz, cx]
                out[m] += vals / 9
    return out

x0, z0 = C.min(0) - 10; x1, z1 = C.max(0) + 10
turned = kept_grey = 0
for sx in range(int(np.floor((x0 - G0) / SIZE)), int(np.floor((x1 - G0) / SIZE)) + 1):
    for sz in range(int(np.floor((z0 - G0) / SIZE)), int(np.floor((z1 - G0) / SIZE)) + 1):
        fn = f'{OUT}/sec/{sx}_{sz}.kvs'
        if not os.path.exists(fn): continue
        raw = gzip.open(fn).read()
        o = 32 + HN * HN * 2
        S = np.frombuffer(raw, 'uint8', SN * SN, o).reshape(SN, SN).copy()
        bx, bz = G0 + sx * SIZE, G0 + sz * SIZE
        cx, cz = np.meshgrid(bx + np.arange(SN) + 0.5, bz + np.arange(SN) + 0.5)
        cand = (S == 1) & (cx > x0) & (cx < x1) & (cz > z0) & (cz < z1)
        if not cand.any(): continue
        q = np.stack([cx[cand], cz[cand]], 1)
        dist, k = tree.query(q)
        across = ((q - C[k]) * NN[k]).sum(1)                   # + to side 1
        s = np.where(across > 0, 1, -1)
        w = np.where(s == 1, KW[1][k], KW[-1][k])
        e = np.abs(across) - H[k]                              # m past the edge on that side
        mouth = np.where(s == 1, OPEN[1][a0[k]], OPEN[-1][a0[k]]) > 0          # (a link road's mouth: its tarmac stays)
        hit = (w > 0) & ~mouth & (e > UNDER) & (e < w + FAR) & (dist < H[k] + FAR + 2)
        if not hit.any(): continue
        rgb = photo_rgb(q[hit, 0], q[hit, 1])
        # (the spring photo's grass and dry ground are olive to dark; its tarmac and concrete lighter and grey. Under the
        # kerb itself always grass: the game paves the kerb's band, src/world/prn/audru.js `hard`)
        grass = ((rgb[:, 1] - rgb[:, 0] > 3) & (rgb.mean(1) < 150)) | (rgb.mean(1) < 128) | (e[hit] <= w[hit] + PAST)
        kept_grey += int((~grass).sum())
        idx = np.flatnonzero(cand)[np.flatnonzero(hit)[grass]]
        S.reshape(-1)[idx] = 0
        turned += len(idx)
        if len(idx) and not CHECK:
            open(fn, 'wb').write(gzip.compress(raw[:o] + S.tobytes() + raw[o + SN * SN:], 6))
print(f'{turned} paved cells of 1 m2 behind the kerbs back to grass; {kept_grey} kept paved (the photo is not grass there)')
