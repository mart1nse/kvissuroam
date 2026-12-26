"""Tallinn as the rail tools of Helsinki and Riga ask for a city (tools/hel/rails.py, tools/riga/lines.py): its frame, its ground, bridges, houses and air photo,
read off the game's own files (tools/tln/rails.py, tramlines.py).

The game's metres: x = E - 548000, z = 6592000 - N, y = height above the sea, from the Estonian grid (EPSG:3301). TLN_SRC is the folder of what is fetched, never in
the repository.
"""
import gzip
import importlib.util
import json
import math
import os
import struct
import sys
import types

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.environ.get('TLN_SRC', '/tmp/tlnsrc')
OUT = os.environ.get('TLN_OUT', os.path.join(ROOT, 'public', 'data', 'tln'))
EPSG = 3301
E0, N0 = 548000.0, 6592000.0
S, G0 = 640, -800                       # a map square's side, the first one's corner
GRASS, PAVED, GRAVEL, DIRT, WATER = range(5)


def work(*p):
    f = os.path.join(SRC, 'work', *p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def tool(city, name):
    """A rail tool of Helsinki's or Riga's on this frame: it asks for `common` and `ground` by name and finds this file; what only its own city has is left out."""
    key = f'{city}_{name}'
    if key not in sys.modules:
        me = sys.modules[__name__]
        sys.modules.setdefault('common', me)
        for n in ('ground', 'crown', 'osm', 'photo', 'street'):
            sys.modules.setdefault(n, types.ModuleType(n))
        q = importlib.util.spec_from_file_location(key, os.path.join(ROOT, 'tools', city, name + '.py'))
        m = importlib.util.module_from_spec(q)
        sys.modules[key] = m
        had = list(sys.path)
        q.loader.exec_module(m)
        sys.path[:] = had + [p for p in sys.path if p not in had]
    return sys.modules[key]


def hel(name):
    return tool('hel', name)


def squares():
    return [(q[0], q[1]) for q in json.load(open(os.path.join(OUT, 'meta.json')))['sector']['list']]


def box(i, j, more=0.0):
    return shapely.box(G0 + i * S - more, G0 + j * S - more, G0 + (i + 1) * S + more, G0 + (j + 1) * S + more)


def xz(points):
    """OpenStreetMap's points in the game's metres."""
    from pyproj import Transformer
    global _T
    if _T is None:
        _T = Transformer.from_crs(4326, EPSG, always_xy=True)
    e, n = _T.transform([p['lon'] for p in points], [p['lat'] for p in points])
    return np.c_[np.array(e) - E0, N0 - np.array(n)]


_T = None


class Square:
    """A map square's file: its heights 2 m apart, what each metre is, its houses' roofs."""

    def __init__(self, i, j):
        f = os.path.join(OUT, 'sec', f'{i}_{j}.kvs')
        self.x0, self.z0 = G0 + i * S, G0 + j * S
        if not os.path.exists(f):
            self.h = None
            return
        b = open(f, 'rb').read()
        b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        _, hn, sn, dn, nv = struct.unpack_from('<4s4I', b)
        self.h = np.frombuffer(b, '<u2', hn * hn, 32).reshape(hn, hn) * 0.01 - 100.0
        o = 32 + hn * hn * 2
        self.s = np.frombuffer(b, 'u1', sn * sn, o).reshape(sn, sn)
        o += sn * sn + dn * dn
        self.tri = np.frombuffer(b, '<i2', nv * 3, o).reshape(-1, 3, 3) * (0.05, 0.01, 0.05)
        self.kind = np.frombuffer(b, 'u1', nv, o + nv * 12)[::3]


class Ground:
    def __init__(self):
        self.sq = {}

    def square(self, i, j):
        if (i, j) not in self.sq:
            self.sq[i, j] = Square(i, j)
        return self.sq[i, j]

    def at(self, p):
        """How high the ground is at some points."""
        p = np.asarray(p, float).reshape(-1, 2)
        out = np.zeros(len(p))
        c = np.floor((p - G0) / S).astype(int)
        for i, j in np.unique(c, axis=0):
            q, m = self.square(int(i), int(j)), (c == (i, j)).all(1)
            if q.h is None:
                continue
            u, v = (p[m, 0] - q.x0) / 2, (p[m, 1] - q.z0) / 2
            a, b = np.minimum(u.astype(int), len(q.h) - 2), np.minimum(v.astype(int), len(q.h) - 2)
            u, v = u - a, v - b
            out[m] = (q.h[b, a] * (1 - u) + q.h[b, a + 1] * u) * (1 - v) + (q.h[b + 1, a] * (1 - u) + q.h[b + 1, a + 1] * u) * v
        return out

    def kind(self, p):
        """What the wheels feel there."""
        p = np.asarray(p, float).reshape(-1, 2)
        out = np.full(len(p), PAVED)
        c = np.floor((p - G0) / S).astype(int)
        for i, j in np.unique(c, axis=0):
            q, m = self.square(int(i), int(j)), (c == (i, j)).all(1)
            if q.h is not None:
                out[m] = q.s[(p[m, 1] - q.z0).astype(int), (p[m, 0] - q.x0).astype(int)]
        return out


def houses(G, squares):
    """The houses of some squares from their roofs: {g its outline, y the ground, h its lowest eave over it}."""
    out = []
    for i, j in squares:
        q = G.square(i, j)
        if q.h is None or not len(q.tri):
            continue
        t = q.tri[q.kind == 1]
        g = shapely.polygons(np.concatenate([t[:, :, [0, 2]], t[:, :1, [0, 2]]], 1) + (q.x0, q.z0))
        ok = shapely.area(g) > 0.05
        g, low = g[ok], t[ok][:, :, 1].min(1)
        T = shapely.STRtree(g)
        for r in shapely.get_parts(shapely.union_all(shapely.make_valid(g).tolist()).buffer(0.1)):
            if r.geom_type != 'Polygon' or r.area < 12:
                continue
            p = shapely.get_coordinates(shapely.boundary(r))
            y = float(np.median(G.at(p)))
            k = T.query(r, predicate='intersects')
            out.append(dict(g=r, y=y, h=float(np.percentile(low[k], 25)) - y))
    return out


def decks():
    """The game's own bridges: (outline, their middle line's points, its heights, is it a dam?)."""
    out = []
    for d in json.load(open(os.path.join(OUT, 'vectors.json')))['decks']:
        p = np.array(d['pts'], float)
        if len(p) < 2:
            continue
        w = np.broadcast_to(np.asarray(d.get('ws') or d['hw'], float), len(p))
        u = np.gradient(p[:, :2], axis=0)
        n = np.c_[-u[:, 1], u[:, 0]] / np.maximum(np.hypot(*u.T), 1e-9)[:, None]
        g = shapely.make_valid(shapely.Polygon(np.r_[p[:, :2] + n * w[:, None], (p[:, :2] - n * w[:, None])[::-1]]))
        out.append((g, p[:, :2], p[:, 2], bool(d.get('wall'))))
    return out


def photo(x0, z0, x1, z1, px):
    """A piece of the air photo, `px` dots a metre."""
    from PIL import Image
    im = Image.new('RGB', (int(round((x1 - x0) * px)), int(round((z1 - z0) * px))))
    for i in range(math.floor((x0 - G0) / S), math.floor((x1 - G0) / S) + 1):
        for j in range(math.floor((z0 - G0) / S), math.floor((z1 - G0) / S) + 1):
            f = lambda a, b: os.path.join(OUT, 'ortho', f'{i}_{j}_{a}_{b}.jpg')
            n = next((n for n in (4, 2, 1) if os.path.exists(f(n - 1, n - 1))), 0)
            for a in range(n):
                for b in range(n):
                    e = S / n
                    X, Z = G0 + i * S + a * e, G0 + j * S + b * e
                    if X < x1 and Z < z1 and X + e > x0 and Z + e > z0:
                        im.paste(Image.open(f(a, b)).resize((int(round(e * px)),) * 2, Image.BILINEAR), (int(round((X - x0) * px)), int(round((Z - z0) * px))))
    return np.asarray(im)
