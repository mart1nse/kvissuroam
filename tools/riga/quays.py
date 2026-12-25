#!/usr/bin/env python3
"""Riga's quays: where the built land ends at the Daugava, its arms, the harbours and the city canal in a wall (tools/riga/parts/rails.md;
src/world/hel/quays.js draws and feels them out of public/data/riga/quays).

    python3 -I tools/riga/quays.py [sx_sz ...]        (2 minutes for the city; after bake.py and vectors.py, again after a new bake)

Helsinki's tool (tools/hel/quays.py, which says how a quay is found and what its files hold) on Riga's frame. What differs: granite is the embankment of
the Old Town from the ferry terminal to the Central Market, all else is concrete; and a third kind of line, 3, is the low edging of stones along the grass
banks of the city canal, which carries no paving.
"""
import gzip
import os
import pickle
import struct
import sys
import types

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402

Q = C.hel('quays')
Q.AHEAD = 1.6                                                       # (the 2 m ground falls to the river's bed over that much on the far side of the map's water line: mounds stood before the walls)
Q.OLD, Q.NEW = [(-190, -560, 900, 1130)], []                        # (the granite embankment, 11. novembra krastmala and Eksporta iela)
LAND = [(77.1, 213.4), (269.8, 529.8), (404.7, 677.8), (854.4, 72.7), (845.2, 65.0), (835.9, 57.4)]              # the embankment's three flights of steps down to the water (river.py): their middle at the edge
EDGE = 0.34                                                         # how far the canal's stones stand over the water (m)


sample = Q.sample


def no_paving(p, surface=False):
    """The ground as that tool asks it, but no hard ground where steps go down to the water: there the edge is no wall."""
    out = sample(p, surface)
    if surface:
        p = np.asarray(p, float).reshape(-1, 2)
        for x, z in LAND:
            out[np.hypot(p[:, 0] - x, p[:, 1] - z) < 10.0] = 0
    return out


Q.sample = no_paving
Q.W['hard'] = [1]


def canal():
    """The city canal's own shape on the map."""
    D = osm.read()
    name = lambda t: 'kanāls' in t.get('name', '') or t.get('water') == 'canal'
    g = [shapely.make_valid(shapely.Polygon(p)) for p, t, _ in D['w'] if len(p) > 3 and t.get('natural') == 'water' and name(t)]
    g += [shapely.make_valid(shapely.MultiPolygon([shapely.Polygon(o) for o in outer if len(o) > 3])) for outer, _, t, _ in D['r'] if t.get('natural') == 'water' and name(t)]
    return shapely.union_all([p for p in g if shapely.distance(p, shapely.Point(900, 100)) < 900])


def edging(quays, sea):
    """The canal's shore where it is no quay: [(points, tops, ends, kind)]."""
    c = canal()
    if c.is_empty:
        return []
    zone = c.buffer(6)
    walls = shapely.union_all([shapely.LineString(q[0]).buffer(2.4) for q in quays]) if quays else shapely.Polygon()
    decks = shapely.union_all([shapely.LineString(d['pts']).buffer(float(np.max(d['hw'])) + 0.5) for d in pickle.load(open(C.work('net.pkl'), 'rb'))['decks'] if d['wet'] and len(d['pts']) > 1 and c.distance(shapely.LineString(d['pts'])) < 5])
    out = []
    for p in getattr(sea, 'geoms', [sea]):
        if p.geom_type != 'Polygon' or not p.intersects(c):
            continue
        p = shapely.simplify(p, 0.3)
        for r in (p.exterior, *p.interiors):
            q = np.asarray(r.coords)
            a, b = q[0], q[1]
            m = (a + b) / 2 + np.array([(b - a)[1], -(b - a)[0]]) / np.hypot(*(b - a)) * 0.3
            if shapely.contains_xy(p, *m):                                          # (the land on the left, as the quays have it)
                q = q[::-1]
            l = shapely.LineString(q).intersection(zone).difference(walls).difference(decks)
            for s in getattr(shapely.line_merge(l) if l.geom_type == 'MultiLineString' else l, 'geoms', [l]):
                if s.geom_type == 'LineString' and s.length > 6:
                    v = np.asarray(shapely.segmentize(s, 3).coords)
                    out.append((v, crest(v), 3))
    return out


def crest(v):
    """How high the stones' tops lie: over the water by EDGE, and with the lawn behind them where that is higher (they lay under it on a third of the way)."""
    w = np.arange(8) * np.pi / 4
    h = np.nanmax(sample((v[:, None] + 0.5 * np.c_[np.cos(w), np.sin(w)]).reshape(-1, 2)).reshape(-1, 8), 1)
    h = np.clip(np.nan_to_num(h) + 0.06, Q.SEA + EDGE, Q.SEA + 2.3)
    p = np.pad(h, 1, mode='edge')
    h = np.maximum(np.maximum(p[:-2], p[1:-1]), p[2:])
    p = np.pad(h, 1, mode='edge')
    return np.maximum((p[:-2] + p[1:-1] + p[2:]) / 3, Q.SEA + EDGE)


class Here:
    """That tool's row of workers as this one process: Riga's shore is some hundred squares."""
    def __init__(self, n): pass
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def map(self, f, l, chunksize=1): return map(f, l)


def main():
    whole, square = Q.shore, Q.square
    Q.ProcessPoolExecutor = Here
    sys.modules['street'] = types.SimpleNamespace(PAVED=1)          # (Helsinki's figure for hard ground, which that tool asks its own street.py for)

    def shore():
        q, sea = whole()
        Q.W['edge'] = edging(q, sea.buffer(Q.AHEAD, join_style='mitre'))
        print(len(Q.W['edge']), 'stretches of the canal\'s edging,', round(sum(np.hypot(*np.diff(e[0], axis=0).T).sum() for e in Q.W['edge']) / 1000, 1), 'km')
        return q, sea
    Q.shore, Q.square = shore, with_edges(square)
    Q.main()


def with_edges(square):
    def own(k):
        r = square(k)
        sx, sz = k
        x0, z0 = C.G0 + sx * C.S, C.G0 + sz * C.S
        lines = []
        for v, top, e in Q.W['edge']:
            mid = (v[:-1] + v[1:]) / 2
            inn = np.all((mid >= (x0, z0)) & (mid < (x0 + C.S, z0 + C.S)), axis=1)
            for a, b in np.flatnonzero(np.diff(np.r_[0, inn.astype(int), 0])).reshape(-1, 2):
                lines.append(struct.pack('<BBH', 3, 0, b - a + 1) + np.c_[np.round((v[a:b + 1] - (x0, z0)) * 50), np.round(top[a:b + 1] * 100)].astype('<i2').tobytes())
        if not lines:
            return r
        f = f'{C.OUT}/quays/{sx}_{sz}.bin'
        b = gzip.decompress(open(f, 'rb').read()) if r else struct.pack('<4H', 0, 0, 0, 0)
        n = struct.unpack_from('<4H', b)
        z = gzip.compress(struct.pack('<4H', n[0], n[1], n[2] + len(lines), 0) + b[8:] + b''.join(lines), 9, mtime=0)
        open(f, 'wb').write(z)
        return f'{sx}_{sz}', len(z), n[0], r[3] if r else 0.0
    return own


if __name__ == '__main__':
    main()
