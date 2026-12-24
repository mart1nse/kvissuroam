#!/usr/bin/env python3
"""What grows and what fences it in, in Helsinki and its part of Vantaa: a file a map square, as Tallinn's (tools/tln/green.py has
the format, src/world/tln/greenfile.js reads it, src/world/prn/greens.js plants it and src/world/prn/yards.js sets the fences).

    python3 tools/hel/green.py [sx_sz ...]        (2 minutes; after bake.py and osm.py)

Helsinki's register of public areas has every bed, shrubbery, clipped hedge, lawn, meadow and reed bed as a polygon, with the species of
many. Fences, private hedges, guard rails and flower beds are OpenStreetMap's; what a fence is made of is told for one in eight, the
others are picked a garden at a time as in the other cities. The land between the houses: a garden within 22 m of a small house, lawn
round a bigger one. None of it in the Thunder circuit's ground or the kart track's (keep.json).
"""
import collections
import gzip
import json
import math
import os
import pickle
import struct
import sys

import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import street  # noqa: E402

CELL, W, S, G0 = 4.0, 160, C.S, C.G0
WET, SAND, WILD, HOME, PARK, WOOD, PLOTS, BANK, WATER, GRAVES, BUSHES, KEPT, BOG = 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14
PICKET, BOARDS, SLATS, MESH, IRON, SHEET, RAIL, HEDGE = 0, 1, 2, 3, 4, 5, 6, 9
COLOURS = [5, 5, 3, 3, 2, 3, 1]
KART = shapely.box(-450, -8800, 550, -8000)
CENTRE = (-300.0, 9900.0, 1500.0)          # the old centre: iron round its yards and squares


def hash01(*k):
    n = 2166136261
    for v in k:
        n = ((n ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    n ^= n >> 15
    n = (n * 2246822519) & 0xffffffff
    n ^= n >> 13
    return n / 4294967296


def rings(g):
    return [np.asarray(p.exterior.coords) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0]


def metres(t, default):
    try:
        return float(str(t.get('height')).replace('m', '').replace(',', '.').strip())
    except ValueError:
        return default


def main():
    only = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]]
    sq = only or C.squares()
    X0, Z0 = G0 + min(q[0] for q in sq) * S, G0 + min(q[1] for q in sq) * S
    nw, nh = int((G0 + (max(q[0] for q in sq) + 1) * S - X0) / CELL), int((G0 + (max(q[1] for q in sq) + 1) * S - Z0) / CELL)

    def raster(shapes):
        im = Image.new('L', (nw, nh))
        d = ImageDraw.Draw(im)
        for r, k in shapes:
            d.polygon([((x - X0) / CELL, (z - Z0) / CELL) for x, z in r], fill=k)
        return np.asarray(im)

    O = pickle.load(open(os.path.join(C.SRC, 'osm', 'hel.pkl'), 'rb'))
    H = pickle.load(open(os.path.join(C.SRC, 'work', 'houses.pkl'), 'rb'))
    keep = [KART] + [shapely.Polygon(k['ring'], k.get('holes')) for k in json.load(open(os.path.join(C.HERE, 'keep.json')))]
    keep = shapely.union_all(keep)
    shapely.prepare(keep)

    # ---- the land's kinds: OpenStreetMap's over the whole map, the city's own over that
    land = {'scrub': WILD, 'wood': WOOD, 'forest': WOOD, 'meadow': WILD, 'grassland': WILD, 'heath': WILD, 'grass': PARK, 'park': PARK, 'garden': PARK, 'wetland': WET, 'farmland': WILD, 'sand': SAND,
            'beach': SAND, 'cemetery': GRAVES, 'allotments': PLOTS, 'pitch': KEPT, 'golf_course': KEPT, 'residential': PARK, 'shrubbery': BUSHES, 'brownfield': WILD, 'farmyard': WILD}
    order = {'residential': 0, 'park': 1, 'farmland': 1, 'forest': 2, 'wood': 2}
    shapes = []
    for q, t in O['w']:
        k = t.get('landuse') or t.get('natural') or t.get('leisure')
        if k in land and len(q) > 3 and np.allclose(q[0], q[-1]):
            shapes.append((order.get(k, 3), -abs(np.dot(q[:-1, 0], q[1:, 1]) - np.dot(q[1:, 0], q[:-1, 1])), q, land[k]))
    shapes.sort(key=lambda a: a[:2])
    L = C.layer('ylre')
    role, _, laid = street.classes()
    mine = {'lawn': PARK, 'meadow': WILD, 'reed': WET, 'wood': WOOD, 'field': WILD, 'plots': PLOTS, 'sand': SAND, 'rough': WILD, 'water': WATER, 'play': KEPT}
    A = shapely.area(L.g)
    own = [(r, mine[role[i]]) for i in np.argsort(-A) if role[i] in mine for r in rings(L.g[i])]
    grid = raster([(s[2], s[3]) for s in shapes] + own).copy()
    small = raster([(r, 1) for h in H if h['g'].area < 320 for r in rings(h['g'])])
    grid[(distance_transform_edt(small == 0) * CELL < 22) & np.isin(grid, (0, PARK))] = HOME
    pond = raster([(q, 1) for q, t in O['w'] if (t.get('natural') == 'water' or t.get('waterway') == 'riverbank') and len(q) > 3]) > 0
    grid[(distance_transform_edt(~pond) * CELL < 7) & np.isin(grid, (WILD, PARK, WOOD))] = BANK
    grid[raster([(r, 1) for r in rings(keep)]) > 0] = KEPT

    tops = C.low_decks()                                   # (nothing planted comes up through a bridge)
    shapely.prepare(tops)
    shut, keep = keep, shapely.union(keep, tops)
    shapely.prepare(shut)
    under = lambda p: shapely.difference(p, tops) if shapely.intersects(tops, p) else p

    out = {q: ([], [], []) for q in sq}
    km = collections.Counter()

    def cells(b):
        for sx in range(math.floor((b[0] - G0) / S), math.floor((b[2] - G0) / S) + 1):
            for sz in range(math.floor((b[1] - G0) / S), math.floor((b[3] - G0) / S) + 1):
                if (sx, sz) in out:
                    yield sx, sz

    def lines(ln, kind, v, h):
        """One line into the squares it runs through; h in metres."""
        if shapely.intersects(keep, ln):
            ln = shapely.difference(ln, keep)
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
                    out[q][2].append((look, np.clip(np.round((r - (x0, z0)) * 100), 0, 64000).astype(int)))

    def bush(x, z, leafy, h):
        q = (math.floor((x - G0) / S), math.floor((z - G0) / S))
        if q in out and not shapely.contains_xy(keep, x, z):
            out[q][1].append((min(64000, round((x - G0 - q[0] * S) * 100)), min(64000, round((z - G0 - q[1] * S) * 100)), leafy, min(255, round(h * 50))))

    # ---- the city's own plantings: a narrow one is a hedge along its middle, a wide one shrubs a stride apart, flowers are beds
    sub, mat = L.p['alatyyppi'], L.p['materiaali']
    for i in np.flatnonzero(role == 'bed'):
        clipped, flower = 'leikattu' in (sub[i] or ''), L.p['paatyyppi'][i] == 'Kukkakasvit'
        m = mat[i] or ''
        small_ = any(w in m for w in ("'Crispa'", 'Little Princess', 'Pumilio', 'Microbiota', 'depressa', 'Stephanandra', 'Waldsteinia', 'Cotoneaster dammeri', 'Potentilla'))
        g = under(shapely.make_valid(L.g[i]))
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type != 'Polygon' or p.area < 0.8 or shapely.intersects(shut, p):
                continue
            seed = hash01(int(p.centroid.x * 10), int(p.centroid.y * 10))
            if flower:
                bed(p, int(seed * 256))
                continue
            width = 2 * p.area / max(p.length, 0.1)
            h = (1.0 if clipped else 0.75 if small_ else 1.15) * (0.85 + 0.35 * seed)
            box = np.asarray(p.minimum_rotated_rectangle.exterior.coords)
            a, b = np.hypot(*(box[1] - box[0])), np.hypot(*(box[2] - box[1]))
            if min(a, b) < 3.2 and p.area > 0.55 * a * b:
                u, v = ((box[0] + box[3]) / 2, (box[1] + box[2]) / 2) if a > b else ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)
                if max(a, b) > 2:
                    lines(shapely.LineString([u, v]), HEDGE, min(255, round(min(a, b, 1.8) * 50)), h)
                    continue
            step = 1.25 if small_ else 1.6
            x0, z0, x1, z1 = p.bounds
            gx, gz = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(z0 + step / 2, z1, step))
            jx = gx + np.sin(gx * 12.9 + gz * 78.2) * 0.3 * step
            jz = gz + np.sin(gx * 39.3 + gz * 11.1) * 0.3 * step
            on = shapely.contains_xy(p, jx, jz)
            if on.sum() > 260:
                on &= np.sin(gx * 7.7 + gz * 3.1) > -1 + 2 * (1 - 260 / on.sum())
            ever = any(w in m for w in ('Pinus', 'Microbiota', 'Taxus', 'Juniperus', 'Thuja'))
            for x, z in zip(jx[on], jz[on]):
                bush(x, z, 0 if ever else 1, h * (0.8 + 0.4 * hash01(int(x * 10), int(z * 10))))
            km['shrubs'] += int(on.sum())

    # ---- OpenStreetMap's fences, rails, hedges and flower beds (none where a landmark has cleared the ground for its own: src/world/hel/plan.json)
    plan = json.load(open(os.path.join(C.ROOT, 'src', 'world', 'hel', 'plan.json')))
    keep = shapely.union(keep, shapely.union_all([shapely.make_valid(shapely.Polygon(np.reshape(c, (-1, 2)))) for v in plan.values() for c in v.get('clear', [])]))
    h = np.array([q['g'] for q in H], object)
    tree = shapely.STRtree(h)
    area = shapely.area(h)
    drive = shapely.STRtree(L.g[np.isin(role, ['drive'])])
    named = {'chain_link': MESH, 'wire': MESH, 'wood': None, 'metal': None, 'railing': IRON, 'metal_bars': IRON, 'bars': IRON, 'steel': MESH, 'pole': SLATS, 'split_rail': SLATS}
    for q, t in O['w']:
        b = t.get('barrier')
        if len(q) < 2 or b not in ('fence', 'hedge', 'guard_rail') and t.get('landuse') != 'flowerbed' and t.get('natural') != 'shrubbery':
            continue
        if b is None:
            if len(q) > 3 and np.allclose(q[0], q[-1]):
                p = under(shapely.make_valid(shapely.Polygon(q)))
                for p in getattr(p, 'geoms', [p]):
                    if p.geom_type == 'Polygon' and p.area > 1.2 and not len(drive.query(p.centroid, predicate='within')) and not shapely.intersects(keep, p):
                        if t.get('landuse') == 'flowerbed':
                            bed(p, int(hash01(int(p.centroid.x), int(p.centroid.y)) * 256))
            continue
        ln = shapely.LineString(q)
        if ln.length < 1.2:
            continue
        m = ln.interpolate(0.5, normalized=True)
        j, d = tree.query_nearest(m, max_distance=45, return_distance=True, all_matches=False)
        o = int(j[0]) if len(j) else -1
        seed = o if o >= 0 else int(m.x // 60) * 7919 + int(m.y // 60)
        r, r2, r3 = (hash01(seed, n) for n in (1, 2, 3))
        if b == 'guard_rail':
            lines(ln, RAIL, 0, 0.75)
            continue
        if b == 'hedge' or t.get('fence_type') == 'hedge':
            lines(ln, HEDGE, 45, float(np.clip(metres(t, 1.1 + 0.9 * r), 0.4, 3)))
            continue
        big = o >= 0 and area[o] > 700
        what = t.get('fence_type') or t.get('material') or ''
        if what in ('stone', 'concrete', 'brick'):
            continue
        kind = named.get(what)
        if kind is None:
            old = math.hypot(m.x - CENTRE[0], m.y - CENTRE[1]) < CENTRE[2]
            if what == 'wood' or not what and o >= 0 and area[o] < 320 and r < 0.5:
                kind = PICKET if r3 < 0.35 else BOARDS if r3 < 0.7 else SLATS
            else:
                kind = IRON if old or r < 0.15 else SHEET if big and r < 0.22 else MESH
        # (in the old centre a fence that stands by no house is the low iron rail round a park's lawn, not a yard's pickets)
        low = kind == IRON and not (o >= 0 and d[0] < 12)
        hh = float(np.clip(metres(t, 0.55 if low else (1.7 if big else 1.15) + 0.4 * r3), 0.45, 4.5))
        lines(ln, kind, int(r2 * COLOURS[kind]) % COLOURS[kind], hh)

    # ---- written down
    folder = os.path.join(C.OUT, 'green')
    os.makedirs(folder, exist_ok=True)
    total, full = 0, 0
    for q in sq:
        a, b = int((G0 + q[0] * S - X0) / CELL), int((G0 + q[1] * S - Z0) / CELL)
        F, B, D = out[q]
        t = [struct.pack('<4H', len(F), len(B), len(D), 0), grid[b:b + W, a:a + W].astype('uint8').tobytes()]
        t += [struct.pack('<4B', kind, v, len(p), hh) + p.astype('<u2').tobytes() for kind, v, hh, p in F]
        t += [struct.pack('<2H2B', x, z, k, hh) for x, z, k, hh in B]
        t += [struct.pack('<2B', len(p), look) + p.astype('<u2').tobytes() for look, p in D]
        t = gzip.compress(b''.join(t), 9, mtime=0)
        total += len(t)
        full = max(full, len(F) + len(B))
        open(os.path.join(folder, f'{q[0]}_{q[1]}.bin'), 'wb').write(t)
    if not only:
        json.dump(dict(files=[f'{a}_{b}' for a, b in sq], bare=[]), open(os.path.join(folder, 'list.json'), 'w'), separators=(',', ':'))
    print(len(sq), 'squares', total // 1024, 'KB; km of picket, boards, slats, mesh, iron, sheet, rail, hedge', {k: round(v) for k, v in km.items()}, 'fullest', full, 'beds', sum(len(v[2]) for v in out.values()))


if __name__ == '__main__':
    main()
