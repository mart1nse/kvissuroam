"""Riga's frame and its open data, as every tool here reads them (tools/riga/README.md).

The game's metres: x = E - 506000, z = 312000 - N, y = height above the sea (LAS-2000.5), from LKS-92 / Latvia TM (EPSG:3059). RIGA_SRC is
the folder of the downloads (tools/riga/fetch.py), never in the repository.
"""
import json
import os

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.environ.get('RIGA_SRC', '/tmp/riga')
OUT = os.environ.get('RIGA_OUT', os.path.join(ROOT, 'public', 'data', 'riga'))
EPSG = 3059
E0, N0, H0 = 506000.0, 312000.0, 0.0
S, G0 = 640, -800                       # a map square's side, the first one's corner


def outline():
    """The drivable area Martin drew on a map (24 Dec 2026), in the game's metres."""
    return shapely.Polygon(json.load(open(os.path.join(HERE, 'outline.json')))).buffer(0)


def drivable():
    """Where a car may go: 120 m past that line."""
    return outline().buffer(120)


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


def work(*p):
    f = os.path.join(SRC, 'work', *p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def hel(name):
    """One of Helsinki's tools (tools/hel/<name>.py) on Riga's frame: it asks for `common` and `ground` by name and finds Riga's own."""
    import importlib.util
    import sys
    for own in ('ground', 'osm'):                       # (Riga's first: that tool puts its own folder before this one)
        if own != name and own not in sys.modules and not name.startswith('ground'):
            __import__(own)
    key = 'hel_' + name
    if key not in sys.modules:
        q = importlib.util.spec_from_file_location(key, os.path.join(ROOT, 'tools', 'hel', name + '.py'))
        m = importlib.util.module_from_spec(q)
        sys.modules[key] = m
        sys.modules.setdefault(name, m)
        had = list(sys.path)
        q.loader.exec_module(m)
        sys.path[:] = had + [p for p in sys.path if p not in had]           # (that tool put its own folder first: Riga's tools stay before it)
    return sys.modules[key]


class Layer:
    """A list of shapes in game metres: `g` the shapes, `p` what is said of each as lists, `tree` to look them up by place."""

    def __init__(self, g, p):
        self.g, self.p, self._t = np.array(list(g) + [None], object)[:-1], p, None

    @property
    def tree(self):
        if self._t is None:
            self._t = shapely.STRtree(self.g)
        return self._t

    def at(self, shape):
        """The numbers of the shapes that touch one."""
        return np.sort(self.tree.query(shape, predicate='intersects'))


def layer(name):
    """What Helsinki's tools ask of that city's register of streets: here only the bridges' outlines on the map (man_made=bridge)."""
    assert name == 'ylre', name
    import osm
    g = [shapely.Polygon(p) for p, t, _ in osm.read()['w'] if t.get('man_made') == 'bridge' and len(p) > 3]
    g = [q if q.is_valid else shapely.make_valid(q) for q in g]
    return Layer(g, {'paatyyppi': ['Silta'] * len(g), 'alatyyppi': [''] * len(g)})
