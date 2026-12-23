#!/usr/bin/env python3
"""What the ground is made of in Tallinn, from the city's own base map (Martin, 22 Dec 2026: "real life location of and shape and size
and visuals of sidewalk kerbs and streets"; "pavement: type"):

Usage:  <python with pyogrio shapely numpy pillow> tools/tln/cover.py TAR_aluskaart_gdb_20261027.gdb [--write]      (a minute)

The ground between the streets was told from the air photo's colours: a lawn in a house's shadow came out as lilac hard ground, a
gravel yard as tarmac, and a car on a tarmac yard drove on grass where the photo had it green. The base map says of every metre
what it is. For every square of the map whose streets are painted from it (basemap.py's), less what the hand-made places lay
themselves (tools/tln/handground.json):

  public/data/tln/cover/{sx}_{sz}.bin   gzip, little-endian

  u32 runs      the 1 m grid of surfaces (`s.S`, what the wheels feel) where it is to be another: u16 metres to skip, u8 metres long, u8 the surface
  u16 shapes    u8 kind, u8 the way its stones run (255 a half turn), u16 rings; a ring: u16 points, the points in i16 dm from the square's corner
  kinds         0 not grass though it lies beside the streets (sand, a playground's floor, left to the photo),
                1 gravel, 2 earth and sand to drive on, 3 yards of paving stones or concrete, 4 lawn unless something is laid there (a hand-made place's,
                and under a house among lawns), 5 tarmac under a house or a canopy

src/world/tln/coverfile.js reads it, src/world/roadtex.js paints the shapes into the square's road picture, src/world/data.js puts the
surfaces right as the square loads. Run it after basemap.py, and again after a new bake of the squares' surfaces.
"""
import gzip
import json
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy.ndimage import binary_opening
from shapely.geometry import box as sbox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pave                                                                 # noqa: E402  (its frame, HAND, read)

DATA, S, G0, HAND = pave.DATA, int(pave.S), pave.G0, pave.HAND
WRITE = '--write' in sys.argv
AT = [a for k, a in zip(sys.argv, sys.argv[1:]) if k == '--at']                # (--at -12_14: a square alone)
GRASS, PAVED, GRAVEL, DIRT, WATER, KEEP = 0, 1, 2, 3, 4, 9
OTHER, LOOSE, EARTH, STONES, HANDS, FLOOR = 0, 1, 2, 3, 4, 5
GREEN = [1101, 1102, 1103, 1104, 1204, 1301, 1302, 1303, 1304, 1305, 1306, 1307, 1308, 1309, 1310, 1311]


def surfaces(sx, sz):
    """What the map had: each metre's surface, and where its houses stand."""
    b = open(os.path.join(DATA, 'sec', f'{sx}_{sz}.kvs'), 'rb').read()
    if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
    hn = S // 2 + 1                                                         # (the heights, 2 m apart, come first)
    nv = struct.unpack('<8I', b[:32])[4]; o = 32 + hn * hn * 2 + S * S + (S * 2 + 1) ** 2
    P = np.frombuffer(b, '<i2', nv * 3, o).reshape(-1, 3, 3) * 0.05; kind = np.frombuffer(b, 'u1', nv, o + nv * 12)[::3]
    im = Image.new('L', (S, S)); d = ImageDraw.Draw(im)
    for t in P[kind == 1]: d.polygon([(p[0], p[2]) for p in t], fill=1)      # (the houses' roofs)
    return np.frombuffer(b, 'u1', S * S, 32 + hn * hn * 2).reshape(S, S), np.asarray(im)


def polygons(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0.5]


def start():
    global OFF
    decks = [shapely.LineString([p[:2] for p in d['pts']]).buffer(d.get('hw', 4) + 1, cap_style='flat')
             for d in json.load(open(os.path.join(DATA, 'vectors.json'))).get('decks', []) if len(d['pts']) > 1]
    OFF = shapely.union_all([*HAND, *decks])


def square(key):
    """A square's file, the metres that change by what they were and are, and its shapes' ground by kind (m2)."""
    off = OFF
    sx, sz = (int(v) for v in key.split('_'))
    x0, z0 = G0 + sx * S, G0 + sz * S
    sq = sbox(x0 - 2, z0 - 2, x0 + S + 2, z0 + S + 2)
    g, f = pave.read('t02_51_maakate', (x0, z0, x0 + S, z0 + S))
    if not len(g): return None
    g = shapely.make_valid(g)
    ty = f['tyyp_id'].astype(int); lk = np.nan_to_num(f['liik'].astype(float)).astype(int); kate = np.array([str(k) for k in f['kate']])
    was, roofs = surfaces(sx, sz)
    road = np.isin(ty, [100, 110, 310, 330, 410])
    hard, loose, earth = np.isin(kate, ['A', 'B', 'Mk', 'Pk', 'kumm', 'puit']), kate == 'Kr', np.isin(kate, ['pinn', 'liiv'])
    # --- the metres' surfaces
    want = np.full(len(g), KEEP)
    want[road & hard] = PAVED; want[road & loose] = GRAVEL; want[road & earth] = DIRT
    want[np.isin(lk, GREEN) | (kate == 'tehismuru')] = GRASS
    # (the ground under what the map has as built: the game has not every house, nor every canopy. Among lawns it is lawn, among
    # tarmac and paving it is tarmac, and a big plot there gravel but for its rim: 0, 1, 2; -1 no such ground. Where the game has
    # the house itself only the foot of its walls shows: `stands`)
    plot = np.full(len(g), -1)
    firm = shapely.buffer(g[road & ~loose & ~earth], 0.3); near = shapely.STRtree(firm)
    for i in np.flatnonzero(ty == 15):
        e = g[i].boundary; by = shapely.length(shapely.intersection(firm[near.query(e, 'intersects')], e)).sum()
        plot[i] = 0 if by < 0.5 * e.length else 2 if g[i].area > 700 else 1
    im = Image.new('I', (S, S), 0); d = ImageDraw.Draw(im)
    for i in np.flatnonzero(plot >= 0):
        for p in polygons(g[i]): d.polygon([(x - x0, z - z0) for x, z in p.exterior.coords], fill=int(i) + 1)
    im = np.asarray(im).ravel(); n = np.bincount(im, minlength=len(g) + 1)[1:]
    stands = np.bincount(im, roofs.ravel(), len(g) + 1)[1:] > 0.6 * np.maximum(n, 1)
    plot[stands & (plot == 0)] = -1; plot[stands & (plot == 2)] = 1
    want[plot == 0] = GRASS; want[(plot > 0) & ~stands] = PAVED; want[plot == 2] = GRAVEL
    im = Image.new('L', (S * 2, S * 2), KEEP); d = ImageDraw.Draw(im)                # (twice as fine: a metre is what its middle is)
    for i in np.argsort(-shapely.area(g)):
        for p in shapely.get_parts(g[i]):
            if p.geom_type != 'Polygon': continue
            d.polygon([((x - x0) * 2, (z - z0) * 2) for x, z in p.exterior.coords], fill=int(want[i]))
    # (a hole in a shape is another shape, and that one is smaller; what the hand-made places and the bridges have stays)
    for p in polygons(off.intersection(sq)): d.polygon([((x - x0) * 2, (z - z0) * 2) for x, z in p.exterior.coords], fill=KEEP)
    swap, area = np.zeros((5, 5), int), np.zeros(6)
    a = np.asarray(im)[1::2, 1::2]
    new = np.where((a == KEEP) | (was == WATER), was, a)
    # (a strip under 3 m along an edge is the wobble of two grids, no other ground)
    new = np.where(binary_opening(new != was, np.ones((3, 3), bool)), new, was)
    ne = (new != was).ravel(); flat = new.ravel()
    for w in range(5):
        for n in range(5): swap[w, n] += int(((was == w) & (new == n)).sum())
    cut = np.flatnonzero(np.diff(np.r_[0, np.where(ne, flat + 1, 0), 0]))            # where one run ends and another begins
    runs, at = [], 0
    ends = np.r_[cut, S * S]
    for i in range(len(cut)):
        o, e = int(cut[i]), int(ends[i + 1])
        if o >= S * S or not ne[o]: continue
        while o < e:
            skip, n = o - at, min(255, e - o)
            while skip > 65535: runs.append((65535, 0, 0)); at += 65535; skip = o - at
            runs.append((skip, n, int(flat[o]))); o += n; at = o
    # --- the shapes
    shapes = []
    def add(kind, mask, way=False, more=(), rough=0.08):
        u = shapely.simplify(shapely.union_all(shapely.intersection(g[mask], sq)), rough) if mask.any() else shapely.Polygon()
        if len(more): u = shapely.union_all([u, *more]).intersection(sq)
        if kind != HANDS: u = u.difference(off)
        if u.is_empty: return
        parts = polygons(u)
        if not parts: return
        area[kind] += u.area
        groups = [(0, parts)]
        if way:                                                                       # (each yard's stones along its own long side)
            groups = []
            for p in parts:
                c = np.asarray(p.minimum_rotated_rectangle.exterior.coords); e = c[1:3] - c[:2]; e = e[np.argmax(np.hypot(*e.T))]
                groups.append((round((np.arctan2(e[1], e[0]) / np.pi + 1) % 1 * 255), [p]))
        for w, ps in groups:
            rings = [np.round((np.asarray(r.coords)[:-1] - (x0, z0)) * 10).astype('<i2') for p in ps for r in (p.exterior, *p.interiors)]
            shapes.append((kind, w, [r for r in rings if len(r) > 2]))
    drive = np.isin(ty, [100, 110, 310])
    add(OTHER, (ty == 320) | (np.isin(ty, [11, 12, 13, 14]) & ~np.isin(lk, GREEN)))
    add(FLOOR, plot > 0, rough=0.25)
    lawns = shapely.union_all(shapely.intersection(g[np.isin(lk, GREEN)], sq))
    add(HANDS, np.zeros(len(g), bool), more=[shapely.simplify(lawns.intersection(OFF), 0.08), *g[plot == 0]])
    add(LOOSE, drive & loose, more=[p.buffer(-1.5) for p in g[plot == 2]]); add(EARTH, drive & earth); add(STONES, (ty == 310) & np.isin(kate, ['B', 'Mk', 'Pk']), True)
    b = [struct.pack('<I', len(runs)), b''.join(struct.pack('<HBB', *r) for r in runs), struct.pack('<H', len(shapes))]
    for kind, w, rings in shapes:
        b.append(struct.pack('<BBH', kind, w, len(rings)))
        for r in rings: b.append(struct.pack('<H', len(r)) + r.tobytes())
    return key, gzip.compress(b''.join(b), 9, mtime=0), swap, area


def main():
    keys = json.load(open(os.path.join(DATA, 'meta.json')))['sector']['bm']
    if AT: keys = [k for k in keys if k in AT]
    out = os.path.join(DATA, 'cover')
    if WRITE and not AT and os.path.isdir(out):
        for f in os.listdir(out): os.remove(os.path.join(out, f))
    if WRITE: os.makedirs(out, exist_ok=True)
    files, total, swap, area = [], 0, np.zeros((5, 5), int), np.zeros(6)
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 3)), initializer=start) as ex:
        for got in ex.map(square, keys, chunksize=4):
            if not got: continue
            key, z, sw, ar = got
            files.append(key); total += len(z); swap += sw; area += ar
            if WRITE: open(os.path.join(out, f'{key}.bin'), 'wb').write(z)
    print('squares', len(files), total // 1024, 'KB; hectares: left to the photo, gravel, earth, stones, lawns of the hand-made places and under houses, tarmac under houses', (area / 1e4).round(1))
    print('metres changed, from (rows) grass, paved, gravel, dirt, water, in hectares:\n', (swap / 1e4).round(1))


if __name__ == '__main__': main()
