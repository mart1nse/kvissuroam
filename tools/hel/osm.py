"""OpenStreetMap's points and lines of the city in game metres (c OpenStreetMap contributors, ODbL): what the cities' own registers
do not have, such as crossings, street lamps, benches, fences, shops.

    python3 tools/hel/osm.py <extract.osm.pbf>        (3 minutes; pip install osmium pyproj; writes HEL_SRC/osm/hel.pkl)

The extract: download.openstreetmap.fr/extracts/europe/finland/uusimaa-latest.osm.pbf. The file is a dict: n, a list of (x, z, tags), and w,
a list of (points, tags) with the points as they are in the map, one array a line.
"""
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

KEYS = ('shop', 'amenity', 'leisure', 'highway', 'barrier', 'natural', 'tourism', 'historic', 'railway', 'building', 'man_made', 'landuse', 'surface', 'power', 'office', 'craft',
        'emergency', 'advertising', 'entrance', 'public_transport', 'waterway', 'sport', 'memorial', 'aeroway')
FILE = os.path.join(C.SRC, 'osm', 'hel.pkl')


def read():
    return pickle.load(open(FILE, 'rb'))


def main():
    import osmium
    from pyproj import Transformer
    to = Transformer.from_crs(4326, 3067, always_xy=True)
    x0, z0, x1, z1 = C.outline().buffer(300).bounds
    back = Transformer.from_crs(3067, 4326, always_xy=True)
    lo, la = back.transform([C.E0 + x0, C.E0 + x1, C.E0 + x0, C.E0 + x1], [C.N0 - z0, C.N0 - z0, C.N0 - z1, C.N0 - z1])
    w = min(lo) - 0.02, min(la) - 0.02, max(lo) + 0.02, max(la) + 0.02
    near = lambda a, b: w[0] < a < w[2] and w[1] < b < w[3]
    nodes, ways = [], []
    for o in osmium.FileProcessor(sys.argv[1]).with_locations():
        if o.is_node():
            if len(o.tags) and near(o.location.lon, o.location.lat):
                d = dict(o.tags)
                if any(k in d for k in KEYS):
                    nodes.append((o.location.lon, o.location.lat, d))
        elif o.is_way():
            d = dict(o.tags)
            if any(k in d for k in KEYS):
                try:
                    p = [(n.lon, n.lat) for n in o.nodes]
                except Exception:              # (a line whose points are outside the extract)
                    continue
                if p and near(*p[0]):
                    ways.append((p, d))

    def xz(a):
        e, n = to.transform(*np.asarray(a).T)
        return np.c_[e - C.E0, C.N0 - n]
    P = xz([n[:2] for n in nodes])
    inside = lambda q: (q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > z0) & (q[:, 1] < z1)
    N = [(float(P[i, 0]), float(P[i, 1]), nodes[i][2]) for i in np.flatnonzero(inside(P))]
    at = np.cumsum([0] + [len(p) for p, _ in ways])
    Q = xz(np.concatenate([np.array(p) for p, _ in ways]))
    out = [(Q[a:b].round(2), d) for a, b, (_, d) in zip(at, at[1:], ways) if inside(Q[a:b]).any()]
    os.makedirs(os.path.dirname(FILE), exist_ok=True)
    pickle.dump(dict(n=N, w=out), open(FILE, 'wb'), 5)
    print(len(N), 'points,', len(out), 'lines')


if __name__ == '__main__':
    main()
