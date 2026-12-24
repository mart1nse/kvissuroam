"""Helsinki's and Vantaa's pavements, islands and kerbs as the cities' own registers have them: shape, what each is laid of, and
where its kerb stands. Written for the game as Tallinn's are, by Tallinn's own tool (tools/tln/pave.py: the file, its tiles, the
edges' kinds), which src/world/tln/pave.js draws and lifts the wheels by.

    python3 tools/hel/pave.py [sx_sz ...]        (8 minutes; after vectors.py)

  public/data/hel/pave/{sx}_{sz}.bin, src/world/hel/pavelist.json

Helsinki's register of public areas has every carriageway, pavement, cycle way, traffic island and the strip of setts between a
pavement and the street as a polygon with its material (street.py). Vantaa's edges are vantaa.py's; its small islands are the holes
in the carriageway. No register has the kerbs themselves, so: a kerb stands where a carriageway meets a pavement, an island or
what lies between it and a pavement; not along an open verge, and let down where a path crosses (OpenStreetMap's crossings,
Vantaa's own `suojatie`) or a tram's track, where a drive or a side road goes over it, and along the drives' own polygons (Tonttiliittymä).
Nothing of it within 3 m of the Thunder circuit or in the kart track's ground (their own threads').
"""
import importlib.util
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:] if '_' in a]
sys.argv = [sys.argv[0], '-', '--write']
import common as C  # noqa: E402
import street  # noqa: E402

_spec = importlib.util.spec_from_file_location('tln_pave', os.path.join(HERE, '..', 'tln', 'pave.py'))
P = importlib.util.module_from_spec(_spec)               # (Tallinn's tool)
sys.modules['tln_pave'] = P
_spec.loader.exec_module(P)

KATE = ['B', 'pavers', 'Mk', 'Pk', 'A', 'Kr']       # street.py's materials in the words of Tallinn's map
WALK, DRIVE, HOUSE, OPEN = 410, 100, 15, 999
KART = shapely.box(-450, -8800, 550, -8000)


def polygons(g):
    return [p for q in g for p in getattr(q, 'geoms', [q]) if p.geom_type == 'Polygon' and p.area > 0.3]


def city():
    """Every polygon of the streets: shape, what it is, what it is laid of; and the places a kerb is let down at."""
    G, ty, kate = [], [], []

    def add(g, t, k):
        for p in polygons([g]):
            G.append(p); ty.append(t); kate.append(k)
    L = C.layer('ylre')
    role, _, laid = street.classes()
    sub = L.p['alatyyppi']
    for i in np.flatnonzero(np.isin(role, ['drive', 'lot', 'walk', 'drop', 'isle', 'strip', 'stairs'])):
        r, k = role[i], laid[i]
        if r in ('drive', 'lot'):
            add(L.g[i], DRIVE, 'Mk' if k in (street.SETTS, street.STONE) else 'A')
        elif k >= 0 and sub[i] != 'Turva-alustat' and not (r == 'strip' and k == street.LOOSE):
            add(L.g[i], WALK, KATE[k])
    # Vantaa: a hair between the two outlines is the pavement's
    D, W = C.layer('van_drive').g, C.layer('van_walk').g
    tree = shapely.STRtree(D)
    for g in D:
        add(g, DRIVE, 'A')
        for p in polygons([g]):
            for r in p.interiors:
                q = shapely.Polygon(r)
                if 2 < q.area < 130 and not len(wtree().query(q, predicate='intersects')):
                    add(q, WALK, 'Mk' if q.area < 40 else 'pavers')
    K = C.layer('van_kevyt')
    lay = K.p.get('paallyste', [None] * len(K.g))
    for g in W:
        q = g.buffer(0.4, join_style='mitre')
        for i in tree.query(q, predicate='intersects'):
            q = q.difference(D[i])
        j = K.tree.nearest(g.representative_point())
        k = str(lay[j] or '')
        add(q, WALK, 'pavers' if 'kivi' in k and 'tuhka' not in k else 'Kr' if 'tuhka' in k or 'sora' in k or 'hiekka' in k else 'A')
    H = pickle.load(open(os.path.join(C.SRC, 'work', 'houses.pkl'), 'rb'))
    for h in H:
        add(h['g'], HOUSE, '')
    # where a kerb is let down: the crossings, drawn a metre longer at both ends
    low = []
    for g in C.layer('van_suojatie').g if os.path.exists(os.path.join(C.SRC, 'src', 'van_suojatie.gz')) else ():
        low.append(g.buffer(1.8, cap_style='square'))
    for i in np.flatnonzero(np.array([str(v) == 'suojatie' for v in K.p['luokka']])):
        low.append(K.g[i].buffer(1.7, cap_style='square'))
    O = pickle.load(open(os.path.join(C.SRC, 'osm', 'hel.pkl'), 'rb'))
    for q, t in O['w']:
        if (t.get('footway') == 'crossing' or t.get('cycleway') == 'crossing' or t.get('path') == 'crossing') and len(q) > 1:
            low.append(shapely.LineString(q).buffer(1.8, cap_style='square'))
        elif t.get('railway') in ('tram', 'light_rail') and not t.get('tunnel') and len(q) > 1:      # (none stands in a tram's track)
            low.append(shapely.LineString(np.asarray(q, float)[:, :2]).buffer(1.25, cap_style='flat'))
    roads = []
    for r in json.load(open(os.path.join(C.OUT, 'vectors.json')))['roads']:
        if r['type'] in ('Rada', 'Kergliiklustee') or len(r['pts']) < 2:
            continue
        roads.append((shapely.LineString([p[:2] for p in r['pts']]), max(1.5, r['w'] / 2 + 0.4)))
    return np.array(G, object), np.array(ty), np.array(kate), np.array(low, object), roads


_w = None


def wtree():
    global _w
    if _w is None:
        _w = shapely.STRtree(C.layer('van_walk').g)
    return _w


def pieces(lines, most=1.4):
    """Straight pieces no longer than `most`."""
    A = []
    for ln in lines:
        c = shapely.get_coordinates(shapely.segmentize(ln, most))
        A.append(np.stack([c[:-1], c[1:]], 1))
    return np.concatenate(A) if A else np.zeros((0, 2, 2))


def kerbs(b):
    """The kerbs in a box."""
    i = T.tree.query(b, predicate='intersects')
    g, ty = T.G[i], T.ty[i]
    road = shapely.union_all(g[ty == DRIVE])
    if road.is_empty:
        return np.array([], object)
    edge = shapely.boundary(road)
    s = pieces([p for p in getattr(edge, 'geoms', [edge]) if p.length > 0.3])
    if not len(s):
        return np.array([], object)
    e = s[:, 1] - s[:, 0]
    ln = np.hypot(*e.T)
    s, e, ln = s[ln > 0.02], e[ln > 0.02], ln[ln > 0.02]
    m, n = s.mean(1), np.c_[-e[:, 1], e[:, 0]] / ln[:, None]
    walks = shapely.STRtree(g[ty == WALK])
    kate = T.kate[i][ty == WALK]
    pt = shapely.points(m)
    keep = np.zeros(len(s), bool)
    if len(walks.geometries):
        hit = np.unique(walks.query(pt, predicate='dwithin', distance=0.2)[0])
        keep[hit] = True
        # (a green strip or a wall between the street and its pavement: a kerb there too)
        for q in (3.2, -3.2):
            k = walks.query(shapely.points(m + n * q), predicate='dwithin', distance=2.6)[0]
            keep[k] = True
    # let down where one walks or drives over it
    if len(T.low):
        keep[T.lowtree.query(pt, predicate='within')[0]] = False
    if len(T.lines):
        a, r = T.rtree.query(pt, predicate='dwithin', distance=6.0)
        near = shapely.distance(pt[a], T.lines[r]) < T.wide[r]
        a, r = a[near], r[near]
        d = shapely.line_locate_point(T.lines[r], pt[a])
        p0, p1 = (shapely.get_coordinates(shapely.line_interpolate_point(T.lines[r], np.maximum(0, d + q))) for q in (-1.5, 1.5))
        u = p1 - p0
        L = np.hypot(*u.T)
        cos = np.abs((u * (e[a] / ln[a][:, None])).sum(1)) / np.where(L > 0, L, 1)
        over = (L > 0.5) & (cos < 0.55)
        keep[a[over]] = False
    s = s[keep]
    return shapely.linestrings(s) if len(s) else np.array([], object)


class T:
    pass


def read(layer, bbox, where=None):
    b = shapely.box(*bbox)
    if where:
        return kerbs(b), {}
    i = T.tree.query(b, predicate='intersects')
    return T.G[i].copy(), {'tyyp_id': T.ty[i], 'kate': T.kate[i], 'tar_id': i}


def split_walks():
    """A pavement's edge gets a corner where a kerb beside it begins or ends: Tallinn's tool asks each edge once, at its middle."""
    inner = P.rings_of

    def rings(g):
        for out in inner(g):
            yield [cut(c) for c in out]

    def cut(c):
        c2 = np.r_[c, c[:1]]
        L = np.hypot(*np.diff(c2, axis=0).T)
        if L.max() < 2.0:
            return c
        out = []
        for a, b, d in zip(c2[:-1], c2[1:], L):
            out.append(a)
            if d < 2.0:
                continue
            seg = shapely.LineString([a, b])
            k = T.endtree.query(seg, predicate='dwithin', distance=0.09) if T.endtree is not None else []
            if len(k):
                t = np.unique(np.round(((T.ends[k] - a) @ (b - a)) / d / d, 4))
                out += [a + (b - a) * v for v in t if 0.3 / d < v < 1 - 0.3 / d]
        return np.array(out)
    P.rings_of = rings


def one(args):
    todo, every = args
    x0 = min(P.G0 + a * P.S for a, _ in todo) - 90
    z0 = min(P.G0 + b * P.S for _, b in todo) - 90
    x1, z1 = max(P.G0 + (a + 1) * P.S for a, _ in todo) + 90, max(P.G0 + (b + 1) * P.S for _, b in todo) + 90
    k = kerbs(shapely.box(x0, z0, x1, z1))
    T.ends, T.endtree = np.zeros((0, 2)), None
    if len(k):
        q = shapely.get_coordinates(k)
        u, n = np.unique(np.round(q * 50).astype(int), axis=0, return_counts=True)
        T.ends = u[n == 1] / 50.0
        T.endtree = shapely.STRtree(shapely.points(T.ends)) if len(T.ends) else None
    return P.block(todo, every)


def main():
    P.DATA = C.OUT
    course = json.load(open(os.path.join(HERE, 'keep.json')))
    P.HAND = [KART] + [shapely.Polygon(k['ring'], k.get('holes')) for k in course]
    P.read = read
    split_walks()
    T.G, T.ty, T.kate, T.low, roads = city()
    T.tree, T.lowtree = shapely.STRtree(T.G), shapely.STRtree(T.low)
    T.lines, T.wide = np.array([r[0] for r in roads], object), np.array([r[1] for r in roads])
    T.rtree = shapely.STRtree(T.lines)
    print(len(T.G), 'polygons', len(T.low), 'crossings', flush=True)
    every = C.squares()
    todo = [k for k in every if not only or k in only]
    blocks = {}
    for q in todo:
        blocks.setdefault((q[0] // 2, q[1] // 2), []).append(q)
    P.BLOCK = 2
    out = os.path.join(C.OUT, 'pave')
    os.makedirs(out, exist_ok=True)
    if not only:
        for f in os.listdir(out):
            os.remove(os.path.join(out, f))
    files, total, km = [], 0, 0.0
    with ProcessPoolExecutor(4) as ex:
        for q, (got, size, k) in enumerate(ex.map(one, [(b, set(todo)) for b in blocks.values()]), 1):
            files += got; total += size; km += k
            if q % 40 == 0:
                print(q, 'of', len(blocks), 'blocks', total // 1024, 'KB', round(km), 'km', flush=True)
    print(len(files), 'squares', total // 1024, 'KB,', round(km), 'km of kerbs')
    f = os.path.join(C.ROOT, 'src', 'world', 'hel', 'pavelist.json')
    if only:
        files = sorted(set(json.load(open(f))) - {f'{a}_{b}' for a, b in only} | set(files))
    open(f, 'w').write(json.dumps(sorted(files), separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
