"""The Biķernieki track's own ground and forest in the map's five squares (tools/riga/bikernieki/README.md, step 5).

    python3 tools/riga/bikernieki/ground.py heights.npz trees.npz [check]

The city's bake has the laser flight at the map's 2 m nodes and knows nothing of the track. Inside the track's outline (box.json):
 - across the track the ground at each station is one even curve from border to border, fitted to the laser's points (lap.py: height,
   tilt, hollow, evened along the lap), so a bend keeps the bank it has and a lap has no steps; it goes on for BESIDE metres past
   each border, under the kerbs and the walls' feet, and eases into the laser's own ground over FADE more;
 - beside it the laser's ground as it is: ditches, earth banks, the hollows under the pines; the 2 m nodes are fitted so that what the
   game reads between them lies nearest to all that;
 - under a wall, a rail or a fence it is evened along its line (`footings`): the laser's ground there is full of the wall itself, of kerbs,
   weeds and heaps, and each block took a step of its own, so a straight wall's top ran in waves;
 - it eases into the city's ground over the outline's last RIM metres, so nothing outside changes;
 - what a wheel is on: tarmac, gravel, sand and earth where the plan has them (plan.py), grass elsewhere;
 - the trees are the forest's own, one by one (trees.py), and the young ones and bushes under them where the laser saw something
   between 1 and 6 m; none on what is paved or gravel, none before a wall or fence; the city's trees there go;
 - the plain blocks of the houses the track has models for go (HOUSES in the plan), and the obstacle field is made again.
Writes public/data/riga/bake/bikernieki-ground.bin too: the heights beside the lap as one small file (the track is built whole
while its far squares are not in the page yet), and the station heights as the game reads them into bikernieki-shape.json.
Run again after every bake of these squares; a second run changes nothing. Then paint.py.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
import shapely
from affine import Affine
from rasterio import features
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

import frame as F
import lap

HERE = f'{F.ROOT}/tools/riga/bikernieki'
PLAN = f'{F.ROOT}/src/world/riga/bikernieki-plan.json'
OUT = f'{F.RIGA}/bake/bikernieki-ground.bin'
RX_SHAPE = f'{F.ROOT}/src/world/riga/bikrx-shape.json'
HN, SN, DN, Q, OFF, S, G0 = 321, 640, 1281, 0.01, -100.0, F.S, F.G0
BESIDE, FADE, RIM = 1.6, 3.0, 14.0
REACH = 46.0                                    # m to each side of the lap the small file goes: stands and masts stand on it
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
rng = np.random.default_rng(1966)               # (the year the track was opened)


def plan():
    return {**json.load(open(PLAN)), **json.load(open(f'{HERE}/marks.json'))} if os.path.exists(PLAN) else {}          # (marks.json: the houses' places and where no tree stands)


def even_ground(path):
    """The laser's ground on its half metre grid with the track evened in it."""
    g, x0, z0, st, read = F.laser(path)
    h = g['h'].astype(float)
    c = lap.fitted(F.L, F.R, lambda p: read(h, p[:, 0], p[:, 1]))[-1]
    nz, nx = h.shape
    X, Z = np.meshgrid(x0 + np.arange(nx) * st, z0 + np.arange(nz) * st)
    m, q, out = F.of(X, Z, F.W.max() / 2 + BESIDE + FADE + 2)
    ok = np.isfinite(out)
    f = m[ok] / F.STEP
    a = np.floor(f).astype(int)
    e = f - a
    to = lambda v: v[a % F.N] * (1 - e) + v[(a + 1) % F.N] * e
    half = to(F.W) / 2
    p = np.clip(q[ok], -half, half)
    y = to(c[:, 0]) + to(c[:, 1]) * q[ok] + to(c[:, 2]) * (p * p + 2 * p * (q[ok] - p))
    w = smooth(1 - (out[ok] - BESIDE) / FADE)
    h[ok] += w * (y - h[ok])
    return h, x0, z0, st, c, g


# (what runs along the ground: metres it is evened over, the most it may move. A wall's blocks were set level; a fence goes with the land more)
LEVEL = {**{k: (6.0, 0.45) for k in ('block', 'long', 'mossy', 'painted', 'jersey', 'jerseygrey', 'pitwall', 'panel', 'scuffpanel', 'tallpanel', 'whitewall', 'oldwall', 'palewall', 'limewall', 'barepanel',
                                    'beltlong', 'beltwall', 'beltred', 'belttyres', 'tyrestack', 'tyrered', 'tyreblock', 'tyrerow', 'gwall', 'gravwall')},
         **{k: (3.5, 0.3) for k in ('pipefence', 'catch', 'catchflat', 'trapfence', 'trapflat', 'trapfence6', 'chainlink', 'stockfence', 'rail2', 'rail2foot', 'rail3', 'rail3w', 'whiterail', 'whiterailshort', 'cablerail')}}


def footings(h, x0, z0, st, out, P):
    """The ground under each wall and fence evened along its line, 0.9 m to each side of it and easing out over 2 m more; not on the track or right
    beside it, where the ground is the track's own curve, nor by a tunnel's mouth."""
    rd = lambda p: ndimage.map_coordinates(h, [(p[:, 1] - z0) / st, (p[:, 0] - x0) / st], order=1, mode='nearest')
    pts, move, heavy, before, after = [], [], [], [], []
    for kind, _, flat, *_ in P.get('runs', []):
        if kind not in LEVEL:
            continue
        over, most = LEVEL[kind]
        a = np.array(flat, float).reshape(-1, 2)
        line = np.concatenate([np.array([F.at(m0 + (m1 - m0) * t, q0 + (q1 - q0) * t) for t in np.arange(0, 1, 1 / max(1, np.ceil(abs(m1 - m0) + abs(q1 - q0))))]).reshape(-1, 2)
                               for (m0, q0), (m1, q1) in zip(a, a[1:])] + [np.array([F.at(*a[-1])]).reshape(-1, 2)])
        far = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
        if far[-1] < 5:
            continue
        t = np.arange(0, far[-1] + 0.25, 0.5)
        p = np.c_[np.interp(t, far, line[:, 0]), np.interp(t, far, line[:, 1])]
        y = rd(p)
        # (a bump is taken off, the land's own slope kept: a line through the first and last metres goes out before the evening and in again after it)
        run = np.interp(t, [t[0], t[-1]], [y[:6].mean(), y[-6:].mean()])
        want = run + ndimage.gaussian_filter1d(ndimage.median_filter(y - run, 9, mode='nearest'), over / 0.5, mode='nearest')
        d = np.clip(want - y, -most, most)
        pts.append(p), move.append(want), heavy.append(np.full(len(p), 2.0 if over > 5 else 1.0))
        before.append(np.abs(np.diff(y, 2)).mean()), after.append(np.abs(np.diff(y + d, 2)).mean())
    pts, move, heavy = np.concatenate(pts), np.concatenate(move), np.concatenate(heavy)
    j, i = np.indices(h.shape)
    X, Z = x0 + i * st, z0 + j * st
    ok = np.isfinite(out) & (out > 0.3)
    d, k = cKDTree(pts).query(np.c_[X[ok], Z[ok]], k=8, distance_upper_bound=2.9)
    w = np.where(np.isfinite(d), heavy[np.minimum(k, len(pts) - 1)] * smooth((2.9 - np.where(np.isfinite(d), d, 9)) / 2.0) ** 2, 0)
    y = (w * move[np.minimum(k, len(pts) - 1)]).sum(1) / np.maximum(w.sum(1), 1e-9)
    share = smooth((2.9 - np.minimum(d[:, 0], 9)) / 2.0) * smooth((out[ok] - 0.3) / 1.0)
    for n, x, z, *_ in P['things']:
        if n in ('tunnelmouth', 'tunnelwide'):
            share *= smooth((np.hypot(X[ok] - x, Z[ok] - z) - 9) / 4)
    was = h[ok]
    h = h.copy()
    h[ok] = was + share * np.clip(y - was, -0.45, 0.45)
    print(f'walls and fences: {len(before)} lines evened; the ground under them turns {np.mean(before) * 100:.1f} cm from step to step before, {np.mean(after) * 100:.1f} after; moved {np.abs(h[ok] - was)[share > 0.5].mean() * 100:.0f} cm on average')
    return h


def nodes(h, st):
    """The 2 m nodes whose reading between them lies nearest to the half metre grid."""
    k = round(2 / st)

    def base(n):
        t = np.arange(n) / k
        i = np.minimum(np.floor(t).astype(int), (n - 1) // k - 1)
        e = t - i
        return sparse.csr_matrix((np.r_[1 - e, e], (np.r_[np.arange(n), np.arange(n)], np.r_[i, i + 1])), (n, (n - 1) // k + 1))
    bz, bx = base(h.shape[0]), base(h.shape[1])
    solve = lambda b: splu((b.T @ b + 1e-6 * sparse.eye(b.shape[1])).tocsc()).solve
    return solve(bx)(solve(bz)(bz.T @ h @ bx).T).T


def mouths(Nn, h, st, x0, z0, P):
    """Where a walkers' tunnel under the track comes out (`tunnelmouth` in the plan): the shoulder level right up to the portal, the cut's floor from
    there on. The fitted nodes swing over and under such a step, so there they are the laser's own readings."""
    j, i = np.indices(Nn.shape)
    X, Z = x0 + i * 2.0, z0 + j * 2.0
    for n, x, z, yaw, _ in P['things']:
        if n not in ('tunnelmouth', 'tunnelwide'):
            continue
        half, high = (2.4, 2.75) if n == 'tunnelmouth' else (3.0, 2.25)
        c, s = np.cos(yaw), np.sin(yaw)
        at = lambda u, v: h[np.round((z - u * s + v * c - z0) / st).astype(int), np.round((x + u * c + v * s - x0) / st).astype(int)]
        g = np.arange(-1.2, 1.3, 0.4)
        top = float(np.median([at(g * 3, np.full(len(g), v)) for v in (-4.6, -4.0, -3.4)]))
        floor = float(np.median([at(g, np.full(len(g), v)) for v in (0.5, 1.0, 1.5, 2.0)]))
        u, v = (X - x) * c - (Z - z) * s, (X - x) * s + (Z - z) * c
        near = (np.abs(u) < 7.5) & (v > -6.5) & (v < 9)
        Nn[near] = ndimage.map_coordinates(h, [(Z[near] - z0) / st, (X[near] - x0) / st], order=1)
        behind, before = near & (v <= np.where(np.abs(u) < half, -0.8, 0.2)) & (np.abs(u) < 6.5), near & (v > -0.8) & (np.abs(u) < half)
        Nn[behind] = np.maximum(Nn[behind], top - 0.02 - 0.22 * np.clip(np.abs(u[behind]) - half - 0.4, 0, None))      # (easing off to the sides: a fence's bay stood in a step)
        Nn[before & (v < 2.6)] = floor
        ramp = before & (v >= 2.6) & (v < 6)
        Nn[ramp] = np.clip(Nn[ramp], floor - 0.1, floor + 0.05 + 0.2 * (v[ramp] - 2.6))
        wings = near & (v > 0.2) & (v < 5.2) & (np.abs(u) >= half) & (np.abs(u) < half + 2.4)          # (the bank stays under the wings' tops: a path's bank came over one)
        Nn[wings] = np.minimum(Nn[wings], floor + high - 0.12 - (high - 0.35) / 4.4 * np.clip(v[wings], 0, 4.4))
        print(f'tunnel mouth at {x:.0f}, {z:.0f}: its floor {top - floor:.2f} m under the shoulder')
    return Nn


def polys(rings):
    out = [shapely.Polygon(r).buffer(0) for r in rings if len(r) > 2]
    return shapely.unary_union(out) if out else shapely.Polygon()


def tarmac():
    ring = [shapely.Polygon(r).buffer(0) for r in (F.L, F.R)]
    ring.sort(key=lambda p: p.area)
    return ring[1].difference(ring[0])


def barriers(P):
    """For each side the farthest wall or fence within 16 m of the border at each metre of the lap (m from the border), 0 where none."""
    n = int(F.LEN)
    far = {-1: np.zeros(n), 1: np.zeros(n)}
    for r in P.get('runs', []):
        side, line = r[1], np.array(r[2], float).reshape(-1, 2)
        for (m0, q0), (m1, q1) in zip(line, line[1:]):
            k = max(2, int(abs(m1 - m0) * 2))
            t = np.linspace(0, 1, k)
            m, q = (m0 + (m1 - m0) * t) % F.LEN, q0 + (q1 - q0) * t
            i = np.floor(m).astype(int) % n
            d = q * side - np.interp(m, np.arange(F.N + 1) * F.STEP, np.r_[F.W, F.W[:1]]) / 2
            ok = (d > 0) & (d < 16)
            np.maximum.at(far[side], i[ok], d[ok])
    return {s: ndimage.maximum_filter1d(v, 3, mode='wrap') for s, v in far.items()}


def forest(path, P, hard, g, built):
    """x, z, height, crown, kind of every tree of the track's."""
    t = np.load(path)
    A = np.c_[t['x'], t['z'], t['h'], t['wide'], t['kind']]
    # (single ones seen in the recordings, in place of what the laser has there: plants.json)
    own = np.array([[*F.at(np.array([m]), np.array([q]))[0], h, w, k] for m, q, h, w, k, _ in json.load(open(f'{HERE}/plants.json')).get('trees', [])], float).reshape(-1, 5)
    A = np.r_[own, A[cKDTree(own[:, :2]).query(A[:, :2])[0] > 5]]
    # what stands between 1 and 6 m under them, within 45 m of the lap: a bush or a young tree for every so much of it
    low, x0, z0 = g['low'], float(g['x0']), float(g['z0'])
    j, i = np.nonzero(ndimage.uniform_filter(low, 3) > 0.16)
    x, z = x0 + i * 2 + rng.random(len(i)) * 2, z0 + j * 2 + rng.random(len(i)) * 2
    out = F.of(x, z)[2]
    keep = (out < 45) & (rng.random(len(x)) < np.clip(low[j, i] * 1.5, 0, 1))
    x, z, share = x[keep], z[keep], low[j, i][keep]
    pick = np.ones(len(x), bool)
    for a, b in cKDTree(np.c_[x, z]).query_pairs(3.6, output_type='ndarray'):
        if pick[a] and pick[b]:
            pick[b] = False
    x, z, share = x[pick], z[pick], share[pick]
    h = 2.2 + 3.8 * rng.random(len(x)) ** 1.6 + share * 1.2
    kind = rng.choice([8, 8, 4, 7, 1, 0, 2], len(x))
    B = np.c_[x, z, h, np.clip(h * np.where(kind == 4, 0.42, 0.75), 1.4, 4.2), kind]
    B = B[cKDTree(A[:, :2]).query(B[:, :2])[0] > 1.3]
    # (what the laser met between 1 and 6 m beside a stand, a hut or a fence is their own rails, seats and wires)
    B = B[~shapely.contains_xy(built.buffer(4.5), B[:, 0], B[:, 1])]
    # (felled since the laser flew: whole pieces of wood, and lamps, poles and wires it took for trees, plants.json)
    P_ = json.load(open(f'{HERE}/plants.json'))
    # (tall broadleaves among the pines, as the recordings and street photographs have them)
    L = np.array([[*F.at(np.array([m]), np.array([rng.uniform(min(q0, q1), max(q0, q1))]))[0], h, 0.5 * h, rng.choice(kinds)]
                  for m0, m1, q0, q1, step, h0, h1, kinds, _ in P_.get('leafy', []) for m in np.arange(m0 + step / 2, m1, step) for h in [rng.uniform(h0, h1)]], float).reshape(-1, 5)
    if len(L):
        B = np.r_[B, L[cKDTree(A[:, :2]).query(L[:, :2])[0] > 1.6]]
    T = np.r_[A, B]
    m, q, out = F.of(T[:, 0], T[:, 1])                               # (farther than 60 m from the lap `of` knows no metre)
    cut = np.isfinite(out) & shapely.contains_xy(polys(P_.get('felled', [])), m, q) & (T[:, 2] > 3)
    cut[:len(own)] = False
    T = T[~cut]
    # a crown leans out over the track to the light, its stem stands behind the fence
    m, q, out = F.of(T[:, 0], T[:, 1])
    side = np.where(q < 0, -1, 1)
    far = barriers(P)
    k = np.floor(np.where(np.isfinite(out), m, 0)).astype(int) % int(F.LEN)
    need = np.where(side < 0, far[-1][k], far[1][k])
    # (a low one's green reaches the ground: it stands so far back that only its tips come over the wall)
    skirt = np.where(T[:, 2] < 14, np.where(T[:, 4] == 4, 0.42, 0.24) * T[:, 3], 0)
    need = np.where(need > 0, need + 0.9 + skirt, 2.6 + skirt)
    push = np.isfinite(out) & (out < need)
    gone = push & (out < need - 5.5) & (T[:, 2] < 9)                    # (small ones that would have to go far: none)
    half = np.interp(m, np.arange(F.N + 1) * F.STEP, np.r_[F.W, F.W[:1]]) / 2
    T[push, :2] = F.at(m[push], (side * (half + need + rng.random(len(T)) * 1.1))[push])
    bad = gone | shapely.contains_xy(hard.buffer(1.1), T[:, 0], T[:, 1])
    T = T[~bad]
    T = T[np.argsort(-T[:, 2])]
    ok = np.ones(len(T), bool)
    for a, b in cKDTree(T[:, :2]).query_pairs(1.5, output_type='ndarray'):
        ok[max(a, b)] = False
    return T[ok], len(A), len(B)


def main():
    check = 'check' in sys.argv[3:]
    P = plan()
    h, x0, z0, st, c, g = even_ground(sys.argv[1])
    # (the hairpin's gravel lies flat: the heaps on it were there on the day the laser flew)
    Xg, Zg = np.meshgrid(x0 + np.arange(h.shape[1]) * st, z0 + np.arange(h.shape[0]) * st)
    mm, qq, past = F.of(Xg, Zg, 60)
    bed = shapely.contains_xy(polys(P['areas']['gravel']), Xg, Zg) & (mm > 494) & (mm < 576) & (qq < 0)
    low = ndimage.uniform_filter(ndimage.minimum_filter(h, 15), 15)
    h = np.where(bed, np.minimum(h, low + 0.15), h)
    h = footings(h, x0, z0, st, past, P)
    Nn = mouths(nodes(h, st), h, st, x0, z0, P)
    ring = tarmac()
    area = {k: polys(P.get('areas', {}).get(k, [])) for k in ('paved', 'gravel', 'sand', 'earth', 'dust')}
    hard = shapely.unary_union([ring, *area.values()])
    houses = polys(P.get('houses', []))
    edge = shapely.Polygon(F.outline())
    T, na, nb = forest(sys.argv[2], P, shapely.unary_union([hard, houses.buffer(0.6), polys(P.get('free', []))]), g, houses)
    print(f'{na} trees of the laser, {nb} young ones and bushes under them; {len(T)} stand')
    rd = lambda A, x, z: ndimage.map_coordinates(A, [(np.asarray(z) - z0) / 2, (np.asarray(x) - x0) / 2], order=1, mode='nearest')
    if check:
        return report(Nn, rd, c, h, st, x0, z0)
    for name in F.SQUARES:
        sx, sz = map(int, name.split('_'))
        X0, Z0 = G0 + sx * S, G0 + sz * S
        path = f'{F.RIGA}/sec/{name}.kvs'
        r = gzip.open(path).read()
        old = np.frombuffer(r, '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF
        X, Z = np.meshgrid(X0 + np.arange(HN) * 2.0, Z0 + np.arange(HN) * 2.0)
        inside = shapely.contains_xy(edge, X, Z)
        d = np.where(inside, shapely.distance(edge.exterior, shapely.points(X, Z)), 0) if inside.any() else np.zeros_like(X)
        w = smooth(d / RIM)
        # (the lake behind the left rail at m 1430: its bed is the city's, dug under the water the laser flew over)
        wet = np.frombuffer(r, 'u1', SN * SN, 32 + HN * HN * 2).reshape(SN, SN) == 4
        if wet.any():
            w = w * smooth((ndimage.distance_transform_edt(~np.pad(wet, ((0, 1), (0, 1)), mode='edge'))[::2, ::2] - 1) / 4)
        hq = np.clip(np.round((old + w * (rd(Nn, X, Z) - old) - OFF) / Q), 0, 65535).astype('<u2')
        new = hq * Q + OFF
        ch = np.abs(new - old)
        # what a wheel is on
        o = 32 + HN * HN * 2
        sur = np.frombuffer(r, 'u1', SN * SN, o).reshape(SN, SN).copy()
        gx, gz = np.meshgrid(X0 + np.arange(SN) + 0.5, Z0 + np.arange(SN) + 0.5)
        ours = shapely.contains_xy(edge.buffer(-4), gx, gz) & (sur != 4)
        sur[ours] = 0
        for k, v in (('earth', 3), ('dust', 3), ('sand', 2), ('gravel', 2), ('paved', 1)):
            if not area[k].is_empty:
                sur[ours & shapely.contains_xy(area[k], gx, gz)] = v
        sur[shapely.contains_xy(ring.buffer(0.5), gx, gz)] = 1
        o += SN * SN
        nv, nt = struct.unpack_from('<2I', r, 16)
        sdf = np.frombuffer(r, 'u1', DN * DN, o).reshape(DN, DN)
        b0 = o + DN * DN
        walls, V, gone = kept(r, b0, nv, X0, Z0, houses)
        t0 = b0 + nv * 15
        tr = np.frombuffer(r, '<f4', nt * 6, t0).reshape(-1, 6).copy()
        if nt:
            tr = tr[~shapely.contains_xy(edge, tr[:, 0], tr[:, 2])]
            read = lambda A: ndimage.map_coordinates(A, [(tr[:, 2] - Z0) / 2, (tr[:, 0] - X0) / 2], order=1, mode='nearest')
            tr[:, 1] += read(new) - read(old)
        q = T[(T[:, 0] >= X0) & (T[:, 0] < X0 + S) & (T[:, 1] >= Z0) & (T[:, 1] < Z0 + S)]
        q = q[~wet[(q[:, 1] - Z0).astype(int).clip(0, SN - 1), (q[:, 0] - X0).astype(int).clip(0, SN - 1)]]
        y = ndimage.map_coordinates(new, [(q[:, 1] - Z0) / 2, (q[:, 0] - X0) / 2], order=1, mode='nearest')
        tr = np.r_[tr, np.c_[q[:, 0], y - 0.05, q[:, 1], q[:, 2], q[:, 3], 16 + q[:, 4]]].astype('<f4')
        sdf = field(sdf, V, tr, X0, Z0, edge)
        head = bytearray(r[:32])
        struct.pack_into('<2I', head, 16, len(walls) // 15, len(tr))
        with open(path, 'wb') as f:
            f.write(gzip.compress(bytes(head) + hq.tobytes() + sur.tobytes() + sdf.tobytes() + walls + tr.tobytes(), 9, mtime=0))
        print(f'{name}: {int((ch > 0.05).sum())} nodes change by over 5 cm, most {ch.max():.2f} m; {len(tr)} trees; {gone} triangles of plain houses go; {os.path.getsize(path) / 1e6:.2f} MB')
    report(Nn, rd, c, h, st, x0, z0)
    d = json.load(open(F.SHAPE))
    d['y'], d['tilt'] = np.round(rd(np.round(Nn, 2), *F.M.T), 3).tolist(), np.round(c[:, 1], 4).tolist()
    json.dump(d, open(F.SHAPE, 'w'), separators=(',', ':'))
    band()


def kept(r, b0, nv, X0, Z0, houses):
    """The square's wall triangles without the houses the track has models for: their bytes, and their outlines from above."""
    raw = [np.frombuffer(r, 'u1', nv * n, b0 + nv * a).reshape(nv, n) for n, a in ((6, 0), (3, 6), (3, 9), (1, 12), (2, 13))]
    if not nv:
        return b'', np.zeros((0, 3, 2)), 0
    pq = np.frombuffer(r, '<i2', nv * 3, b0).reshape(-1, 3)
    V = np.c_[pq[:, 0] * 0.05 + X0, pq[:, 2] * 0.05 + Z0].reshape(-1, 3, 2)
    base = np.frombuffer(r, '<i2', nv, b0 + nv * 13).reshape(-1, 3)[:, 0]
    drop = np.zeros(len(V), bool)
    if not houses.is_empty:
        mid = V.mean(1)
        hit = shapely.contains_xy(houses, mid[:, 0], mid[:, 1])
        for v in np.unique(base[hit]):              # (a house's triangles share its base: all of it goes, not a corner)
            of = base == v
            near = of & (shapely.distance(houses, shapely.points(mid)) < 4)
            drop |= near
    keep = np.repeat(~drop, 3)
    return b''.join(a[keep].tobytes() for a in raw), V[~drop], int(drop.sum())


def field(sdf, V, tr, X0, Z0, edge):
    """How far the nearest wall or stem is, made again inside the outline and 13 m round it."""
    pad, res = 16.0, 0.25
    n = int((S + 2 * pad) / res)
    ax, az = X0 - pad - res / 2, Z0 - pad - res / 2
    shapes = [(shapely.Polygon(t), 1) for t in V if abs((t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])) > 0.02]
    occ = features.rasterize(shapes, (n, n), transform=Affine(res, 0, ax, 0, res, az), all_touched=True) > 0 if shapes else np.zeros((n, n), bool)
    big = tr[tr[:, 3] > 6.5]                                            # (a bush and a sapling give way)
    r = np.clip(0.012 * big[:, 3], 0.14, 0.4)                           # (a pine of 28 m is some 35 cm at a car's height)
    u, v = (big[:, 0] - ax) / res, (big[:, 2] - az) / res
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1):
            i, j = np.floor(u).astype(int) + du, np.floor(v).astype(int) + dv
            ok = (i >= 0) & (j >= 0) & (i < n) & (j < n) & ((i + 0.5 - u) ** 2 + (j + 0.5 - v) ** 2 <= np.maximum(r / res, 0.71) ** 2)
            occ[j[ok], i[ok]] = True
    sd = (ndimage.distance_transform_edt(~occ) - ndimage.distance_transform_edt(occ)) * res if occ.any() else np.full(occ.shape, 99.0)
    k = int(pad / res)
    sd = sd[k:k + DN * 2:2, k:k + DN * 2:2][:DN, :DN]
    fresh = np.clip(np.round((sd + 4) / 16 * 255), 0, 255).astype('u1')
    gx, gz = np.meshgrid(X0 + np.arange(DN) * 0.5, Z0 + np.arange(DN) * 0.5)
    return np.where(shapely.contains_xy(edge.buffer(13), gx, gz), fresh, sdf).astype('u1')


def report(Nn, rd, c, h, st, x0, z0):
    fine = lambda x, z: ndimage.map_coordinates(h, [(z - z0) / st, (x - x0) / st], order=1)
    err = []
    for q in (-0.92, -0.5, 0, 0.5, 0.92):
        p = F.M + F.U * (F.W / 2 * q)[:, None]
        err.append(rd(Nn, *p.T) - fine(*p.T))
    err = np.array(err)
    y = rd(Nn, *F.M.T)
    up = np.gradient(ndimage.gaussian_filter1d(y, 2, mode='wrap')) / 2 * 100
    print(f'the track as the game reads it against the evened ground: {np.sqrt((err ** 2).mean()) * 100:.1f} cm rms, most {np.abs(err).max() * 100:.0f} cm at m {int(np.abs(err).max(0).argmax()) * 2}; steepest up {up.max():.1f} %, down {-up.min():.1f} %')


def band():
    """The map's own heights, node for node, in a band along the lap."""
    lo, hi = np.floor((F.M.min(0) - REACH - G0) / 2).astype(int), np.ceil((F.M.max(0) + REACH - G0) / 2).astype(int)
    nx, nz = hi - lo + 1
    X, Z = np.meshgrid((np.arange(nx) + lo[0]) * 2.0 + G0, (np.arange(nz) + lo[1]) * 2.0 + G0)
    p = np.c_[X.ravel(), Z.ravel()]
    near = np.isfinite(F.TREE.query(p, distance_upper_bound=REACH)[0])
    if os.path.exists(RX_SHAPE):                 # (and beside the rallycross track inside it: rx/ground.py)
        near |= np.isfinite(F.Track(RX_SHAPE).TREE.query(p, distance_upper_bound=30.0)[0])
    near = near.reshape(nz, nx)
    H = np.zeros((nz, nx), '<u2')
    for name in F.SQUARES:
        sx, sz = map(int, name.split('_'))
        q = np.frombuffer(gzip.open(f'{F.RIGA}/sec/{name}.kvs').read(), '<u2', HN * HN, 32).reshape(HN, HN)
        c, d = sx * (HN - 1) - lo[0], sz * (HN - 1) - lo[1]
        a0, a1, b0, b1 = max(c, 0), min(c + HN, nx), max(d, 0), min(d + HN, nz)
        if a1 > a0 and b1 > b0:
            H[b0:b1, a0:a1] = q[b0 - d:b1 - d, a0 - c:a1 - c]
    H[~near] = 0
    if (H[near] == 0).any():
        print('some of the band lies outside the five squares:', int((H[near] == 0).sum()), 'nodes')
    head = np.array([lo[0] * 2 + G0, lo[1] * 2 + G0, nx, nz, 2, Q, OFF, 0], '<f4')
    out = gzip.compress(head.tobytes() + H.tobytes(), 9, mtime=0)
    open(OUT, 'wb').write(out)
    print(f'bikernieki-ground.bin: {int(near.sum())} heights of {nx} by {nz}, {len(out) / 1000:.0f} KB')


if __name__ == '__main__':
    main()
