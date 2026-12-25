"""What grows and what fences it in, in Riga: a file a map square, as Helsinki's and Tallinn's (tools/tln/green.py has the format, src/world/tln/greenfile.js
reads it, src/world/prn/greens.js plants it and src/world/prn/yards.js sets the fences).

    python3 -I tools/riga/green.py [sx_sz ...]          (some 2 minutes for the city; after houses0.py and street.py, nothing of the bake's is read)

All of it is OpenStreetMap's, which has Riga's fences (3,000 km of lines), hedges, flower beds and lawns drawn from the same air photos: the land's kinds, 4 m a
cell (a garden within 22 m of a small house, lawn between the blocks of flats, a cemetery, allotments, a wood, reeds and the bank where wild ground meets
water), the hedges and shrubberies, every flower bed in its own outline, the guard rails. What a fence is made of is said for one in eight; the others are picked
a garden at a time by the house they stand round: boards, pickets and slats round wooden cottages, netting and thin bars round newer ones, sheets round a yard of
halls, iron in the centre. Nothing on a street, a path, a track, in a house or over a deck, in the race track's ground, nor where a landmark has its own.
"""
import collections
import gzip
import json
import math
import os
import struct
import sys

import cv2
import numpy as np
import shapely
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import land  # noqa: E402

CELL, W, S, G0 = 4.0, 160, C.S, C.G0
WET, SAND, WILD, HOME, PARK, WOOD, PLOTS, BANK, WATER, GRAVES, BUSHES, KEPT, BOG = 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14
PICKET, BOARDS, SLATS, MESH, IRON, SHEET, RAIL, HEDGE = 0, 1, 2, 3, 4, 5, 6, 9
COLOURS = [5, 5, 3, 3, 2, 3, 1]
NAMED = {'chain_link': MESH, 'wire': MESH, 'wire_mesh': MESH, 'barbed_wire': MESH, 'net': MESH, 'steel': MESH, 'railing': IRON, 'bars': IRON, 'metal_bars': IRON, 'corrugated_metal': SHEET, 'panel': SHEET, 'pole': SLATS, 'slatted': SLATS, 'split_rail': SLATS}
NOT = {'stone', 'concrete', 'brick', 'wall', 'glass', 'temporary', 'gate', 'chain', 'rope'}
# the land's word -> what grows there (99: a lawn that is a garden's near a small house)
GROWS = {'home': 99, 'yard': 0, 'site': 0, 'waste': WILD, 'rails': 0, 'field': WILD, 'park': PARK, 'golf': KEPT, 'graves': GRAVES, 'plots': PLOTS, 'meadow': WILD, 'wood': WOOD, 'wet': WET, 'scrub': BUSHES, 'garden': PARK, 'lawn': PARK, 'pitch': KEPT,
         'play': KEPT, 'sand': SAND, 'bushes': PARK, 'bed': KEPT, 'water': WATER}


def hash01(*k):
    n = 2166136261
    for v in k:
        n = ((n ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    n ^= n >> 15
    n = (n * 2246822519) & 0xffffffff
    n ^= n >> 13
    return n / 4294967296


def metres(t, default):
    try:
        return float(str(t.get('height')).replace('m', '').replace(',', '.').strip())
    except ValueError:
        return default


TOPS = {}


def plants(p):
    """How high the scan has a plant at each point (N, 2), m; 0: none."""
    e, n = np.floor(p[:, 0] + C.E0).astype(int), np.floor(C.N0 - p[:, 1]).astype(int)
    out = np.zeros(len(p), 'f4')
    for t in set(zip((e // 1000).tolist(), (n // 1000).tolist())):
        if t not in TOPS:
            f = C.work('top', '%d_%d.npy' % t)
            TOPS[t] = np.load(f, mmap_mode='r') if os.path.exists(f) else None
        if TOPS[t] is not None:
            i = np.flatnonzero((e // 1000 == t[0]) & (n // 1000 == t[1]))
            out[i] = TOPS[t][999 - n[i] % 1000, e[i] % 1000] / 100.0
    return out


def grown(ln):
    """A line the scan has a hedge along: how high, m. A plant between knee and head height in most of its metres, no crown over it. 0: none."""
    k = max(int(ln.length / 0.7), 3)
    c = shapely.get_coordinates(shapely.line_interpolate_point(ln, (np.arange(k) + 0.5) / k, normalized=True))
    u = np.asarray(ln.coords)[-1] - np.asarray(ln.coords)[0]
    v = np.array([-u[1], u[0]]) / max(np.hypot(*u), 0.1) * 0.8
    h = np.stack([plants(c + v * o) for o in (-1, 0, 1)])
    low = np.where((h > 0.6) & (h < 2.6), h, 0).max(0)
    return float(np.median(low[low > 0])) if (low > 0).mean() > 0.72 and (h.max(0) > 3.5).mean() < 0.15 else 0.0


FLOOR = 16                                      # cells of the land's kinds a pixel of the floor's picture (64 m)
# how much of the open field's litter lies there, and how wild it is (no molehills, bare earth or tall flowers in a kept lawn); 0: nothing is written there, a yard's grass
LITTER = {0: 0.55, HOME: 0.6, PARK: 0.65, KEPT: 0.4, GRAVES: 0.7, PLOTS: 0.6, SAND: 0.3, WILD: 1, BANK: 1, BOG: 0.9, WET: 1, WOOD: 0.8, BUSHES: 1}
UNKEPT = {0: 0.12, HOME: 0.1, PARK: 0.12, KEPT: 0, GRAVES: 0.2, PLOTS: 0.25, SAND: 0.3, WILD: 0.7, BANK: 0.8, BOG: 0.8, WET: 0.8, WOOD: 0.6, BUSHES: 0.8}


def floor(grid, X0, Z0):
    """The whole city's floor in one small picture, driven.png as the other cities have it (red how much litter, green how wild; src/world/trackwoods.js)
    and in its blue, Riga's alone, where a wood stands: there the ground's program lays the needles, leaves and moss (RIGA in src/world/terrain.js)."""
    from PIL import Image
    h, w = (v // FLOOR for v in grid.shape)
    g = grid[:h * FLOOR, :w * FLOOR].reshape(h, FLOOR, w, FLOOR)
    dry = np.maximum((g != WATER).mean((1, 3)), 1e-3)
    of = lambda t: np.array([t.get(k, 0) for k in range(256)], 'f4')[g].mean((1, 3)) / dry
    wood = np.clip(((g == WOOD).mean((1, 3)) / dry - 0.25) / 0.5, 0, 1)
    img = np.clip(np.round(np.stack([of(LITTER), of(UNKEPT), wood], 2) * 15), 0, 15) * 17      # (sixteen steps a figure: a smaller file, and the card draws between them)
    Image.fromarray(img.astype('uint8')).save(os.path.join(C.OUT, 'driven.png'), optimize=True)
    json.dump(dict(x0=X0, z0=Z0, w=w * FLOOR * CELL, h=h * FLOOR * CELL, n=[w, h], squares=0), open(os.path.join(C.OUT, 'driven.json'), 'w'))
    print(f'the floor: {w} x {h} pixels, {os.path.getsize(os.path.join(C.OUT, "driven.png")) // 1024} KB, wood {round(float(wood.sum()) * (FLOOR * CELL) ** 2 / 1e4)} ha')


def main():
    only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:] if '_' in a]
    sq = only or C.squares()
    X0, Z0 = G0 + min(q[0] for q in sq) * S, G0 + min(q[1] for q in sq) * S
    nw, nh = int((G0 + (max(q[0] for q in sq) + 1) * S - X0) / CELL), int((G0 + (max(q[1] for q in sq) + 1) * S - Z0) / CELL)
    all_ = shapely.box(X0, Z0, X0 + nw * CELL, Z0 + nh * CELL)
    L = land.Land()
    track, own = L.clear()

    def raster(shapes, a=None):
        a = np.zeros((nh, nw), 'uint8') if a is None else a
        for p, k in shapes:
            land.fill(a, [p], X0, Z0, k, CELL)
        return a

    # ---- the land's kinds
    parks = shapely.union_all([a.g for a in L.areas if a.k in ('park', 'garden') and a.a < 6e5])
    shapely.prepare(parks)
    s = []
    for a in L.areas:
        if not a.g.intersects(all_):
            continue
        k = GROWS[a.k]
        if a.k in ('meadow', 'scrub') and a.a < 3000 and shapely.contains_xy(parks, a.g.representative_point().x, a.g.representative_point().y):
            k = PARK                                                       # (a park's own lawn or shrubs, whatever it is called)
        if a.k == 'wet' and a.t.get('wetland') in ('swamp', 'bog', 'peat_bog', 'wet_meadow'):
            k = BOG
        if a.k == 'pitch' and a.t.get('surface') in (None, 'grass') and 'soccer' not in a.t.get('sport', ''):
            k = KEPT
        s += [(p, k) for p in land.polys(a.g)]
    grid = raster(s)
    small = raster([(p, 1) for g, h in zip(L.hg, L.houses) if 25 < g.area < 320 for p in land.polys(g)])
    near = distance_transform_edt(small == 0) * CELL
    pond = raster([(p, 1) for p in L.water]) > 0
    shore = distance_transform_edt(~pond) * CELL
    off_centre = np.hypot(X0 + (np.arange(nw) + 0.5) * CELL - land.CENTRE[0], Z0 + (np.arange(nh)[:, None] + 0.5) * CELL - land.CENTRE[1])
    centre = off_centre < 1900
    # (in the centre only where no big house stands by: a shed in a courtyard makes no garden)
    big = raster([(p, 1) for g in L.hg if g.area > 450 for p in land.polys(g)])
    grid[(near < 22) & np.isin(grid, (0, 99)) & ~(centre & (distance_transform_edt(big == 0) * CELL < 26))] = HOME
    grid[grid == 99] = PARK
    grid[(shore < 7) & (np.isin(grid, (WILD, WOOD, BUSHES)) | np.isin(grid, (0, PARK)) & ~centre)] = BANK
    grid[(grid == PARK) & (off_centre < 2300)] = KEPT                          # (the canal's parks, Vermanes, Esplanade, Ziedondarzs: mown lawns, and what stands in them is in the map; no strips left to flower)
    grid[(raster([(p, 1) for d in L.under.decks for p in land.polys(d.g)]) > 0) & ~pond] = 0                      # (nothing grows by itself under a bridge: bare earth, or the street's own)
    grid[pond] = WATER
    grid[raster([(p, 1) for p in land.polys(shapely.union(track, own))]) > 0] = KEPT

    # ---- what stands in nothing's way
    # (a street's piece can be a kilometre of a district: in halves till each is small, or every fence by it is held against all of it)
    hard, drive = [], []

    def halves(g, d):
        x0, z0, x1, z1 = g.bounds
        if shapely.get_num_coordinates(g) < 120 or max(x1 - x0, z1 - z0) < 60:
            hard.append(g)
            drive.append(d)
            return
        m, k = ((x0 + x1) / 2, (z0 + z1) / 2), x1 - x0 > z1 - z0
        for c in (shapely.box(x0, z0, m[0], z1), shapely.box(m[0], z0, x1, z1)) if k else (shapely.box(x0, z0, x1, m[1]), shapely.box(x0, m[1], x1, z1)):
            for p in land.polys(shapely.intersection(g, c)):
                halves(p, d)
    for v in L.street:
        if v['mat'] != 'grass' or v['role'] == 'drive':
            for p in land.polys(land.ok(v['g'])):
                halves(p, v['role'] == 'drive')
    L.under.tails()
    for g in L.under.on:                                                   # (and the carriageways below bridges and in tunnels that street.py has not: a guard rail stood across the ring road's ramp)
        for p in land.polys(land.ok(g)):
            halves(p, True)
    htree = shapely.STRtree(hard)
    # (and what is well inside a paved walk: no fence stands there, whatever its line in the map says, nor across a path)
    walks = [p for v in L.street if v['role'] in ('walk', 'path', 'cycle', 'square') and v['mat'] not in ('grass', 'earth') for p in land.polys(shapely.buffer(land.ok(v['g']), -0.6)) if p.area > 1]
    wtree = shapely.STRtree(walks)
    keep = shapely.union_all([track, own] + [d.g.buffer(0.8) for d in L.under.decks])      # (the bridges as the game has them: tools/riga/under.py)
    shapely.prepare(keep)

    def off(g, r, all_streets=True):
        """A shape without what is built or driven on, r m clear of it."""
        b = shapely.buffer(g, r + 2)
        c = [L.hg[i] for i in L.htree.query(b, predicate='intersects')] + [shapely.buffer(L.rails[i], 1.6) for i in L.railtree.query(b, predicate='intersects')] + [L.water[i] for i in L.wtree.query(b, predicate='intersects')]
        c += [hard[i] for i in htree.query(b, predicate='intersects') if all_streets or drive[i]]
        if c:
            g = shapely.difference(g, shapely.union_all([land.ok(q) for q in c]).buffer(r))
        return shapely.difference(g, keep) if shapely.intersects(keep, g) else g

    out = {q: ([], [], []) for q in sq}
    km = collections.Counter()

    def cells(b):
        for sx in range(math.floor((b[0] - G0) / S), math.floor((b[2] - G0) / S) + 1):
            for sz in range(math.floor((b[1] - G0) / S), math.floor((b[3] - G0) / S) + 1):
                if (sx, sz) in out:
                    yield sx, sz

    def lines(ln, kind, v, h):
        """One line into the squares it runs through; h in metres."""
        for part in shapely.get_parts(ln):
            if part.geom_type != 'LineString' or part.length < 1.0:
                continue
            part = shapely.simplify(part, 0.06)
            km[kind] += part.length / 1000
            for q in cells(part.bounds):
                x0, z0 = G0 + q[0] * S, G0 + q[1] * S
                for p in shapely.get_parts(shapely.intersection(part, C.box(*q))):
                    if p.geom_type != 'LineString' or p.length < 0.6:
                        continue
                    c = np.clip(np.round((np.asarray(p.coords) - (x0, z0)) * 100), 0, 64000).astype(int)
                    for k in range(0, len(c) - 1, 200):
                        out[q][0].append((kind, v, max(1, min(255, round(h * 50))), c[k:k + 201]))

    def bed(p, look):
        for q in cells(p.bounds):
            x0, z0 = G0 + q[0] * S, G0 + q[1] * S
            for c in shapely.get_parts(shapely.intersection(shapely.simplify(p, 0.12), C.box(*q))):
                if c.geom_type != 'Polygon' or c.area < 0.8:
                    continue
                r = np.asarray(c.exterior.coords)[:-1]
                if len(r) > 250:
                    r = np.asarray(shapely.simplify(c, 0.5).exterior.coords)[:-1][:250]
                if len(r) >= 3:
                    km['beds'] += 1
                    out[q][2].append((look, np.clip(np.round((r - (x0, z0)) * 100), 0, 64000).astype(int)))

    def bush(x, z, leafy, h):
        q = (math.floor((x - G0) / S), math.floor((z - G0) / S))
        if q in out:
            km['shrubs'] += 1
            out[q][1].append((min(64000, round((x - G0 - q[0] * S) * 100)), min(64000, round((z - G0 - q[1] * S) * 100)), leafy, min(255, round(h * 50))))

    def shrubs(g, h, step, ever=False, most=260):
        """A shrubbery: a narrow one a hedge along its middle, a wide one shrubs a stride apart."""
        for p in land.polys(off(g, 0.35), 0.8):
            box = np.asarray(p.minimum_rotated_rectangle.exterior.coords)
            a, b = np.hypot(*(box[1] - box[0])), np.hypot(*(box[2] - box[1]))
            if min(a, b) < 3.0 and p.area > 0.55 * a * b and max(a, b) > 2.5:
                u, v = ((box[0] + box[3]) / 2, (box[1] + box[2]) / 2) if a > b else ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)
                lines(shapely.LineString([u, v]), HEDGE, min(255, round(min(a, b, 1.8) * 50)), h)
                continue
            x0, z0, x1, z1 = p.bounds
            gx, gz = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(z0 + step / 2, z1, step))
            jx, jz = gx + np.sin(gx * 12.9 + gz * 78.2) * 0.3 * step, gz + np.sin(gx * 39.3 + gz * 11.1) * 0.3 * step
            on = shapely.contains_xy(p, jx, jz)
            if on.sum() > most:
                on &= np.sin(gx * 7.7 + gz * 3.1) > -1 + 2 * (1 - most / on.sum())
            for x, z in zip(jx[on], jz[on]):
                bush(x, z, 0 if ever else 1, h * (0.8 + 0.4 * hash01(int(x * 10), int(z * 10))))

    # ---- flower beds and shrubberies
    for a in L.areas:
        if not a.g.intersects(all_):
            continue
        c = a.g.representative_point()
        r = hash01(int(c.x * 10), int(c.y * 10))
        if a.k == 'bed':
            for p in land.polys(off(a.g, 0.1), 1.2):
                bed(p, int(r * 256))
        elif a.k == 'bushes':
            shrubs(a.g, 0.9 + 0.5 * r, 1.4)
        elif a.k == 'scrub' and a.a < 700 and shapely.contains_xy(parks, c.x, c.y):
            shrubs(a.g, 1.2 + 0.8 * r, 1.7)
    for x, z, t in L.osm['n']:
        if t.get('natural') == 'shrub' and not shapely.is_empty(off(shapely.Point(x, z), 0.3)):
            r = hash01(int(x * 10), int(z * 10))
            bush(x, z, 0 if t.get('leaf_type') == 'needleleaved' else 1, float(np.clip(metres(t, 1.0 + 0.8 * r), 0.4, 3.5)))

    # ---- fences, rails and hedges
    area = shapely.area(L.hg)
    for q, t, i in L.osm['w']:
        b = t.get('barrier')
        if len(q) < 2 or b not in ('fence', 'hedge', 'guard_rail', 'handrail') or i in land.HOARDING:
            continue
        ln = shapely.LineString(q)
        if ln.length < 1.2 or not ln.intersects(all_):
            continue
        m = ln.interpolate(0.5, normalized=True)
        j, d = L.htree.query_nearest(m, max_distance=45, return_distance=True, all_matches=False)
        o = int(j[0]) if len(j) else -1
        seed = o if o >= 0 else int(m.x // 60) * 7919 + int(m.y // 60)
        r, r2, r3 = (hash01(seed, n) for n in (1, 2, 3))
        if b == 'guard_rail':
            lines(off(ln, 0.0, False), RAIL, 0, 0.75)
            continue
        if b == 'hedge' or t.get('fence_type') == 'hedge':
            lines(off(ln, 0.45), HEDGE, 45, float(np.clip(metres(t, grown(ln) or 1.0 + 0.9 * r), 0.4, 3)))
            continue
        # (a garden's fence that a hedge has grown along, by the scan)
        if o >= 0 and area[o] < 700 and ln.length > 5 and b == 'fence':
            h = 0
            for part in shapely.get_parts(shapely.segmentize(ln, 40)) if len(q) == 2 else [shapely.LineString(q[i:i + 2]) for i in range(len(q) - 1)]:
                if part.length > 5 and (g := grown(part)):
                    lines(off(part, 0.45), HEDGE, 40, float(np.clip(g, 0.7, 2.2)))
                    km['grown'] += part.length / 1000
                    h += part.length
            if h > 0.7 * ln.length:
                continue
        what = t.get('fence_type') or t.get('material') or ''
        if what in NOT or t.get('location') == 'roof':
            continue
        big = o >= 0 and area[o] > 700
        far = math.hypot(m.x - land.CENTRE[0], m.y - land.CENTRE[1])
        kind = NAMED.get(what, IRON if b == 'handrail' else None)
        wooden = o >= 0 and 'wood' in str(L.houses[o].get('mat', '')).lower()
        if kind is None:
            if what == 'wood' or not what and o >= 0 and area[o] < 320 and (wooden or far > 1800) and r < (0.62 if wooden else 0.42):      # (none of planks among the centre's stone houses: the Esplanade's had them)
                kind = PICKET if r3 < 0.3 else BOARDS if r3 < 0.66 else SLATS
            else:
                kind = IRON if far < 1500 or r < 0.16 else SHEET if big and r < 0.24 else MESH
        # (in the centre a fence by no house is the low iron rail round a park's lawn)
        low = kind == IRON and not (o >= 0 and d[0] < 10)
        hh = float(np.clip(metres(t, 0.55 if low else (1.7 if big else 1.2) + 0.45 * r3), 0.45, 4.5))
        ln = off(ln, 0.12, far < 2300)
        if len(c := wtree.query(ln, predicate='intersects')):
            ln = shapely.difference(ln, shapely.union_all([walks[i] for i in c]))
        lines(ln, kind, int(r2 * COLOURS[kind]) % COLOURS[kind], hh)

    # ---- written down
    folder = os.path.join(C.OUT, 'green')
    os.makedirs(folder, exist_ok=True)
    total, full = 0, 0
    for q in sq:
        a, b = int((G0 + q[0] * S - X0) / CELL), int((G0 + q[1] * S - Z0) / CELL)
        F, B, D = out[q]
        t = [struct.pack('<4H', len(F), len(B), len(D), 0), grid[b:b + W, a:a + W].tobytes()]
        t += [struct.pack('<4B', kind, v, len(p), hh) + p.astype('<u2').tobytes() for kind, v, hh, p in F]
        t += [struct.pack('<2H2B', x, z, k, hh) for x, z, k, hh in B]
        t += [struct.pack('<2B', len(p), look) + p.astype('<u2').tobytes() for look, p in D]
        t = gzip.compress(b''.join(t), 9, mtime=0)
        total += len(t)
        full = max(full, len(F) + len(B))
        open(os.path.join(folder, f'{q[0]}_{q[1]}.bin'), 'wb').write(t)
    if not only or 'LIST' in os.environ:
        json.dump(dict(files=[f'{a}_{b}' for a, b in sq], bare=[]), open(os.path.join(folder, 'list.json'), 'w'), separators=(',', ':'))
        floor(grid, X0, Z0)
    names = {PICKET: 'pickets', BOARDS: 'boards', SLATS: 'slats', MESH: 'netting', IRON: 'iron', SHEET: 'sheets', RAIL: 'guard rail', HEDGE: 'hedge'}
    print(len(sq), 'squares,', total // 1024, 'KB; km:', {names[k]: round(v, 1) for k, v in km.items() if k in names}, '; of hedge along fences, by the scan', round(km['grown'], 1), '; beds', km['beds'], 'shrubs', km['shrubs'], '; the fullest square', full)
    n = np.bincount(grid.ravel(), minlength=16) * CELL * CELL / 1e4
    print('ha:', {w: round(n[k]) for w, k in dict(reeds=WET, sand=SAND, wild=WILD, gardens=HOME, park=PARK, wood=WOOD, plots=PLOTS, bank=BANK, graves=GRAVES, bushes=BUSHES, kept=KEPT, bog=BOG).items()})


if __name__ == '__main__':
    main()
