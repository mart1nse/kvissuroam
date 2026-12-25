"""The whole map's ground on the game's 2 m nodes, its water and its bridges, made once for every square to be cut from.

    python3 -I tools/riga/ground.py         (some 5 minutes, 6 GB; after scan.py and roads.py; writes RIGA_SRC/work/ground.npy, wet.npy, net.pkl)

Helsinki's tool (tools/hel/ground.py: how a bridge becomes a slab, how a road is laid level and the ground brought up to a bridge) on Riga's own
sources: heights from the laser scan's ground returns, waters from OpenStreetMap. The Daugava, its arms, the lakes and the city canal stand at the
sea's height within a hand's width (the scan's own shores say so), so they are one level; a pond has its own.
"""
import os
import pickle
import sys

import numpy as np
import shapely
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402

H = C.hel('ground')
WORK, SQ, X0, Z0, X1, Z1, NX, NZ = H.WORK, H.SQ, H.X0, H.Z0, H.X1, H.Z1, H.NX, H.NZ
rast, Ground, pieces, along, chains, decks, approaches, grade = H.rast, H.Ground, H.pieces, H.along, H.chains, H.decks, H.approaches, H.grade
SEA = H.SEA


def dem():
    """The height at every node, the holes (houses, water) filled from round them, and a little evened: a node is some 12 returns of 4 cm."""
    import scan
    h, n = np.load(f'{WORK}/dem.npy'), np.load(f'{WORK}/dem_n.npy')
    h = np.where(n > 0, h, 0)
    h = scan.filled(h, n)
    # (a node whose height stands off all round it: a car's bonnet, a cellar's stair)
    m = ndimage.median_filter(h, 3)
    h = np.where(np.abs(h - m) > 0.35, m, h)
    k = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], 'float32') / 16
    return ndimage.convolve(h, k, mode='nearest').astype('float32')


def waters():
    """Every water on the map: (its shape, its tags)."""
    d, out = osm.read(), []
    ok = lambda t: t.get('natural') == 'water' or t.get('waterway') == 'riverbank' or t.get('landuse') in ('basin', 'reservoir') and t.get('basin') != 'infiltration'
    for p, t, _ in d['w']:
        if ok(t) and len(p) > 3:
            out.append((shapely.make_valid(shapely.Polygon(p)), t))
    for o, n, t, _ in d['r']:
        if ok(t) and o:
            g = shapely.union_all([shapely.make_valid(shapely.Polygon(q)) for q in o if len(q) > 3])
            h = [shapely.make_valid(shapely.Polygon(q)) for q in n if len(q) > 3]
            out.append((g.difference(shapely.union_all(h)) if h else g, t))
    return [(g, t) for g, t in out if t.get('intermittent') != 'yes' and t.get('covered') != 'yes' and t.get('water') != 'puddle' and t.get('swimming_pool') is None]


# waters open to the river whose shores say otherwise (quay walls, fills): Andrejosta, the canal by the Central Market and its end by the Daugava
OPEN = [(-143, -910), (895, 825), (1128, 655)]
# small waters that fall down a slope: Bastejkalns' two brooks. One level for the whole of one cut a ditch three metres deep into the hill
BROOKS = [(749, 8), (767, 28)]
STEP = 0.4
is_brook = lambda g, p: g.area < 1500 and g.distance(shapely.Point(*p)) < 2.5


def brook(g, h):
    """A brook as little pools, one a step of 0.4 m down the slope: [(its level, its shape)], from the ground's own height at every node."""
    x0, z0, x1, z1 = g.bounds
    out = {}
    for x in np.arange(x0 // 2 * 2 - 2, x1 + 2, 2.0):
        for z in np.arange(z0 // 2 * 2 - 2, z1 + 2, 2.0):
            q = g.intersection(shapely.box(x - 1, z - 1, x + 1, z + 1))
            if q.area > 0.02:
                out.setdefault(int(np.floor(h[int((z - Z0) // 2), int((x - X0) // 2)] / STEP)), []).append(q)
    return [(round(k * STEP + 0.05, 2), p) for k, qs in sorted(out.items()) for p in pieces(shapely.union_all(qs).buffer(0.05)) if p.area > 0.3]


def water(h):
    """Every water with its level, and its bed dug into the ground."""
    zone = shapely.box(X0 - 3000, Z0 - 3000, X1 + 3000, Z1 + 3000)
    W = [(g.intersection(zone), t) for g, t in waters()]
    W = [(p, t) for g, t in W for p in pieces(g) if p.area > 25]
    rows = []
    for g, t in W:
        # the shore's own height: the lowest third of the nodes within 5 m of it
        ln = g.exterior
        p = shapely.get_coordinates(shapely.line_interpolate_point(ln, np.arange(0, ln.length, 3.0)))
        inside = (p[:, 0] > X0) & (p[:, 0] < X1) & (p[:, 1] > Z0) & (p[:, 1] < Z1)
        y = np.nan
        if inside.sum() > 2:
            c, r = ((p[inside, 0] - X0) / 2).round().astype(int), ((p[inside, 1] - Z0) / 2).round().astype(int)
            near = np.stack([h[np.clip(r + a, 0, NZ - 1), np.clip(c + b, 0, NX - 1)] for a in (-1, 0, 1) for b in (-1, 0, 1)])
            y = float(np.percentile(near.min(0), 30))
        rows.append((g, t, y))
    big = [g for g, t, y in rows if not np.isfinite(y) or y < 0.75 and (g.area > 1500 or t.get('water') in ('river', 'canal')) or any(g.contains(shapely.Point(*p)) for p in OPEN)]
    sea = shapely.union_all([g.buffer(0.3) for g in big]).buffer(-0.2)
    shapely.prepare(sea)
    lev = np.full(h.shape, np.nan, 'float32')
    seam = rast([sea]) > 0
    lev[seam] = SEA
    thin = np.zeros(h.shape, bool)
    out = []
    sq = shapely.union_all([C.box(i, j, 2) for i, j in SQ])
    for g, t, y in rows:
        if not np.isfinite(y) or sea.contains(g.representative_point()):
            continue
        x0, z0, x1, z1 = g.bounds
        c0, r0 = max(int((x0 - X0) // 2) - 1, 0), max(int((z0 - Z0) // 2) - 1, 0)
        c1, r1 = min(int((x1 - X0) // 2) + 3, NX), min(int((z1 - Z0) // 2) + 3, NZ)
        if c1 - c0 < 2 or r1 - r0 < 2:
            continue
        if any(is_brook(g, p) for p in BROOKS):
            for v, q in brook(g, h):
                mm = rast([q], X0 + 2 * c0, Z0 + 2 * r0, c1 - c0, r1 - r0) > 0
                lev[r0:r1, c0:c1][mm], thin[r0:r1, c0:c1][mm] = v, True
                out.append((v, q))
            continue
        cut = [g]
        m = rast([g], X0 + 2 * c0, Z0 + 2 * r0, c1 - c0, r1 - r0) > 0
        if m.sum() < 3:
            continue
        lo, hi = np.percentile(h[r0:r1, c0:c1][m], [10, 90])
        runs = t.get('waterway') or t.get('water') in ('river', 'stream', 'ditch', 'canal')
        if hi - lo > 0.5 and g.area > 700 and max(x1 - x0, z1 - z0) > 120 and runs:            # it runs downhill (a lake is level whatever its shore)
            cut = [q for x in np.arange(x0 // 100 * 100, x1, 100) for z in np.arange(z0 // 100 * 100, z1, 100) for q in pieces(g.intersection(shapely.box(x, z, x + 100, z + 100))) if q.area > 3]
        for q in cut:
            mm = rast([q], X0 + 2 * c0, Z0 + 2 * r0, c1 - c0, r1 - r0) > 0
            if mm.sum() < 2:
                continue
            v = max(float(np.percentile(h[r0:r1, c0:c1][mm], 30)) if len(cut) > 1 else y, SEA)
            lev[r0:r1, c0:c1][mm] = v
            if q.intersects(sq):
                out.append((round(v, 2), q))
    wet = ~np.isnan(lev)
    d = ndimage.distance_transform_edt(wet).astype('float32') * 2
    depth = np.where(seam, np.minimum(4.0, 0.45 * d), np.where(thin, 0.22, np.minimum(1.2, 0.35 * d)))
    h[wet] = (np.maximum(lev, SEA) - depth)[wet]
    # (the first metres of a shore are never under its water, or the bank would be wet to look at and dry to drive on)
    rim = ndimage.binary_dilation(wet, iterations=2) & ~wet
    h[rim] = np.maximum(h[rim], SEA + 0.12)
    y = np.array([y for g, t, y in rows if np.isfinite(y) and g.area > 1500])
    print(len(big), 'waters at the sea\'s height,', len(out), 'others,', round(float(wet.sum()) * 4 / 1e6, 1), 'km2; shores of the larger ones', np.percentile(y, [5, 25, 50, 75, 95]).round(2))
    return wet, sea, out


def lines_up(links, G):
    """A height at every point of every link: the ground's, and over a bridge even from one landing to the other (the scan gives it its own, deckscan.py)."""
    node = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    fixed, B = {}, []
    for r in links:
        if r['lvl'] >= 1:
            B.append(r)
            continue
        r['pts'][:, 2] = G.at(r['pts'][:, :2])
        for e in (0, -1):
            q = r['pts'] if e == 0 else r['pts'][::-1]
            d, a, _ = along(q, 1.0)
            v = a[(d >= 2) & (d <= 9), 2]
            fixed.setdefault(node(q[0]), []).append(float(np.median(v)) if len(v) else float(q[0, 2]))
    ids, E = {}, []
    for r in B:
        a, b = (ids.setdefault(node(r['pts'][e]), len(ids)) for e in (0, -1))
        L = max(float(np.hypot(*np.diff(r['pts'][:, :2], axis=0).T).sum()), 0.5)
        E.append((a, b, 1 / L))
    from scipy.sparse import coo_matrix, csr_matrix
    from scipy.sparse.linalg import spsolve
    n = len(ids)
    E = np.array(E)
    i, j, w = E[:, 0].astype(int), E[:, 1].astype(int), E[:, 2]
    A = coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (n, n)).tocsr()
    y = np.zeros(n)
    k = np.zeros(n, bool)
    for q, a in ids.items():
        if q in fixed:
            y[a], k[a] = np.median(fixed[q]), True
    P = {a: q for q, a in ids.items()}
    g = G.at(np.array([P[a] for a in range(n)]) / 5.0)
    # (a bridge that no road on the ground leads to: its own ends' ground)
    from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(csr_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False)
    has = np.zeros(lab.max() + 1, bool)
    has[lab[k]] = True
    lone = ~has[lab]
    y[lone], k[lone] = g[lone], True
    f = ~k
    if f.any():
        y[f] = np.atleast_1d(spsolve(A[f][:, f].tocsc(), -A[f][:, k] @ y[k]))
    for r in B:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(r['pts'][:, :2], axis=0).T))]
        a, b = ids[node(r['pts'][0])], ids[node(r['pts'][-1])]
        r['pts'][:, 2] = np.interp(s, [0, max(s[-1], 1e-6)], [y[a], y[b]])
    print(n, 'bridge ends,', int(k.sum()), 'of them on the ground')


def measured(links):
    """The streets' middle lines and widths as the scan shows them (widths.py), where it told."""
    f = f'{WORK}/widths.pkl'
    if not os.path.exists(f):
        print('no widths.pkl: the widths are the map\'s own words')
        return
    n = 0
    for r, q in zip(links, pickle.load(open(f, 'rb'))['links']):
        if q is None or len(q['pts']) != len(r['pts']) or r['foot']:
            continue
        r['pts'][:, :2] = q['pts']
        r['w'] = float(np.clip(np.median(q['l'] + q['r']), 2.6, 40))
        n += 1
    print(n, 'roads as wide and where the scan has them')


def main():
    links = pickle.load(open(f'{WORK}/links.pkl', 'rb'))
    measured(links)
    h = dem()
    G = Ground(h)
    raw = h.copy()
    lines_up(links, G)
    wet, sea, ponds = water(h)
    ds = decks(links, h, wet, G)
    C.hel('deckscan').heights(ds, links, G)
    grade(links, ds, h, wet, G)
    approaches(ds, h, wet, G)
    np.save(f'{WORK}/ground.npy', h)
    np.save(f'{WORK}/wet.npy', wet)
    pickle.dump({'sea': sea, 'ponds': ponds, 'decks': ds}, open(f'{WORK}/net.pkl', 'wb'))
    pickle.dump(links, open(f'{WORK}/links.pkl', 'wb'), 5)
    d = np.abs(h - raw)[~wet]
    print('ground moved by', np.percentile(d, [50, 90, 99, 99.9]).round(2), 'm')


if __name__ == '__main__':
    main()
