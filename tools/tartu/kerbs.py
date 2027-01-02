"""Where the kerbs of Tartu stand and how high, measured (22 Dec 2026, Martin: "include in these areas
real life pavement, kerbs, with correct heights etc. do not change any kerbs in the track").

    python -I tools/tartu/kerbs.py /tmp/tt/lid        # half an hour for the whole town; the folder takes the Land Board's flight

The Land Board flew Tartu low in the spring of 2024 (geoportaal.maaruum.ee, lidar "madalalend", 1 km sheets as
<sheet>_2024_madal.laz; a sheet that is not in the folder is fetched, its ground points near a street kept there, and let go): some 50 points a square metre, each to a centimetre or two, with the colour seen from the
aeroplane. Across a street a kerb is a step of 5 to 16 cm in the ground points, and it shows wherever no car stood on it.
1. A station each metre of every street, the ground points beside it by how far out they lie; along each side the step is
   followed (a dynamic programme: the biggest step, not jumping from one metre to the next).
2. The carriageways, as wide as the steps say, made one shape with rounded corners; along its edge, a point a metre, the
   ground measured again square to the edge: the kerb's height, the grass strip behind it, the walk's width by its colour
   (grass is green in the near infrared), and how high the ground lies at the walk's back.
Writes tools/tartu/kerbs.npz (what tools/tartu/walks.py lays the walks by), so the walks can be laid again without
the flight's 21 GB. Nothing within 45 m of a lap.

    python -I tools/tartu/kerbs.py <an empty folder with the sheets> add='Vankri tee' walk=2.3      # (2 Jan 2027: streets named, beside the rest)

adds to that file the edges of the streets named alone ("a | b"), yards' lanes too, whose kerbs were seen in photographs: a new district with one
kerbed street among gravel verges, or streets built since the whole town was done. Once each: what the file has beside them already stops it.
walk: how wide the walk behind that kerb is there, off the newest photo, where the flight saw bare new ground behind it and takes all of it for one.
"""
import glob
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import shapely
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frame                                                 # noqa: E402
from frame import E0, H0, N0, SHEETS                         # noqa: E402  (the game's x = E - E0, z = N0 - N, height over H0)

BOX = frame.KERBS                                            # x and z from, x and z to (Tartu's: the squares 3_5 to 4_8)
NOT = ('Rada', 'Kergliiklustee', 'Muu tee')
ADD = [q for a in sys.argv if a.startswith('add=') for q in a[4:].split(' | ')]
WALK = next((float(a[5:]) for a in sys.argv if a.startswith('walk=')), None)
LO, D, NB = -13.5, 0.1, 270                                  # the first pass's bins across a street
OUT0, NO = -0.8, 90                                          # the second's, square to the kerb: from 0.8 m inside to 8.2 out


def streets():
    v = frame.vectors()
    if ADD:                                                  # (those and whatever they meet, for the corners)
        line = lambda q: LineString([p[:2] for p in q['pts']])
        near = unary_union([line(q) for q in v['roads'] if q['name'] in ADD]).buffer(60)
    R = [q for q in v['roads'] if (q['name'] in ADD or q['type'] not in NOT[:2] and line(q).intersects(near) if ADD else q['type'] not in NOT)
         and not q.get('e') and len(q['pts']) > 1 and q.get('s') not in (2, 3)
         and any(BOX[0] - 40 < p[0] < BOX[2] + 40 and BOX[1] - 40 < p[1] < BOX[3] + 40 for p in q['pts'])]
    S = []
    for ri, q in enumerate(R):
        s0 = 0.0
        for a, b in zip(q['pts'], q['pts'][1:]):
            l = math.dist(a[:2], b[:2])
            if l < 0.01:
                continue
            ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            t = math.ceil(s0) - s0
            while t < l:
                S.append((a[0] + ux * t, a[1] + uz * t, ux, uz, q['w'] / 2, ri, s0 + t))
                t += 1
            s0 += l
    return v, R, np.array(S)


GROUND = np.dtype([('x', '<f4'), ('z', '<f4'), ('h', '<f4'), ('v', '<f4'), ('i', '<i4')])     # (0.5 mm at 5 km)


def sheet(job):
    """One sheet of the flight: its ground points within 13.5 m of a street (x, z, height, near infrared index, station), kept in
    the folder as g_<sheet>.npy. A sheet that is not there is fetched and thrown away again: the whole of Tartu is 21 GB."""
    import subprocess
    import laspy
    src, sh, S, I = job
    name, out = os.path.join(src, f'{sh}_{frame.YEAR}_madal.laz'), os.path.join(src, f'g_{sh}.npy')
    if os.path.exists(out):
        return sh, len(np.load(out, mmap_mode='r'))
    if not os.path.exists(name):                           # (Pärnu's outer sheets were flown in other years)
        name = (sorted(glob.glob(os.path.join(src, f'{sh}_*_madal.laz'))) or [name])[-1]
    mine = not os.path.exists(name)
    if mine:
        url = f'https://geoportaal.maaruum.ee/index.php?lang_id=1&plugin_act=otsing&page_id=614&dl=1&kaardiruut={sh}&andmetyyp=lidar_laz_madal&f={sh}_{frame.YEAR}_madal.laz'
        subprocess.run(['curl', '-s', '-f', '--retry', '4', '-o', name + '.part', url], check=True)
        os.rename(name + '.part', name)
    T, got = cKDTree(S), []
    for c in laspy.open(name).chunk_iterator(4_000_000):
        m = np.asarray(c.classification) == 2
        x, z = np.asarray(c.x)[m] - E0, N0 - np.asarray(c.y)[m]
        d, i = T.query(np.c_[x, z], distance_upper_bound=13.5)
        g = np.isfinite(d)
        if not g.any():
            continue
        r, n = np.asarray(c.red)[m][g].astype(np.float32), np.asarray(c.nir)[m][g].astype(np.float32)
        q = np.zeros(int(g.sum()), GROUND)
        q['x'], q['z'], q['h'], q['v'], q['i'] = x[g], z[g], np.asarray(c.z)[m][g] - H0, (n - r) / np.maximum(1, n + r), I[i[g]]
        got.append(q)
    got = np.concatenate(got) if got else np.zeros(0, GROUND)
    np.save(out + '.part.npy', got)
    os.rename(out + '.part.npy', out)
    if mine:
        os.remove(name)
    return sh, len(got)


def corner(sh):
    """A sheet's x and z from (its name: thousands of its south edge and its west one)."""
    return int(sh[3:]) * 1000 - E0, N0 - (6001 + int(sh[:3])) * 1000


def ground(src, S):
    """Every sheet's ground points beside the streets, three sheets side by side."""
    jobs = []
    for sh in SHEETS:
        x, z = corner(sh)
        I = np.flatnonzero((S[:, 0] > x - 14) & (S[:, 0] < x + 1014) & (S[:, 1] > z - 14) & (S[:, 1] < z + 1014))
        if len(I):
            jobs.append((src, sh, S[I, :2], I))
    n = 0
    with Pool(int(os.environ.get('N', '3'))) as pool:
        for k, (sh, m) in enumerate(pool.imap_unordered(sheet, jobs)):
            n += m
            print(sh, m, f'{k + 1} of {len(jobs)}', flush=True)
    return [os.path.join(src, f'g_{j[1]}.npy') for j in jobs], n


def stations_near(S):
    """The stations a sheet of the flight covers: the rest of the town's streets keep the map's own edges."""
    ok = np.zeros(len(S), bool)
    for sh in SHEETS:
        x, z = corner(sh)
        ok |= (S[:, 0] >= x) & (S[:, 0] < x + 1000) & (S[:, 1] >= z) & (S[:, 1] < z + 1000)
    return ok


def runs(i):
    c = np.r_[0, np.flatnonzero(np.diff(i)) + 1, len(i)]
    return list(zip(c, c[1:]))


def boxsum(a, lo, hi):
    """For every edge between two bins the sum of the bins from lo to hi of it."""
    c = np.concatenate([np.zeros((len(a), 1)), np.cumsum(a, 1, dtype=np.float64)], 1)
    e = np.arange(a.shape[1] + 1)
    return c[:, np.clip(e + hi, 0, a.shape[1])] - c[:, np.clip(e + lo, 0, a.shape[1])]


def middle(job):
    """A sheet's points on the middle of the street: station, height."""
    P, q = np.load(job), np.load(os.path.join(os.path.dirname(job), 'stations.npy'))
    i = P['i']
    o = -(P['x'] - q[i, 0]) * q[i, 3] + (P['z'] - q[i, 1]) * q[i, 2]
    m = np.abs(o) < 1.3
    return i[m], P['h'][m]


def across(job):
    """A sheet's points in bins across the street: count and height over the street's middle, by station and bin."""
    f, src = job
    P, S, c, slope = np.load(f), np.load(os.path.join(src, 'stations.npy')), *np.load(os.path.join(src, 'middle.npy'))
    i = P['i']
    dx, dz = P['x'] - S[i, 0], P['z'] - S[i, 1]
    o, al = -dx * S[i, 3] + dz * S[i, 2], dx * S[i, 2] + dz * S[i, 3]
    h = P['h'] - (c[i] + slope[i] * np.clip(al, -1, 1))
    ok = np.isfinite(h) & (np.abs(h) < 1.2)
    u, k = np.unique(i[ok], return_inverse=True)
    key = k * NB + np.clip(((o[ok] - LO) / D).astype(int), 0, NB - 1)
    return u, *(np.bincount(key, w, len(u) * NB).reshape(-1, NB).astype(np.float32) for w in (None, h[ok]))


def follow(S, files, src, pool):
    """The step along each side of each street: metres from its middle, the step (m), by station."""
    n, cut = len(S), runs(S[:, 5])
    np.save(os.path.join(src, 'stations.npy'), S)
    got = pool.map(middle, files, chunksize=1)
    im, hm = np.concatenate([g[0] for g in got]), np.concatenate([g[1] for g in got])
    order = np.argsort(im, kind='stable')
    im, hm = im[order], hm[order]
    st = np.searchsorted(im, np.arange(n + 1))
    c = np.array([np.median(hm[a:b]) if b - a > 4 else np.nan for a, b in zip(st, st[1:])])
    slope = np.zeros(n)
    for a, b in cut:
        q, ok = c[a:b], np.isfinite(c[a:b])
        if ok.sum() < 2:
            c[a:b] = np.nan
            continue
        c[a:b] = gaussian_filter1d(median_filter(np.interp(np.arange(b - a), np.flatnonzero(ok), q[ok]), 5, mode='nearest'), 1.5, mode='nearest')
        if b - a > 2:
            slope[a:b] = np.gradient(c[a:b])
    np.save(os.path.join(src, 'middle.npy'), np.stack([c, slope]))
    N, H = (np.zeros((n, NB), np.float32) for _ in range(2))
    for u, a, b in pool.imap_unordered(across, [(f, src) for f in files]):
        N[u] += a
        H[u] += b
    # (the streets in lots of some 40 km: a lot's own arrays, side by side)
    lots, last = [], 0
    for a, b in cut:
        if b - last > 40000 or b == n:
            lots.append((S[last:b], N[last:b], H[last:b]))
            last = b
    res = pool.imap(steps, lots)
    parts = list(res)
    return {side: tuple(np.concatenate([p[side][k] for p in parts]) for k in (0, 1)) for side in (-1, 1)}, c


def steps(job):
    """The step followed along the streets of a lot."""
    S, N, H = job
    n, cut = len(S), runs(S[:, 5])

    def along(a, k):
        r = np.empty_like(a)
        for p, q in cut:
            m = min(k, q - p)
            r[p:q] = uniform_filter1d(a[p:q], m, axis=0, mode='constant') * m
        return r
    N, H = along(N, 7), along(H, 7)
    K = np.arange(-16, 31)                                   # the step looked for 1.6 m inside to 3 m outside the map's own edge
    pen = 0.03 * np.minimum(np.abs(K[:, None] - K[None]), 8)
    res = {}
    for side in (-1, 1):
        ins, out = ((-4, -1), (1, 4)) if side > 0 else ((1, 4), (-4, -1))
        ni, no = boxsum(N, *ins), boxsum(N, *out)
        step = boxsum(H, *out) / np.maximum(no, 1) - boxsum(H, *ins) / np.maximum(ni, 1)
        step[(ni < 14) | (no < 14)] = np.nan
        e0 = np.round((side * S[:, 4] - LO) / D).astype(int)
        s = np.nan_to_num(np.take_along_axis(step, np.clip(e0[:, None] + side * K[None], 0, NB), 1))
        val = np.clip(s, 0, 0.16) - 0.35 * np.clip(s - 0.2, 0, 1) - 0.0045 * np.abs(K) * D - 0.012 * np.clip(K * D - 0.6, 0, 9)      # (the innermost of two like steps; a wall is no kerb)
        off = np.zeros(n)
        for p, q in cut:
            cost, back = val[p].copy(), np.zeros((q - p, len(K)), np.int16)
            for k in range(1, q - p):
                t = cost[None] - pen
                j = t.argmax(1)
                back[k], cost = j, t[np.arange(len(K)), j] + val[p + k]
            j = int(cost.argmax())
            for k in range(q - p - 1, -1, -1):
                off[p + k] = K[j] * D
                j = back[k, j]
        res[side] = (S[:, 4] + off, step[np.arange(n), np.clip(e0 + np.round(side * off / D).astype(int), 0, NB)])
    return res


def smooth_edges(S, res, poly):
    """The followed step made a line: true where it was seen, carried on past what hid it, the map's own width where there is
    none at all. poly: each station inside another street (a junction) knows nothing of its own."""
    out = {}
    for side in (-1, 1):
        e, st = res[side]
        r = e.copy()
        seen = np.nan_to_num(st) > 0.04
        for a, b in runs(S[:, 5]):
            ok = seen[a:b] & ~poly[side][a:b]
            ok &= uniform_filter1d(ok.astype(float), min(9, b - a)) > 0.5
            x = np.arange(b - a)
            if ok.sum() < max(6, 0.12 * (b - a)):
                r[a:b] = S[a:b, 4]
                seen[a:b] = False
                continue
            q = np.interp(x, x[ok], e[a:b][ok])
            r[a:b] = gaussian_filter1d(median_filter(q, 9, mode='nearest'), 2.0, mode='nearest')
        out[side] = r
    return out


def one_street(job):
    c, l, r = job
    return unary_union([Polygon([l[j], l[j + 1], r[j + 1], r[j]]).buffer(0.01, join_style=2) for j in range(len(c) - 1) if np.hypot(*(c[j + 1] - c[j])) > 0.01] or [Point(*c[0]).buffer(0.1)])


def round_corner(job):
    p, near = job
    g = unary_union(near).intersection(box(p[0] - 30, p[1] - 30, p[0] + 30, p[1] + 30))
    return g.buffer(4.5, quad_segs=6).buffer(-4.5, quad_segs=6).intersection(Point(p).buffer(15))


def carriageway(S, edge, R, pool):
    """All carriageways as one shape, its corners rounded where streets meet."""
    n = np.c_[-S[:, 3], S[:, 2]]
    work = []
    for a, b in runs(S[:, 5]):
        q = R[int(S[a, 5])]
        p0, p1 = np.array(q['pts'][0][:2]), np.array(q['pts'][-1][:2])
        c = np.r_[p0[None], S[a:b, :2], p1[None]]
        k = np.r_[a, np.arange(a, b), b - 1]
        work.append((c, c - n[k] * edge[-1][k, None], c + n[k] * edge[1][k, None]))
    shapes = pool.map(one_street, work, chunksize=40)
    ends = {}
    lines = [LineString([p[:2] for p in R[int(S[a, 5])]['pts']]) for a, b in runs(S[:, 5])]
    for g in lines:
        for p in (g.coords[0], g.coords[-1]):
            ends[(round(p[0], 1), round(p[1], 1))] = ends.get((round(p[0], 1), round(p[1], 1)), 0) + 1
    tree, T, meet = STRtree(lines), STRtree(shapes), []
    for p, m in ends.items():
        if m < 2 and len(tree.query(Point(p), predicate='dwithin', distance=0.3)) < 2:
            continue
        q = T.query(Point(p).buffer(1))
        if len(q) > 1:
            meet.append((p, [shapes[k] for k in q]))
    fill = pool.map(round_corner, meet, chunksize=40)
    return unary_union(shapes + fill).buffer(0.6, join_style=2).buffer(-0.6, join_style=2).simplify(0.03)


def ring_points(C):
    """Its edge, a point a metre: x, z, the way out, which ring."""
    out = []
    shapely.prepare(C)
    for g in (C.geoms if hasattr(C, 'geoms') else [C]):
        g = orient(g)
        for r in [g.exterior] + list(g.interiors):
            r = np.array(r.coords)
            al = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]
            m = int(round(al[-1]))
            if m < 12:
                continue
            u = np.arange(m) * al[-1] / m
            q = np.c_[np.interp(u, al, r[:, 0]), np.interp(u, al, r[:, 1])]
            t = np.roll(q, -2, 0) - np.roll(q, 2, 0)
            t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]
            o = np.c_[-t[:, 1], t[:, 0]]
            if shapely.contains_xy(C, *(q + o * 0.4).T).mean() > 0.5:
                o = -o
            out.append(np.c_[q, o, np.full(m, len(out))])
    return np.concatenate(out)


def around(a, ring, k):
    """The sum over k points along each ring, round its seam."""
    r = np.empty_like(a)
    for p, q in runs(ring):
        m = min(k, q - p)
        r[p:q] = uniform_filter1d(a[p:q], m, axis=0, mode='wrap') * m
    return r


def beside(job):
    """A sheet's points beside the edge: the ring's point each is nearest to, out from it, along it, height, greenness."""
    f, src = job
    P, Q = np.load(f), np.load(os.path.join(src, 'edge.npy'), mmap_mode='r')
    if not len(P):
        return None
    lo, hi = (P['x'].min() - 9, P['z'].min() - 9), (P['x'].max() + 9, P['z'].max() + 9)
    I = np.flatnonzero((Q[:, 0] > lo[0]) & (Q[:, 0] < hi[0]) & (Q[:, 1] > lo[1]) & (Q[:, 1] < hi[1]))
    if not len(I):
        return None
    d, i = cKDTree(Q[I, :2]).query(np.c_[P['x'], P['z']], distance_upper_bound=8.4)
    g = np.isfinite(d)
    i, p = I[i[g]], P[g]
    dx, dz = p['x'] - Q[i, 0], p['z'] - Q[i, 1]
    return i, dx * Q[i, 2] + dz * Q[i, 3], dx * Q[i, 3] - dz * Q[i, 2], p['h'], p['v']


def gutter(job):
    q = beside(job)
    if q is None:
        return None
    i, o, al, h, v = q
    m = (o > -0.6) & (o < -0.12)
    u, k = np.unique(i[m], return_inverse=True)
    return u, np.bincount(k, h[m], len(u)), np.bincount(k, None, len(u)).astype(float)


def square_to(job):
    q = beside(job)
    if q is None:
        return None
    i, o, al, h, v = q
    gut, slope, sgn = np.load(os.path.join(job[1], 'gutter.npy'))
    h = h - gut[i] - slope[i] * sgn[i] * np.clip(al, -0.6, 0.6)
    ok = np.isfinite(h) & (h > -0.5) & (h < 1.0) & (o >= OUT0) & (o < OUT0 + NO * D)
    u, k = np.unique(i[ok], return_inverse=True)
    key = k * NO + np.clip(((o[ok] - OUT0) / D).astype(int), 0, NO - 1)
    return u, *(np.bincount(key, w, len(u) * NO).reshape(-1, NO).astype(np.float32) for w in (None, h[ok], np.clip(v[ok], -0.3, 0.6)))


def measure(Q, files, src, pool):
    """Square to the edge: heights over the gutter and greenness in 10 cm bins, by point."""
    n, jobs = len(Q), [(f, src) for f in files]
    np.save(os.path.join(src, 'edge.npy'), Q)
    # the gutter's own height along the ring
    s, c = np.zeros(n), np.zeros(n)
    for q in pool.imap_unordered(gutter, jobs):
        if q is not None:
            s[q[0]] += q[1]
            c[q[0]] += q[2]
    s, c = around(s, Q[:, 4], 3), around(c, Q[:, 4], 3)
    gut = np.where(c > 5, s / np.maximum(c, 1), np.nan)
    for a, b in runs(Q[:, 4]):
        ok = np.isfinite(gut[a:b])
        if ok.sum() < 5:
            gut[a:b] = np.nan
            continue
        x = np.arange(b - a)
        gut[a:b] = gaussian_filter1d(median_filter(np.interp(x, x[ok], gut[a:b][ok], period=b - a), 5, mode='wrap'), 1.2, mode='wrap')
        # (nothing seen within 30 m: nothing known there, however long the ring)
        gut[a:b][around(ok.astype(float), np.zeros(b - a), 61) < 0.5] = np.nan
    # the ground's way along the ring: a point's height set to its own place between two of the ring's
    slope = np.concatenate([(np.roll(gut[a:b], -1) - np.roll(gut[a:b], 1)) / 2 for a, b in runs(Q[:, 4])])
    way = np.concatenate([np.sum((np.roll(Q[a:b, :2], -1, 0) - np.roll(Q[a:b, :2], 1, 0)) * np.c_[Q[a:b, 3], -Q[a:b, 2]], 1) for a, b in runs(Q[:, 4])])
    np.save(os.path.join(src, 'gutter.npy'), np.stack([gut, slope, np.sign(way)]))
    N, H, V = (np.zeros((n, NO), np.float32) for _ in range(3))
    for q in pool.imap_unordered(square_to, jobs):
        if q is not None:
            N[q[0]] += q[1]
            H[q[0]] += q[2]
            V[q[0]] += q[3]
    return gut, N, H, V


def behind(N, H, Ng, V):
    """What lies behind the kerb by what was measured there: how wide the grass strip is, how wide the hard ground after it (0
    where there is none), how high the ground at its back stands over the gutter."""
    f = int(round(-OUT0 / D))                                # (the bin at the edge)
    N, H, Ng, V = (a[:, f:] for a in (N, H, Ng, V))
    h = np.where(N > 5, H / np.maximum(N, 1), np.nan)
    known, green = Ng > 5, V / np.maximum(Ng, 1)
    hard = np.where(known, green < 0.045, 0.5).astype(np.float32)
    m = hard.shape[1]
    ahead = lambda a, k: boxsum(a, 0, k)[:, :m] / k
    go = ahead(hard, 6) >= 0.8
    go[:, :1] = False
    go[:, 52:] = False                                       # (hard ground past 5 m is no walk of this street)
    s = np.where(go.any(1), go.argmax(1), 0)
    a = np.arange(m)[None]
    up = np.abs(np.nan_to_num(np.concatenate([h[:, 3:], np.full((len(h), 3), np.nan)], 1) - h)) > 0.22      # (a wall, a stair)
    stop = ((ahead(hard, 4) < 0.4) | up | (~known & (ahead(known.astype(np.float32), 5) < 0.3))) & (a > s[:, None] + 2)
    stop[:, m - 3:] = True
    e = stop.argmax(1)
    width = np.where(go.any(1), (e - s) * D, 0.0)
    verge = np.where(go.any(1), np.where(s * D <= 0.45, 0.0, s * D), 0.0)
    b = np.where(go.any(1), np.clip(e - 2, 0, m - 1), 12)
    r = np.arange(len(h))
    back = np.nanmedian(np.stack([h[r, np.clip(b + k, 0, m - 1)] for k in (-2, -1, 0, 1)]), 0)
    return verge, width, back


def delta(v, ring):
    """Centimetres from the ring's point before."""
    q = np.round(v * 100).astype(np.int64)
    d = np.diff(q, prepend=q[:1])
    d[[a for a, _ in runs(ring)]] = 0
    return d.astype(np.int16)


def main():
    src = sys.argv[1]
    t0 = time.time()
    v, R, S = streets()
    keep = stations_near(S)                                  # (whole streets: one with a third of it under the flight)
    share = np.bincount(S[:, 5].astype(int), keep) / np.maximum(1, np.bincount(S[:, 5].astype(int)))
    S = S[share[S[:, 5].astype(int)] > 0.33]
    print('stations', len(S), flush=True)
    files, got = ground(src, S)
    print('ground points', got, round(time.time() - t0), 's', flush=True)
    with Pool(int(os.environ.get('N', '3'))) as pool:
        res, c = follow(S, files, src, pool)
        print('steps', round(time.time() - t0), 's', flush=True)
        # a station whose edge lies in another street's carriageway knows nothing of a kerb of its own
        n = np.c_[-S[:, 3], S[:, 2]]
        body = [LineString([p[:2] for p in q['pts']]).buffer(q['w'] / 2 + 0.8, cap_style=2) for q in R]
        T, poly = STRtree(body), {}
        for side in (-1, 1):
            q = S[:, :2] + side * n * S[:, 4, None]
            a, b = T.query(shapely.points(q), predicate='intersects')
            poly[side] = np.zeros(len(S), bool)
            poly[side][a[b != S[a, 5]]] = True
        edge = smooth_edges(S, res, poly)
        C = carriageway(S, edge, R, pool)
        Q = ring_points(C)
        print('carriageways', round(time.time() - t0), 's', flush=True)
        d = cKDTree(frame.lap()).query(Q[:, :2])[0]
        own = (d > 48) & (Q[:, 0] > BOX[0] + 4) & (Q[:, 0] < BOX[2] - 4) & (Q[:, 1] > BOX[1] + 4) & (Q[:, 1] < BOX[3] - 4)
        if ADD:
            own &= shapely.dwithin(unary_union([LineString([p[:2] for p in q['pts']]) for q in R if q['name'] in ADD]), shapely.points(Q[:, :2]), 8)
            old = np.load(frame.KERB_FILE)
            there = np.concatenate([np.cumsum(np.r_[old['first'][k, a][None], old[n][b:c][1:]]) / 100 for a, n in enumerate('xz') for k, (b, c) in enumerate(runs(old['ring']))]).reshape(2, -1).T
            if (cKDTree(there[old['own']]).query(Q[own, :2])[0] < 3).any():
                sys.exit('the file has edges there already')
        print('edge', len(Q), 'm, ours', own.sum(), round(time.time() - t0), 's', flush=True)
        gut, N, H, V = measure(Q, files, src, pool)
    near = lambda a, k: around(a, Q[:, 4], k)
    bins = lambda a, lo, hi: a[:, int(round((lo - OUT0) / D)):int(round((hi - OUT0) / D))].sum(1)
    n3, h3 = near(N, 3), near(H, 3)
    lo, hi = bins(h3, -0.5, -0.1) / np.maximum(1, bins(n3, -0.5, -0.1)), bins(h3, 0.1, 0.45) / np.maximum(1, bins(n3, 0.1, 0.45))
    kerb = np.where((bins(n3, -0.5, -0.1) > 7) & (bins(n3, 0.1, 0.45) > 7), hi - lo, np.nan)
    del n3, h3
    a9 = near(N, 9), near(H, 9), near(N, 13), near(V, 13)
    verge, width, back = (np.concatenate(q) for q in zip(*[behind(*(a[k:k + 100000] for a in a9)) for k in range(0, len(Q), 100000)]))
    if ADD:                                                  # (a side whose kerb is not seen along some 60 m of it has none; under 100 m of one is a building site's edge)
        own &= around((np.nan_to_num(kerb) > 0.045).astype(float)[:, None], Q[:, 4], 61)[:, 0] > 21
        c = np.r_[0, np.flatnonzero(np.diff(own.astype(int) + 2 * Q[:, 4].astype(int))) + 1, len(own)]
        for a, b in zip(c, c[1:]):
            own[a:b] &= b - a >= 100
    if WALK:
        k = int(round((WALK - OUT0) / D))
        verge[:], width[:], back[:] = 0, WALK, a9[1][:, k - 3:k + 1].sum(1) / np.maximum(1, a9[0][:, k - 3:k + 1].sum(1))
    out = dict(ring=Q[:, 4].astype(np.int32), own=own, x=delta(Q[:, 0], Q[:, 4]), z=delta(Q[:, 1], Q[:, 4]), first=np.array([np.round(Q[a, :2] * 100) for a, _ in runs(Q[:, 4])], np.int32),
                        way=np.round(np.arctan2(Q[:, 3], Q[:, 2]) * 40).astype(np.int8), kerb=np.clip(np.nan_to_num(np.round(kerb * 200), nan=-99), -99, 99).astype(np.int8),
                        verge=np.round(verge * 10).astype(np.int8), width=np.round(width * 10).astype(np.int8), back=np.clip(np.nan_to_num(np.round(back * 100), nan=-99), -99, 99).astype(np.int8))
    if ADD:
        out['ring'] += old['ring'].max() + 1
        out = {k: np.concatenate([old[k], q]) for k, q in out.items()}
    np.savez_compressed(frame.KERB_FILE, **out)
    print('kerbs.npz', os.path.getsize(frame.KERB_FILE) // 1024, 'KB; kerb seen on', round(float((kerb[own] > 0.045).mean()), 2), 'of', own.sum(), 'm,', round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
