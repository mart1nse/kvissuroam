#!/usr/bin/env python3
"""No bump, dip or hard edge in a street's own ground, in the whole city (Martin, 26 Dec 2026: "some bumps/jumps in helsinki").

    python3 tools/bake/street_bumps.py city=<folder of public/data> [box=x0,z0,x1,z1] [look] [nodes=<file>] [-v]
    (a minute and a half for a big city; look writes nothing, nodes= what moved and how far)

The ground is a height each 2 m, read off a model of 1 m that knows nothing of streets: a bank, a wall's foot, a parked lorry or the edge of a cutting beside a
street reaches in over its outer lane by a node or two, and a car met 10 to 40 cm of it there at every speed. bridge_ends.py and street_kinks.py have
the streets by the bridges; this one has all the rest. Every street is walked as wheels go, along the lines its lanes' wheels take, and where the ground
rises or falls out of its own line by more than FOUND within 3 m, or its slope changes by more than that within 8 m, it is laid anew: the
least change (few nodes moved much, not many a little) after which no wheel's line there bends more than ASKED, with the verge going along over 6 m. A line that is even stays so
whatever its neighbour asks: of two streets side by side at two heights neither may buy its peace with the other's.
Held as they are: what lies under a bridge or by its ends, the timed laps, tracks and tunnels (KEEP in bridge_ends.py), the quays, a landmark's own ground,
and all where more than MOST would have to go: that is a wall, a stair or a street the map draws too wide, and it is told, not levelled.
`node tools/street-bumps-test.mjs city=...` walks the same streets in the game's own code.
"""
import glob
import gzip
import json
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import scipy.sparse as sp
import scipy.sparse.csgraph as csgraph
import scipy.sparse.linalg as spl
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree

import bridge_ends as B

FOUND, ASKED = (0.06, 0.09), (0.02, 0.045)                 # a hump over the middle of what is 1.5 m before and after it (m), a change of slope between the 4 m before and after
MOST = 4                                                   # m a node may go: what wants more is a street drawn over a wall or a bridge's edge
ROUND, VERGE, HOLD = 14, 3, 3.5                            # m round a found spot that may move, nodes of verge, m before a bridge's ends (and beside it where a street lies level with it) that stay
STEP, BLOCK = 0.5, 4                                       # m between the points of a wheel's line; squares a side worked out in one go
W = {}


def lanes(w):
    """The lines its wheels take, across a street, and a line between two that lie over 2 m apart."""
    m = [-w / 2 + 2, -w / 6, w / 6, w / 2 - 2] if w >= 11 else [-w / 4, w / 4] if w >= 5.5 else [0]
    o = sorted({round(q + d, 2) for q in m for d in (-0.75, 0.75)})
    return o + [(a + b) / 2 for a, b in zip(o, o[1:]) if b - a > 2]


# (bridge_ends.py keeps whole squares of the Thunder circuit's; the streets on past its walls are the city's)
NEAR_LAP = {'hel': lambda: [B.lap('thunder', 40), shapely.box(-450, -8800, 550, -8000)] + [shapely.box(B.G0 + a * B.S, B.G0 + b * B.S, B.G0 + (a + 1) * B.S, B.G0 + (b + 1) * B.S) for a, b in ((1, -12), (0, -12), (0, -13), (1, -13))] + B.tubes()}


def fixed(c):
    """What no node of may move, and where no wheel's line is read: laps and tunnels; bridges; quays; landmarks' ground."""
    own = NEAR_LAP[B.CITY]() if B.CITY in NEAR_LAP else [c.keep]
    f = f'{B.ROOT}/src/world/{B.CITY}/plan.json'
    for p in json.load(open(f)).values() if os.path.exists(f) else ():
        for q in p.get('clear', []) + [s[1:] for s in p.get('slabs', [])]:
            q = np.asarray(q, float).reshape(-1, 2)
            own.append(shapely.Polygon(q).buffer(2) if len(q) > 2 else shapely.Point(0, 0).buffer(0))
    quay = []
    for f in glob.glob(f'{B.DIR[0]}/quays/*_*.bin'):
        b = gzip.open(f).read()
        k = [int(v) for v in os.path.basename(f)[:-4].split('_')]
        n = struct.unpack_from('<4H', b)[1]
        quay.append(np.frombuffer(b, '<u2', n * 4, 8).reshape(-1, 4)[:, :2] / 100 + np.array(k) * B.S + B.G0)
    # before a bridge's ends the ground was laid to meet it; to its sides it is held only where it lies level with it
    end = []
    for d in c.D:
        xy, n = shapely.get_coordinates(d.line), np.c_[-d.t[:, 1], d.t[:, 0]] * d.W[:, None]
        end += [shapely.LineString([xy[e] + n[e], xy[e] - n[e]]).buffer(HOLD) for e in (0, -1)]
        u = np.linspace(0, d.line.length, max(2, int(d.line.length / 3)))
        p, w = shapely.get_coordinates(shapely.line_interpolate_point(d.line, u)), np.interp(u, d.at, d.W)
        i = np.clip(np.searchsorted(d.at, u) - 1, 0, len(d.at) - 2)
        for o in (-1, 1):
            m, r = np.c_[-d.t[i][:, 1], d.t[i][:, 0]] * o, d.top(*(p + np.c_[-d.t[i][:, 1], d.t[i][:, 0]] * (w * o * 0.98)[:, None]).T)
            q = p + m * (w + 1.2)[:, None]
            for k in np.flatnonzero(np.abs(B.heights(*q.T) - r) < 0.5):
                end.append(shapely.Point(q[k]).buffer(HOLD))
    over = shapely.union_all([d.shape for d in c.D])
    return shapely.union_all(own), over, cKDTree(np.concatenate(quay)) if quay else None, shapely.union_all([over.buffer(0.2), *end])


def lines(c, box):
    """Each wheel's line in a box: points STEP m apart, whose three or more in a row make a row of the sum."""
    x0, z0, x1, z1 = box
    out = []
    for i in c.rt.query(shapely.box(*box), 'intersects'):
        l, r = c.L[i], c.R[i]
        # (on over the crossing at its end, where another goes on)
        P = np.asarray(l.coords)
        for e in (0, -1):
            if len(c.et.query(shapely.Point(P[e]), 'dwithin', 0.5)) > 1:
                d = P[e] - np.asarray(l.interpolate(min(3, l.length / 2) if e == 0 else max(l.length - 3, l.length / 2)).coords[0])
                P = np.insert(P, 0 if e == 0 else len(P), P[e] + d / max(np.hypot(*d), 1e-6) * 5, 0)
        l = shapely.LineString(P)
        s = np.arange(0, l.length, STEP)
        if len(s) < 8:
            continue
        p = shapely.get_coordinates(shapely.line_interpolate_point(l, s))
        t = np.gradient(p, axis=0)
        t = ndimage.uniform_filter1d(t, 13, axis=0, mode='nearest')
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        for o in lanes(r['w']):
            q = p + np.c_[-t[:, 1], t[:, 0]] * o
            out.append((i, q))
    return out


def block(at):
    c, held, over, quay = W['c'], W['held'], W['over'], W['quay']
    a, b = at
    x0, z0 = B.G0 + a * B.S, B.G0 + b * B.S
    x1, z1 = x0 + BLOCK * B.S, z0 + BLOCK * B.S
    L = lines(c, (x0 - 8, z0 - 8, x1 + 8, z1 + 8))
    if not L:
        return [], []
    at = np.cumsum([0] + [len(q) for _, q in L])
    P, road = np.concatenate([q for _, q in L]), np.repeat([i for i, _ in L], np.diff(at))
    h = B.heights(P[:, 0], P[:, 1])
    ok = np.isfinite(h) & (P[:, 0] > x0 - 40) & (P[:, 0] < x1 + 40) & (P[:, 1] > z0 - 40) & (P[:, 1] < z1 + 40)
    there = ok.copy()                                       # (on held ground nothing is mended, but no line that comes off it may get worse)
    ok &= ~shapely.contains_xy(held, P) & ~shapely.contains_xy(over, P)
    if quay:
        ok &= quay.query(P, distance_upper_bound=4)[0] > 3.9
    last = np.repeat(at[1:], np.diff(at))                   # (a row stays in its own line)
    I = np.arange(len(P))
    rows = []
    # a hump: the point against the two 1.5 m off; a kink: the mean slope of the 4 m before it against the 4 m after it
    for n, k, lim, ask in ((3, 2.0, FOUND[0], ASKED[0]), (8, 4.0, FOUND[1], ASKED[1])):
        i = I[(I + 2 * n < last)]
        i = i[there[i] & there[i + n] & there[i + 2 * n]]
        if n == 8:
            i = i[(i & 1) == 0]
        d, all_ = (h[i + n] * 2 - h[i] - h[i + 2 * n]) / k, ok[i] & ok[i + n] & ok[i + 2 * n]
        rows.append((i, n, k, np.where(all_, lim, np.inf), np.where(all_, ask, np.maximum(ask, np.abs(d))), d))
    bad = np.concatenate([P[i + n][np.abs(d) > lim] for i, n, _, lim, _, d in rows])
    bad = bad[(bad[:, 0] >= x0) & (bad[:, 0] < x1) & (bad[:, 1] >= z0) & (bad[:, 1] < z1)]
    if not len(bad):
        return [], []
    near = cKDTree(bad)
    # the unknowns: the nodes the wheels' lines go over by the bad spots, with a verge of VERGE nodes; all numbered over the city
    j0, i0 = int((x0 - B.G0) / 2) - 24, int((z0 - B.G0) / 2) - 24
    M = BLOCK * 320 + 49
    fx, fz = (P[:, 0] - B.G0) / 2 - j0, (P[:, 1] - B.G0) / 2 - i0
    inside = (fx > 0) & (fz > 0) & (fx < M - 1.001) & (fz < M - 1.001)
    ok &= inside
    there &= inside
    col, rw = np.where(inside, fx, 0).astype(int), np.where(inside, fz, 0).astype(int)
    u, v = np.where(inside, fx - col, 0), np.where(inside, fz - rw, 0)
    N4 = np.stack([rw * M + col, rw * M + col + 1, rw * M + M + col, rw * M + M + col + 1], 1)
    W4 = np.stack([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v], 1)
    close = ok & (near.query(P, distance_upper_bound=ROUND + 1)[0] < ROUND)
    lane = np.zeros(M * M, bool)
    lane[N4[close].ravel()] = True
    grid = lane.reshape(M, M)
    free = ndimage.binary_dilation(grid, iterations=VERGE)
    f = np.flatnonzero(free.ravel())
    X = np.c_[(f % M + j0) * 2.0 + B.G0, (f // M + i0) * 2.0 + B.G0]
    H = B.heights(X[:, 0], X[:, 1])
    stay = ~np.isfinite(H) | shapely.contains_xy(held, X) | shapely.contains_xy(W['near'], X) | (H < 0.05)
    if quay:
        stay |= quay.query(X, distance_upper_bound=6)[0] < 5
    f, X, H = f[~stay], X[~stay], H[~stay]
    no = np.full(M * M, -1)
    no[f] = np.arange(len(f))
    # the rows, each over up to 12 nodes: a verge that goes along may be another street's lane, whose lines are asked too
    use, moves = [], (no[N4] >= 0).any(1)
    for i, n, k, lim, ask, d in rows:
        mine = close[i] | close[i + n] | close[i + 2 * n]
        g = (mine | moves[i] | moves[i + n] | moves[i + 2 * n]) & inside[i] & inside[i + n] & inside[i + 2 * n]
        use.append((i[g], n, k, np.where(mine, ask, np.maximum(ask, np.abs(d)))[g], d[g], np.full(g.sum(), FOUND[n == 8]), mine[g]))
    m, R, C, V, base, asked, felt, own = 0, [], [], [], [], [], [], []
    for i, n, k, ask, d, lim, mine in use:
        for o, s in ((n, 2.0), (0, -1.0), (2 * n, -1.0)):
            R.append(np.repeat(np.arange(len(i)) + m, 4)); C.append(no[N4[i + o]].ravel()); V.append((W4[i + o] * s / k).ravel())
        m += len(i)
        base.append(d); asked.append(ask); felt.append(lim); own.append(mine)
    R, C, V, base, asked, felt, own = map(np.concatenate, (R, C, V, base, asked, felt, own))
    g = C >= 0
    D = sp.csr_matrix((V[g], (R[g], C[g])), (m, len(f)))
    some = np.flatnonzero(np.diff(D.indptr))
    D, base, asked, felt, own = D[some], base[some], asked[some], felt[some], own[some]
    # the verge: what lies beside goes along, less and less to nothing
    E = []
    for o in (1, M):
        a_, b_ = f, no[f + o]
        g = b_ >= 0
        E.append((np.flatnonzero(g), b_[g]))
    e0, e1 = np.concatenate([e[0] for e in E]), np.concatenate([e[1] for e in E])
    q = np.arange(len(e0))
    G = sp.csr_matrix((np.r_[np.ones(len(q)), -np.ones(len(q))], (np.r_[q, q], np.r_[e0, e1])), (len(q), len(f)))
    street = grid.ravel()[f]
    tie = np.where(street[e0] & street[e1], 0.02, 1.0)
    told, stuck = [], np.zeros(len(f), bool)
    d, todo = np.zeros(len(f)), np.ones(len(f), bool)
    _, part = csgraph.connected_components(D.T @ D + G.T @ G, directed=False)          # (spots that know nothing of one another)
    firm = (np.abs(base) < felt) | ~own                            # (what is even now stays even: two streets side by side at two heights must not buy one's peace with the other's)
    asked = np.where(firm, np.maximum(asked, np.abs(base)), asked)
    for _ in range(8):
        r, e = todo[D.indices[D.indptr[:-1]]], todo[e0]
        d[todo] = least(D[r][:, todo], base[r], asked[r], firm[r], G[e][:, todo], tie[e], street[todo], stuck[todo])
        # where it would have to go too far the ground stays, and a line there is only not to get worse; the rest once more so
        far, now = np.abs(d) > MOST, np.abs(D @ d + base)
        worse = (now > felt) & (now > np.abs(base) + 0.02)
        if not far.any() and not worse.any():
            break
        T = cKDTree(X[far]) if far.any() else None
        lab, n = ndimage.label(ndimage.binary_dilation(spread(f, far, M), iterations=2))
        k = lab.ravel()[f]
        for j in range(1, n + 1):
            g = np.flatnonzero((k == j) & far)
            e = g[np.argmax(np.abs(d[g]))]
            told.append((round(float(X[e, 0])), round(float(X[e, 1])), round(float(d[e]), 1)))
        if far.any():
            stuck |= T.query(X, distance_upper_bound=5)[0] < 4.5
        amiss = far | (abs(D).T @ worse.astype(float) > 0) & (np.abs(d) > 0.005)
        stuck |= amiss
        by = abs(D) @ stuck.astype(float) > 0
        asked, firm = np.where(by, np.maximum(asked, np.abs(base)), asked), firm | by
        todo = np.isin(part, part[amiss])
    else:
        d[todo] = 0
    go = (np.abs(d) > 0.006) & (np.abs(d) <= MOST)
    return np.c_[X[go], d[go]], told


def spread(f, v, M):
    big = np.zeros(M * M, bool)
    big[f] = v
    return big.reshape(M, M)


def least(D, base, asked, firm, G, tie, street, stuck):
    """The least change of the nodes after which no row is over what is asked of it (the sum of |change|, by weights made anew; each round by splitting).
    A firm row holds whatever it costs; nothing changed holds them all."""
    n = D.shape[1]
    d, z, y, rho, soft = np.zeros(n), np.clip(base, -asked, asked), np.zeros(len(base)), 30.0, np.where(firm, 1e9, 3000.0)
    for _ in range(4):
        w = np.where(stuck, 1e6, np.where(street, 0.05 / (np.abs(d) + 0.05), 0.3))
        K = spl.splu((sp.diags(w) + G.T @ sp.diags(tie) @ G + rho * D.T @ D).tocsc())
        for _ in range(60):
            d = K.solve(rho * (D.T @ (z - base - y)))
            v = D @ d + base + y
            z = np.where(np.abs(v) <= asked, v, (rho * v + soft * asked * np.sign(v)) / (rho + soft))
            y = v - z
    if '-v' in sys.argv:
        r = np.abs(D @ d + base) - asked
        print('rows', len(r), 'over what is asked by more than a third', (r > asked / 3).sum(), 'before', (np.abs(base) > asked * 4 / 3).sum(), 'nodes', n)
    return d


def main():
    c = B.City()
    W['c'] = c
    W['held'], W['over'], W['quay'], W['near'] = fixed(c)
    shapely.prepare(W['held']); shapely.prepare(W['over']); shapely.prepare(W['near'])
    k = [tuple(int(v) for v in os.path.basename(f)[:-4].split('_')) for f in glob.glob(f'{B.DIR[0]}/sec/*.kvs')]
    if 'box' in B.ARG:
        x0, z0, x1, z1 = map(float, B.ARG['box'].split(','))
        k = [q for q in k if B.G0 + q[0] * B.S < x1 and B.G0 + (q[0] + 1) * B.S > x0 and B.G0 + q[1] * B.S < z1 and B.G0 + (q[1] + 1) * B.S > z0]
    blocks = sorted({(a // BLOCK * BLOCK, b // BLOCK * BLOCK) for a, b in k})
    moved, told = [], []
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        for m, t in ex.map(block, blocks):
            if len(m):
                moved.append(m)
            told += t
    moved = np.concatenate(moved) if moved else np.zeros((0, 3))
    # (a node by a block's edge that both moved goes as far as the one that moved it more: both had the same spots before them)
    _, i = np.unique(moved[np.argsort(-np.abs(moved[:, 2]))][:, :2], axis=0, return_index=True)
    moved = moved[np.argsort(-np.abs(moved[:, 2]))][i]
    a = np.abs(moved[:, 2])
    print(f'{B.CITY}: {len(moved)} nodes of the ground moved, half of them under {np.median(a) * 100 if len(a) else 0:.0f} cm, {(a > 0.1).sum()} by over 10 cm, {(a > 0.3).sum()} by over 30, {a.max() if len(a) else 0:.2f} m at most')
    if told:
        print(f'  {len(told)} left as they are (a wall, a stair, a street drawn too wide):', ' '.join(f'({x},{z}: {d})' for x, z, d in sorted(told, key=lambda t: -abs(t[2]))))
    if 'nodes' in B.ARG:
        json.dump(np.round(moved, 3).tolist(), open(B.ARG['nodes'], 'w'))
    if 'look' in sys.argv:
        return
    at = np.round((moved[:, :2] - B.G0) / 2).astype(int)
    n = B.N - 1
    for sx, sz in sorted({(int(x) // n - i, int(z) // n - j) for x, z in at for i in (0, 1) for j in (0, 1)}):       # (a node on an edge is in both squares)
        q = B.square((sx, sz))
        if not q.file:
            continue
        i, j = at[:, 1] - sz * n, at[:, 0] - sx * n
        g = (i >= 0) & (i <= n) & (j >= 0) & (j <= n)
        if g.any():
            if not q.moved:
                q.moved, q.H = True, q.H.copy()
            q.H[i[g], j[g]] = np.round(q.H[i[g], j[g]] + moved[g, 2], 2)
    k = [q for q in B.SQ.values() if q.file and q.moved and (np.abs(q.H - q.was) > 0.004).any()]
    for q in k:
        q.write()
    print(f'  {len(k)} squares written')


if __name__ == '__main__':
    main()
