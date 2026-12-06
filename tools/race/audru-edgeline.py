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

Then (2.) the whole lap's both edges on the photo's line and smoothed: see below.

  python3 tools/race/audru-edgeline.py <mosaic.npy> [check]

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
PASSES = os.environ.get('PASSES', '1234')           # which passes run (PASSES=3: only the straights, on a lap 1-2 already did)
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

for SIDE, a, b, none, hold, win, ramp in (STRETCHES if '1' in PASSES else ()):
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

# ---- 2. the whole lap, both edges, on the photo's own line (Martin 6 Dec 2026, 17:44: "if you can do it in a way that the
# result will be smooth white lines and halos then i think we should go for it"): the game's line (LINE_MID m past the edge
# in its middle) is laid on the middle of the photo's line wherever the photo shows one (a thin light line standing out of
# what is on either side of it, the nearest to where the game's is, at most READ_MAX m off), and the whole edge is then
# smoothed: the offsets (a median over 7 points, then a gaussian of SIGMA points), then the edge itself (a cubic over WIN2
# points). Where nothing is read (mouths, kerbs, worn paint) the offset fades to nothing within 6 points of the last reading.
# The right edge beside the pit wall's straight end (FIXED, eased over 6 points) stays: race.js and audru.js draw it straight.
LINE_MID, READ_MAX, SIGMA, WIN2 = 0.09, 0.6, 3, 11
FIXED = {1: [], -1: [(80, 116)]}
dress0 = json.load(open(DRESS))
ut = np.arange(-1.2, 1.2001, 1 / 32)
KT = int(0.22 * 32)                        # (the sides of a line: 0.22 m either way)
for SIDE in ((1, -1) if '2' in PASSES else ()):
    mouth = np.array(dress0['openL' if SIDE == 1 else 'openR']).astype(bool)
    kerb = np.zeros(N, bool)
    for k in dress0['kerbs']:
        if k['s'] == SIDE:
            kerb[np.arange(k['a'] - 2, k['a'] + k['n'] + 3) % N] = True
    held = np.zeros(N)
    for a, b in FIXED[SIDE]:
        for i in range(a - 6, b + 7):
            held[i % N] = max(held[i % N], np.clip(min(i - (a - 6), (b + 6) - i) / 6, 0, 1))
    X = E[SIDE][:, 0, None] + NRM[:, 0, None] * SIDE * ut
    Z = E[SIDE][:, 1, None] + NRM[:, 1, None] * SIDE * ut
    r, c = (Z - MZ0) / MPX - 0.5, (X - MX0) / MPX - 0.5
    I = np.stack([ndimage.map_coordinates(np.asarray(M[..., ch], np.float32), [r.ravel(), c.ravel()], order=1).reshape(X.shape)
                  for ch in range(3)], -1)
    g = ndimage.gaussian_filter1d(I.mean(-1), 1.0, axis=1)
    stand = g - np.maximum(np.roll(g, KT, 1), np.roll(g, -KT, 1))
    stand[:, :KT] = stand[:, -KT:] = 0
    stand[(I.max(-1) - I.min(-1)) > 40] = 0                        # (white paint is grey; the straw of the grass is not)
    peak = (stand >= np.roll(stand, 1, 1)) & (stand >= np.roll(stand, -1, 1)) & (stand > 10)
    dev = np.full(N, np.nan)
    for i in range(N):
        if mouth[i] or kerb[i] or held[i] > 0:
            continue
        ks = np.nonzero(peak[i])[0]
        if len(ks):
            j = ks[np.argmin(np.abs(ut[ks] - LINE_MID))]
            if abs(ut[j] - LINE_MID) <= READ_MAX:
                dev[i] = ut[j] - LINE_MID
    ok = np.isfinite(dev)
    full = np.interp(np.arange(N), np.nonzero(ok)[0], dev[ok], period=N)
    gap = ndimage.distance_transform_edt(np.tile(~ok, 3))[N:2 * N]
    full *= np.clip(1 - (gap - 2) / 4, 0, 1)
    full = ndimage.gaussian_filter1d(ndimage.median_filter(full, 7, mode='wrap'), SIGMA, mode='wrap')
    T = savgol_filter(E[SIDE] + NRM * SIDE * np.clip(full, -0.5, 0.5)[:, None], WIN2, 3, axis=0, mode='wrap')
    w = (1 - held)[:, None]
    was = E[SIDE].copy()
    E[SIDE] = E[SIDE] * (1 - w) + T * w
    mv = np.einsum('ij,ij->i', E[SIDE] - was, NRM * SIDE)
    print(f'whole lap, {"left" if SIDE == 1 else "right"}: photo line read at {int(ok.sum())} of {N} points; edge moved '
          f'over 0.1 m at {int((np.abs(mv) > 0.1).sum())}, over 0.2 m at {int((np.abs(mv) > 0.2).sum())}, most {np.abs(mv).max():.2f} m at {int(np.abs(mv).argmax())}')

# ---- 3. straights laid straight (Martin 6 Dec 2026, evening: "after the first hard lefthander and in the end of that straight.
# the cones are in good position, but the painted white line should track the straight white line from the map pic"). Pass 2
# follows the photo only where it reads a line; past the mouth on the straight after the hairpin the paint is faint and the
# edge bulged 0.7 m out. On a STRAIGHT the photo's line is one straight line: fitted (trimmed least squares) to the strong
# readings of its middle, and the edge laid LINE_MID m inside it, eased in over RAMP3 points at both ends.
STRAIGHTS = [(1, 396, 472)]
RAMP3, STRONG = 4, 14
for SIDE, a, b in (STRAIGHTS if '3' in PASSES else ()):
    ii = np.arange(a, b + 1)
    mouth = np.array(dress0['openL' if SIDE == 1 else 'openR']).astype(bool)
    n = NRM[ii] * SIDE
    X = E[SIDE][ii, 0, None] + n[:, 0, None] * ut
    Z = E[SIDE][ii, 1, None] + n[:, 1, None] * ut
    r, c = (Z - MZ0) / MPX - 0.5, (X - MX0) / MPX - 0.5
    I = np.stack([ndimage.map_coordinates(np.asarray(M[..., ch], np.float32), [r.ravel(), c.ravel()], order=1).reshape(X.shape)
                  for ch in range(3)], -1)
    g = ndimage.gaussian_filter1d(I.mean(-1), 1.0, axis=1)
    stand = g - np.maximum(np.roll(g, KT, 1), np.roll(g, -KT, 1))
    stand[:, :KT] = stand[:, -KT:] = 0
    stand[(I.max(-1) - I.min(-1)) > 40] = 0
    peak = (stand >= np.roll(stand, 1, 1)) & (stand >= np.roll(stand, -1, 1)) & (stand >= STRONG)
    Q = []
    for k, i in enumerate(ii):
        if mouth[i % N]:
            continue
        ks = np.nonzero(peak[k] & (np.abs(ut - LINE_MID) <= 1.0))[0]
        if len(ks):
            j = ks[np.argmin(np.abs(ut[ks] - LINE_MID))]
            Q.append(E[SIDE][i] + n[k] * ut[j])
    Q = np.array(Q)
    o = E[SIDE][a]
    d = (E[SIDE][b] - o) / np.hypot(*(E[SIDE][b] - o))
    sq, dq = (Q - o) @ d, (Q - o) @ np.array([-d[1], d[0]])
    keep = np.ones(len(Q), bool)
    for _ in range(4):
        k1, k0 = np.polyfit(sq[keep], dq[keep], 1)
        res = dq - (k0 + k1 * sq)
        keep = np.abs(res) < max(0.06, 2.5 * np.median(np.abs(res[keep])))
    q0 = o + np.array([-d[1], d[0]]) * k0
    dl = d + np.array([-d[1], d[0]]) * k1
    dl /= np.hypot(*dl)
    x = np.array([cross(dl, q0 - E[SIDE][i]) / cross(dl, nn) for i, nn in zip(ii, n)])
    T = E[SIDE][ii] + n * (x - LINE_MID)[:, None]
    w = np.clip(np.minimum(ii - a, b - ii) / RAMP3, 0, 1)
    w = (w * w * (3 - 2 * w))[:, None]
    was = E[SIDE][ii].copy()
    E[SIDE][ii] = was * (1 - w) + T * w
    mv = np.einsum('ij,ij->i', E[SIDE][ii] - was, n)
    print("  kept along the chord (m):", " ".join(f"{v:.0f}" for v in np.sort(sq[keep])))
    print(f'straight {"left" if SIDE == 1 else "right"} {a}-{b}: {len(Q)} readings, {int(keep.sum())} kept, spread '
          f'{np.std(res[keep]) * 100:.1f} cm; edge moved ' + ' '.join(f'{i}:{m:+.2f}' for i, m in zip(ii[::4], mv[::4])))

# ---- 4. lines Martin drew (6 Dec 2026, 19:06, on a picture from above with our kerb and halo hidden: "do you feel as well
# that this should be our actual white line? i painted over the map white line in blue"). The hairpin's inside: inside its
# kerb pass 2 reads nothing (kerb points are skipped) and the photo's paint there is the kerb's, so his line is the guide.
# His drawing taken back to the ground through the game's camera: where the middle of our line should go, m past it
# (+ = out past our line, into the corner), by lap point; smoothed, eased in and out over the first and last points of each.
DRAWN = [(1, {134: 0.0, 136: 0.40, 138: 0.74, 140: 0.97, 142: 1.02, 144: 0.87, 146: 0.69, 148: 0.51, 150: 0.46, 152: 0.42,
              154: 0.39, 156: 0.42, 158: 0.39, 160: 0.35, 162: 0.28, 164: 0.23, 166: 0.15, 168: 0.03, 170: 0.0})]
for SIDE, tab in (DRAWN if '4' in PASSES else ()):
    ks = sorted(tab)
    ii = np.arange(ks[0], ks[-1] + 1)
    off = np.interp(ii, ks, [tab[k] for k in ks])
    off = ndimage.gaussian_filter1d(off, 1.0, mode='nearest')
    off[0] = off[-1] = 0
    was = E[SIDE][ii].copy()
    E[SIDE][ii] = was + NRM[ii] * SIDE * off[:, None]          # (+ = out past the edge, into the corner's grass)
    print(f'drawn {"left" if SIDE == 1 else "right"} {ks[0]}-{ks[-1]}: edge moved out ' + ' '.join(f'{i}:{m:.2f}' for i, m in zip(ii[::2], off[::2])))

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
    moved_in = np.einsum('ij,ij->i', Cn - Co, Nn * SIDE) < -0.2      # (only beside the points that came in, off any mouth)
    moved_in &= ~np.array(dress['openL'], bool)[i0 % N]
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
            flip = (dist < 3) & moved_in[k] & (e_new > REACH) & (e_old < REACH + 0.3) & (cells == 1)
            turned += int(flip.sum())
            cells[flip] = 0
            S[box] = cells
            if flip.any() and not CHECK:
                open(fn, 'wb').write(gzip.compress(raw[:o] + S.tobytes() + raw[o + SN * SN:], 6))
print(f'surface: {turned} cells of 1 m2 beside the edge that came in become grass')
