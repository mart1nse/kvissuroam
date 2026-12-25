"""Riga's pavements, islands and kerbs for the game: shape, what each is laid of, and where its kerb stands, written as Tallinn's are and by
Tallinn's own tool (tools/tln/pave.py: the file, its tiles, the edges' kinds), which src/world/tln/pave.js draws and lifts the wheels by.

    python3 -I tools/riga/pave.py [sx_sz ...]        (some 7 minutes, 2 GB; after street.py and vectors.py; the squares named alone, or all)
    PAVE_OUT=<folder> python3 -I tools/riga/pave.py --part sx_sz ...      (a trial from street.py's run for some squares, written elsewhere)

  public/data/riga/pave/{sx}_{sz}.bin, src/world/riga/pavelist.json

The surfaces are street.py's, the kerbs widths.py's: one stands along a carriageway where the scan saw its step, with grass behind it or paving; where the
scan saw nothing (parked cars, a tree) along a street in the centre or one whose pavement lies right beside it; and round every island. None in the Old Town but where one was
seen, since many of its streets are level from wall to wall. It is let down where a path crosses the street (OpenStreetMap's crossings and lowered kerbs), where a drive goes
into a yard and in a tram's track. Nothing of it inside the race track's ground (track.json: the Bikernieki circuit's own).
"""
import importlib.util
import json
import os
import pickle
import shutil
import sys

import numpy as np
import shapely
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:] if '_' in a]
PART = '--part' in sys.argv
sys.argv = [sys.argv[0], '-', '--write']
import common as C  # noqa: E402
import osm  # noqa: E402
import street  # noqa: E402
import under  # noqa: E402
from widths import spread  # noqa: E402

_spec = importlib.util.spec_from_file_location('tln_pave', os.path.join(HERE, '..', 'tln', 'pave.py'))
P = importlib.util.module_from_spec(_spec)               # (Tallinn's tool)
sys.modules['tln_pave'] = P
_spec.loader.exec_module(P)

KATE = dict(slabs='B', concrete='B', pavers='pavers', setts='Mk', asphalt='A', gravel='Kr', earth='Kr')       # street.py's materials in the words of Tallinn's map
WALK, DRIVE, HOUSE = 410, 100, 15
OUT = os.environ.get('PAVE_OUT', C.OUT)
LIST = os.path.join(C.ROOT, 'src', 'world', 'riga', 'pavelist.json')


class T:
    pass


def city():
    """Every piece of the streets: shape, what it is, what it is laid of, whether it is an island; the houses; the places a kerb is let down at."""
    G, ty, kate, isle = [], [], [], []
    U = under.Under()
    # (a street in a tunnel has no carriageway in street.py: a pavement lay across both ends of Emilijas Benjaminas iela's, and kerbs of the ring road before the ramp under it)
    floors = U.floors(walks=True)
    floor = shapely.union_all(floors)
    B = shapely.STRtree(U.bare())                       # (where a carriageway is the bridge's own top in the photo: no kerb of it on the ground)

    def add(g, t, k, i=False):                                       # (cut on the tiles' own borders: a street's outline across a whole block takes long to ask)
        for p in street.cells(g, 80.0 if t == DRIVE else 160.0) if g.length > 400 else [g]:
            G.append(p); ty.append(t); kate.append(k); isle.append(i)
    for s in pickle.load(open(C.work('street-part.pkl' if PART else 'street.pkl'), 'rb')):
        r, m = s['role'], s['mat']
        g = U.lies(s)
        if g is not None and r not in ('drive', 'lot') and shapely.intersects(g, floor):
            g = shapely.difference(g, floor)
        if g is None or shapely.is_empty(g):
            continue
        s = {**s, 'g': g}                                           # (without what would hang on a bridge's bank)
        if r in ('drive', 'lot'):
            k = B.query(s['g'], predicate='intersects') if r == 'drive' else []
            add(shapely.difference(s['g'], shapely.union_all(B.geometries[k])) if len(k) else s['g'], DRIVE, 'Mk' if m == 'setts' else 'A')
        elif r == 'path' and m in ('asphalt', 'gravel', 'earth'):
            continue                                                # (the ground's own picture has a park's paths)
        else:
            if r == 'square' and m == 'asphalt' and street.OLD.contains(s['g'].representative_point()):
                m = 'setts'                                         # (the map only says "paved" there: the Riflemen's square west of the Blackheads and its like are granite setts, never tarmac)
            add(s['g'], WALK, KATE[m], r == 'isle')
    for h in street.houses():
        for p in street.polys(h):
            add(p, HOUSE, '')
    for g in floors:
        add(g, DRIVE, 'A')
    low, lanes = [g.buffer(0.5) for g in floors], []
    O = osm.read()
    from roads import level
    for q, t, _ in O['w']:
        if len(q) < 2:
            continue
        if t.get('footway') == 'crossing' or t.get('cycleway') == 'crossing' or t.get('path') == 'crossing':
            low.append(shapely.LineString(q).buffer(1.8, cap_style='square'))
        elif t.get('railway') in ('tram', 'light_rail') and level(t) == 0:                # (none stands in a tram's track)
            low.append(shapely.LineString(q).buffer(1.25, cap_style='flat'))
        elif t.get('highway') == 'service' and t.get('service') == 'driveway' and t.get('area') != 'yes' and level(t) == 0 and shapely.LineString(q).length < 26:
            low.append(shapely.LineString(q).buffer(1.6, cap_style='square'))              # (a drive too short to be a road of the map)
    # a crossing that is only a point on the street: across it, at right angles
    L = pickle.load(open(C.work('links.pkl'), 'rb'))
    road = [r for r in L if not r['foot'] and r['lvl'] == 0 and r['cls'] <= 6]
    line = np.array([shapely.LineString(r['pts'][:, :2]) for r in road], object)
    tree = shapely.STRtree(line)
    cut = shapely.STRtree(low)
    pts = [(x, z) for x, z, t in O['n'] if t.get('highway') == 'crossing' and t.get('crossing') != 'no']
    n = 0
    for x, z in pts:
        p = shapely.Point(x, z)
        if len(cut.query(p, predicate='dwithin', distance=2.5)):
            continue
        j = tree.query_nearest(p, max_distance=5)
        if not len(j):
            continue
        g = line[j[0]]
        d = shapely.line_locate_point(g, p)
        a, b = (shapely.get_coordinates(shapely.line_interpolate_point(g, min(max(d + q, 0), g.length)))[0] for q in (-2, 2))
        u = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        c = shapely.get_coordinates(shapely.line_interpolate_point(g, d))[0]
        w = road[j[0]]['w'] / 2 + 2.5
        low.append(shapely.LineString([c + w * np.array([u[1], -u[0]]), c - w * np.array([u[1], -u[0]])]).buffer(1.8, cap_style='flat'))
        n += 1
    for x, z, t in O['n']:
        if t.get('kerb') in ('lowered', 'flush', 'no'):
            low.append(shapely.Point(x, z).buffer(1.5, 4))
    print(n, 'crossings that are a point on the street')
    return np.array(G, object), np.array(ty), np.array(kate), np.array(isle), np.array(low, object)


def pieces(lines, most=1.4):
    """Straight pieces no longer than `most`."""
    A = []
    for ln in lines:
        c = shapely.get_coordinates(shapely.segmentize(ln, most))
        A.append(np.stack([c[:-1], c[1:]], 1))
    return np.concatenate(A) if A else np.zeros((0, 2, 2))


def kerbs(b):
    """The kerbs in a box."""
    none = np.array([], object)
    i = T.tree.query(b, predicate='intersects')
    g, ty, isle = T.G[i], T.ty[i], T.isle[i]
    road = street.join(g[ty == DRIVE])
    if road.is_empty:
        return none
    # (a hair between two pieces of the same street is no edge)
    road = shapely.buffer(shapely.buffer(road, 0.03, join_style='mitre'), -0.03, join_style='mitre')
    edge = shapely.boundary(road)
    s = pieces([p for p in shapely.get_parts(edge) if p.length > 0.3])
    if not len(s):
        return none
    e = s[:, 1] - s[:, 0]
    ln = np.hypot(*e.T)
    s, e, ln = s[ln > 0.02], e[ln > 0.02], ln[ln > 0.02]
    m, n = s.mean(1), np.c_[-e[:, 1], e[:, 0]] / ln[:, None]
    pt = shapely.points(m)
    near = lambda sel, d: np.isin(np.arange(len(s)), shapely.STRtree(g[sel]).query(pt, predicate='dwithin', distance=d)[0]) if sel.any() else np.zeros(len(s), bool)
    walk, isl = near((ty == WALK) & ~isle, 0.2), near((ty == WALK) & isle, 0.25)
    wall = near(ty == HOUSE, 0.3)
    # what the scan saw at the edge nearest to it; round a corner what the most of the nearest say
    d, j = T.kt.query(m, k=5, distance_upper_bound=11.0)
    has = np.isfinite(d)
    j = np.where(has, j, 0)
    w = np.where(has, 1 / (0.6 + d), 0) * np.where(d < np.maximum(d[:, :1] * 2.2, 3.0), 1, 0)
    seen = (T.K[j, 3] == 2) & (T.K[j, 2] > 0.04) & ((T.K[j, 2] < 0.28) | (T.K[j, 4] <= 5))          # (higher by a yard's lane: a bank or a wall's foot)
    share = (w * seen).sum(1) / np.maximum(w.sum(1), 1e-9)
    silent = (w * (T.K[j, 3] == 0)).sum(1) / np.maximum(w.sum(1), 1e-9)
    cls = np.where(has[:, 0], T.K[j[:, 0], 4], 9)
    old, core = (shapely.contains_xy(a, m[:, 0], m[:, 1]) for a in (street.OLD, street.CORE))
    main = cls <= 5
    keep = share > 0.5
    keep |= walk & main & ~old & (share + silent > 0.35)
    keep |= walk & (cls <= 4) & ~old
    keep |= core & main & ~old & (share + silent > 0.6)                # (in the centre every street that is not level from wall to wall has kerbs)
    keep |= isl
    keep &= ~wall
    # a main street's kerb does not stop for a tree or a row of cars: seen on most of 40 m, it is there on all of them
    keep |= (cls <= 4) & ~old & steady(s, share > 0.5, 15) & (d[:, 0] < 3)
    keep &= ~wall
    # short gaps and short bits are the scan's, not the street's: along each edge the word of its neighbours
    keep = steady(s, keep)
    if len(T.low):
        keep[T.lowtree.query(pt, predicate='within')[0]] = False
    q, v = T.feet                                                      # (none across the lanes where a street comes onto a bridge)
    i, j = q.query(pt, predicate='intersects')
    keep[i[np.abs((e[i] * v[j]).sum(1)) < 0.5 * ln[i]]] = False
    for q in yards():                                                  # (a car park or a row of garages that a recipe has laid level: no kerb before its doors)
        keep &= ~shapely.contains(q, pt)
    s = s[keep]
    return shapely.linestrings(s) if len(s) else none


def yards():
    if not hasattr(T, 'yards'):
        plan = json.load(open(os.path.join(C.ROOT, 'src', 'world', 'riga', 'plan.json')))
        T.yards = [shapely.Polygon(np.reshape(q[1:], (-1, 2))) for k, v in plan.items() if k == 'cars_garazas' for q in v.get('level', [])]
    return T.yards


def steady(s, keep, reach=4):
    """Each piece as most of the pieces up to `reach` before and after it on the same edge say."""
    joined = np.r_[False, np.hypot(*(s[1:, 0] - s[:-1, 1]).T) < 0.01]
    run = np.cumsum(~joined)
    v = np.zeros(len(s))
    c = np.zeros(len(s))
    for q in range(-reach, reach + 1):
        a = np.clip(np.arange(len(s)) + q, 0, len(s) - 1)
        same = run[a] == run
        v += same * keep[a]
        c += same
    return v * 2 > c


def read(layer, bbox, where=None):
    b = shapely.box(*bbox)
    if where:
        return T.now[shapely.STRtree(T.now).query(b, predicate='intersects')] if len(T.now) else T.now, {}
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
        if L.max() < 2.0 or T.endtree is None:
            return c
        out = []
        for a, b, d in zip(c2[:-1], c2[1:], L):
            out.append(a)
            if d < 2.0:
                continue
            k = T.endtree.query(shapely.LineString([a, b]), predicate='dwithin', distance=0.09)
            if len(k):
                t = np.unique(np.round(((T.ends[k] - a) @ (b - a)) / d / d, 4))
                out += [a + (b - a) * v for v in t if 0.3 / d < v < 1 - 0.3 / d]
        return np.array(out)
    P.rings_of = rings


def one(args):
    todo, every = args
    x0 = min(P.G0 + a * P.S for a, _ in todo) - 101
    z0 = min(P.G0 + b * P.S for _, b in todo) - 101
    x1, z1 = max(P.G0 + (a + 1) * P.S for a, _ in todo) + 101, max(P.G0 + (b + 1) * P.S for _, b in todo) + 101
    k = T.now = kerbs(shapely.box(x0, z0, x1, z1))                    # (worked out once, for the ends and for Tallinn's tool)
    T.ends, T.endtree = np.zeros((0, 2)), None
    if len(k):
        u, n = np.unique(np.round(shapely.get_coordinates(k) * 50).astype(int), axis=0, return_counts=True)
        T.ends = u[n == 1] / 50.0
        T.endtree = shapely.STRtree(shapely.points(T.ends)) if len(T.ends) else None
    return P.block(todo, every)


def main():
    P.DATA = C.work('paveout')                                       # (made there whole, then put in the game's folder in one go)
    shutil.rmtree(P.DATA, ignore_errors=True)
    os.makedirs(os.path.join(P.DATA, 'pave'))
    if os.path.exists(os.path.join(C.OUT, 'meta.json')):
        os.symlink(os.path.join(C.OUT, 'meta.json'), os.path.join(P.DATA, 'meta.json'))
    # (Tallinn's tool leaves the ground under every deck bare. Here the lower street's pavements and kerbs go on under a bridge: only the dams
    # and what of a bridge lies by the ground are shut)
    json.dump({'decks': under.Under().low()}, open(os.path.join(P.DATA, 'vectors.json'), 'w'))
    P.HAND = [shapely.Polygon(json.load(open(os.path.join(HERE, 'track.json')))).buffer(0)]
    P.read = read
    split_walks()
    T.G, T.ty, T.kate, T.isle, T.low = city()
    T.tree, T.lowtree = shapely.STRtree(T.G), shapely.STRtree(T.low)
    q = under.Under(rails=False).feet()
    T.feet = shapely.STRtree([g for g, _ in q]), np.array([v for _, v in q])
    T.K = pickle.load(open(C.work('kerbs.pkl'), 'rb'))
    T.kt = cKDTree(T.K[:, :2])
    print(len(T.G), 'pieces,', len(T.low), 'places where a kerb is let down', flush=True)
    every = C.squares()
    todo = [k for k in every if not only or k in only]
    blocks = {}
    for q in todo:
        blocks.setdefault((q[0] // 2, q[1] // 2), []).append(q)
    P.BLOCK = 2
    files, total, km = [], 0, 0.0
    for q, (got, size, k) in enumerate(spread(one, [(b, set(todo)) for b in blocks.values()]), 1):
        files += got; total += size; km += k
        if q % 40 == 0:
            print(q, 'of', len(blocks), 'blocks', total // 1024, 'KB', round(km), 'km', flush=True)
    print(len(files), 'squares', total // 1024, 'KB,', round(km), 'km of kerbs')
    out = os.path.join(OUT, 'pave')
    os.makedirs(out, exist_ok=True)
    for f in files:                                                 # (never a moment without the file: the dev server forgets one that goes)
        shutil.copyfile(os.path.join(P.DATA, 'pave', f + '.bin'), os.path.join(out, f + '.bin.new'))
        os.replace(os.path.join(out, f + '.bin.new'), os.path.join(out, f + '.bin'))
    for f in os.listdir(out):
        if f[:-4] not in files and (not only or f[:-4] in {f'{a}_{b}' for a, b in only}):
            os.remove(os.path.join(out, f))
    if OUT != C.OUT:
        return                                                      # (a trial somewhere else)
    if only:
        old = set(json.load(open(LIST))) if os.path.exists(LIST) else set()
        files = sorted(old - {f'{a}_{b}' for a, b in only} | set(files))
    os.makedirs(os.path.dirname(LIST), exist_ok=True)
    open(LIST, 'w').write(json.dumps(sorted(files), separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
