"""The whole map's ground on the game's 2 m nodes, its water and its bridges, made once for every square to be cut from.

    python3 -I tools/hel/ground.py         (4 minutes, 6 GB; after roads.py; writes HEL_SRC/work/ground.npy, wet.npy, net.pkl)

The heights are the National Land Survey's 2 m model (bridges taken out of it, underpasses in it). Water gets a bed under its own level:
the sea one level, a pond its own, a river cut in pieces of 100 m that step down with it. A road is laid level from edge to edge, and
the ground before a bridge rises to meet the deck.
"""
import glob
import os
import pickle
import sys

import numpy as np
import pyogrio
import rasterio
import rasterio.features
import shapely
from affine import Affine
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

WORK = os.path.join(C.SRC, 'work')
SQ = C.squares()
X0, Z0 = C.G0 + C.S * min(s[0] for s in SQ), C.G0 + C.S * min(s[1] for s in SQ)
X1, Z1 = C.G0 + C.S * (max(s[0] for s in SQ) + 1), C.G0 + C.S * (max(s[1] for s in SQ) + 1)
NX, NZ = (X1 - X0) // 2 + 1, (Z1 - Z0) // 2 + 1
SEA = 0.2
APPROACH, JOINT = 18.0, 2.5


def dem():
    """The height at every node: the mean of the four cells of the model that meet there."""
    a = np.full((NZ + 1, NX + 1), np.nan, 'float32')
    for f in glob.glob(f'{C.SRC}/dem/*.tif'):
        with rasterio.open(f) as d:
            t = d.read(1)
            t = np.where(t == d.nodata, np.nan, t)
            c, r = int((d.bounds.left - C.E0 - (X0 - 2)) // 2), int((C.N0 - d.bounds.top - (Z0 - 2)) // 2)
        assert (C.E0 + X0) % 2 == 0 and (C.N0 - Z0) % 2 == 0
        r0, c0, r1, c1 = max(r, 0), max(c, 0), min(r + t.shape[0], NZ + 1), min(c + t.shape[1], NX + 1)
        if r1 > r0 and c1 > c0:
            a[r0:r1, c0:c1] = t[r0 - r:r1 - r, c0 - c:c1 - c]
    h = (a[:-1, :-1] + a[1:, :-1] + a[:-1, 1:] + a[1:, 1:]) / 4
    assert not np.isnan(h).any()
    return h


def rast(shapes, x0=X0, z0=Z0, nx=NX, nz=NZ, res=2.0, all_touched=False, dtype='uint8'):
    """Which nodes of a grid lie in the shapes (each a shape, or a shape and its number)."""
    s = [g if isinstance(g, tuple) else (g, 1) for g in shapes]
    if not s:
        return np.zeros((nz, nx), dtype)
    return rasterio.features.rasterize(s, out_shape=(nz, nx), transform=Affine(res, 0, x0 - res / 2, 0, res, z0 - res / 2), dtype=dtype, all_touched=all_touched)


class Ground:
    def __init__(self, h):
        self.h = h

    def at(self, p):
        p = np.atleast_2d(p)
        fx, fz = np.clip((p[:, 0] - X0) / 2, 0, NX - 1.001), np.clip((p[:, 1] - Z0) / 2, 0, NZ - 1.001)
        c, r = fx.astype(int), fz.astype(int)
        fx, fz, h = fx - c, fz - r, self.h
        return (h[r, c] * (1 - fx) + h[r, c + 1] * fx) * (1 - fz) + (h[r + 1, c] * (1 - fx) + h[r + 1, c + 1] * fx) * fz


def pieces(g):
    return [p for p in shapely.get_parts(shapely.make_valid(g)) if p.geom_type == 'Polygon'] if not g.is_empty else []


def mtk(part, classes):
    """The topographic database's shapes of some classes (`part`: the letters its files begin with, m_ land, l_ lines ...)."""
    b = C.outline().buffer(4000).bounds
    out = []
    for f in sorted(glob.glob(f'{C.SRC}/mtk/x/{part[0]}_*_{part[1]}.shp')):
        m, _, g, d = pyogrio.raw.read(f, columns=['LUOKKA'], bbox=(b[0] + C.E0, C.N0 - b[3], b[2] + C.E0, C.N0 - b[1]))
        out += [(int(k), q) for k, q in zip(d[0], C.to_game(shapely.from_wkb(g))) if int(k) in classes]
    return out


def under_bridges(links):
    """The water below the bridges: the land cover is as seen from above, with a deck where the water goes on."""
    w = [g for k, g in mtk('mp', {36200, 36211, 36313})]
    tree, out = shapely.STRtree(w), []
    for r in links:
        if r['lvl'] < 1 or len(r['pts']) < 2:
            continue
        b = shapely.LineString(r['pts'][:, :2]).buffer((r.get('w') or 3.6) / 2 + 7)
        out += [shapely.intersection(shapely.make_valid(shapely.clip_by_rect(w[j], *b.bounds)), b) for j in tree.query(b, predicate='intersects')]
    return pieces(shapely.union_all(out))


def water(h, links):
    """Every water with its level, and its bed dug into the ground."""
    far = shapely.box(X0 - 3400, Z0 - 900, X1 + 1200, Z1 + 2700)
    sea = shapely.union_all([g.buffer(0) for g in C.layer('mp_merialue').g]).intersection(far)
    gaps = under_bridges(links)
    sea = shapely.union_all([sea] + [g.buffer(0.3) for g in gaps if g.distance(sea) < 1.5]).buffer(0.3).buffer(-0.3)
    gaps = [g for g in gaps if g.distance(sea) >= 0.1]
    zone = shapely.union_all([C.box(i, j, 2) for i, j in SQ])
    fresh = [p for g in shapely.get_parts(shapely.union_all([g.buffer(0.05) for g in C.layer('mp_vesi').g if g.is_valid] + [g.buffer(0.3) for g in gaps])) for p in pieces(g) if p.area > 25]
    out, lev = [], np.full(h.shape, np.nan, 'float32')
    seam = rast([sea]) > 0
    lev[seam] = SEA
    for g in fresh:
        x0, z0, x1, z1 = g.bounds
        c0, r0 = max(int((x0 - X0) // 2) - 1, 0), max(int((z0 - Z0) // 2) - 1, 0)
        c1, r1 = min(int((x1 - X0) // 2) + 3, NX), min(int((z1 - Z0) // 2) + 3, NZ)
        if c1 - c0 < 2 or r1 - r0 < 2:
            continue
        m = rast([g], X0 + 2 * c0, Z0 + 2 * r0, c1 - c0, r1 - r0) > 0
        sub = h[r0:r1, c0:c1]
        if m.sum() < 4:
            continue
        lo, hi = np.percentile(sub[m], [10, 90])
        cut = [g]
        if hi - lo > 0.25 and g.area > 700:               # it runs downhill
            T = 60.0 if hi - lo > 3 else 100.0
            cut = [q for x in np.arange(x0 // T * T, x1, T) for z in np.arange(z0 // T * T, z1, T) for q in pieces(g.intersection(shapely.box(x, z, x + T, z + T))) if q.area > 3]
        for q in cut:
            if len(cut) > 1:
                a0, b0, a1, b1 = q.bounds
                k0, j0, k1, j1 = max(int((a0 - X0) // 2) - 1, 0), max(int((b0 - Z0) // 2) - 1, 0), min(int((a1 - X0) // 2) + 3, NX), min(int((b1 - Z0) // 2) + 3, NZ)
                if k1 - k0 < 1 or j1 - j0 < 1:
                    continue
                mm = rast([q], X0 + 2 * k0, Z0 + 2 * j0, k1 - k0, j1 - j0) > 0
                s2 = h[j0:j1, k0:k1]
                if not mm.any():
                    continue
                y = float(np.percentile(s2[mm], 30))
                lev[j0:j1, k0:k1][mm] = y
            else:
                y = float(np.percentile(sub[m], 30))
                lev[r0:r1, c0:c1][m] = y
            if q.intersects(zone):
                out.append((round(max(y, SEA), 2), q))
    wet = ~np.isnan(lev)
    d = ndimage.distance_transform_edt(wet).astype('float32') * 2
    depth = np.where(seam, np.minimum(4.0, 0.45 * d), np.minimum(1.2, 0.35 * d))
    h[wet] = (np.maximum(lev, SEA) - depth)[wet]
    print(len(out), 'waters,', round(wet.sum() * 4 / 1e6, 1), 'km2')
    return wet, sea, out


def along(pts, step):
    """Stations along a line of points: metres along it, its place there, its way."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts[:, :2], axis=0).T))]
    n = max(int(np.ceil(s[-1] / step)), 1)
    d = np.linspace(0, s[-1], n + 1)
    p = np.stack([np.interp(d, s, pts[:, k]) for k in range(pts.shape[1])], 1)
    e = 0.6
    t = np.stack([np.interp(np.minimum(d + e, s[-1]), s, pts[:, k]) - np.interp(np.maximum(d - e, 0), s, pts[:, k]) for k in (0, 1)], 1)
    return d, p, t / np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]


def chains(links, same):
    """Links joined end to end where two alike meet and nothing else does."""
    node = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    ends = {}
    for i, r in enumerate(links):
        for e in (0, -1):
            ends.setdefault(node(r['pts'][e]), []).append((i, e))
    done, out = set(), []
    for i in range(len(links)):
        if i in done:
            continue
        done.add(i)
        run = [(i, False)]
        for tail in (True, False):
            while True:
                k, rev = run[-1] if tail else run[0]
                p = links[k]['pts'][0 if (rev == tail) else -1]
                o = [(j, e) for j, e in ends[node(p)]]
                if len(o) != 2:
                    break
                j, e = o[0] if o[0][0] != k else o[1]
                if j in done or not same(links[k], links[j]):
                    break
                flip = (e == -1) if tail else (e == 0)
                if flip and (links[j]['one'] or links[k]['one']):
                    break
                done.add(j)
                run.insert(len(run) if tail else 0, (j, flip))
        parts = [links[k]['pts'][::-1] if rev else links[k]['pts'] for k, rev in run]
        pts = np.concatenate([parts[0]] + [q[1:] for q in parts[1:]])
        out.append(([k for k, _ in run], pts))
    return out


def decks(links, h, wet, G):
    """The bridges: each a slab along its line, as wide as the street polygons on it (or its lanes), level with the ground at its ends."""
    B = [r for r in links if r['lvl'] >= 1 and len(r['pts']) > 1]
    node = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    ground = {}
    for r in links:
        if r['lvl'] < 1:
            for e, f in ((0, 1), (-1, -2)):
                ground.setdefault(node(r['pts'][e]), []).append(r)
    # each end's height: the ground's where a road comes on to it, else the bridge's own raised by what its ends on the ground were
    bias = {}
    for r in B:
        for e in (0, -1):
            n = node(r['pts'][e])
            if n in ground and n not in bias:
                p = r['pts'][e]
                y = []
                for q in ground[n]:
                    s = q['pts'] if node(q['pts'][0]) == n else q['pts'][::-1]
                    d, a, _ = along(s, 1.0)
                    a = a[(d >= 2) & (d <= 9)]
                    if len(a):
                        y.append(np.median(G.at(a[:, :2]) - a[:, 2]))
                if y:
                    bias[n] = float(np.clip(np.median(y), -1.5, 1.5))
    # between nodes with a known one: spread along the bridge's own links
    near = {}
    for r in B:
        a, b = node(r['pts'][0]), node(r['pts'][-1])
        near.setdefault(a, set()).add(b)
        near.setdefault(b, set()).add(a)
    val = {n: bias.get(n, 0.0) for n in near}
    for _ in range(60):
        val = {n: bias[n] if n in bias else float(np.mean([val[m] for m in near[n]])) for n in near}
    silta = C.layer('ylre')
    on = np.array([('Silta' in (a or '')) or ('Silta' in (b or '')) for a, b in zip(silta.p['paatyyppi'], silta.p['alatyyppi'])])
    sg = shapely.union_all([g.buffer(0.05) for g in silta.g[on] if g.is_valid]) if on.any() else None
    sp = shapely.get_parts(sg)
    stree = shapely.STRtree(sp)
    ch = chains(B, lambda a, b: a['foot'] == b['foot'] and a['lvl'] == b['lvl'] and (a['foot'] or abs(a['w'] - b['w']) < 2.5))
    runs = []
    for ks, pts in ch:
        # (each link's own correction, from end to end)
        y, s = [], 0.0
        for k in ks:
            r = B[k]
            c = r['pts'].copy()
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]
            c[:, 2] += np.interp(d, [0, max(d[-1], 1e-6)], [val[node(c[0])], val[node(c[-1])]])
            y.append(c)
        tr = {tuple(np.round(p[:2], 3)): p[2] for c in y for p in c}
        p = pts.copy()
        p[:, 2] = [tr[tuple(np.round(q[:2], 3))] for q in pts]
        L = np.hypot(*np.diff(p[:, :2], axis=0).T).sum()
        if L < 3:
            continue
        r = B[max(ks, key=lambda k: len(B[k]['pts']))]
        hw = 1.9 if r['foot'] else r['w'] / 2 + 0.9
        runs.append({'pts': p, 'hw': hw, 'foot': r['foot'], 'len': L, 'name': r['name'], 'ks': ks, 'lvl': r['lvl'], 'g': shapely.LineString(p[:, :2])})
    runs.sort(key=lambda r: (r['foot'], -r['hw'] * 100 - r['len'] * 0.01))
    slab = [r['g'].buffer(r['hw'], cap_style='flat') for r in runs]
    tree = shapely.STRtree(slab)
    out, gone = [], set()
    for i, r in enumerate(runs):
        if i in gone:
            continue
        d, p, t = along(r['pts'], 2.0)
        if len(d) > 9:
            y = ndimage.gaussian_filter1d(p[:, 2], 4, mode='nearest')
            w = np.clip(np.minimum(d, d[-1] - d) / 10, 0, 1)
            p[:, 2] = p[:, 2] * (1 - w) + y * w
        # what lies beside it on the same bridge: footways and the other half of the street, alike in height and way
        U = [slab[i]]
        for j in tree.query(slab[i].buffer(4.0)):
            q = runs[j]
            if j == i or j in gone or not q['foot'] and q['hw'] > r['hw'] + 1:
                continue
            c = q['pts']
            m = shapely.line_locate_point(r['g'], shapely.points(c[:, :2]))
            yy = np.interp(m, np.r_[0, np.cumsum(np.hypot(*np.diff(r['pts'][:, :2], axis=0).T))], r['pts'][:, 2])
            v = c[-1, :2] - c[0, :2]
            u = r['g'].interpolate(float(m.max())).coords[0], r['g'].interpolate(float(m.min())).coords[0]
            u = np.subtract(u[0], u[1])
            if np.hypot(*u) < 0.7 * np.hypot(*v) or np.abs(np.dot(u, v)) < 0.96 * np.hypot(*u) * np.hypot(*v) or np.abs(yy - c[:, 2]).max() > 0.9:
                continue
            gap = shapely.distance(r['g'], shapely.points(c[:, :2])).max() - r['hw'] - q['hw']
            if gap > 2.2 or q['len'] > r['len'] * 1.25:
                continue
            U.append(slab[j].buffer(max(gap, 0) / 2 + 0.2, cap_style='flat'))
            gone.add(j)
        k = stree.query(slab[i], predicate='intersects')
        k = [a for a in k if shapely.area(shapely.intersection(sp[a], slab[i])) > 0.5 * min(slab[i].area, sp[a].area)]
        u = shapely.union_all(U + [sp[a] for a in k])
        shapely.prepare(u)
        q = np.arange(0, 22, 0.25)
        lr = []
        for sd in (1, -1):
            x = p[:, 0, None] - sd * t[:, 1, None] * q
            z = p[:, 1, None] + sd * t[:, 0, None] * q
            v = shapely.contains_xy(u, x, z)
            v[:, 0] = True
            e = np.argmin(np.c_[v, np.zeros(len(v), bool)], 1) * 0.25
            e = np.minimum(np.maximum(e, r['hw'] * 0.8), r['hw'] + (9 if len(U) > 1 or len(k) else 0.3))
            if len(e) > 6:
                e = ndimage.median_filter(e, 7, mode='nearest')
            e[:2], e[-2:] = e[min(2, len(e) - 1)], e[max(-3, -len(e))]
            lr.append(ndimage.uniform_filter1d(e, 3, mode='nearest'))
        off, hw = (lr[0] - lr[1]) / 2, (lr[0] + lr[1]) / 2
        q = np.c_[p[:, 0] - t[:, 1] * off, p[:, 1] + t[:, 0] * off, p[:, 2]]
        over = wet[np.clip(((q[:, 1] - Z0) / 2).round().astype(int), 0, NZ - 1), np.clip(((q[:, 0] - X0) / 2).round().astype(int), 0, NX - 1)]
        out.append({'pts': q, 'hw': hw, 't': t, 'foot': r['foot'], 'name': r['name'], 'wet': bool(over.mean() > 0.3 or over.sum() * 2 > 16), 'len': d[-1],
                    'joint': [node(r['pts'][0]) in ground, node(r['pts'][-1]) in ground]})
    print(len(B), 'bridge links,', len(out), 'decks,', round(sum(o['len'] for o in out) / 1000, 1), 'km,', sum(o['wet'] for o in out), 'over water')
    return out


def approaches(ds, h, wet, G):
    """The ground before a deck brought up or down to it, and kept under its first metres."""
    for o in ds:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(o['pts'][:, :2], axis=0).T))]
        for e, u, n in ((0, -o['t'][0], 1), (-1, o['t'][-1], -2)):
            if not o['joint'][e]:
                continue
            p, hw = o['pts'][e, :2], float(o['hw'][e])
            k = min(4, len(d) - 1)
            i, j = (0, k) if e == 0 else (-1, -1 - k)
            slope = (o['pts'][i, 2] - o['pts'][j, 2]) / max(abs(d[i] - d[j]), 0.5)
            slope = float(np.clip(slope, -0.09, 0.09))
            ye = float(o['pts'][e, 2])
            R = APPROACH + hw + 4
            c0, r0 = max(int((p[0] - R - X0) // 2), 0), max(int((p[1] - R - Z0) // 2), 0)
            c1, r1 = min(int((p[0] + R - X0) // 2) + 2, NX), min(int((p[1] + R - Z0) // 2) + 2, NZ)
            if c1 <= c0 or r1 <= r0:
                continue
            x, z = np.meshgrid(np.arange(c0, c1) * 2.0 + X0, np.arange(r0, r1) * 2.0 + Z0)
            a = (x - p[0]) * u[0] + (z - p[1]) * u[1]
            s = np.abs((z - p[1]) * u[0] - (x - p[0]) * u[1])
            cur = h[r0:r1, c0:c1]
            yA = float(G.at(p + u * APPROACH)[0])
            f = np.clip(a / APPROACH, 0, 1)
            ramp = (2 * f ** 3 - 3 * f ** 2 + 1) * ye + (f ** 3 - 2 * f ** 2 + f) * slope * APPROACH + (3 * f ** 2 - 2 * f ** 3) * yA
            side = np.clip((hw + 2.5 - s) / 2.0, 0, 1)
            w = np.where(a >= 0, np.clip((APPROACH - a) / 4, 0, 1), 0) * side * ~wet[r0:r1, c0:c1]
            new = cur * (1 - w) + ramp * w
            w = np.where((a < 0) & (a > -JOINT), np.clip(hw + 0.5 - s, 0, 1), 0) * ~wet[r0:r1, c0:c1]
            h[r0:r1, c0:c1] = np.where(w > 0, np.maximum(new, new * (1 - w) + (ye - 0.35) * w), new)


def grade(links, ds, h, wet, G):
    """Every road level from edge to edge at its middle's height, fading into the ground beside it over 2 m."""
    st = []
    for r in links:
        if r['foot'] or r['lvl'] not in (0, -1) or r['w'] < 3.4:
            continue
        d, p, _ = along(r['pts'], 2.0)
        y = G.at(p[:, :2])
        if len(y) > 2:
            y = ndimage.uniform_filter1d(y.astype('float64'), min(5, len(y)), mode='nearest')
        st.append(np.c_[p[:, :2], y, np.full(len(p), r['w'] / 2)])
    st = np.concatenate(st)
    keep = rast([shapely.LineString(o['pts'][:, :2]).buffer(float(o['hw'].max()) + 1.5, cap_style='flat') for o in ds]) > 0
    keep |= wet
    tree = cKDTree(st[:, :2])
    near = rast([shapely.buffer(shapely.linestrings(r['pts'][:, :2]), r['w'] / 2 + 3.5) for r in links if not r['foot'] and r['lvl'] in (0, -1) and r['w'] >= 3.4]) > 0
    rr, cc = np.nonzero(near & ~keep)
    for k in range(0, len(rr), 4_000_000):
        r, c = rr[k:k + 4_000_000], cc[k:k + 4_000_000]
        dist, i = tree.query(np.c_[X0 + 2.0 * c, Z0 + 2.0 * r], k=3, distance_upper_bound=30, workers=-1)
        # the nearest three stations' heights together, by nearness: no step where one road's nearest changes to another's
        w = np.where(np.isfinite(dist), 1 / (dist + 0.5) ** 2, 0)
        i = np.minimum(i, len(st) - 1)
        y = (st[i, 2] * w).sum(1) / np.maximum(w.sum(1), 1e-9)
        f = np.clip((st[i[:, 0], 3] + 3.0 - dist[:, 0]) / 2.0, 0, 1) * (w.sum(1) > 0)
        h[r, c] += ((y - h[r, c]) * f).astype('float32')
    print(len(st), 'stations,', len(rr), 'nodes levelled')


def main():
    links = pickle.load(open(f'{WORK}/links.pkl', 'rb'))
    h = dem()
    G = Ground(h)
    raw = h.copy()
    wet, sea, ponds = water(h, links)
    ds = decks(links, h, wet, G)
    import deckscan
    deckscan.heights(ds, links, G)
    grade(links, ds, h, wet, G)
    approaches(ds, h, wet, G)
    np.save(f'{WORK}/ground.npy', h)
    np.save(f'{WORK}/wet.npy', wet)
    pickle.dump({'sea': sea, 'ponds': ponds, 'decks': ds}, open(f'{WORK}/net.pkl', 'wb'))
    d = np.abs(h - raw)[~wet]
    print('ground moved by', np.percentile(d, [50, 90, 99, 99.9]).round(2), 'm')


if __name__ == '__main__':
    main()
