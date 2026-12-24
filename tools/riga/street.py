"""Riga's street surfaces as polygons: carriageway, car park, pavement, traffic island, cycle path, footpath, square, stairs, each with what it is laid of.

    python3 -I tools/riga/street.py [sx_sz ...]        (some 20 minutes on a busy machine, 3 GB in all; after widths.py and houses0.py; writes RIGA_SRC/work/street.pkl)
    python3 -I tools/riga/street.py --see x,z ...      (pictures of it, 240 m a side, into work/see; --part those of a run for some squares)

No register has them. The carriageways are ribbons between the edges widths.py measured, joined at the junctions with corners as round as the scan shows them;
the pavements lie between the kerb and the houses' walls where the wall is near, else in a strip as wide as the scan or the map's own line of the pavement says,
with grass between where there is some; islands, squares and car parks are OpenStreetMap's own outlines, and what the scan shows raised in a carriageway.
Bridges and tunnels are left out (a bridge's top is a slab of its own, ground.py).

street.pkl is a list of dicts: g (a polygon, game metres), role ('drive', 'lot', 'walk', 'isle', 'cycle', 'path', 'square', 'stairs'), mat ('asphalt', 'pavers', 'setts',
'slabs', 'concrete', 'gravel', 'earth'), kerb (metres, how far it stands over the street beside it; 0 none). No two of them lie over one another; what is long is cut each 1280 m.
work/kerbs.pkl beside it is every street's two edges as points: x, z, the kerb's height, how sure (0 not seen, 1 an edge without a kerb, 2 a kerb), the street's class.
"""
import json
import os
import pickle
import sys
import time

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402
from widths import houses, picture, relief, spread  # noqa: E402

OUT = C.work('street.pkl')
SETT = {'sett', 'cobblestone', 'unhewn_cobblestone', 'cobblestone:flattened', 'cobblestone:lanes', 'stone', 'pebblestone:lanes'}
PAVER = {'paving_stones', 'bricks', 'paving_stones:lanes', 'grass_paver'}
MAT = {**{k: 'setts' for k in SETT}, **{k: 'pavers' for k in PAVER}, 'concrete:plates': 'concrete', 'concrete': 'concrete', 'concrete:lanes': 'concrete', 'asphalt': 'asphalt', 'paved': 'asphalt', 'chipseal': 'asphalt',
       **{k: 'gravel' for k in ('gravel', 'fine_gravel', 'compacted', 'pebblestone', 'unpaved', 'rock')}, **{k: 'earth' for k in ('ground', 'dirt', 'sand', 'earth', 'grass', 'mud', 'woodchips')}}
OLD = shapely.Polygon([(145, -15), (230, -25), (660, -20), (730, 140), (890, 300), (960, 420), (985, 590), (720, 785), (600, 750), (500, 700), (430, 590), (330, 490), (120, 180), (115, 80)])      # the Old Town, from the river's quay to its boulevards
CORE = shapely.Point(700, 100).buffer(2100)               # the centre: houses to the pavement's edge, granite kerbs
B = 1280                                                   # m, a block worked out at once

ok = lambda g: g if shapely.is_valid(g) else shapely.make_valid(g)


def safe(op, a, b=None):
    """A union or a difference that does not stop at an awkward shape: on a grid of a centimetre where the plain way fails."""
    for k in range(3):
        try:
            if op is shapely.union_all:
                return op(a) if k == 0 else op(shapely.make_valid(np.array(list(a), object)), grid_size=0.01 * k)
            return op(a, b) if k == 0 else op(shapely.make_valid(a), shapely.make_valid(b), grid_size=0.01 * k)
        except shapely.errors.GEOSException:
            continue
    return shapely.buffer(a, 0) if b is not None else shapely.union_all(shapely.buffer(np.array(list(a), object), 0.005))


join = lambda a: safe(shapely.union_all, a) if len(a) else shapely.Polygon()
less = lambda a, b: safe(shapely.difference, a, b)
both = lambda a, b: safe(shapely.intersection, a, b)


def polys(g, least=0.3):
    if g is None or g.is_empty:
        return []
    return [p for p in shapely.get_parts(shapely.get_parts([g])) if p.geom_type == 'Polygon' and p.area > least] if g.geom_type == 'GeometryCollection' else [p for p in shapely.get_parts([g]) if p.geom_type == 'Polygon' and p.area > least]


# ------------------------------------------------------------------ ribbons
def dense(P, step=4.0):
    """A line with a point at least each `step`: the points, and where each lies along the old one's points."""
    P = np.asarray(P, float)[:, :2]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.unique(np.r_[d, np.arange(step, d[-1], step)].round(3))
    keep = np.r_[True, np.diff(s) > 0.05]
    s = s[keep]
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s


def lefts(p):
    """Which way is left at each point (x east, z south), and how much longer the way is at a bend."""
    t = np.diff(p, axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    a, b = np.r_[t[:1], t], np.r_[t, t[-1:]]
    m = a + b
    L = np.hypot(*m.T)
    m = np.where(L[:, None] > 0.4, m / np.maximum(L, 1e-9)[:, None], a)
    k = 1 / np.clip((m * a).sum(1), 0.62, 1)
    return np.c_[m[:, 1], -m[:, 0]], k, (a * b).sum(1)


def ribbon(p, a, b):
    """The strip from `a` to `b` metres left of a line (numbers a point; under 0 is right of it), as pieces."""
    n, k, turn = lefts(p)
    A, Bb = p + n * (a * k)[:, None], p + n * (b * k)[:, None]
    q = np.stack([A[:-1], A[1:], Bb[1:], Bb[:-1]], 1)
    g = shapely.polygons(q)
    bad = ~shapely.is_valid(g)
    if bad.any():
        g[bad] = shapely.convex_hull(shapely.multipoints(q[bad]))
    return g[shapely.area(g) > 1e-4], np.flatnonzero(turn < 0.9)


class Street:
    """A link as its edges lie: points along it (p), the metres to the left and right edge (l, R), the kerbs' heights (k), the paved strips beside it (a to w), how sure (q)."""
    __slots__ = ('i', 'r', 'p', 'l', 'R', 'kl', 'kr', 'al', 'ar', 'wl', 'wr', 'ql', 'qr', 'mat')


def material(r, default='asphalt'):
    m = MAT.get(r['surf'].split(';')[0])
    return m or default


def streets(links, W):
    out = []
    for i, r in enumerate(links):
        if r['foot'] or r['lvl'] != 0:
            continue
        q = Street()
        q.i, q.r = i, r
        w = W['links'][i] if W else None
        if w is not None and len(w.get('S', ())) > 1:
            S = w['S'].astype(float)
            q.p = S[:, :2]
            q.l, q.R, q.kl, q.kr, q.al, q.ar, q.wl, q.wr, q.ql, q.qr = S[:, 2:].T
        else:
            q.p, _ = dense(r['pts'], 6.0)
            h = np.full(len(q.p), r['w'] / 2)
            o = np.zeros(len(q.p))
            k = np.full(len(q.p), 0.12 if r['cls'] <= 5 else 0.0)
            q.l, q.R, q.kl, q.kr, q.al, q.ar, q.wl, q.wr, q.ql, q.qr = h, h, k, k, o, o, o, o, o, o
        d = 'gravel' if r['gravel'] else 'asphalt'
        if r['h'] == 'track':
            d = 'earth'
        elif r['h'] == 'pedestrian':
            d = 'setts' if OLD.contains(shapely.Point(q.p[len(q.p) // 2])) else 'pavers'
        q.mat = material(r, d)
        out.append(q)
    return out


# ------------------------------------------------------------------ what one block needs
class D:
    pass


def load():
    D.links = pickle.load(open(C.work('links.pkl'), 'rb'))
    f = C.work('widths.pkl')
    W = pickle.load(open(f, 'rb')) if os.path.exists(f) else None
    D.S = streets(D.links, W)
    D.W, F = W is not None, (W or {}).get('foot', {})
    D.pts = [None if w is None else (w['pts'], len(w.get('S', ()))) for w in W['links']] if W else []       # (the rest of it is not needed again: 300 MB)
    del W
    # the carriageways, piece by piece
    G, own = [], []
    key = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    meet = {}
    for q in D.S:
        if q.r['h'] != 'pedestrian':
            for a in {key(p) for p in q.r['pts']}:
                meet[a] = meet.get(a, 0) + 1
    for k, q in enumerate(D.S):
        if q.r['h'] == 'pedestrian':
            continue
        g, turn = ribbon(q.p, -q.R, q.l)
        G.append(g); own.append(np.full(len(g), k))
        ends = [j for j in (0, -1) if meet[key(q.r['pts'][j])] > 1]              # (round where another street joins on; cut straight at a yard's end or a bridge's)
        for j in [*turn, *(j % len(q.p) for j in ends)]:
            G.append([shapely.Point(q.p[j]).buffer(max(min(q.l[j], q.R[j]) - 0.02, 0.5), 8)]); own.append([k])
    D.dg, D.do = np.concatenate(G), np.concatenate(own).astype(int)
    D.dt = shapely.STRtree(D.dg)
    D.dm = np.array([q.mat for q in D.S])
    mixed()
    D.ped = [k for k, q in enumerate(D.S) if q.r['h'] == 'pedestrian']
    kerbs()
    D.hg = houses()
    D.ht = shapely.STRtree(D.hg)
    o = osm.read()
    D.areas, D.lots, D.isles, D.green, D.steps = [], [], [], [], []

    def area(g, t):
        """An outline of the map: where it goes."""
        g = ok(g)
        h, a, s = t.get('highway', ''), t.get('area:highway', ''), t.get('surface', '')
        if C_level(t) != 0 or g.area < 2 or t.get('indoor') == 'yes':
            return
        if a == 'traffic_island' or t.get('traffic_calming') in ('island', 'choker', 'chicane') or h == 'traffic_island':
            D.isles.append((g, MAT.get(s) if s != 'grass' else 'grass'))
        elif t.get('amenity') == 'parking' and t.get('parking', 'surface') in ('surface', 'street_side', 'lane', 'yes') or t.get('amenity') == 'fuel' and g.area < 6000:
            D.lots.append((g, MAT.get(s, 'asphalt'), t.get('parking', '')))
        elif h == 'service' or a in ('service', 'yes', 'living_street', 'bus') or h in ('living_street', 'residential') and t.get('area') == 'yes':
            if g.area < 40000:
                D.lots.append((g, MAT.get(s, 'asphalt'), 'yard'))
        elif h == 'pedestrian' or t.get('place') == 'square' and s:
            D.areas.append((g, 'square', MAT.get(s)))
        elif h == 'footway' or a in ('footway', 'pedestrian') or h == 'platform' or t.get('railway') == 'platform' or t.get('public_transport') == 'platform':
            D.areas.append((g, 'walk', MAT.get(s)))
        elif a == 'steps' or h == 'steps':
            D.steps.append((g, MAT.get(s, 'concrete')))
        elif t.get('landuse') in ('grass', 'flowerbed', 'meadow', 'forest', 'village_green') or t.get('leisure') in ('park', 'garden') or t.get('natural') in ('grassland', 'wood', 'scrub', 'shrubbery', 'water') or s == 'grass':
            D.green.append((g, t.get('leisure') in ('park', 'garden')))
    from roads import level as C_level
    D.crossings, D.tram = [], []
    for p, t, i in o['w']:
        shut = len(p) > 3 and np.hypot(*(p[0] - p[-1])) < 0.05
        if shut and not (t.get('highway') and t.get('area') != 'yes' and t.get('highway') not in ('traffic_island', 'platform')):
            area(shapely.Polygon(p), t)
        elif t.get('footway') == 'crossing' or t.get('cycleway') == 'crossing' or t.get('path') == 'crossing':
            D.crossings.append(shapely.LineString(p))
        elif t.get('railway') == 'tram' and C_level(t) == 0:
            D.tram.append(shapely.LineString(p))
    for a, b, t, i in o['r']:
        g = shapely.union_all([ok(shapely.Polygon(q)) for q in a if len(q) > 3]) if a else None
        if g is not None:
            h = [ok(shapely.Polygon(q)) for q in b if len(q) > 3]
            area(g.difference(shapely.union_all(h)) if h else g, t)
    # the footways
    D.feet = [(i, r) for i, r in enumerate(D.links) if r['foot'] and r['lvl'] == 0 and r['tags'].get('footway') not in ('crossing', 'link', 'traffic_island')
              and r['tags'].get('cycleway') != 'crossing' and r['tags'].get('path') != 'crossing' and r['tags'].get('tunnel') != 'yes']
    D.fl, D.fw = [], []
    for i, r in D.feet:
        w = r['w'] if 'width' in r['tags'] else {'footway': 2.4 if r['tags'].get('footway') == 'sidewalk' else 2.0, 'cycleway': 2.4, 'steps': 2.6, 'path': 1.3}.get(r['h'], 1.8)
        if i in F:
            D.fl.append(shapely.LineString(F[i][0])); D.fw.append(F[i][1] or w)
        else:
            D.fl.append(shapely.LineString(r['pts'][:, :2])); D.fw.append(w)
    D.fl, D.fw = np.array(D.fl, object), np.array(D.fw)
    D.ft = shapely.STRtree(D.fl)
    D.fside = np.array([r['tags'].get('footway') == 'sidewalk' for i, r in D.feet])
    for k in ('areas', 'lots', 'isles', 'green', 'steps'):
        v = getattr(D, k)
        setattr(D, k + '_g', np.array([q[0] for q in v] + [None], object)[:-1])
        setattr(D, k + '_t', shapely.STRtree(getattr(D, k + '_g')))
    laid()


def mixed():
    """Where streets laid of different things meet, the meeting place is as most of what comes together there: those streets' own pieces round it (D.xg, D.xm), which go first."""
    node = {}
    for k, q in enumerate(D.S):
        if q.r['h'] in ('pedestrian', 'track'):
            continue
        n = len(q.r['pts'])
        for j, p in enumerate(q.r['pts']):
            P = D.pts[q.i][0][j] if D.W and D.pts[q.i] is not None else p[:2]
            node.setdefault((round(float(p[0]) * 5), round(float(p[1]) * 5)), []).append((k, 1 if j in (0, n - 1) else 2, P))
    at, best = [], []
    for v in node.values():
        if len({D.dm[k] for k, _, _ in v}) < 2:
            continue
        w = {}
        for k, n, _ in v:
            q = D.S[k]
            w[D.dm[k]] = w.get(D.dm[k], 0) + n * (q.l.mean() + q.R.mean()) * (10 - q.r['cls'])
        m = max(w, key=w.get)
        at.append(shapely.Point(v[0][2])); best.append((m, {k for k, _, _ in v if D.dm[k] == m}))
    D.xg, D.xm = [], []
    if at:
        i, j = D.dt.query(np.array(at, object), predicate='dwithin', distance=11.0)
        for a, b in zip(i, j):
            if D.do[b] in best[a][1] and len(D.dg[b].exterior.coords) < 7:                  # (the ribbons, not the round ends)
                D.xg.append(D.dg[b]); D.xm.append(best[a][0])
    D.xg = np.array(D.xg + [None], object)[:-1]
    D.xt = shapely.STRtree(D.xg)


def laid():
    """What each footway and square with no word on it is laid of: as the nearest one of its kind that has one; concrete stones in the centre, setts and slabs in the Old Town."""
    want = np.array([MAT.get(r['surf'].split(';')[0], '') for i, r in D.feet])
    side = np.array([r['h'] in ('footway', 'cycleway') for i, r in D.feet])
    mid = shapely.get_coordinates(shapely.line_interpolate_point(D.fl, 0.5, normalized=True))
    from scipy.spatial import cKDTree
    know = np.flatnonzero((want != '') & side)
    D.known = cKDTree(mid[know]), want[know]
    d, j = D.known[0].query(mid[want == ''], k=3)
    near = [max(set(q), key=list(q).count) if a[0] < 220 else 'asphalt' for a, q in zip(d, want[know][j])]
    want = want.astype(object)
    want[want == ''] = near
    for k, (i, r) in enumerate(D.feet):
        if r['h'] == 'path' and not r['surf']:
            want[k] = 'earth'
        elif r['h'] == 'steps' and not r['surf']:
            want[k] = 'concrete'
    D.fm = want


def ground_of(x, z):
    """The likeliest paving of a pavement at a place that no line of the map tells of."""
    if OLD.contains(shapely.Point(x, z)):
        return 'setts'
    d, j = D.known[0].query([x, z], k=5)
    q = list(D.known[1][j])
    return max(set(q), key=q.count) if d[0] < 260 else 'asphalt'


# ------------------------------------------------------------------ corners
def corner(a, ea, eb, R):
    """The ground between two roads' edges at a junction, filled to an arc of radius R: ea, eb the edges' lines, each running away from the junction."""
    ca, cb = shapely.offset_curve(ea[0], ea[1] * R), shapely.offset_curve(eb[0], eb[1] * R)
    x = shapely.intersection(ca, cb)
    if x.is_empty:
        return None
    q = shapely.get_coordinates(x)
    o = shapely.Point(q[np.argmin(np.hypot(*(q - a).T))])
    ta, tb = (shapely.line_interpolate_point(e[0], shapely.line_locate_point(e[0], o)) for e in (ea, eb))
    k = shapely.intersection(ea[0], eb[0])
    if k.is_empty:
        return None
    k = shapely.get_coordinates(k)
    k = k[np.argmin(np.hypot(*(k - a).T))]
    tri = shapely.Polygon([k, ta.coords[0], o.coords[0], tb.coords[0]])
    return ok(tri).difference(o.buffer(R, 24)).buffer(0.01)


def legs():
    """At each junction, the roads that leave it in turn round it, each with its left and right edge as lines running away from it."""
    node = {}
    key = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    for k, q in enumerate(D.S):
        if q.r['h'] in ('track', 'pedestrian'):
            continue
        P = D.pts[q.i][0] if D.W and D.pts[q.i] is not None and len(q.p) == D.pts[q.i][1] else q.r['pts'][:, :2]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(q.p, axis=0).T))]
        for j in range(len(P)):
            node.setdefault(key(P[j]), []).append((k, d[j] / max(d[-1], 1e-6) * s[-1], j == 0, j == len(P) - 1, tuple(P[j])))
    return {a: v for a, v in node.items() if len(v) > 1}


def leg(k, s0, way, far):
    """`far` metres of a street from a place on it, one way or the other: its middle, its left and right edge as one sees it going away."""
    q = D.S[k]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q.p, axis=0).T))]
    e = min(s0 + far, s[-1]) if way > 0 else max(s0 - far, 0)
    u = np.unique(np.r_[s0, e, s[(s > min(s0, e)) & (s < max(s0, e))]])
    if way < 0:
        u = u[::-1]
    if len(u) < 2 or abs(u[-1] - u[0]) < 2:
        return None
    f = lambda v: np.interp(u, s, v)
    p = np.c_[f(q.p[:, 0]), f(q.p[:, 1])]
    l, r = (f(q.l), f(q.R)) if way > 0 else (f(q.R), f(q.l))
    n, m, _ = lefts(p)
    return p, p + n * (l * m)[:, None], p + n * (-r * m)[:, None], abs(u[-1] - u[0]), q


ROUND = {1: 10, 2: 9, 3: 8, 4: 7, 5: 5.5, 6: 4, 7: 3}
RADII = np.array([1.2, 1.8, 2.5, 3.2, 4, 5, 6, 7, 8, 9.5, 11, 13, 15, 18, 22])


def corners(nodes):
    """Every junction's rounded corners: (polygon, the two streets it joins, its radius). The radius is the one along whose arc the scan steps up most. Also how many corners there were, and the radii seen."""
    J = []
    for key, v in nodes.items():
        L = []
        for k, s0, first, last, P in v:
            for way in (1, -1):
                if way > 0 and last or way < 0 and first:
                    continue
                g = leg(k, s0, way, 42)
                if g is not None:
                    d = g[0][min(len(g[0]) - 1, 2)] - g[0][0]
                    L.append((np.arctan2(d[1], d[0]), g))
        if len(L) < 3:
            continue
        L.sort(key=lambda t: t[0])
        for (a0, a), (b0, b) in zip(L, L[1:] + L[:1]):
            turn = (b0 - a0) % (2 * np.pi)                        # (z runs south: the next one round lies to the right of the first)
            if not 0.35 < turn < 2.75:
                continue
            ea, eb = shapely.LineString(a[2]), shapely.LineString(b[1])
            k = shapely.intersection(ea, eb)
            if k.is_empty:
                continue
            k = shapely.get_coordinates(k)
            k = k[np.argmin(np.hypot(*(k - P).T))]
            way = []
            for e in (ea, eb):
                d = shapely.line_locate_point(e, shapely.Point(k))
                q = shapely.get_coordinates(shapely.line_interpolate_point(e, [d + 2, min(d + 14, e.length)]))
                way.append((q[1] - q[0]) / max(np.hypot(*(q[1] - q[0])), 1e-6))
            half = np.arccos(np.clip(way[0] @ way[1], -1, 1)) / 2
            if not 0.17 < half < 1.4 or not np.isfinite(half):
                continue
            ca, cb = a[4].r['cls'], b[4].r['cls']
            R0 = min(ROUND.get(ca, 4), ROUND.get(cb, 4)) * (1.0 if half > 0.6 else 1.25)
            most = 0.8 * np.tan(half) * max(min(a[3], b[3]) - max(a[4].R.mean(), b[4].l.mean()), 0.5)
            J.append((P, a[4], b[4], ea, eb, k, way, half, R0, most))
    if not J:
        return [], 0, []
    # all arcs of all corners at once
    K, U, V, H = np.array([j[5] for j in J]), np.array([j[6][0] for j in J]), np.array([j[6][1] for j in J]), np.array([j[7] for j in J])
    m = U + V
    m /= np.maximum(np.hypot(*m.T), 1e-9)[:, None]
    o = K[:, None] + m[:, None] * (RADII / np.sin(H)[:, None])[..., None]                  # (the arcs' middles: corner, radius)
    w = np.linspace(-0.8, 0.8, 9)
    an = np.arctan2(-m[:, 1], -m[:, 0])[:, None] + w * (np.pi / 2 - H)[:, None]            # (which way from there the arc's points lie)
    dx = np.stack([np.cos(an), np.sin(an)], -1)
    P = lambda off: o[:, :, None] + dx[:, None] * (np.maximum(RADII + off, 0.2))[None, :, None, None]
    inn, out_ = P(-0.55), P(0.55)
    up = relief(inn[..., 0], inn[..., 1]) - relief(out_[..., 0], out_[..., 1])
    n = np.isfinite(up).sum(-1)
    score = np.where(n >= 5, np.nansum(np.clip(up, -0.05, 0.15), -1) / np.maximum(n, 1), -1)
    R0, most = np.array([j[8] for j in J]), np.array([j[9] for j in J])
    score = np.where(RADII[None] <= most[:, None] + 0.6, score, -1) - 0.012 * np.abs(np.log(RADII[None] / R0[:, None]))
    b = score.argmax(1)
    seen = score[np.arange(len(J)), b] > 0.035
    R = np.minimum(np.where(seen, RADII[b], R0), most)
    out = []
    for j, r in zip(J, R):
        if r < 0.6:
            continue
        try:
            g = corner(j[0], (j[3], 1), (j[4], -1), float(r))
        except (shapely.errors.GEOSException, ValueError):
            g = None
        if g is not None and 0.03 < g.area < 500:
            out += [(p, j[1].i, j[2].i, float(r)) for p in polys(g, 0.03)]
    return out, len(J), R[seen]


def islands(drive, b):
    """What stands raised by a kerb inside a carriageway though no map has it: outlines off the scan's relief (a speed hump, from edge to edge, is none)."""
    import cv2
    x0, z0, x1, z1 = b
    r = 0.25
    w, h = int((x1 - x0) / r), int((z1 - z0) / r)
    m = np.zeros((h, w), 'uint8')
    for p in polys(drive):
        q = [np.round((shapely.get_coordinates(c) - [x0, z0]) / r * 16).astype('int32') for c in (p.exterior, *p.interiors)]
        cv2.fillPoly(m, q, 1, cv2.LINE_8, 4)
    m = cv2.erode(m, np.ones((5, 5), 'uint8'))
    if not m.any():
        return []
    X, Z = np.meshgrid(x0 + (np.arange(w) + 0.5) * r, z0 + (np.arange(h) + 0.5) * r)
    y = np.full((h, w), np.nan, 'float32')
    k = m > 0
    y[k] = relief(X[k], Z[k])
    y = np.where(np.isfinite(y), y, np.nan)
    ok_ = np.isfinite(y)
    disc = np.ones((27, 27), 'uint8')
    lo = cv2.erode(np.where(ok_, y, 1e3).astype('float32'), disc)
    base = cv2.dilate(np.where(lo < 900, lo, -1e3).astype('float32'), disc)
    up = np.where(ok_, y - base, 0)
    # (how sharply it steps up within three quarters of a metre)
    s3 = np.ones((3, 3), 'uint8')
    step = cv2.dilate(np.where(ok_, y, -1e3).astype('float32'), s3) - cv2.erode(np.where(ok_, y, 1e3).astype('float32'), s3)
    step = np.where((step > 0) & (step < 1), step, 0)
    c = ((up > 0.05) & (up < 0.6)).astype('uint8')
    c = cv2.morphologyEx(cv2.morphologyEx(c, cv2.MORPH_OPEN, s3), cv2.MORPH_CLOSE, np.ones((5, 5), 'uint8'))
    n, lab, st, _ = cv2.connectedComponentsWithStats(c, connectivity=4)
    rim = (cv2.erode(m, s3) == 0) & k
    out = []
    for i in range(1, n):
        a = st[i, 4] * r * r
        if not 1.5 < a < 900:
            continue
        x, z, ww, hh = st[i, :4]
        x, z, ww, hh = max(x - 2, 0), max(z - 2, 0), ww + 4, hh + 4
        one = (lab[z:z + hh, x:x + ww] == i).astype('uint8')
        ring = cv2.dilate(one, s3) - cv2.erode(one, s3) > 0
        touch = (rim[z:z + hh, x:x + ww] & (one > 0)).sum() / max(ring.sum() / 2, 1)
        if touch > 0.12 or np.median(step[z:z + hh, x:x + ww][ring]) < 0.055:
            continue
        cs, _ = cv2.findContours(one, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        q = max(cs, key=len)[:, 0].astype(float)
        if len(q) < 6:
            continue
        p = ok(shapely.Polygon(np.c_[(q[:, 0] + x + 0.5) * r + x0, (q[:, 1] + z + 0.5) * r + z0]))
        p = p.buffer(0.5, 6).buffer(-0.8, 6).buffer(0.45, 6).simplify(0.12)
        hull = shapely.minimum_rotated_rectangle(p)
        if p.is_empty or p.area < 2 or p.area / max(hull.area, 1e-6) < 0.55 or p.area / shapely.convex_hull(p).area < 0.8:
            continue
        out += polys(p, 2)
    return out


# ------------------------------------------------------------------ a block
def front(q, side):
    """What stands beside a street on one side, in metres past its edge: the first wall, the map's own line of a pavement with half its width."""
    e = q.l if side > 0 else q.R
    n, _, _ = lefts(q.p)
    n = n * side
    p0 = q.p + n * (e + 0.05)[:, None]
    ray = shapely.linestrings(np.stack([p0, q.p + n * (e + 9.5)[:, None]], 1))
    wall = np.full(len(p0), np.inf)
    i, j = D.ht.query(ray, predicate='intersects')
    if len(i):
        np.minimum.at(wall, i, shapely.distance(shapely.points(p0[i]), shapely.intersection(ray[i], D.hg[j])) + 0.05)
    line, half, mat = np.full(len(p0), np.inf), np.zeros(len(p0)), np.full(len(p0), -1)
    i, j = D.ft.query(ray, predicate='intersects')
    if len(i):
        m = D.fside[j]
        i, j = i[m], j[m]
    if len(i):
        d = shapely.distance(shapely.points(p0[i]), shapely.intersection(ray[i], D.fl[j])) + 0.05
        o = np.argsort(-d)
        line[i[o]], half[i[o]], mat[i[o]] = d[o], D.fw[j[o]] / 2, j[o]
    return wall, line, half, mat


def tagged(r, side):
    """What the map's words say of a pavement on that side: True, False or None (nothing)."""
    t = r['tags']
    one = 'left' if side > 0 else 'right'
    for k in (f'sidewalk:{one}', 'sidewalk:both'):
        if k in t:
            return True if t[k] == 'yes' else None if t[k] == 'separate' else False
    v = t.get('sidewalk')
    return None if v in (None, 'separate') else v in ('both', 'yes', one)


def bridge(on, n=3):
    """Gaps of up to n points in a row of yes and no closed, and what is shorter than that dropped."""
    from scipy import ndimage
    if on.all() or not on.any():
        return on
    p = np.pad(on, n, mode='edge')
    p = ndimage.binary_closing(p, np.ones(2 * (n // 2) + 1))
    return ndimage.binary_opening(p, np.ones(3))[n:-n] | on & False


def strip(q, side):
    """A street's pavement on one side: from and to which metre past its edge at each point (nan: none), and which line of the map it is (-1: none)."""
    wall, line, half, fi = front(q, side)
    e, kerb, sure = (q.l, q.kl, q.ql) if side > 0 else (q.R, q.kr, q.qr)
    sa, sb = (q.al, q.wl) if side > 0 else (q.ar, q.wr)
    c = q.r['cls']
    mid = shapely.Point(q.p[len(q.p) // 2])
    old, core = OLD.contains(mid), CORE.contains(mid)
    told = tagged(q.r, side)
    a, b = np.full(len(e), np.nan), np.full(len(e), np.nan)
    # the map has the pavement's own line: its place, as wide as the scan and the photo have it there
    has = line < 9.0
    lo, hi = line - half, line + half
    fits = has & (sb > 0) & (sa < line) & (sb > line) & (sb - sa < 7)
    lo, hi = np.where(fits, sa, lo), np.where(fits, np.clip(sb, hi, hi + 1.6), hi)
    a = np.where(has, np.where(lo < 0.9, 0, lo), a)
    b = np.where(has, np.where(wall < hi + (2.6 if core else 1.1), np.minimum(wall, 20) + 0.3, hi), b)
    # none drawn on the map, but told of, or seen: a paved strip behind a kerb that goes on along the street
    seen = (sb > 0) & (sb - sa > 0.9) & (sb - sa < (8 if core else 4.6))
    n = len(e)
    kerbed = (sure == 2).mean() if n else 0
    town = c <= 5 and (kerbed > 0.35 or core) and told is not False
    yard = c > 5 and kerbed > 0.55 and told is not False
    r = np.zeros(n, bool)
    if told is True or town or yard:
        r = seen & ~has
        if told is True and r.mean() < 0.5:
            r = ~has
        elif not core and r.mean() < 0.35:
            r &= False
    if (c <= 5 or old) and told is not False:                        # (in the centre the houses stand at the pavement's edge)
        r |= ~has & (wall < (8.0 if old else 6.5 if core else 3.6))
    lo, hi = np.where(seen, sa, 0), np.where(seen, sb, 2.0)
    near = wall < np.where(seen, hi + 0.9, 8.0 if old else 6.5 if core else 3.6)
    hi = np.where(near, np.minimum(wall, 20) + 0.3, np.minimum(hi, 5.0 if not core else 8))
    lo = np.where(near & (old or core), 0, lo)
    a, b = np.where(r, np.where(lo < 0.9, 0, lo), a), np.where(r, hi, b)
    on = bridge(np.isfinite(a) & np.isfinite(b) & (b - a > 0.5))
    k = np.arange(n)
    good = np.isfinite(a) & np.isfinite(b)
    if on.any() and good.any():
        a, b = np.interp(k, k[good], a[good]), np.interp(k, k[good], b[good])
        if n > 4:                                                    # (evened, but where it runs to a wall)
            f = np.convolve(np.pad(b, 2, mode='edge'), np.ones(5) / 5, 'valid')
            b = np.where(np.isfinite(wall) & (np.abs(b - wall - 0.3) < 0.02), b, np.where(np.abs(f - b) < 1.2, f, b))
            f = np.convolve(np.pad(a, 2, mode='edge'), np.ones(5) / 5, 'valid')
            a = np.where((a > 0) & (np.abs(f - a) < 1.0), f, a)
    return a, b, on, fi


def cells(g, side=80.0):
    """A shape cut in pieces of a grid: small ones are quick to take from each other."""
    out = []
    for p in polys(g, 0.02):
        x0, z0, x1, z1 = p.bounds
        a, b = np.arange(np.floor(x0 / side), np.floor(x1 / side) + 1), np.arange(np.floor(z0 / side), np.floor(z1 / side) + 1)
        if len(a) * len(b) == 1:
            out.append(p)
            continue
        X, Z = (q.ravel() * side for q in np.meshgrid(a, b))
        q = shapely.intersection(shapely.box(X, Z, X + side, Z + side), p)
        out += list(q[~shapely.is_empty(q)])
    return out


def minus(G, done):
    """Pieces less all that is taken: `done` a list of lists of shapes."""
    G = np.array(list(G) + [None], object)[:-1]
    if not len(G):
        return G
    D_ = np.concatenate(done)
    i, j = shapely.STRtree(D_).query(G, predicate='intersects')
    if len(i):
        o = np.argsort(i, kind='stable')
        i, j = i[o], j[o]
        at = np.flatnonzero(np.r_[True, i[1:] != i[:-1]])
        for a, b in zip(at, np.r_[at[1:], len(i)]):
            G[i[a]] = ok(less(G[i[a]], join(D_[j[a:b]])))
    return G[~shapely.is_empty(G)]


def block(c):
    bx, bz = c
    x0, z0 = C.G0 + bx * B, C.G0 + bz * B
    mine, wide = shapely.box(x0, z0, x0 + B, z0 + B), shapely.box(x0 - 60, z0 - 60, x0 + B + 60, z0 + B + 60)
    out = []
    near = lambda T: T.query(wide)
    houses = join(D.hg[near(D.ht)])
    core = CORE.intersects(mine)
    # ---- carriageways
    i = near(D.dt)
    ci = near(D.ct) if len(D.cg) else np.zeros(0, int)
    drive = safe(shapely.union_all, np.r_[D.dg[i], D.cg[ci]])
    drive = shapely.buffer(shapely.buffer(drive, 0.2, join_style='mitre'), -0.2, join_style='mitre')        # (no slits between two pieces)
    isl, lots = near(D.isles_t), near(D.lots_t)
    # (a hair between a carriageway and the bays beside it is the bays')
    shapes = [D.lots[k][0].buffer(1.2, join_style='mitre') if D.lots[k][2] in ('street_side', 'lane') else D.lots[k][0] for k in lots]
    lot = less(join(shapes), houses) if len(lots) else shapely.Polygon()
    drive = both(drive, shapely.buffer(shapely.buffer(drive, -0.5, join_style='mitre'), 0.55, join_style='mitre'))      # (no needles beside a corner)
    drive = less(drive, houses)
    # small holes that are no island (a sliver between two ribbons) are road; narrow ones are islands of their own
    keep, holes = [], []
    for p in polys(drive):
        r = []
        for h in p.interiors:
            g = shapely.Polygon(h)
            if g.area > 5 and g.buffer(-0.4).area > 0.4:
                r.append(h)
                if g.buffer(-2.2).is_empty and g.area > 5:
                    holes.append(g)
        keep.append(shapely.Polygon(p.exterior, r))
    drive = join(keep)
    raised = [(both(D.isles[k][0], drive.buffer(1.0)), D.isles[k][1]) for k in isl]
    raised = [(less(g, houses), m) for g, m in raised if not g.is_empty]
    known = join([g for g, _ in raised])
    if D.W:
        big = [q for k, q in zip(D.do[i], D.dg[i]) if D.S[k].r['cls'] <= 5]       # (in a yard or a wood it is a heap, a car, a root)
        for p in islands(less(both(join(big), drive), known), (x0, z0, x0 + B, z0 + B)) if big else []:
            ring = less(p.buffer(1.8), p)                           # (one goes past it on nearly every side; in the Old Town it is a parked car or a doorstep)
            if both(ring, drive).area > 0.8 * ring.area and not OLD.intersects(p):
                raised.append((p, None if p.area < 90 else 'grass'))
    known = join([g for g, _ in raised])
    for h in holes:
        g = less(less(h, known), houses)
        if g.area > 3:
            raised.append((g, None))
    known = join([g for g, _ in raised])
    drive = less(drive, known)
    lot = less(less(lot, drive), known)
    road = join([drive, lot])
    # ---- the pavements along the streets
    W, sq = {}, {}
    for k in np.unique(np.concatenate([D.do[i], [j for j in D.ped if shapely.box(*D.S[j].p.min(0), *D.S[j].p.max(0)).intersects(wide)]]).astype(int)):
        q = D.S[k]
        h = q.r['h']
        if h == 'track':
            continue
        if h == 'pedestrian':                                      # (from wall to wall)
            w = []
            for side in (1, -1):
                wall = front(q, side)[0]
                e = q.l if side > 0 else q.R
                w.append(e + np.where(wall < 9, wall + 0.3, 0))
            g, _ = ribbon(q.p, -w[1], w[0])
            sq.setdefault(('square', q.mat), []).append(join(g))
            continue
        for side in (1, -1):
            a, b, on, fi = strip(q, side)
            if not on.any():
                continue
            e = q.l if side > 0 else q.R
            g = ribbon_on(q.p, side * (e + a - 0.05 * (a == 0)), side * (e + b), on)
            if len(g):
                v = fi[on & (fi >= 0)]
                m = D.fm[np.bincount(v).argmax()] if len(v) else ground_of(*q.p[len(q.p) // 2])
                W.setdefault(m, []).append(join(g))
    P, Y, ST = {}, {}, []
    for k in near(D.ft):
        r = D.feet[k][1]
        g = D.fl[k].buffer(D.fw[k] / 2, cap_style='flat', join_style='round', quad_segs=4)
        m = D.fm[k]
        if r['h'] == 'steps':
            ST.append((g, m))
        elif r['h'] == 'cycleway':
            Y.setdefault(m, []).append(g)
        elif D.fside[k]:
            W.setdefault(m, []).append(g)
        else:
            P.setdefault(m, []).append(g)
    for k in near(D.areas_t):
        g, role, m = D.areas[k]
        c0 = g.representative_point()
        m = m or ('setts' if OLD.contains(c0) else ground_of(c0.x, c0.y))
        sq.setdefault((role, m), []).append(g)
    if core and W:
        slits(W, join([road, houses, known]), join([g for v in sq.values() for g in v]), wide.intersection(CORE))
    done = [np.array(q, object) for q in (cells(road), D.hg[near(D.ht)], [g for g, _ in raised if not g.is_empty]) if len(q)]

    def put(g, role, mat, kerb, least=0.5):
        g = minus(cells(g), done)
        g = shapely.buffer(shapely.buffer(g, -0.06, join_style='mitre'), 0.06, join_style='mitre')
        g = g[~shapely.is_empty(g)]
        if not len(g):
            return
        done.append(g)
        for p in polys(both(safe(shapely.union_all, g), mine), least):
            out.append(dict(g=p, role=role, mat=mat, kerb=kerb if kerb == 0 else kerb_at(p)))
    # carriageways by what they are laid of: where two meet, as the greater street is
    by = {}
    for k, g in zip(D.do[i], D.dg[i]):
        by.setdefault((D.S[k].r['cls'], D.dm[k]), []).append(g)
    for k in ci:
        by.setdefault((9, D.cm[k]), []).append(D.cg[k])
    for k in near(D.xt):
        by.setdefault((0, D.xm[k]), []).append(D.xg[k])
    rest, laid_ = drive, {}
    for (n, m), v in sorted(by.items(), key=lambda t: (t[0][0], -len(t[1]))):
        if not rest.is_empty:
            g = shapely.buffer(safe(shapely.union_all, v), 0.15, join_style='mitre')
            laid_.setdefault(m, []).append(both(g, rest))
            rest = less(rest, g)
    if not rest.is_empty:
        T = shapely.STRtree(D.dg[i])
        for p in polys(rest, 0.01):
            laid_.setdefault(D.dm[D.do[i][T.nearest(p)]], []).append(p)
    for m, v in laid_.items():
        for p in polys(both(join(v), mine)):
            p = shapely.Polygon(p.exterior, [h for h in p.interiors if shapely.Polygon(h).area > 0.4])
            out.append(dict(g=p, role='drive', mat=m, kerb=0.0))
    used = shapely.Polygon()
    for k, g in zip(lots, shapes):
        g = less(both(g, lot), used)
        used = join([used, g])
        for p in polys(both(g, mine)):
            out.append(dict(g=p, role='lot', mat=D.lots[k][1], kerb=0.0))
    for g, m in raised:
        if m == 'grass':
            continue
        for p in polys(both(g, mine)):
            out.append(dict(g=p, role='isle', mat=m or ('setts' if CORE.contains(p.centroid) else 'pavers'), kerb=kerb_at(p)))
    for g, m in ST:
        put(g, 'stairs', m, 0.0)
    for (role, m), g in sorted(sq.items(), key=lambda t: t[0][0] != 'square'):
        put(join(g), role, m, 0.12)
    for m, g in sorted(W.items(), key=lambda t: -sum(q.area for q in t[1])):
        put(join(g), 'walk', m, 0.12)
    for m, g in Y.items():
        put(join(g), 'cycle', m, 0.12)
    for m, g in P.items():
        put(join(g), 'path', m, 0.0)
    if OLD.intersects(mine):                                       # (what is left between the Old Town's houses is paved, but where it is green)
        g = minus(cells(less(OLD.intersection(mine), join(D.green_g[near(D.green_t)]))), done)
        g = shapely.buffer(shapely.buffer(join(g), -0.45, join_style='mitre'), 0.45, join_style='mitre')          # (no hair between two houses' walls)
        for p in polys(g, 1.0):
            if not grassy(p):
                out.append(dict(g=p, role='walk', mat='setts', kerb=0.0 if p.distance(road) > 0.5 else kerb_at(p)))
    return c, out


def slits(W, solid, others, b, most=1.2):
    """In the centre no strip of grass is left a metre or two wide between a pavement, a wall and a kerb: it goes to the pavement beside it."""
    m = list(W)
    U = [join(W[k]) for k in m]
    all_ = both(join([solid, others, *U]), b)
    new = less(shapely.buffer(shapely.buffer(all_, most, join_style='mitre', mitre_limit=2), -most, join_style='mitre', mitre_limit=2), all_)
    T = shapely.STRtree(U)
    new = both(new, shapely.buffer(join(U), 2.0))                     # (not on into the gap between two houses)
    for p in polys(new, 0.05):
        k = T.query(p, predicate='dwithin', distance=0.05)
        if len(k):
            n = np.argmax([shapely.buffer(p, 0.1).intersection(U[j]).area for j in k])
            W[m[k[n]]].append(p.buffer(0.02))


def grassy(p):
    """Whether a piece of ground is green on the infrared air photo."""
    import photo
    x0, z0, x1, z1 = p.bounds
    n = int(max(x1 - x0, z1 - z0)) + 2
    a = photo.crop('cir', x0, z0, x0 + n, z0 + n, n).astype('float32')
    v = (a[..., 0] - a[..., 1]) / (a[..., 0] + a[..., 1] + 8)
    Z, X = np.mgrid[0:n, 0:n] + 0.5
    k = shapely.contains_xy(p, X + x0, Z + z0)
    return bool(k.any() and v[k].mean() > 0.10)


def kerb_at(p):
    """How high a kerb the scan saw round a piece: the middle one of those near it; 0.12 where it saw none but a street with kerbs is near, 0 by a yard's lane without."""
    if D.kt is None:
        return 0.12
    c = shapely.get_coordinates(p.exterior)
    d, j = D.kt.query(c[::max(1, len(c) // 12)], distance_upper_bound=4.0)
    j = np.unique(j[np.isfinite(d)])
    if not len(j):
        return 0.0
    h, s = D.kh[j], D.ks[j]
    if (s == 2).sum() * 2 >= len(j):
        return round(float(np.clip(np.median(h[s == 2]), 0.05, 0.2)), 3)
    return 0.12 if D.kc[j].min() <= 5 and (s == 2).any() else 0.0


def kerbs():
    """Every street's edges as points: where, the kerb's height, how sure, the street's class; work/kerbs.pkl, for pave.py."""
    K = []
    for q in D.S:
        if q.r['h'] in ('track', 'pedestrian'):
            continue
        n, _, _ = lefts(q.p)
        c = np.full(len(q.p), q.r['cls'])
        K += [np.c_[q.p + n * q.l[:, None], q.kl, q.ql, c], np.c_[q.p - n * q.R[:, None], q.kr, q.qr, c]]
    K = np.concatenate(K)
    pickle.dump(K.astype('float32'), open(C.work('kerbs.pkl'), 'wb'), 5)
    from scipy.spatial import cKDTree
    D.kt, D.kh, D.ks, D.kc = (cKDTree(K[:, :2]) if D.W else None), K[:, 2], K[:, 3], K[:, 4]


def ribbon_on(p, a, b, on):
    """`ribbon` only where both ends of a piece are wanted."""
    n, k, turn = lefts(p)
    A, Bb = p + n * (a * k)[:, None], p + n * (b * k)[:, None]
    w = on[:-1] & on[1:]
    q = np.stack([A[:-1], A[1:], Bb[1:], Bb[:-1]], 1)[w]
    if not len(q):
        return np.array([], object)
    g = shapely.polygons(q)
    bad = ~shapely.is_valid(g)
    if bad.any():
        g[bad] = shapely.convex_hull(shapely.multipoints(q[bad]))
    return g


COLOUR = dict(asphalt=(170, 160, 160), pavers=(200, 190, 215), setts=(130, 150, 210), slabs=(210, 210, 190), concrete=(200, 200, 200), gravel=(170, 215, 235), earth=(120, 160, 190))
ROLE = dict(lot=(125, 105, 95), isle=(60, 200, 250), cycle=(230, 150, 90), path=(150, 220, 240), square=(180, 140, 230), stairs=(40, 40, 220))
ROAD = dict(asphalt=(95, 90, 90), setts=(70, 95, 150), pavers=(120, 120, 170), concrete=(150, 150, 150), gravel=(140, 190, 215), earth=(90, 140, 170))


def see(at, half=120, px=5):
    """Pictures of the finished pieces round some places, the houses dark; beside each, their outlines over the scan's relief."""
    import cv2
    L = pickle.load(open(OUT if '--part' not in sys.argv else C.work('street-part.pkl'), 'rb'))
    T, H = shapely.STRtree([r['g'] for r in L]), houses()
    HT = shapely.STRtree(H)
    os.makedirs(C.work('see'), exist_ok=True)
    for x, z in at:
        b = shapely.box(x - half, z - half, x + half, z + half)
        two, _ = picture(x, z, half, px)
        img = np.full_like(two, (110, 150, 120))
        for p, c in [(p, (40, 45, 60)) for i in HT.query(b) for p in polys(H[i])] + [(L[i]['g'], (COLOUR if L[i]['role'] == 'walk' else ROAD).get(L[i]['mat']) if L[i]['role'] in ('walk', 'drive') else ROLE[L[i]['role']]) for i in T.query(b)]:
            q = [np.round((shapely.get_coordinates(r) - [x - half, z - half]) * px * 16).astype('int32') for r in (p.exterior, *p.interiors)]
            m = np.zeros(img.shape[:2], 'uint8')
            cv2.fillPoly(m, q, 255, cv2.LINE_8, 4)
            img[m > 0] = c
            cv2.polylines(img, q, True, (30, 30, 30), 1, cv2.LINE_AA, 4)
            cv2.polylines(two, q, True, (60, 60, 255) if c == (40, 45, 60) else c, 1, cv2.LINE_AA, 4)
        cv2.imwrite(C.work('see', 'street_%d_%d.png' % (x, z)), np.hstack([img, two]))


def main():
    t0 = time.time()
    only = {tuple(int(v) for v in a.split('_')) for a in sys.argv[1:] if '_' in a}
    load()
    print('read', round(time.time() - t0), 's;', len(D.S), 'streets', flush=True)
    N = legs()
    if only:                                                       # (a trial: the junctions near those squares)
        z = shapely.box(*shapely.total_bounds([C.box(*q) for q in only])).buffer(700)
        N = {k: v for k, v in N.items() if z.contains(shapely.Point(k[0] / 5, k[1] / 5))}
    K = sorted(N, key=lambda k: (k[0] // 5000, k[1] // 5000))         # (a kilometre at a time: the scan's pictures are read once each)
    parts = [{k: N[k] for k in K[a:a + 1500]} for a in range(0, len(K), 1500)]
    got = list(spread(corners, parts))
    co, R = [q for g in got for q in g[0]], np.concatenate([np.zeros(0), *[g[2] for g in got]])
    S = {q.i: q for q in D.S}
    D.cg = np.array([q[0] for q in co] + [None], object)[:-1]
    D.cm = [a.mat if a.mat == b.mat else a.mat if a.r['cls'] <= b.r['cls'] else b.mat for a, b in ((S[q[1]], S[q[2]]) for q in co)]
    D.ct = shapely.STRtree(D.cg)
    print(len(R), 'of', sum(g[1] for g in got), 'corners seen by the scan, radius', np.percentile(R, [10, 50, 90]).round(1) if len(R) else '', round(time.time() - t0), 's', flush=True)
    sq = [q for q in C.squares() if not only or q in only]
    todo = sorted({(q[0] // 2, q[1] // 2) for q in sq})
    done = {}
    for n, (c, r) in enumerate(spread(block, todo), 1):
        done[c] = r
        if n % 25 == 0:
            print(n, 'of', len(todo), 'blocks', round(time.time() - t0), 's', flush=True)
    out = [q for c in todo for q in done[c]]
    f = OUT if not only else C.work('street-part.pkl')
    pickle.dump(out, open(f + '.part', 'wb'), 5)
    os.replace(f + '.part', f)
    km = {}
    for r in out:
        a = km.setdefault((r['role'], r['mat']), [0, 0])
        a[0] += 1; a[1] += r['g'].area / 1e4
    print(len(out), 'polygons', round(time.time() - t0), 's')
    for k in sorted(km):
        print(' ', *k, km[k][0], round(km[k][1], 1), 'ha')


if __name__ == '__main__':
    if '--see' in sys.argv:
        see([tuple(float(v) for v in a.split(',')) for a in sys.argv if ',' in a])
    else:
        main()
