#!/usr/bin/env python3
"""What Martin marked by hand on drone views of the Audru circuit (5 Dec 2026) that the photo readers miss.

KERBS. "first corner missing majority of its kerbs (see the bw area inside the aperx)" and "second to last corner inside
missing the kerbs": tools/race/audru-dress.py found only short pieces of the kerbs inside the hairpin (lap points 143 to
176, the photo's worn white and blue band) and inside the second to last corner (1324 to 1357); and inside the right
after the start/finish bend, by the guardrail ("Longer kerb", 113 to 135). They are laid over the
whole band (HAND_KERBS), each stripe white or blue as the photo shows it every 0.6 m, and their cells paved.

THE PIT WALL'S END. The end of the Audru pit wall after the start/finish bend, and what follows it (Martin, on a drone view of
the bend with lines drawn on it: "after start finish on the right hand side the concrete wall extends straight (red
line), then it continues with the lower metal barrier following the line on the ground (highlighted in blue) and then
between the metal barrier and the track there is grass (in green)").

The air photo shows it: the pit wall runs on straight to lap point 108, where a dark block ends it; from there a thin
dark line (a guardrail and its shadow) leaves the track's edge and runs out to 9 m from it and back in to the pit
exit's own wall at lap point 137; between it and the track is grass (the map called it paved: the car went over it as
over tarmac, and it was drawn as such).

  python3 tools/race/audru-hand.py <mosaic.npy> [check]

  - the pit wall ('p' in src/world/prn/audru-dress.json) is carried on straight from its last point to WALL_END;
  - the guardrail ('g', drawn by src/world/prn/audru.js as a steel beam on posts, a box a stretch for the physics) is
    traced on the photo along the dark line (the path of strongest dark line from one quarter lap point to the next,
    moving at most 19 cm a step), a little in from the line's middle (its shadow falls outward), smoothed;
  - grass blades (vergeR) reach out to the guardrail, and the map's surface cells between the track (past its white
    line and the kerbs) and the guardrail become grass (public/data/prn/sec), and so does the ground photo there
    (public/data/prn/ortho: the paddock's own green grass read into the strip; run once, a second run paints it again
    from the same patch, which changes nothing but the JPEG's loss).

Run after audru-dress.py and audru-walls.py (they write the dress file afresh); audru-ground.py may run before or after
(it paves the kerbs and the white line's outside only, which this leaves paved).
"""
import gzip
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DRESS = os.path.join(ROOT, 'src/world/prn/audru-dress.json')
OUT = os.path.join(ROOT, 'public/data/prn')
MX0, MZ0, MPX = -352.0, -232.0, 0.125
SIDE = -1                        # the pit side (right in the driving direction)
WALL_END = 108                   # lap point where the photo's pit wall ends (its dark end block)
RAIL_END = 137                   # lap point where the guardrail meets the pit exit's wall
IN = 0.15                        # m the rail stands in from the dark line's middle (the shadow falls outward)
RAIL_H = 0.75
# (each 0.1 m wider than the paint, out into the grass: 0.3 on 6 Dec 2026, 20 cm narrower on 7 Dec; the hairpin's from 140, where the photo's kerb begins)
HAND_KERBS = [(-1, 113, 135, 1.1), (1, 140, 176, 1.3), (-1, 1324, 1357, 1.1)]       # side, first and last lap point, width (m)

mos = sys.argv[1]
CHECK = len(sys.argv) > 2 and sys.argv[2] == 'check'
lap = json.load(open(os.path.join(ROOT, 'src/race/audru.json')))
P, HW = np.array(lap['pts']), np.array(lap['hw'])
N = len(P)
t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
t /= np.hypot(t[:, 0], t[:, 1])[:, None]
NRM = np.stack([t[:, 1], -t[:, 0]], 1)
d = json.load(open(DRESS))
pit = next(w for w in d['walls'] if w['k'] == 'p')
d['walls'] = [w for w in d['walls'] if w['k'] != 'g']


def station(I):
    """the lap's middle, its way across and half width at fractional lap points"""
    a = np.floor(I).astype(int)
    f = (I - a)[:, None]
    a0, a1 = a % N, (a + 1) % N
    nn = NRM[a0] * (1 - f) + NRM[a1] * f
    return P[a0] * (1 - f) + P[a1] * f, nn / np.hypot(nn[:, 0], nn[:, 1])[:, None], HW[a0] * (1 - f[:, 0]) + HW[a1] * f[:, 0]


def lap_at(q):
    """lap point nearest q, and q's distance past the pit side's edge there"""
    i = int(cKDTree(P).query(q)[1])
    return i, float((np.asarray(q) - P[i]) @ NRM[i] * SIDE - HW[i])


# ---- the pit wall straight on to its end
pw = [list(q) for q in pit['pts']]
i_end, off_end = lap_at(pw[-1])
if i_end < WALL_END - 2:
    a, b = np.array(pw[-2]), np.array(pw[-1])
    u = (b - a) / np.hypot(*(b - a))
    C, NN, hw = station(np.array([float(WALL_END)]))
    # (how far along u the wall's line crosses the lap's line across at WALL_END)
    tg = np.array([-NN[0, 1], NN[0, 0]])
    s_end = float((C[0] - b) @ tg / (u @ tg))
    for s in np.arange(2.0, s_end + 0.01, 2.0):
        pw.append([round(float(b[0] + u[0] * s), 2), round(float(b[1] + u[1] * s), 2)])
    pit['pts'] = pw
    print(f'pit wall carried on {s_end:.1f} m straight, from lap point {i_end} ({off_end:.2f} m past the edge) to {lap_at(pw[-1])[0]} ({lap_at(pw[-1])[1]:.2f} m)')
else:
    print('pit wall already reaches lap point', i_end)
end = np.array(pit['pts'][-1])

# ---- the guardrail: traced along the photo's dark line
M = np.load(mos, mmap_mode='r')
I = np.arange(WALL_END, RAIL_END + 0.01, 0.25)
C, NN, hw = station(I)
du = 0.0625
u = np.arange(0, 14, du)
X = C[:, 0, None] + NN[:, 0, None] * SIDE * (hw[:, None] + u)
Z = C[:, 1, None] + NN[:, 1, None] * SIDE * (hw[:, None] + u)
L = np.asarray(M[((Z - MZ0) / MPX).astype(int), ((X - MX0) / MPX).astype(int)]).astype(float)[..., :3].mean(-1)
L = ndimage.uniform_filter1d(L, 5, axis=0)
sc = ndimage.uniform_filter1d(L, 17, axis=1) - L              # darker than the metre round it
n, m = sc.shape
W = 3
cost = np.full((n, m), -1e9)
back = np.zeros((n, m), int)
j0 = int(round(lap_at(end)[1] / du))
cost[0, max(0, j0 - 8):j0 + 9] = sc[0, max(0, j0 - 8):j0 + 9]
for r in range(1, n):
    for k in range(-W, W + 1):
        sh = np.roll(cost[r - 1], k)
        if k > 0:
            sh[:k] = -1e9
        if k < 0:
            sh[k:] = -1e9
        c = sh - 0.5 * abs(k)
        better = c > cost[r]
        cost[r] = np.where(better, c, cost[r])
        back[r] = np.where(better, np.arange(m) - k, back[r])
    cost[r] += sc[r]
j = int(cost[-1].argmax())
path = [j]
for r in range(n - 1, 0, -1):
    j = back[r, j]
    path.append(j)
off = ndimage.gaussian_filter1d(np.array(path[::-1]) * du - IN, 6, mode='nearest')
off[0] = lap_at(end)[1]
off[:12] = np.interp(np.arange(12), [0, 11], [off[0], off[11]])        # (joined to the wall's end over the first 3 m)
rail = C + NN * (SIDE * (hw + off))[:, None]
keep = [0]
for k in range(1, len(rail)):
    if np.hypot(*(rail[k] - rail[keep[-1]])) >= 2.0 or k == len(rail) - 1:
        keep.append(k)
d['walls'].append({'k': 'g', 'h': RAIL_H, 'pts': [[round(float(q[0]), 2), round(float(q[1]), 2)] for q in rail[keep]]})
print(f'guardrail {len(keep)} points, {sum(np.hypot(*np.diff(rail[keep], axis=0).T)):.0f} m, out to {off.max():.1f} m from the edge: ' +
      ' '.join(f'{I[k]:.0f}:{off[k]:.1f}' for k in range(0, len(I), 12)))

# ---- grass blades out to it
V = d['vergeR'] if SIDE == -1 else d['vergeL']
for k in range(WALL_END, RAIL_END + 1):
    V[k] = round(max(V[k] or 0, float(np.interp(k, I, off)) - 0.2), 1)

# ---- the kerbs the photo reader missed: over the whole band, the photo's stripes on each
M_ = M
for s_, a_, b_, w_ in HAND_KERBS:
    d['kerbs'] = [k for k in d['kerbs'] if not (k['s'] == s_ and k['a'] + k['n'] > a_ and k['a'] < b_ + 1)]
    n_ = b_ - a_
    Ik = a_ + np.arange(0, n_, 0.3) + 0.15                     # (a stripe every 0.3 lap point, 0.6 m, as audru.js lays them)
    Ck, NNk, hwk = station(Ik)
    lum = np.zeros(len(Ik))
    for o in (0.3, 0.5, 0.7, 0.9):
        X = Ck[:, 0] + NNk[:, 0] * s_ * (hwk + o)
        Z = Ck[:, 1] + NNk[:, 1] * s_ * (hwk + o)
        lum += np.asarray(M_[((Z - MZ0) / MPX).astype(int), ((X - MX0) / MPX).astype(int)]).astype(float)[:, :3].mean(-1) / 4
    lum = ndimage.gaussian_filter1d(lum, 0.8, mode='nearest')
    w01 = ndimage.median_filter((lum > ndimage.median_filter(lum, 9, mode='nearest')).astype(int), 3, mode='nearest')
    pat = ''.join(str(v) for v in w01)
    d['kerbs'].append({'s': s_, 'a': a_, 'n': n_, 'w': w_, 'p': pat})
    print(f'kerb side {s_:+d} lap points {a_} to {b_}, {w_} m wide: {pat}')
d['kerbs'].sort(key=lambda k: (-k['s'], k['a']))

# ---- the map's surface: grass between the track (past its white line and the kerbs) and the guardrail
kw = np.zeros(N)
for kk in d['kerbs']:
    if kk['s'] == SIDE:
        for jj in range(-1, kk['n'] + 2):
            kw[(kk['a'] + jj) % N] = kk['w']
meta = json.load(open(f'{OUT}/meta.json'))
HN, SN, SIZE, G0 = meta['height']['n'], meta['surface']['n'], meta['sector']['size'], meta['sector']['grid0']
Is = np.arange(WALL_END - 1, RAIL_END + 1, 0.1)
Cs, NNs, hws = station(Is)
offs = np.interp(Is, I, off, left=0, right=0)
inner = np.maximum(0.7, np.interp(Is, np.arange(N), kw) + 0.8)
tree = cKDTree(Cs)
where = np.concatenate([rail] + [station(np.arange(a_, b_ + 1.0))[0] for _, a_, b_, _ in HAND_KERBS])
x0, x1 = where[:, 0].min() - 20, where[:, 0].max() + 20
z0, z1 = where[:, 1].min() - 20, where[:, 1].max() + 20
turned = paved = 0
for sx in range(int(np.floor((x0 - G0) / SIZE)), int(np.floor((x1 - G0) / SIZE)) + 1):
    for sz in range(int(np.floor((z0 - G0) / SIZE)), int(np.floor((z1 - G0) / SIZE)) + 1):
        f = f'{OUT}/sec/{sx}_{sz}.kvs'
        raw = gzip.open(f).read()
        o = 32 + HN * HN * 2
        S = np.frombuffer(raw, 'uint8', SN * SN, o).reshape(SN, SN).copy()
        bx, bz = G0 + sx * SIZE, G0 + sz * SIZE
        cx, cz = np.meshgrid(bx + np.arange(SN) + 0.5, bz + np.arange(SN) + 0.5)
        box = (cx > x0) & (cx < x1) & (cz > z0) & (cz < z1)
        q = np.stack([cx[box], cz[box]], 1)
        dist, k = tree.query(q)
        e = (q[:, 0] - Cs[k, 0]) * NNs[k, 0] * SIDE + (q[:, 1] - Cs[k, 1]) * NNs[k, 1] * SIDE - hws[k]
        g = (dist < 25) & (e > inner[k]) & (e < offs[k] - 0.1) & (offs[k] > inner[k] + 0.3)
        pave = np.zeros(len(q), bool)
        for s_, a_, b_, w_ in HAND_KERBS:
            Ck, NNk, hwk = station(np.arange(a_ - 1, b_ + 1, 0.1))
            dk, kk_ = cKDTree(Ck).query(q)
            ek = (q[:, 0] - Ck[kk_, 0]) * NNk[kk_, 0] * s_ + (q[:, 1] - Ck[kk_, 1]) * NNk[kk_, 1] * s_ - hwk[kk_]
            pave |= (dk < 25) & (ek > -1) & (ek < w_ + 0.8)
        cells = S[box]
        flip = g & (cells != 0) & (cells != 4)
        turned += int(flip.sum())
        cells[flip] = 0
        pv = pave & (cells != 1) & (cells != 4)
        paved += int(pv.sum())
        cells[pv] = 1
        flip |= pv
        S[box] = cells
        if flip.any() and not CHECK:
            new = raw[:o] + S.tobytes() + raw[o + SN * SN:]
            open(f, 'wb').write(gzip.compress(new, 6))
print(f'surface: {turned} cells of 1 m2 become grass, {paved} paved under the kerbs')

# ---- the paved area the map paints over the photo (public/data/prn/vectors.json: the circuit and its paddock are one
# big ETAK area of tarmac, drawn as asphalt by src/world/roadtex.js) gets the strip as a hole
from shapely.geometry import Polygon
from shapely.ops import unary_union
VEC = f'{OUT}/vectors.json'
vec = json.load(open(VEC))
Ih = np.arange(WALL_END + 1, RAIL_END - 0.5, 0.25)
Ch, NNh, hwh = station(Ih)
offh = np.interp(Ih, I, off)
okh = offh > 1.2
lo_ = Ch + NNh * (SIDE * (hwh + 0.55))[:, None]
hi_ = Ch + NNh * (SIDE * (hwh + offh - 0.12))[:, None]
strip = Polygon(np.r_[lo_[okh], hi_[okh][::-1]]).buffer(0)
holes_added = 0
for a_ in vec['areas']:
    if a_['t'] == 4:
        continue
    A = Polygon(a_['outer'])
    if not A.intersects(strip):
        continue
    old_h = unary_union([Polygon(h) for h in a_.get('holes', [])]) if a_.get('holes') else None
    cut = strip.intersection(A)
    if old_h is not None:
        cut = cut.difference(old_h.buffer(0.05))
    for g in getattr(cut, 'geoms', [cut]):
        if g.geom_type == 'Polygon' and g.area > 1:
            if any(Polygon(h).equals_exact(g, 0.5) for h in a_.get('holes', [])):
                continue
            a_.setdefault('holes', []).append([[round(x, 2), round(z, 2)] for x, z in list(g.exterior.coords)[:-1]])
            holes_added += 1
print(f'paved area: {holes_added} holes cut, {strip.area:.0f} m2 of grass beside the guardrail')
if not CHECK and holes_added:
    json.dump(vec, open(VEC, 'w'), separators=(',', ':'))

# ---- and grass in the ground photo there: the spring flight shows that strip pale and bare where the wall ends, the game
# drew it as grey as the tarmac beside it. Its pixels take the photo's own green grass of the paddock beside the pit
# exit (GRASS_FROM, a patch read along the strip as it runs, wrapping), fading in over the strip's first and last 0.4 m.
from PIL import Image
GRASS_FROM, GRASS_SIZE = (-198.0, -55.0), (11.0, 16.0)       # world x, z of the patch's corner; its size across, along
ORTHO = f'{OUT}/ortho'
lists = {(a_, b_): n_ for a_, b_, n_ in meta['sector']['list']}
Ig = np.arange(WALL_END - 4, RAIL_END + 0.01, 0.05)
Cg, NNg, hwg = station(Ig)
offg = np.interp(Ig, I, off, left=0, right=0)
along = np.r_[0, np.cumsum(np.hypot(*np.diff(Cg, axis=0).T))]
tg = cKDTree(Cg)
painted = 0
for (sx, sz), n_ in lists.items():
    bx, bz, tile = G0 + sx * SIZE, G0 + sz * SIZE, SIZE / n_
    for ti in range(n_):
        for tj in range(n_):
            tx0, tz0 = bx + ti * tile, bz + tj * tile
            if tx0 > x1 or tx0 + tile < x0 or tz0 > z1 or tz0 + tile < z0:
                continue
            f = f'{ORTHO}/{sx}_{sz}_{ti}_{tj}.jpg'
            if not os.path.exists(f):
                continue
            im = np.asarray(Image.open(f).convert('RGB')).astype(float)
            px = im.shape[0] / tile
            yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
            wx, wz = tx0 + (xx + 0.5) / px, tz0 + (yy + 0.5) / px
            near = (wx > x0) & (wx < x1) & (wz > z0) & (wz < z1)
            if not near.any():
                continue
            q = np.stack([wx[near], wz[near]], 1)
            dist, k = tg.query(q)
            e = (q[:, 0] - Cg[k, 0]) * NNg[k, 0] * SIDE + (q[:, 1] - Cg[k, 1]) * NNg[k, 1] * SIDE - hwg[k]
            lo, hi = 0.3, offg[k] - 0.12
            wgt = np.clip(np.minimum(e - lo, hi - e) / 0.4, 0, 1) * (dist < 20) * (hi > lo + 0.3)
            wgt *= np.clip(np.minimum(Ig[k] - (WALL_END - 4), RAIL_END - Ig[k]) / 1.5, 0, 1)
            if not (wgt > 0).any():
                continue
            sxw = GRASS_FROM[0] + np.mod(e, GRASS_SIZE[0])
            szw = GRASS_FROM[1] + np.mod(along[k], GRASS_SIZE[1])
            # (the patch is in this tile or a neighbour: read it from the whole sector's photo)
            si = np.floor((sxw - bx) / tile).astype(int)
            sj = np.floor((szw - bz) / tile).astype(int)
            src = np.zeros((len(q), 3))
            for (a_, b_) in set(zip(si.tolist(), sj.tolist())):
                m_ = (si == a_) & (sj == b_)
                sim = np.asarray(Image.open(f'{ORTHO}/{sx}_{sz}_{a_}_{b_}.jpg').convert('RGB')).astype(float)
                cx_ = ((sxw[m_] - bx - a_ * tile) * px).astype(int).clip(0, sim.shape[1] - 1)
                cz_ = ((szw[m_] - bz - b_ * tile) * px).astype(int).clip(0, sim.shape[0] - 1)
                src[m_] = sim[cz_, cx_]
            cur = im[near]
            im[near] = cur * (1 - wgt[:, None]) + src * wgt[:, None]
            painted += int((wgt > 0.5).sum())
            if not CHECK:
                Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(f, quality=88)
print(f'photo: {painted} pixels of grass painted beside the guardrail')
if not CHECK:
    json.dump(d, open(DRESS, 'w'), separators=(',', ':'))
    print('written', DRESS)
