#!/usr/bin/env python3
"""What grows and what fences it in, in Tallinn (Martin, 22 Dec 2026: "greenery aswell, make it rich. use blender in all steps"):

Usage:  <python with pyogrio shapely numpy pillow scipy> tools/tln/green.py TAR_aluskaart_gdb_20261027.gdb [--write]      (a minute)

From the city's own base map (Tallinna aluskaart, see basemap.py): every garden and yard fence with what it is made of and its height
class (2,260 km), every hedge (117 km, and one along each fence that has bushes), every flower bed (2,448), single bushes, and the land's
kinds. For every square of the map in the city, less those within 1.2 km of a race track (pave.py's rule) and less what the
hand-made places lay themselves (tools/tln/handground.json):

  public/data/tln/green/{sx}_{sz}.bin   gzip; a map square's own, everything cut at its border
  public/data/tln/green/list.json       { files: the squares that have one, bare: squares past the city's map: gardens at the houses only }

which src/world/tln/greenfile.js reads for the plants (src/world/prn/greens.js) and the fences (src/world/prn/yards.js). Little-endian,
places in u16 cm from the square's corner:
  u16 lines, u16 bushes, u16 beds, u16 0
  160 x 160 bytes   the land's kind in cells of 4 m (ZONES; the first twelve as tools/prn/greens_zones.py's)
  lines             u8 kind (0 to 5: yards.js KINDS, 9 a hedge), u8 its colour (a hedge: its width in 1/50 m), u8 points, u8 height in
                    1/50 m; the points
  bushes            x, z, u8 kind (0 evergreen, 1 leafy), u8 height in 1/50 m
  beds              u8 points, u8 its look; the points
What a fence of a height class measures is not told, so each garden gets one of its class; the kinds of wooden and steel fences
are picked a garden at a time, the same for all lines round one house.
After it `tools/tln/tramlines.py greens` again: what grows on the trams' tracks goes.
"""
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
import pyogrio
import shapely
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Polygon, box as sbox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pave                                                                 # noqa: E402  (its frame, HAND, race_squares, read)

DATA, S, G0, HAND = pave.DATA, pave.S, pave.G0, pave.HAND
C, W = 4.0, 160
WET, SAND, WILD, HOME, PARK, WOOD, PLOTS, BANK, WATER, GRAVES, BUSHES, KEPT, BOG = 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14
LAND = {1101: PARK, 1102: HOME, 1103: PLOTS, 1104: KEPT, 1204: WILD, 1301: WILD, 1302: BUSHES, 1303: WOOD, 1304: WOOD, 1305: WOOD, 1306: WOOD, 1307: BOG, 1308: BOG, 1309: BOG,
        1310: WOOD, 1311: BOG, 1401: SAND, 1405: SAND}
PICKET, BOARDS, SLATS, MESH, IRON, SHEET, HEDGE = 0, 1, 2, 3, 4, 5, 9
COLOURS = [5, 5, 3, 3, 2, 3]                                                 # (yards.js KINDS: how many colours each has)
OLD = (-5700.0, 2560.0, 620.0)                                               # the Old Town and its gardens: iron
WRITE = '--write' in sys.argv


def raster(shapes, x0, z0, w, h):
    """Shapes with their kinds, largest first, as cells of C from (x0, z0)."""
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for ring, kind in shapes: d.polygon([((x - x0) / C, (z - z0) / C) for x, z in ring], fill=kind)
    return np.asarray(im)


def hash01(*k):
    n = 2166136261
    for v in k: n = ((n ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    n ^= n >> 15; n = (n * 2246822519) & 0xffffffff; n ^= n >> 13
    return n / 4294967296


def main():
    meta = json.load(open(os.path.join(DATA, 'meta.json')))
    squares = [(q[0], q[1]) for q in meta['sector']['list']]
    race = pave.race_squares(squares); todo = [q for q in squares if q not in race]
    xs, zs = [q[0] for q in todo], [q[1] for q in todo]
    X0, Z0, X1, Z1 = G0 + min(xs) * S, G0 + min(zs) * S, G0 + (max(xs) + 1) * S, G0 + (max(zs) + 1) * S
    nw, nh = int((X1 - X0) / C), int((Z1 - Z0) / C); bb = (X0, Z0, X1, Z1)

    # ---- the land's kinds
    g, f = pave.read('t02_51_maakate', bb)
    ty = f['tyyp_id'].astype(int); lk = np.nan_to_num(f['liik'].astype(float)).astype(int); area = shapely.area(g)
    known = np.zeros((nh, nw), bool); shapes = []
    for i in np.argsort(-area):
        kind = WATER if ty[i] in (21, 22, 23) else LAND.get(lk[i], 0)
        for p in shapely.get_parts(g[i]): shapes.append((np.asarray(p.exterior.coords), kind + 1))
    grid = raster(shapes, X0, Z0, nw, nh); known = grid > 0; grid = np.where(known, grid - 1, 0).astype(np.uint8)
    h, fh = pave.read('t02_71_hoone', bb)
    small = (fh['tyyp_id'].astype(int) == 1) & (shapely.area(h) < 320)
    homes = raster([(np.asarray(p.exterior.coords), 1) for q in h[small] for p in shapely.get_parts(q)], X0, Z0, nw, nh)
    by_home = distance_transform_edt(homes == 0) * C < 22
    grid[(grid == PARK) & by_home] = HOME
    u, fu = pave.read('t02_44_maakasutus', bb)
    for t, kind in ((1, GRAVES), (4, KEPT)):
        m = raster([(np.asarray(p.exterior.coords), 1) for q in u[fu['tyyp_id'].astype(int) == t] for p in shapely.get_parts(q)], X0, Z0, nw, nh) > 0
        grid[m & np.isin(grid, (PARK, HOME, WILD))] = kind
    e, fe = pave.read('t02_40_t2iendala', bb)
    for t, kind in ((3, BUSHES), (4, WET)):
        m = raster([(np.asarray(p.exterior.coords), 1) for q in e[fe['tyyp_id'].astype(int) == t] for p in shapely.get_parts(q)], X0, Z0, nw, nh) > 0
        grid[m & np.isin(grid, (0, PARK, WILD, SAND) if kind == BUSHES else (0, PARK, WILD, SAND, WATER))] = kind
    fresh = raster([(np.asarray(p.exterior.coords), 1) for i in np.flatnonzero(np.isin(ty, (22, 23)) & (lk != 2207)) for p in shapely.get_parts(g[i])], X0, Z0, nw, nh) > 0
    grid[(distance_transform_edt(~fresh) * C < 7) & np.isin(grid, (WILD, PARK, BUSHES))] = BANK

    hand = shapely.union_all([p.buffer(1.0) for p in HAND]); shapely.prepare(hand)
    grid[raster([(np.asarray(p.exterior.coords), 1) for p in shapely.get_parts(hand)], X0, Z0, nw, nh) > 0] = KEPT
    out = {q: ([], [], []) for q in todo}; want = set(todo)
    def cells(b):
        for sx in range(math.floor((b[0] - G0) / S), math.floor((b[2] - G0) / S) + 1):
            for sz in range(math.floor((b[1] - G0) / S), math.floor((b[3] - G0) / S) + 1):
                if (sx, sz) in want: yield sx, sz
    def lines(ln, kind, v, height):
        """One line into the squares it runs through."""
        ln = shapely.difference(ln, hand) if shapely.intersects(hand, ln) else ln
        for part in shapely.get_parts(ln):
            if part.geom_type != 'LineString' or part.length < 1.0: continue
            part = shapely.simplify(part, 0.06)
            for q in cells(part.bounds):
                x0, z0 = G0 + q[0] * S, G0 + q[1] * S
                for p in shapely.get_parts(shapely.intersection(part, sbox(x0, z0, x0 + S, z0 + S))):
                    if p.geom_type != 'LineString' or p.length < 0.6: continue
                    c = np.clip(np.round((np.asarray(p.coords) - (x0, z0)) * 100), 0, 64000).astype(int)
                    for k in range(0, len(c) - 1, 200): out[q][0].append((kind, v, min(255, round(height / 2)), c[k:k + 201]))

    # ---- the fences, one look for all lines round a house
    ln, fl = pave.read('t02_71_piirav_rajatis_j', bb, 'tyyp_id = 1')
    mid = shapely.line_interpolate_point(shapely.line_merge(ln), 0.5, normalized=True)
    bad = shapely.is_missing(mid) | shapely.is_empty(mid); mid[bad] = shapely.centroid(ln[bad])
    tree = shapely.STRtree(h); own = np.full(len(ln), -1); i, j = tree.query_nearest(mid, max_distance=45, all_matches=False); own[i] = j
    big = np.zeros(len(ln), bool); big[own >= 0] = shapely.area(h[own[own >= 0]]) > 700
    P = shapely.get_coordinates(mid); km = {}
    for k in range(len(ln)):
        cls, mat = np.nan_to_num(float(fl['k6rgus'][k])), int(fl['materjal'][k] or 0)
        if mat in (1, 2, 6) or cls == 1: continue                            # (a kerb-high edge, a wall)
        seed = int(own[k]) if own[k] >= 0 else int(P[k, 0] // 60) * 7919 + int(P[k, 1] // 60); r, r2, r3 = (hash01(seed, mat, n) for n in (1, 2, 3))
        tall = cls >= 3; old = math.hypot(P[k, 0] - OLD[0], P[k, 1] - OLD[1]) < OLD[2]
        if mat == 4: kind = (BOARDS if r < 0.6 else SLATS) if tall else PICKET if r < 0.56 else SLATS if r < 0.8 else BOARDS
        elif old: kind = IRON
        elif tall: kind = SHEET if r < (0.3 if big[k] else 0.1) else IRON if r > 0.93 else MESH
        else: kind = MESH if r < 0.72 else SLATS if r < 0.86 else IRON
        height = {2: 1.05 + 0.4 * r3, 3: 1.6 + 0.4 * r3, 4: 3.1, 6: 4.0}.get(int(cls), 1.25)
        col = int(r2 * COLOURS[kind]) % COLOURS[kind]
        lines(ln[k], kind, col, round(height * 100)); km[kind] = km.get(kind, 0) + shapely.length(ln[k]) / 1000
        if int(fl['puittaimed'][k] or 0) == 1:                                # bushes grown along it: a hedge half a metre from it on the house's side, as high or a little over
            both = [shapely.offset_curve(shapely.line_merge(ln[k]), d, join_style='mitre') for d in (0.55, -0.55)]
            side = min(both, key=lambda c: 1e9 if c.is_empty else shapely.distance(shapely.line_interpolate_point(shapely.line_merge(c), 0.5, normalized=True) if c.geom_type == 'LineString' else shapely.centroid(c), h[own[k]])) if own[k] >= 0 else both[r2 < 0.5]
            if not side.is_empty: lines(side, HEDGE, 45, round((height + 0.1 + 0.5 * r) * 100)); km[HEDGE] = km.get(HEDGE, 0) + shapely.length(ln[k]) / 1000
    ln, fl = pave.read('t02_65_loodusobjekt_j', bb, 'tyyp_id = 1')
    for k in range(len(ln)):
        cls = np.nan_to_num(float(fl['k6rgus'][k])); r = hash01(k, 5)
        lines(ln[k], HEDGE, 40 if cls < 2 else 55, round({1: 0.45, 2: 0.8 + 0.6 * r, 3: 1.6 + 0.6 * r, 4: 3.0}.get(int(cls), 1.0) * 100)); km[HEDGE] = km.get(HEDGE, 0) + shapely.length(ln[k]) / 1000

    # ---- single bushes, and the flower beds
    pt, fp = pave.read('t02_65_yksik_puittaim', bb, 'tyyp_id in (1, 4, 5)')
    for k in range(len(pt)):
        t, cls, sort = int(fp['tyyp_id'][k]), np.nan_to_num(float(fp['k6rgus'][k])), np.nan_to_num(float(fp['liik'][k]))
        if t == 1 and (sort != 3 or cls > 4): continue                        # (a big conifer stands among the map's trees)
        p = shapely.get_coordinates(pt[k])[0]; q = (math.floor((p[0] - G0) / S), math.floor((p[1] - G0) / S))
        if q not in want or shapely.contains_xy(hand, *p): continue
        height = {1: 0.45, 2: 1.1, 3: 2.0, 4: 3.2}.get(int(cls), 1.2) * (0.85 + 0.3 * hash01(k, 9))
        out[q][1].append((round((p[0] - G0 - q[0] * S) * 100), round((p[1] - G0 - q[1] * S) * 100), 1 if t == 5 else 0, round(height * 50)))
    nb = 0
    for i in np.flatnonzero(lk == 1104):
        b = g[i] if shapely.is_valid(g[i]) else shapely.make_valid(g[i])
        if shapely.intersects(hand, b): b = shapely.difference(b, hand)
        look = int(hash01(int(P[0, 0]) + i, 3) * 256)
        for p in shapely.get_parts(b):
            if p.geom_type != 'Polygon' or p.area < 1.2: continue
            for q in cells(p.bounds):
                x0, z0 = G0 + q[0] * S, G0 + q[1] * S
                for c in shapely.get_parts(shapely.intersection(shapely.simplify(p, 0.12), sbox(x0, z0, x0 + S, z0 + S))):
                    if c.geom_type != 'Polygon' or c.area < 0.8: continue
                    r = np.asarray(c.exterior.coords)[:-1]
                    if len(r) > 250: r = np.asarray(shapely.simplify(c, 0.5).exterior.coords)[:-1][:250]
                    if len(r) < 3: continue
                    out[q][2].append((look, np.clip(np.round((r - (x0, z0)) * 100), 0, 64000).astype(int))); nb += 1

    # ---- written down
    folder = os.path.join(DATA, 'green'); files, bare, total = [], [], 0
    if WRITE:
        os.makedirs(folder, exist_ok=True)
        for n in os.listdir(folder): os.remove(os.path.join(folder, n))
    for q in todo:
        a, b = int((G0 + q[0] * S - X0) / C), int((G0 + q[1] * S - Z0) / C); z = grid[b:b + W, a:a + W]; L, B, F = out[q]
        if not known[b:b + W, a:a + W].any(): bare.append(f'{q[0]}_{q[1]}'); continue
        t = struct.pack('<4H', len(L), len(B), len(F), 0) + z.tobytes()
        for kind, v, height, p in L: t += struct.pack('<4B', kind, v, len(p), height) + p.astype('<u2').tobytes()
        for x, y, k, hh in B: t += struct.pack('<2H2B', x, y, k, min(255, hh))
        for look, p in F: t += struct.pack('<2B', len(p), look) + p.astype('<u2').tobytes()
        t = gzip.compress(t, 9, mtime=0); files.append(f'{q[0]}_{q[1]}'); total += len(t)
        if WRITE: open(os.path.join(folder, files[-1] + '.bin'), 'wb').write(t)
    if WRITE: open(os.path.join(folder, 'list.json'), 'w').write(json.dumps(dict(files=files, bare=bare), separators=(',', ':')) + '\n')
    size = sorted(len(v[0]) for v in out.values())
    print(len(files), 'squares', total // 1024, 'KB,', len(bare), 'bare; km by kind', {k: round(v) for k, v in sorted(km.items())}, 'lines in the fullest square', size[-1], 'beds', nb, 'bushes', sum(len(v[1]) for v in out.values()))
    print('cells', {int(k): int(v) for k, v in zip(*np.unique(grid, return_counts=True))})


if __name__ == '__main__': main()
