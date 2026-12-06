"""Toomemägi's banks without the stairs of the 2 m height grid (Martin 6 Dec 2026, on the inside of the Vallikraavi bend:
"these wavy parts have appeared here too", then "ok lets try to fix then yes, the main issue was in the apex itself").

The bake lays each street level and the terrain model's ground begins about a metre past its edge. Where the lap runs
under a steep bank (the hill on the inside of the Vallikraavi bend rises 1.3 m in a metre), the crease at the bank's foot
sits wherever the 2 m grid's nodes fall: from one node to the next along the street it comes 0 or 15 cm up, and the
triangles between them draw it as a saw tooth, with the lap's edge glow and line drawn over it (race.js
levelTrackShoulders, which levels a strip to 2.4 m past the edge as the squares load, moves the crease out but cannot
straighten it).

The brick pavement at the kerb on that side (src/race/baeristreet.js, 0.2 to 2.0 m past the edge) lay over that crease,
and the bank's triangles poked through its outer edge in teeth.

So on the hill side of the bend (STRETCHES; only where a real bank is, the ground BANK m or more above or below the lap at
2 to 6 m past its edge), each height node from FROM to TO m past the edge takes the ground's mean about it:
  - along the lap, ALONG m each way, at its own distance from the edge: the bank's foot comes out at one height down the
    street, not in steps;
  - across it, a tent WIDE m each way: the crease is rounded over more than a grid cell, which the grid can draw;
  - where the pavement runs at the kerb, read from SHIFT m nearer the lap (fading to none by SHIFT_TO m past the edge): the
    bank stands back behind the pavement, which lies flat, as in the street;
  - fading back to the ground as it is from FADE to TO, and nowhere moving a node by more than MOVE (fading out).
Nothing within 2.5 m of a house, 2 m of a wall or 3 m of water, nor the lap itself (to FROM past its edge; race.js levels
that). Trees are put back on the ground. Tartu's squares only (public/data/sec); the other cities are untouched.

  python3 tools/race/toome-banks.py [check]

Run it ONCE on the baked squares, and again after a new bake of them (a second run moves what is moved already). `check` prints what would change.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public', 'data')
CHECK = len(sys.argv) > 1 and sys.argv[1] == 'check'
FROM, FADE, TO = 1.0, 9.0, 11.0               # m past the lap's edge
WIDE = 1.0                                    # m each way across
ALONG = 5.0                                   # m each way along the lap
BANK = 0.6                                    # m above or below the lap at 2 to 6 m past the edge: a bank
MOVE = (1.6, 2.2)                             # m: see `cap`
# where: (first, last point of track.json, side: -1 right, 1 left). The hill on the inside of the Vallikraavi bend only:
# the lap's other banks stand behind stone walls (Vallikraavi by Vilde ja Vine, Vanemuise, Jakobi), whose foot and top
# belong where they are.
STRETCHES = [(225, 305, -1)]
# and where the pavement runs at the kerb (0.2 to 2.0 m past the edge, src/race/baeristreet.js), the bank stands back by
# SHIFT m behind it: (track.json point, m), eased between, back to its own place by SHIFT_TO m past the edge
SHIFT = [(225, 0.0), (244, 0.0), (252, 1.5), (290, 1.5), (300, 0.0)]
SHIFT_FROM, SHIFT_TO = 3.0, 9.0

meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SN, DN = meta['surface']['n'], meta['sdf']['n']
DMIN, DSPAN = meta['sdf']['min'], meta['sdf']['max'] - meta['sdf']['min']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HRES = SIZE / (HN - 1)

lap = json.load(open(os.path.join(ROOT, 'src', 'race', 'track.json')))
P0, HW0 = np.array(lap['pts'], float), np.array(lap['hw'], float)
# the lap every 0.5 m (closed): place, half width, way across (left), distance along
seg = np.roll(P0, -1, 0) - P0
L = np.hypot(seg[:, 0], seg[:, 1])
s0 = np.concatenate([[0], np.cumsum(L)])
LEN = s0[-1]
S = np.arange(0, LEN, 0.5)
IN = {sd: np.zeros(len(S), bool) for sd in (1, -1)}
for a, b, sd in STRETCHES:
    IN[sd] |= (S >= s0[a]) & (S <= s0[b])
SH = np.interp(S, [s0[i] for i, _ in SHIFT], [m for _, m in SHIFT], left=0, right=0)
k = np.searchsorted(s0, S, 'right') - 1
f = (S - s0[k]) / np.maximum(L[k], 1e-9)
P = P0[k] + seg[k] * f[:, None]
HW = HW0[k] + (np.roll(HW0, -1)[k] - HW0[k]) * f
t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
t /= np.hypot(t[:, 0], t[:, 1])[:, None]
NL = np.stack([t[:, 1], -t[:, 0]], 1)
M = len(P)

# the squares the lap comes near
secs_all = [(a, b) for a, b, *_ in meta['sector']['list']]
near = set()
for x, z in P[::8]:
    for dx in (-TO - 20, 0, TO + 20):
        for dz in (-TO - 20, 0, TO + 20):
            near.add((int((x + dx - G0) // SIZE), int((z + dz - G0) // SIZE)))
secs = [s for s in secs_all if s in near]
sx0, sz0 = min(a for a, _ in secs), min(b for _, b in secs)
nsx, nsz = max(a for a, _ in secs) - sx0 + 1, max(b for _, b in secs) - sz0 + 1
X0, Z0 = G0 + sx0 * SIZE, G0 + sz0 * SIZE
NXT, NZT = nsx * (HN - 1) + 1, nsz * (HN - 1) + 1
raw = {}
Hq = np.zeros((NZT, NXT), '<u2')
have = np.zeros((NZT, NXT), bool)
near_b = np.full((NZT, NXT), 99.0, 'float32')
wet = np.zeros((NZT, NXT), bool)
trees, walls = [], []
for sx, sz in secs:
    d = raw[sx, sz] = gzip.open(f'{OUT}/sec/{sx}_{sz}.kvs').read()
    r0, c0 = (sz - sz0) * (HN - 1), (sx - sx0) * (HN - 1)
    o = 32
    Hq[r0:r0 + HN, c0:c0 + HN] = np.frombuffer(d, '<u2', HN * HN, o).reshape(HN, HN)
    have[r0:r0 + HN, c0:c0 + HN] = True
    o += HN * HN * 2
    Sf = np.frombuffer(d, 'uint8', SN * SN, o).reshape(SN, SN)
    o += SN * SN
    w = ndimage.binary_dilation(Sf == 4, iterations=3)
    kk = int(round(HRES * SN / SIZE))
    idx = np.minimum(np.arange(HN) * kk, SN - 1)
    wet[r0:r0 + HN, c0:c0 + HN] |= w[np.ix_(idx, idx)]
    D = np.frombuffer(d, 'uint8', DN * DN, o).reshape(DN, DN)
    kd = (DN - 1) // (HN - 1)
    near_b[r0:r0 + HN, c0:c0 + HN] = np.minimum(near_b[r0:r0 + HN, c0:c0 + HN], DMIN + D[::kd, ::kd] / 255.0 * DSPAN)
    nv, nt = struct.unpack_from('<2I', d, 16)
    if nt:
        o_t = 32 + HN * HN * 2 + SN * SN + DN * DN + nv * 15
        trees.append(np.frombuffer(d, '<f4', nt * 6, o_t).reshape(-1, 6)[:, [0, 2]].astype('float64'))
    if nv:
        # (the houses' upright triangles, x0 + q * 0.05: their edges every 0.5 m)
        pq = np.frombuffer(d, '<i2', nv * 3, 32 + HN * HN * 2 + SN * SN + DN * DN).reshape(-1, 3, 3)[:, :, [0, 2]] * 0.05
        pq = pq + [G0 + sx * SIZE, G0 + sz * SIZE]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            for f in np.arange(0, 1.0, 0.1):
                walls.append(pq[:, a] + (pq[:, b] - pq[:, a]) * f)
H = (Hq * Q + OFF).astype('float64')
print(f'{len(secs)} squares by the lap, {NXT} x {NZT} nodes')


def bil(G, x, z):
    fx, fz = (x - X0) / HRES, (z - Z0) / HRES
    c, r = np.clip(np.floor(fx).astype(np.int64), 0, NXT - 2), np.clip(np.floor(fz).astype(np.int64), 0, NZT - 2)
    fx, fz = np.clip(fx - c, 0, 1), np.clip(fz - r, 0, 1)
    return (G[r, c] * (1 - fx) + G[r, c + 1] * fx) * (1 - fz) + (G[r + 1, c] * (1 - fx) + G[r + 1, c + 1] * fx) * fz


smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))

# the nodes near the lap: nearest point of the lap, side, distance past the edge
tree = cKDTree(P)
cs, rs = np.meshgrid(np.arange(NXT), np.arange(NZT))
xs, zs = X0 + cs * HRES, Z0 + rs * HRES
dist, near_i = tree.query(np.stack([xs.ravel(), zs.ravel()], 1), distance_upper_bound=12 + TO)
ok = np.isfinite(dist)
cand = np.flatnonzero(ok)
ni = near_i[cand]
nx, nz = xs.ravel()[cand], zs.ravel()[cand]
lat = (nx - P[ni, 0]) * NL[ni, 0] + (nz - P[ni, 1]) * NL[ni, 1]
side = np.sign(lat)
past = np.abs(lat) - HW[ni]
keep = (past > FROM) & (past < TO)
cand, ni, side, past = cand[keep], ni[keep], side[keep], past[keep]
rr, cc = cand // NXT, cand % NXT
# (houses keep their own baked foot: none within 2.5 m of a house's wall, nor 2 m of a wall; trees go with the ground)
house_d = cKDTree(np.concatenate(walls)).query(np.stack([xs.ravel()[cand], zs.ravel()[cand]], 1))[0]
tree_d = cKDTree(np.concatenate(trees)).query(np.stack([xs.ravel()[cand], zs.ravel()[cand]], 1))[0] if trees else np.full(len(cand), 99.0)
wall = (near_b[rr, cc] < 2.0) & (tree_d > near_b[rr, cc] + 1.0)      # near a wall (the obstacle field, not a trunk)
keep = have[rr, cc] & (house_d > 2.5) & ~wall & ~wet[rr, cc] & np.where(side > 0, IN[1][ni], IN[-1][ni])
cand, ni, side, past, rr, cc = cand[keep], ni[keep], side[keep], past[keep], rr[keep], cc[keep]
print(f'{len(cand)} nodes 1 to {TO:.0f} m past the lap\'s edges')


def at_side(i, sd, d):
    """the ground at lap places i, side sd, d m past the edge"""
    o = sd * (HW[i] + d)
    return bil(H, P[i, 0] + NL[i, 0] * o, P[i, 1] + NL[i, 1] * o)


# where a bank is: per lap place and side, the ground at 2 to 6 m past the edge against the lap's middle
mid_h = bil(H, P[:, 0], P[:, 1])
bank = {}
for sd in (1, -1):
    hh = np.stack([at_side(np.arange(M), sd, d) for d in (2.0, 3.0, 4.0, 5.0, 6.0)], 1) - mid_h[:, None]
    big = np.max(np.abs(hh), 1) >= BANK
    # (a bank somewhere within ALONG + 4 m along counts, so its ends ease too)
    bank[sd] = ndimage.maximum_filter1d(big.astype(np.uint8), int((ALONG + 4) / 0.5) * 2 + 1, mode='wrap') > 0
is_bank = np.where(side > 0, bank[1][ni], bank[-1][ni])
cand, ni, side, past, rr, cc = cand[is_bank], ni[is_bank], side[is_bank], past[is_bank], rr[is_bank], cc[is_bank]
print(f'{len(cand)} of them beside a bank')

# the ground's mean along the lap (ALONG m each way) and across it (a tent WIDE m each way) about the node: along, the
# bank's foot comes out at one height down the street, not in steps; across, its crease is rounded over two grid cells and
# more, which the grid can draw. The lap's own height counts to FROM past the edge (the verge levelled by race.js).
steps = np.arange(-ALONG, ALONG + 0.01, 0.5)
across = np.arange(-WIDE, WIDE + 0.01, 0.5)
acc = np.zeros(len(cand))
wsum = 0.0
for q in across:
    w = 1 - abs(q) / (WIDE + 0.5)
    pq = past + q
    for a in steps:
        j = (ni + int(round(a / 0.5))) % M
        src = pq - SH[j] * (1 - smooth((pq - SHIFT_FROM) / (SHIFT_TO - SHIFT_FROM)))   # (the bank standing back)
        v = at_side(j, side, np.maximum(src, FROM))
        acc += w * np.where(src < FROM, bil(H, P[j, 0], P[j, 1]), v)
    wsum += w * len(steps)
target = acc / wsum
old = H[rr, cc]
# (none where it would move a node by over MOVE, fading from the first figure)
cap = 1 - smooth((np.abs(target - old) - MOVE[0]) / (MOVE[1] - MOVE[0]))
target = old + (target - old) * cap
# fading back to the ground as it is from FADE to TO
back = smooth((past - FADE) / (TO - FADE))
new = target * (1 - back) + old * back
H2 = H.copy()
H2[rr, cc] = new
mv = np.abs(new - old)
print(f'moved: mean {mv.mean() * 100:.1f} cm, 95 % under {np.percentile(mv, 95) * 100:.1f} cm, most {mv.max() * 100:.0f} cm')


# how even the ground is along the lap at 1.5 to 4 m past each edge, before and after (cm rms from a 3-point mean)
def wobble(G):
    out = []
    for d in (1.5, 2.5, 3.5):
        r = []
        for sd in (1, -1):
            hb = bank[sd] & IN[sd]
            o = sd * (HW + d)
            h = bil(G, P[:, 0] + NL[:, 0] * o, P[:, 1] + NL[:, 1] * o)[::2]
            m = ndimage.uniform_filter1d(h, 5, mode='wrap')
            r.append((h - m)[hb[::2]])
        out.append(np.sqrt(np.mean(np.concatenate(r) ** 2)) * 100)
    return out


wb, wa = wobble(H), wobble(H2)
for d, b, a in zip((1.5, 2.5, 3.5), wb, wa):
    print(f'  beside banks, {d} m past the edge: waves {b:.1f} cm before, {a:.1f} cm after')

if CHECK:
    np.save('/tmp/toome_banks_check.npy', H2)
    sys.exit()
Hq2 = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2')
Hq2 = np.where(np.abs(H2 - H) > 0.004, Hq2, Hq)
changed = 0
for sx, sz in secs:
    d = raw[sx, sz]
    r0, c0 = (sz - sz0) * (HN - 1), (sx - sx0) * (HN - 1)
    hq = np.ascontiguousarray(Hq2[r0:r0 + HN, c0:c0 + HN]).tobytes()
    new_b = d[:32] + hq + d[32 + len(hq):]
    nv, nt = struct.unpack_from('<2I', d, 16)
    o_t = 32 + len(hq) + SN * SN + DN * DN + nv * 15
    if nt:
        tr = np.frombuffer(new_b, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
        g0 = bil(H, tr[:, 0].astype('float64'), tr[:, 2].astype('float64'))
        g1 = bil(H2, tr[:, 0].astype('float64'), tr[:, 2].astype('float64'))
        m = np.abs(g1 - g0) > 0.03
        if m.any():
            tr[m, 1] += (g1 - g0)[m]
            new_b = new_b[:o_t] + tr.astype('<f4').tobytes() + new_b[o_t + nt * 24:]
    if new_b != d:
        assert len(new_b) == len(d)
        open(f'{OUT}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(new_b, 6))
        changed += 1
print('squares changed', changed)
