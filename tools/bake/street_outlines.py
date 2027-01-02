"""New streets as wide as they really are, their tarmac cut out of the newest air photo.

The national map gives a road the width of its whole bed: shoulders, bus bays and ditches' edges on a highway (12.6 m where the tarmac is
10.3), and for a housing estate one outline round street, verge and footpath together. Painted so, every verge is tarmac and a highway from
11.5 m on has four lanes. Written for the ground east of Tartu along the Räpina road (2 Jan 2027, Martin: "planning an extension of tartu to
east. main focus on the ringraja tee and hobunurme tee"); any extension of a map can use it, once, after merge_extension.py.

  python3 tools/bake/street_outlines.py tools/bake/seen/<list>.json [dry] [shapes=<out.pkl>]      # some 30 s; needs numpy, scipy, shapely, rasterio

The list says: `map` the map's folder, `ground` the rings (x, z) it works in, `wide` a road's true width by name (or by type and the map's own width) as
measured on the photo, `national` the roads whose tarmac is the national outline less so many metres on each side, `mend` older pieces of them that are to
be as wide, `bays` what tarmac a national road has beside its outline, `loose` where that outline is gravel, `stones` bays of gravel, `paths` footpaths, and
`roads` what is known of single ones, each told by its two ends (`at`): `w` its width, `off` how far to the right of the map's line its middle lies, `set`
keys of its own, `new` one of the new roads though most of it runs outside the ground, `cut` where it ends, in metres, and becomes another (`then`).
  - Local streets: the newest photo at 0.1 m a pixel (the Land Board's, asked for and not kept in the repository); whatever is not plainly green within the
    national outline or a street's reach is tarmac, so parked cars, paint and shadows stay in; strips of grass, turning places and the mouths of drives come by themselves.
  - Lines: each road's middle line is moved to the middle of its tarmac (up to a metre off in the national map), ends that meet moved together.
  - A 1 m square's ground under the wheels: what was tarmac by the old widths and is none goes back to grass, a highway's rim to gravel.
  - Colours: a road's and an outline's `c` are read off the photo again inside their true edges (the bake's had the verge in them).
A road done says `hw: 1`, an outline `hw: 1`: nothing is done twice. Islands stand on the tarmac as slabs of their own, later: no holes for them here, as a
road's own stroke lies over them.
"""
import gzip
import json
import math
import os
import pickle
import struct
import subprocess
import sys
import tempfile
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union

warnings.filterwarnings('ignore')
L = json.load(open(sys.argv[1]))
DRY = 'dry' in sys.argv
SHAPES = next((a[7:] for a in sys.argv if a.startswith('shapes=')), '')
MAP = L['map']
meta = json.load(open(f'{MAP}/meta.json'))
E0, N0, S, G0 = meta['origin']['e'], meta['origin']['n'], meta['sector']['size'], meta['sector']['grid0']
V = json.load(open(f'{MAP}/vectors.json'))
KEEP = os.environ.get('PHOTOS') or tempfile.mkdtemp()          # (the photo's pieces, kept between runs if a folder is given)
DRIVEN = ('Kergliiklustee', 'Rada')
XO, ZO = -E0 % 100, N0 % 100                                   # (the photo's pieces lie on whole hundreds of the country's own grid)


def polys(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0]


def area_of(a):
    r = lambda q: np.array(q, float).reshape(-1, 2)
    return Polygon(r(a['outer']), [r(h) for h in a.get('holes', [])]).buffer(0)


@lru_cache(None)
def photo(i, j):
    """100 m of ground from (100 i + XO, 100 j + ZO): 500 x 500 x 3, 0.2 m a pixel."""
    e, n = round(E0 + i * 100 + XO), round(N0 - j * 100 - ZO - 100)
    f = f'{KEEP}/{e}_{n}.jpg'
    if not os.path.exists(f):
        u = ('https://kaart.maaamet.ee/wms/fotokaart?layers=EESTIFOTO&service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301'
             f'&format=image/jpeg&bbox={e},{n},{e + 100},{n + 100}&width=1000&height=1000')
        for k in range(6):
            p = subprocess.run(['curl', '-s', '-f', '--max-time', '90', u], capture_output=True)
            if p.returncode == 0 and p.stdout[:2] == b'\xff\xd8':
                open(f, 'wb').write(p.stdout)
                break
            time.sleep(1 + 2 * k)
        else:
            raise SystemExit('no reply: ' + u)
    from PIL import Image
    im = np.asarray(Image.open(f).convert('RGB')).astype('f4')
    return im.reshape(500, 2, 500, 2, 3).mean((1, 3)).round().astype('u1')


def colour(P):
    """What colour the tarmac has at these points: the grey ones, the middle of their brightness (surface.py's own rule)."""
    P = np.asarray(P, float).reshape(-1, 2)
    i, j = np.floor((P[:, 0] - XO) / 100).astype(int), np.floor((P[:, 1] - ZO) / 100).astype(int)
    u, v = ((P[:, 0] - XO - i * 100) * 5).astype(int).clip(0, 499), ((P[:, 1] - ZO - j * 100) * 5).astype(int).clip(0, 499)
    c = np.array([photo(int(a), int(b))[q, p] for a, b, p, q in zip(i, j, u, v)], float).reshape(-1, 3)
    if len(c) < 6:
        return None
    sat = (c.max(1) - c.min(1)) / np.maximum(c.max(1), 1)
    c = c[sat < 0.16] if (sat < 0.16).sum() >= 6 else c
    lum = c.mean(1)
    lo, hi = np.percentile(lum, [25, 75])
    return [int(round(v)) for v in np.median(c[(lum >= lo) & (lum <= hi)], 0)]


def hard_ground(D):
    """What of D is neither grass nor in the shade on the photo, and what is in the shade (a tree's, a car's: there the photo says nothing)."""
    from affine import Affine
    from rasterio import features
    from scipy import ndimage
    x0, z0, x1, z1 = D.bounds
    piece = lambda i, j: box(i * 100 + XO, j * 100 + ZO, i * 100 + XO + 100, j * 100 + ZO + 100)
    at = [(i, j, D.intersection(piece(i, j))) for i in range(math.floor((x0 - XO) / 100), math.ceil((x1 - XO) / 100))
          for j in range(math.floor((z0 - ZO) / 100), math.ceil((z1 - ZO) / 100)) if D.intersects(piece(i, j))]

    def one(t):
        i, j, d = t
        im = np.stack([ndimage.median_filter(c, 3) for c in np.moveaxis(photo(i, j), 2, 0)], 2).astype('f4')
        m = im.mean(2) + 1
        r, g, b = (im[..., k] for k in range(3))
        soft = ((2 * g - r - b) / m > 0.085) | ((r + g - 2 * b) / m > 0.33)              # green; dry grass and sand
        T = Affine(0.2, 0, i * 100 + XO, 0, 0.2, j * 100 + ZO)
        here, dark = features.rasterize([d], (500, 500), transform=T) > 0, ndimage.uniform_filter(m, 5) < 82
        as_shapes = lambda a: [Polygon(s['coordinates'][0], s['coordinates'][1:]).buffer(0.01) for s, v in features.shapes(a.astype('u1'), mask=a, transform=T)]
        return as_shapes(here & ~soft & ~dark), as_shapes(here & dark)
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(one, at))
    return [unary_union([p for q in got for p in q[k]]).simplify(0.12) for k in (0, 1)]


ground = unary_union([Polygon(r).buffer(0) for r in L['ground']])
roads = V['roads']
if any(r.get('hw') for r in roads if LineString(r['pts']).intersects(ground)):
    raise SystemExit('done already: start from the vectors.json of merge_extension.py')
whose = lambda r: tuple(float(v) for v in (*r['pts'][0], *r['pts'][-1]))
told, known = {tuple(map(float, q['at'])): q for q in L.get('roads', [])}, {}
for r in list(roads):
    q = told.pop(whose(r), None)
    if q is None:
        continue
    known[id(r)] = q
    r.update(q.get('set', {}))
    if 'cut' in q:
        P = LineString(r['pts'])
        rest = {**r, 'pts': [list(c) for c in substring(P, q['cut'], P.length).coords], **q['then'].get('set', {})}
        r['pts'] = [list(c) for c in substring(P, 0, q['cut']).coords]
        roads.append(rest)
        known[id(rest)] = {'new': 1, **q['then']}
assert not told, list(told)
ends = {tuple(map(float, q)) for q in L.get('mend', [])}
mend = [r for r in roads if whose(r) in ends]
mine = [r for r in roads if whose(r) not in ends and (known.get(id(r), {}).get('new') or LineString(r['pts']).intersection(ground).length > 0.5 * LineString(r['pts']).length)]
assert len(mend) == len(ends), (len(mend), len(ends))
was = {id(r): r['w'] for r in mine + mend}
paved = lambda r: r.get('s') not in (2, 3)


def wide(r):
    if 'w' in known.get(id(r), {}):
        return known[id(r)]['w']
    w = L['wide'].get(r['name'])
    if isinstance(w, dict):
        w = w.get(str(r.get('s', 0)))
    return w or L['wide'].get(f"{r['type']} {r.get('s', 0)} {r['w']}") or L['wide'].get(f"{r['type']} {r.get('s', 0)}") or r['w']


# ---- the outlines: the national roads' from the national map, the streets' from the photo
corridor = unary_union([LineString(r['pts']).buffer(14, cap_style='flat') for r in mend]) if mend else Polygon()
old = [a for a in V['areas'] if a['t'] == 1 and not a.get('hw') and area_of(a).intersects(unary_union([ground, corridor]))]
was_outline = unary_union([area_of(a) for a in old]).intersection(unary_union([ground, corridor]))
line = lambda name, k=0: unary_union([LineString(r['pts']) for r in mine + mend if r['name'] == name and paved(r)])
taken, nat = Polygon(), []
for q in L['national']:
    zone = line(q['name']).buffer(q['reach'])
    for x, z, r in q.get('round', []):
        zone = zone.union(Point(x, z).buffer(r))
    zone = zone.difference(taken)
    nat.append(was_outline.buffer(-q['less']).intersection(zone))
    taken = taken.union(zone)
nat = unary_union(nat)
for p in L.get('loose', []):                                  # (what the national outline has of a gravel road)
    nat = nat.difference(Polygon(p).buffer(0))
nat = unary_union([nat, *[Polygon(p).buffer(0) for p in L.get('bays', [])]])
local = [r for r in mine if paved(r) and r['type'] not in DRIVEN and r['name'] not in {q['name'] for q in L['national']}]
reach = unary_union([LineString(r['pts']).buffer(r['w'] / 2 + 2.5) for r in local])
D = unary_union([was_outline.buffer(1.5), reach]).difference(taken).intersection(ground)
seen, dark = hard_ground(D)
stroke = lambda less: unary_union([LineString(r['pts']).buffer(wide(r) / 2 - less) for r in local]).intersection(D)
core = unary_union([stroke(0.9), stroke(0.1).intersection(dark.buffer(0.8))])                                       # (what a tree's crown or its shade hides)
whole = unary_union([seen, core]).buffer(-0.35).buffer(0.35)
out = []
for p in polys(whole):
    if p.area < 25 or p.intersection(core).area < 3:                                                                   # (a car on a lawn, a shed's roof)
        continue
    holes = [Polygon(h) for h in p.interiors]
    long = lambda h: h.minimum_rotated_rectangle.length ** 2 / max(h.minimum_rotated_rectangle.area, 0.1) > 25            # (a strip of grass, over 4 times as long as wide; not a car)
    keep = [h for h in holes if h.area > (2.5 if long(h) else 9) and h.buffer(-0.28).area > 0.3 * h.area]
    solid = Polygon(p.exterior).buffer(0.5).buffer(-1.0).buffer(0.5)
    out.append(solid.difference(unary_union(keep)) if keep else solid)
streets = unary_union(out).difference(taken.difference(nat)).simplify(0.13)
tarmac = unary_union([nat, streets.buffer(0.15), nat.buffer(0.7).intersection(streets.buffer(0.7))]).buffer(0.3, join_style='mitre').buffer(-0.3, join_style='mitre').simplify(0.06)
tarmac = unary_union([p for p in polys(tarmac) if p.area > 20])
print('tarmac', round(tarmac.area), 'm2 for', round(was_outline.area), 'by the national outline:', len(polys(tarmac)), 'pieces,', sum(len(p.interiors) for p in polys(tarmac)), 'holes')

# ---- each road's middle line to the middle of its tarmac
edge = shapely.prepared.prep(tarmac)


def across(r):
    """How far its tarmac reaches to either side of a road's line (the median along it), and the width it is to have."""
    P = LineString(r['pts'])
    w, l, rr = wide(r), [], []
    for s in np.arange(min(4, P.length / 2), P.length, 4.0):
        a, b = P.interpolate(max(0, s - 1)), P.interpolate(min(P.length, s + 1))
        t = np.array([b.x - a.x, b.y - a.y])
        t /= np.hypot(*t) + 1e-9
        n, c = np.array([-t[1], t[0]]), np.array(P.interpolate(s).coords[0])
        for side, into in ((-1, l), (1, rr)):
            q = LineString([c, c + n * side * 12]).intersection(tarmac)
            g = min(getattr(q, 'geoms', [q]), key=lambda q: q.distance(Point(c)), default=None)
            into.append(g.length if g is not None and not g.is_empty and g.distance(Point(c)) < 1.0 else np.nan)
    ok = np.isfinite(l) & np.isfinite(rr)
    if ok.sum() < 2:
        return 0.0
    l, rr = -float(np.median(np.array(l)[ok])), float(np.median(np.array(rr)[ok]))
    if rr - l - w > 1.0:                                       # (a footpath or a lay-by beside it: the nearer kerb is the street's own)
        return l + w / 2 if -l < rr else rr - w / 2
    return (l + rr) / 2


move = {}
for r in mine + mend:                                          # (gravel roads and footpaths: as the list has them, measured on the photo)
    c = known[id(r)]['off'] if 'off' in known.get(id(r), {}) else across(r) if paved(r) and r['type'] not in DRIVEN else 0.0
    move[id(r)] = float(np.clip(c, -1.3, 1.3)) if abs(c) > 0.1 else 0.0
node = {}
for r in roads:
    for k in (0, -1):
        node.setdefault(tuple(r['pts'][k]), []).append((r, k))
shift = {}
for at, who in node.items():
    if not any(id(r) in move for r, _ in who):
        continue
    A, b = [np.eye(2) * 0.15], [np.zeros(2)]
    for r, k in who:
        a, q = np.array(r['pts'][k], float), np.array(r['pts'][1 if k == 0 else -2], float)
        t = (q - a if k == 0 else a - q)
        t /= np.hypot(*t) + 1e-9
        weight = r['w'] if id(r) in move else 8.0 * r['w']             # (an old road stays where it is)
        A.append(np.array([[-t[1], t[0]]]) * weight)
        b.append(np.array([move.get(id(r), 0.0) * weight]))
    q = np.linalg.lstsq(np.vstack(A), np.concatenate(b), rcond=None)[0]
    shift[at] = q * min(1.0, 1.5 / (np.hypot(*q) + 1e-9))
far = (0.0, ())
for r in mine + mend:
    P = np.array(r['pts'], float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    total = d[-1]
    ease = min(15.0, total / 2)
    at = np.unique(np.r_[d, [q for q in (ease, total - ease) if total > 2]])
    X = np.stack([np.interp(at, d, P[:, 0]), np.interp(at, d, P[:, 1])], 1)
    t = np.gradient(X, axis=0)
    t /= np.hypot(*t.T)[:, None] + 1e-9
    own = np.stack([-t[:, 1], t[:, 0]], 1) * move[id(r)]
    f0, f1 = np.clip(1 - at / max(ease, 0.1), 0, 1)[:, None], np.clip(1 - (total - at) / max(ease, 0.1), 0, 1)[:, None]
    n0, n1 = shift[tuple(r['pts'][0])], shift[tuple(r['pts'][-1])]
    mid = np.clip(1 - f0 - f1, 0, 1)
    X2 = X + f0 * n0 + f1 * n1 + mid * own
    far = max(far, (round(float(np.hypot(*(X2 - X).T).max()), 2), whose(r)))
    r['new'] = np.array(LineString(X2).simplify(0.05).coords) if total > 2 else X2
print('lines moved by', *far, 'm at most;', sum(1 for r in mine + mend if move[id(r)]), 'of', len(mine + mend))

# ---- the lists
before = {id(r): LineString(r['pts']).buffer(was[id(r)] / 2 + 0.3, cap_style='flat') for r in mine + mend}
verges = []
for r in mine + mend:
    r['pts'] = [[round(float(x), 1), round(float(z), 1)] for x, z in r.pop('new')]
    r['w'] = wide(r)
    r['hw'] = 1
    for q in L['national']:
        if q['name'] == r['name'] and paved(r):
            mid = LineString(r['pts']).interpolate(0.5, normalized=True)
            plain = any(Polygon(p).contains(mid) for p in q.get('bare', []))
            r.update({k: v for k, v in q['paint'].items() if not plain} if not plain else {'nomark': 1, 'noKerb': 1})
            if q.get('tone'):
                r['tone'] = next((c for x0, z0, x1, z1, c in q['tone'] if x0 <= mid.x <= x1 and z0 <= mid.y <= z1), None) or r.get('tone')
                if not r['tone']:
                    r.pop('tone')
keep_out = unary_union([ground, corridor])
areas = []
for a in V['areas']:
    if a not in old:
        areas.append(a)
        continue
    for p in polys(area_of(a).difference(keep_out)):
        if p.area > 4:
            areas.append({**{k: v for k, v in a.items() if k not in ('outer', 'holes')}, 'outer': [[round(x, 1), round(z, 1)] for x, z in p.exterior.coords],
                          **({'holes': [[[round(x, 1), round(z, 1)] for x, z in h.coords] for h in p.interiors]} if p.interiors else {})})
ring = lambda c: [[round(x, 1), round(z, 1)] for x, z in c]
for p in polys(tarmac):
    holes = [ring(h.coords) for h in p.interiors if Polygon(h).area > 1]
    x0, z0, x1, z1 = p.bounds
    step = max(1.0, math.sqrt(p.area / 400))
    X, Z = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(z0 + step / 2, z1, step))
    c = colour(np.stack([X, Z], -1)[shapely.contains_xy(p.buffer(-0.6), X, Z)])
    areas.append({'t': 1, 'hw': 1, **({'c': c} if c else {}), 'outer': ring(p.exterior.coords), **({'holes': holes} if holes else {})})
for r in mine + mend:
    P = LineString(r['pts'])
    if paved(r) and P.length > 6:
        at, k = np.arange(2.0, P.length - 1.0, 3.0), max(r['w'] / 4 - 0.2, 0.3)
        sides = [P.parallel_offset(k, q) for q in ('left', 'right')] if r['w'] > 3 else [P]
        c = colour([q.interpolate(s * q.length / P.length).coords[0] for q in [q if q.geom_type == 'LineString' and not q.is_empty else P for q in sides] for s in at])
        if c:
            r['c'] = c
for q in L.get('paths', []):                                  # (a footpath beside a street: its tarmac is in the outline, the map shows its line)
    V['roads'].append({'name': q['name'], 'type': 'Kergliiklustee', 'w': q['w'], 'pts': q['pts'], 'hw': 1})
V['areas'] = areas
# (a road laid anew is one tone out to its own edge, mouths with it: its stroke alone lay as a dark ribbon in a pale fan. Another road's mouth
# is its own from half way between their lines on, a national road's from its edge)
for t in sorted({r['tone'] for r in mine + mend if r.get('tone')}):
    toned = [r for r in mine + mend if r.get('tone') == t]
    those = [r for r in mine + mend if r.get('tone') != t and paved(r) and r['type'] not in DRIVEN]
    reach = unary_union([LineString(r['pts']).buffer(r['w'] / 2 + 9) for r in toned])
    P, own = [], []
    for k, q in ((1, toned), (0, those)):
        for r in q:
            c = LineString(r['pts'])
            if c.intersects(reach):
                P += [c.interpolate(s).coords[0] for s in np.arange(0.5, c.length, 1.0)]
                own += [k] * (len(P) - len(own))
    cells = shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(P)))
    of = shapely.STRtree(shapely.points(P)).query(cells, predicate='contains')
    near_it = unary_union(cells[[i for i, j in of.T if own[j]]])
    main = unary_union([LineString(r['pts']).buffer(r['w'] / 2, cap_style='flat') for r in those if r['name'] in {q['name'] for q in L['national']}])
    strip = unary_union([LineString(r['pts']).buffer(r['w'] / 2, cap_style='flat') for r in toned])
    for p in polys(unary_union([tarmac.intersection(reach).intersection(near_it), strip]).difference(main).buffer(0.3).buffer(-0.3).simplify(0.15)):
        if p.area > 6:
            V.setdefault('toneOver', []).append({'outer': ring(p.exterior.coords), 'tone': t, 'hw': 1})
            print('one tone', t, 'over', round(p.area), 'm2 with', len(p.interiors), 'holes')
if SHAPES:
    pickle.dump({'F': tarmac, 'O': was_outline, 'nat': nat, 'roads': [r['pts'] for r in mine + mend]}, open(SHAPES, 'wb'))
for r in V['roads']:
    r.pop('new', None)

# ---- what a wheel stands on, a metre a cell
strokes = lambda f: unary_union([LineString(r['pts']).buffer(r['w'] / 2, cap_style='round') for r in mine + mend if f(r)])
reached = unary_union([*before.values(), was_outline.buffer(0.5)]).intersection(keep_out.buffer(8))
tar = unary_union([tarmac, strokes(paved), *[LineString(q['pts']).buffer(q['w'] / 2) for q in L.get('paths', [])]])
gravel, dirt = unary_union([strokes(lambda r: r.get('s') == 2), *[Polygon(p).buffer(0) for p in L.get('stones', [])]]), strokes(lambda r: r.get('s') == 3)
rim = nat.buffer(L.get('rim', 1.0))
other = unary_union([area_of(a) for a in areas if not a.get('hw') and a['t'] in (0, 2, 3)] + [LineString(r['pts']).buffer(r['w'] / 2 + 0.3) for r in V['roads'] if not r.get('hw') and paved(r)
                     and LineString(r['pts']).intersects(reached)])
from affine import Affine
from rasterio import features
SN, HN = meta['surface']['n'], meta['height']['n']
turned = 0
x0, z0, x1, z1 = reached.bounds
for sx in range(math.floor((x0 - G0) / S), math.floor((x1 - G0) / S) + 1):
    for sz in range(math.floor((z0 - G0) / S), math.floor((z1 - G0) / S) + 1):
        f = f'{MAP}/sec/{sx}_{sz}.kvs'
        sq = box(G0 + sx * S, G0 + sz * S, G0 + sx * S + S, G0 + sz * S + S)
        if not os.path.exists(f) or not reached.intersects(sq):
            continue
        b = bytearray(gzip.decompress(open(f, 'rb').read()))
        o = 32 + HN * HN * 2
        g = np.frombuffer(bytes(b[o:o + SN * SN]), 'u1').reshape(SN, SN).copy()
        first = g.copy()
        T = Affine(S / SN, 0, sq.bounds[0], 0, S / SN, sq.bounds[1])
        drawn = lambda shape: features.rasterize([shape.intersection(sq)], (SN, SN), transform=T) > 0 if shape.intersects(sq) else np.zeros((SN, SN), bool)
        t, land = drawn(tar), g != 4
        g[drawn(reached) & ~t & ~drawn(other) & land] = 0
        g[drawn(rim) & ~t & (g == 0)] = 2
        g[drawn(gravel) & ~t & land & (g != 1)] = 2
        g[drawn(dirt) & ~t & land & (g == 0)] = 3
        g[t & land] = 1
        turned += int((g != first).sum())
        if not DRY and (g != first).any():
            b[o:o + SN * SN] = g.tobytes()
            open(f, 'wb').write(gzip.compress(bytes(b), 9, mtime=0))
print(turned, 'cells of a metre changed')
if not DRY:
    json.dump(V, open(f'{MAP}/vectors.json', 'w'), separators=(',', ':'), ensure_ascii=False)
