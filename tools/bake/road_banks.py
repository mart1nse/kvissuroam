"""The ground beside the roads, without the stairs of the 2 m height grid (Martin 5 Dec 2026, Pärnu: "taking the big
highway into town, it was the same issue in many places. waves on both sides").

The bake lays every road level from side to side (terrain.py grade_roads) and lets the terrain model's own ground begin
2 m past the road's edge: the bank of the road, its ditch, the cycle path a metre lower. Those run along the road, and a
road that crosses the height grid at an angle gets them in steps: a bank at 20 degrees to the grid is a step every 5.5 m,
the photo's tarmac and its shoulder rise and fall with each one, and a wheel past the white line meets a wave.

What is beside a road runs along it, so here every height node within 14 m of a levelled road takes the mean of the ground along
the road at its own distance from it (a window long enough to hold a step and a half of that road's angle to the grid, 6
to 24 m each way), and then a mean across the road over 3 m each way, which rounds the crease where the bank begins so
that the grid can hold it. The road itself is not touched (the nodes to 1 m past its edge), nor anything within reach of
a building, water, a bridge or its ramps, and paths narrower than the levelled roads are smoothed along themselves, so a
drive over a ditch keeps its fill. A bank keeps its height and its place; a ditch narrower than 4 m comes out shallower; a node that the mean would move
by over 0.6 to 1.2 m (a mound, a pit, a heap beside the road) is left as it is.
Trees are put back on the ground.

  python3 tools/bake/road_banks.py public/data/prn [check]

Run it ONCE on a city's baked squares (a second run smooths what is smooth already, a little more each time), and before
tools/race/audru-ground.py in Pärnu: the Audru circuit's own ground is left alone here (30 m round its lap).
`check` prints what would change and writes nothing.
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
OUT = sys.argv[1]
CHECK = len(sys.argv) > 2 and sys.argv[2] == 'check'
REACH = 14.0                 # m past a levelled road's edge that the ground is evened (in full to 10 m)
PATH = 2.0                   # m beside a path that is evened along the path
BAND = (1.0, 2.5)            # a levelled road's own nodes stay to 1 m past its edge; full effect from 2.5 m
NO_GRADE = ('Rada', 'Kergliiklustee')
L_MIN, L_MAX, TAPS = 6.0, 24.0, 31
ACROSS = 3.0
MOVE = (0.6, 1.2)            # m: a node moved by more than this is left as it is (fading from the first figure)
KEEP_LAPS = {'prn': ('src/race/audru.json', 30.0), 'rpl': ('src/race/rapla.json', 30.0)}       # a circuit whose ground is its own (tools/race/audru-ground.py)

meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SN, DN = meta['surface']['n'], meta['sdf']['n']
DMIN, DSPAN = meta['sdf']['min'], meta['sdf']['max'] - meta['sdf']['min']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HRES = SIZE / (HN - 1)
secs = [(a, b) for a, b, *_ in meta['sector']['list']]
sx0, sz0 = min(a for a, _ in secs), min(b for _, b in secs)
nsx, nsz = max(a for a, _ in secs) - sx0 + 1, max(b for _, b in secs) - sz0 + 1
X0, Z0 = G0 + sx0 * SIZE, G0 + sz0 * SIZE
NXT, NZT = nsx * (HN - 1) + 1, nsz * (HN - 1) + 1
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))

# ---- the squares as one grid of heights; per node: how near a building is, and whether water is
raw = {}
Hq = np.zeros((NZT, NXT), '<u2')
have = np.zeros((NZT, NXT), bool)
near_b = np.full((NZT, NXT), 99.0, 'float32')
wet = np.zeros((NZT, NXT), bool)
for sx, sz in secs:
    d = raw[sx, sz] = gzip.open(f'{OUT}/sec/{sx}_{sz}.kvs').read()
    r0, c0 = (sz - sz0) * (HN - 1), (sx - sx0) * (HN - 1)
    o = 32
    Hq[r0:r0 + HN, c0:c0 + HN] = np.frombuffer(d, '<u2', HN * HN, o).reshape(HN, HN)
    have[r0:r0 + HN, c0:c0 + HN] = True
    o += HN * HN * 2
    S = np.frombuffer(d, 'uint8', SN * SN, o).reshape(SN, SN)
    o += SN * SN
    w = ndimage.binary_dilation(S == 4, iterations=3)
    k = int(round(HRES * SN / SIZE))                       # surface cells a node
    wn = np.zeros((HN, HN), bool)
    idx = np.minimum(np.arange(HN) * k, SN - 1)
    wn |= w[np.ix_(idx, idx)] | w[np.ix_(np.maximum(idx - 1, 0), idx)] | w[np.ix_(idx, np.maximum(idx - 1, 0))] | w[np.ix_(np.maximum(idx - 1, 0), np.maximum(idx - 1, 0))]
    wet[r0:r0 + HN, c0:c0 + HN] |= wn
    D = np.frombuffer(d, 'uint8', DN * DN, o).reshape(DN, DN)
    kd = (DN - 1) // (HN - 1)
    near_b[r0:r0 + HN, c0:c0 + HN] = np.minimum(near_b[r0:r0 + HN, c0:c0 + HN], DMIN + D[::kd, ::kd] / 255.0 * DSPAN)
H = (Hq * Q + OFF).astype('float32')
print(f'{len(secs)} squares, {NXT} x {NZT} nodes')


def bil(G, x, z):
    """G at world points, and whether all four nodes round each are in a square of the map"""
    fx, fz = (x - X0) / HRES, (z - Z0) / HRES
    c, r = np.clip(np.floor(fx).astype(np.int64), 0, NXT - 2), np.clip(np.floor(fz).astype(np.int64), 0, NZT - 2)
    fx, fz = np.clip(fx - c, 0, 1), np.clip(fz - r, 0, 1)
    ok = have[r, c] & have[r, c + 1] & have[r + 1, c] & have[r + 1, c + 1]
    return (G[r, c] * (1 - fx) + G[r, c + 1] * fx) * (1 - fz) + (G[r + 1, c] * (1 - fx) + G[r + 1, c + 1] * fx) * fz, ok


# ---- the roads as chains: pieces that run on into each other (under 35 degrees of a turn) are one line, so the mean
# along a road does not stop at every side street
vec = json.load(open(f'{OUT}/vectors.json'))
roads = []
for r in vec['roads']:
    p = np.array(r['pts'], float)[:, :2]
    keep = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 0.05]
    p = p[keep]
    if len(p) >= 2:
        roads.append((p, r['w'] / 2, r['w'] >= 4.5 and r['type'] not in NO_GRADE))
ends = {}
for i, (p, hw, g) in enumerate(roads):
    for e in (0, 1):
        q = p[0] if e == 0 else p[-1]
        ends.setdefault((round(q[0], 1), round(q[1], 1)), []).append((i, e))


def out_dir(i, e):                   # the direction a road leaves its end in
    p = roads[i][0]
    v = (p[0] - p[min(2, len(p) - 1)]) if e == 0 else (p[-1] - p[max(len(p) - 3, 0)])
    return v / np.hypot(*v)


link = {}
for lst in ends.values():
    if len(lst) < 2:
        continue
    pairs = []
    for a in range(len(lst)):
        for b in range(a + 1, len(lst)):
            if lst[a][0] == lst[b][0] or roads[lst[a][0]][2] != roads[lst[b][0]][2]:
                continue
            turn = np.degrees(np.arccos(np.clip(-np.dot(out_dir(*lst[a]), out_dir(*lst[b])), -1, 1)))
            if turn < 35:
                pairs.append((turn, lst[a], lst[b]))
    for _, a, b in sorted(pairs):
        if a not in link and b not in link:
            link[a], link[b] = b, a
used, chains = set(), []
for i in range(len(roads)):
    if i in used:
        continue
    # walk back to the chain's start, then forward
    cur, e, seen = i, 0, {i}
    while (cur, e) in link and link[cur, e][0] not in seen:
        cur, e2 = link[cur, e]
        e = 1 - e2
        seen.add(cur)
    start, e_in = cur, 1 - e                               # the chain is entered at the far end of `start`
    pts, hws, grade = [], [], roads[start][2]
    cur, e = start, e_in
    walked = set()
    while True:
        walked.add(cur)
        p, hw, _ = roads[cur]
        p = p if e == 1 else p[::-1]                         # e: the end we leave by
        pts.append(p if not pts else p[1:])
        hws.append(np.full(len(p) if len(hws) == 0 else len(p) - 1, hw))
        nxt = link.get((cur, e))
        if nxt is None or nxt[0] in walked:
            break
        cur, e = nxt[0], 1 - nxt[1]
    used |= walked
    chains.append((np.concatenate(pts), np.concatenate(hws), grade))
SP, SNm, SHW, SG, SA, SB, STH = [], [], [], [], [], [], []
n0 = 0
for p, hw, g in chains:
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.r_[0, np.cumsum(seg)]
    n = max(int(s[-1]) + 1, 2)
    t = np.linspace(0, s[-1], n)
    q = np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
    tg = np.gradient(q, axis=0)
    tg = ndimage.uniform_filter1d(tg, min(5, n), axis=0, mode='nearest')
    tg /= np.maximum(np.hypot(tg[:, 0], tg[:, 1]), 1e-9)[:, None]
    SP.append(q)
    SNm.append(np.stack([tg[:, 1], -tg[:, 0]], 1))
    SHW.append(np.interp(t, s, hw))
    SG.append(np.full(n, g))
    SA.append(np.full(n, n0))
    SB.append(np.full(n, n0 + n))
    th = np.abs(np.arctan2(tg[:, 1], tg[:, 0])) % (np.pi / 2)
    STH.append(np.minimum(th, np.pi / 2 - th))
    n0 += n
SP, SNm, SHW, SG, SA, SB, STH = (np.concatenate(v) for v in (SP, SNm, SHW, SG, SA, SB, STH))
STEP = 1.0                                                   # (about: a chain's stations are evenly spaced, a metre or a little less)
print(f'{len(roads)} road pieces in {len(chains)} chains, {len(SP)} stations')

# ---- the nodes within reach of a road, each with the road whose edge is nearest
st_r, st_c = np.round((SP[:, 1] - Z0) / HRES).astype(int), np.round((SP[:, 0] - X0) / HRES).astype(int)
ok = (st_r >= 0) & (st_r < NZT) & (st_c >= 0) & (st_c < NXT)
seed = np.ones((NZT, NXT), bool)
seed[st_r[ok], st_c[ok]] = False
far = ndimage.distance_transform_edt(seed, sampling=HRES)
cand = have & (far <= REACH + SHW.max() + 3) & ~wet
del seed, far
nr, nc = np.nonzero(cand)
NX_, NZ_ = (X0 + nc * HRES).astype('float64'), (Z0 + nr * HRES).astype('float64')
print(f'{len(nr)} nodes near roads')
# (the nearest edge of a levelled road, and of a path or a narrow drive, each looked up among its own kind: the stations
# of a path beside a highway are nearer than the highway's own and would hide it)
rows = np.arange(len(nr))
Q2 = np.stack([NX_, NZ_], 1)
near = {}
for kind in (True, False):
    ids = np.nonzero(SG == kind)[0]
    dist, kk = cKDTree(SP[ids]).query(Q2, k=8, distance_upper_bound=REACH + SHW.max() + 3, workers=-1)
    fin = np.isfinite(dist)
    kk = ids[np.where(fin, kk, 0)]
    ee = np.where(fin, dist - SHW[kk], 1e9)
    j = ee.argmin(1)
    near[kind] = (kk[rows, j], ee[rows, j])
(kg, e_gr), (kn, e_ng) = near[True], near[False]
# (a node is a levelled road's, the one whose edge is nearest; but on a path or a narrow drive and 2 m beside it, it is
# the path's, and is evened along the path: a drive over the road's ditch keeps its fill)
path = (e_ng <= PATH) & (e_ng < e_gr)
ks, e = np.where(path, kn, kg), e_gr
lat = (NX_ - SP[ks, 0]) * SNm[ks, 0] + (NZ_ - SP[ks, 1]) * SNm[ks, 1]
wgt = (1 - smooth((e - (REACH - 4)) / 4)) * smooth((e_gr - BAND[0]) / (BAND[1] - BAND[0])) * smooth((near_b[nr, nc] - 1.0) / 2.5)
wgt *= e < 1e8
# bridges and their ramps
for d in vec.get('decks', []):
    p = np.array(d['pts'], float)[:, :2]
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.r_[0, np.cumsum(seg)]
    t = np.linspace(0, s[-1], max(int(s[-1]), 2))
    q = np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
    dd, _ = cKDTree(q).query(np.stack([NX_, NZ_], 1), distance_upper_bound=d['hw'] + 22)
    wgt *= smooth((dd - d['hw'] - 12) / 8)
city = os.path.basename(os.path.normpath(OUT))
if city in KEEP_LAPS:
    lap = np.array(json.load(open(os.path.join(ROOT, KEEP_LAPS[city][0])))['pts'], float)[:, :2]
    dd, _ = cKDTree(lap).query(np.stack([NX_, NZ_], 1), distance_upper_bound=KEEP_LAPS[city][1] + 12)
    wgt *= smooth((dd - KEEP_LAPS[city][1]) / 10)
m = wgt > 0.004
nr, nc, NX_, NZ_, ks, lat, wgt = nr[m], nc[m], NX_[m], NZ_[m], ks[m], lat[m], wgt[m]
print(f'{len(nr)} nodes to even')

# ---- 1. the mean along the road, at the node's own distance from it
per = HRES / np.maximum(np.tan(STH[ks]), 1e-3)                # m of road to a step of the grid
Lh = np.clip(1.5 * per, L_MIN, L_MAX)
u = np.linspace(-1, 1, TAPS)
hann = 0.5 * (1 + np.cos(np.pi * u))
S1 = np.zeros(len(nr), 'float32')
CH = 200000
for a in range(0, len(nr), CH):
    b = min(a + CH, len(nr))
    off = np.round(Lh[a:b, None] * u[None] / STEP).astype(np.int64)
    idx = ks[a:b, None] + off
    inside = (idx >= SA[ks[a:b]][:, None]) & (idx < SB[ks[a:b]][:, None])
    idx = np.clip(idx, 0, len(SP) - 1)
    x, z = SP[idx, 0] + SNm[idx, 0] * lat[a:b, None], SP[idx, 1] + SNm[idx, 1] * lat[a:b, None]
    h, okk = bil(H, x, z)
    w = hann[None] * inside * okk
    sw = w.sum(1)
    S1[a:b] = np.where(sw > 0.25 * hann.sum(), (w * h).sum(1) / np.maximum(sw, 1e-6), H[nr[a:b], nc[a:b]])
G1 = H.copy()
G1[nr, nc] = H[nr, nc] + wgt * (S1 - H[nr, nc])

# ---- 2. and across it, which rounds the crease where the bank begins
v = np.arange(-ACROSS, ACROSS + 0.01, 1.0)
tri = 1 - np.abs(v) / (ACROSS + 1)
S2 = np.zeros(len(nr), 'float32')
for a in range(0, len(nr), CH):
    b = min(a + CH, len(nr))
    x, z = NX_[a:b, None] + SNm[ks[a:b], 0][:, None] * v[None], NZ_[a:b, None] + SNm[ks[a:b], 1][:, None] * v[None]
    h, okk = bil(G1, x, z)
    w = tri[None] * okk
    S2[a:b] = (w * h).sum(1) / np.maximum(w.sum(1), 1e-6)
# (a node the mean would move by more than a stair of a road's bank can be is something of its own beside the road, a
# mound, a pit, a heap: it stays)
dv = S2 - H[nr, nc]
wgt *= 1 - smooth((np.abs(dv) - MOVE[0]) / (MOVE[1] - MOVE[0]))
H2 = H.copy()
H2[nr, nc] = H[nr, nc] + wgt * dv
if os.environ.get('DBG'):
    qx, qz = map(float, os.environ['DBG'].split(','))
    for j in np.nonzero(np.hypot(NX_ - qx, NZ_ - qz) < 7)[0]:
        print(f'  dbg {NX_[j]:.0f},{NZ_[j]:.0f} road {ks[j]} grade {SG[ks[j]]} hw {SHW[ks[j]]:.1f} lat {lat[j]:+.1f} w {wgt[j]:.2f} h {H[nr[j], nc[j]]:.2f} s1 {S1[j]:.2f} s2 {S2[j]:.2f} L {Lh[j]:.0f}')
ch = np.abs(H2 - H)[nr, nc]
print(f'heights: {int((ch > 0.005).sum())} nodes change, {int((ch > 0.05).sum())} by over 5 cm, {int((ch > 0.2).sum())} by over 20 cm, most {ch.max() * 100:.0f} cm')

# how much the ground rises and falls along lines beside the levelled roads (what a wheel on the shoulder meets):
# the height's departure from its own 9 m running mean along the line, cm rms
gs = np.nonzero(SG)[0][::3]
for eo in (1.5, 2.5, 3.5, 5.0):
    res = []
    for G in (H, H2):
        acc = []
        for side in (1, -1):
            o = side * (SHW[gs] + eo)
            h, okk = bil(G, SP[gs, 0] + SNm[gs, 0] * o, SP[gs, 1] + SNm[gs, 1] * o)
            run = (gs[1:] - gs[:-1] == 3) & (SA[gs[1:]] == SA[gs[:-1]]) & okk[1:] & okk[:-1]
            mid = ndimage.uniform_filter1d(h.astype('float64'), 3)
            acc.append((h - mid)[1:-1][run[1:] & run[:-1]])
        res.append(np.sqrt(np.mean(np.concatenate(acc) ** 2)) * 100)
    print(f'  {eo} m past a road\'s edge: {res[0]:.1f} cm before, {res[1]:.1f} cm after')

if CHECK:
    np.save('/tmp/road_banks_check.npy', H2)
    sys.exit()
Hq2 = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2')
Hq2 = np.where(np.abs(H2 - H) > 0.004, Hq2, Hq)
changed = 0
for sx, sz in secs:
    d = raw[sx, sz]
    r0, c0 = (sz - sz0) * (HN - 1), (sx - sx0) * (HN - 1)
    hq = np.ascontiguousarray(Hq2[r0:r0 + HN, c0:c0 + HN]).tobytes()
    new = d[:32] + hq + d[32 + len(hq):]
    nv, nt = struct.unpack_from('<2I', d, 16)
    o_t = 32 + len(hq) + SN * SN + DN * DN + nv * 15
    if nt:
        tr = np.frombuffer(new, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
        g0, ok0 = bil(H, tr[:, 0].astype('float64'), tr[:, 2].astype('float64'))
        g1, _ = bil(H2, tr[:, 0].astype('float64'), tr[:, 2].astype('float64'))
        mv = ok0 & (np.abs(g1 - g0) > 0.03)
        if mv.any():
            tr[mv, 1] += (g1 - g0)[mv]
            new = new[:o_t] + tr.astype('<f4').tobytes() + new[o_t + nt * 24:]
    if new != d:
        assert len(new) == len(d)
        open(f'{OUT}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(new, 6))
        changed += 1
print('squares changed', changed)
