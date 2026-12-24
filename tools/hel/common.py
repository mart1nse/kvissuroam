"""Helsinki's frame and its open data, as every tool here reads them (tools/hel/README.md).

The game's metres: x = E - 386000, z = 6682000 - N, y = height above the sea (N2000), from ETRS-TM35FIN (EPSG:3067). HEL_SRC is the
folder of the downloads (tools/hel/fetch.py), never in the repository.
"""
import gzip
import json
import os
import pickle

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.environ.get('HEL_SRC', '/tmp/hel')
OUT = os.environ.get('HEL_OUT', os.path.join(ROOT, 'public', 'data', 'hel'))
E0, N0, H0 = 386000.0, 6682000.0, 0.0
S, G0 = 640, -800                       # a map square's side, the first one's corner


def outline():
    """The drivable area Martin drew on a map (23 Dec 2026), in the game's metres."""
    return shapely.Polygon(json.load(open(os.path.join(HERE, 'outline.json'))))


def drivable():
    """Where a car may go: 120 m past that line, and the water along Kruunuvuorensilta to its landing on the far shore (the whole bridge lies past the
    line but for its first quarter), as far as the squares reach."""
    f = os.path.join(HERE, 'kruunu.json')
    a = outline().buffer(120)
    if not os.path.exists(f):
        return a
    way = shapely.LineString(json.load(open(f))['track']).buffer(250)
    return a.union(way.intersection(shapely.union_all([box(i, j) for i, j in squares()]).buffer(-8)))


def squares():
    """The map's squares: those within 150 m of the outline."""
    a = outline().buffer(150)
    shapely.prepare(a)
    x0, z0, x1, z1 = a.bounds
    r = lambda v: int((v - G0) // S)
    return [(i, j) for j in range(r(z0), r(z1) + 1) for i in range(r(x0), r(x1) + 1) if a.intersects(box(i, j))]


def box(sx, sz, pad=0.0):
    return shapely.box(G0 + sx * S - pad, G0 + sz * S - pad, G0 + (sx + 1) * S + pad, G0 + (sz + 1) * S + pad)


def to_game(g):
    return shapely.transform(shapely.force_2d(g), lambda c: np.c_[c[:, 0] - E0, N0 - c[:, 1]])


class Layer:
    """One downloaded layer: `g` its shapes in game metres, `p` its attributes as lists, `tree` to look them up by place."""

    def __init__(self, g, p):
        self.g, self.p, self._t = g, p, None

    @property
    def tree(self):
        if self._t is None:
            self._t = shapely.STRtree(self.g)
        return self._t

    def at(self, shape):
        """The numbers of the shapes that touch one."""
        return np.sort(self.tree.query(shape, predicate='intersects'))


def layer(name, keep=None):
    """A layer of tools/hel/fetch.py (HEL_SRC/src/<name>.gz, a line a feature), kept read and mended in HEL_SRC/cache."""
    out = os.path.join(SRC, 'cache', name + '.pkl')
    if not os.path.exists(out):
        gs, ps = [], []
        with gzip.open(os.path.join(SRC, 'src', name + '.gz'), 'rt') as f:
            for ln in f:
                d = json.loads(ln)
                gs.append(json.dumps(d['g'])); ps.append(d['p'])
        g = to_game(shapely.from_geojson(gs))
        bad = ~shapely.is_valid(g)
        g[bad] = shapely.make_valid(g[bad])
        keys = list(ps[0]) if ps else []
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out + '.part', 'wb') as f:
            pickle.dump((shapely.to_wkb(g), {k: [p.get(k) for p in ps] for k in keys}), f, 5)
        os.rename(out + '.part', out)
    w, p = pickle.load(open(out, 'rb'))
    return Layer(shapely.from_wkb(w), p if keep is None else {k: p[k] for k in keep})


def low_decks(clear=2.4):
    """The footprints of the bridges, where they are less than that over the ground: what would grow there comes up through them."""
    import ground as U
    h, out = np.load(f'{U.WORK}/ground.npy', mmap_mode='r'), []
    for d in json.load(open(f'{OUT}/vectors.json'))['decks']:
        P, w = np.asarray([p[:3] for p in d['pts']]), d.get('ws') or [d['hw']] * len(d['pts'])
        for a, b, u, v in zip(P, P[1:], w, w[1:]):
            n = max(1, round(float(np.hypot(*(b - a)[:2])) / 4))
            for k in range(n):
                q, r = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                m = (q + r) / 2
                if m[2] - h[int(round((m[1] - U.Z0) / 2)), int(round((m[0] - U.X0) / 2))] < clear:
                    out.append(shapely.LineString([q[:2], r[:2]]).buffer(max(u, v) + 0.2, cap_style='flat'))
    return shapely.union_all(out)
