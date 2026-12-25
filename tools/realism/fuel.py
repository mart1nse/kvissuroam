#!/usr/bin/env python3
"""Fuel stations dressed in their brand's look (Martin, 2 Dec 2026: "add that dressing to all tallinn gas stations",
then "the same for tartu too").

Usage:  CITY=tallinn python3 tools/realism/fuel.py      (or CITY=tartu, the default)

Reads the fuel pylons signs.py placed (public/data[/tln]/signs.json and the suburbs' sv/*.json: kind 1, styles 7 Circle K, 8 Neste, 9 Olerex,
10 Alexela, 11 Terminal; OpenStreetMap's amenity=fuel), the map's roofed areas (the Land Board's LOD1 "katusealused",
baked as dark grey slabs) and its buildings, and writes public/data[/tln]/fuel.json:
  brands: ['circlek', 'neste', 'olerex', 'alexela', 'terminal']
  st: [{ b: brand, p: [x, z, yaw (deg)] the pylon by the road,
         c: [cx, cz, len, wid, yaw (rad), y0, y1] or absent: the canopy's slab (len along the local x axis, which is
            (cos yaw, -sin yaw)), its underside and top,
         s: { y: band top, w: [[ax, az, bx, bz, nx, nz], ...] } or absent: the shop's walls (outward normals) }]
src/world/fuel.js builds the kit at each on approach, and signs.js leaves out the plain pylon of a dressed station.
Stations already dressed by hand are left out (HAND below). A station near a race line (the Pirita-Kose lap and the
velodrome by 900 m, the Audru circuit too since its laps keep what they load as Pirita's do, 9 Dec 2026; the other
lines by 300 m) is marked `lap: 1`: fuel.js builds it only while no lap or race runs and
keeps it while lapping (Martin, 2 Dec 2026: "you can modify pirita ones as well, just with no cost").
Run it again after signs.py.
"""
import glob, json, math, os, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import MultiPoint, Point

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world

ROOT = world.ROOT
TALLINN = world.CITY == 'tallinn'
S, G0 = world.S, world.G0
BRANDS = ['circlek', 'neste', 'olerex', 'alexela', 'terminal', 'teboil', 'abc', 'st1', 'closed'] + (['virsi', 'viada', 'kool', 'straujupite'] if world.CITY == 'riga' else [])   # styles 7..11, 30, 31, 69, 70, Riga's 89..92 in src/world/signs.js
STYLE_B = {7: 0, 8: 1, 9: 2, 10: 3, 11: 4, 30: 5, 31: 6, 69: 7, 70: 8, **({89: 9, 90: 10, 91: 11, 92: 12} if world.CITY == 'riga' else {})}
CARPORT = (70, 70, 74)

# dressed by hand already (their own canopies, pumps and pylons): [x, z] of the station
HAND = {
    'rapla': [],
    'hameenlinna': [],
    'helsinki': [],
    'riga': [],
    'parnu': [
        [152.79, 839.45],      # Olerex Papsaare, Haapsalu mnt 45 (prn/papsaare.js)
        [387.07, 894.15],      # Circle K Papsaare, Haapsalu mnt 43a (prn/papsaare.js)
    ],
    'tallinn': [
        [-5317.5, 2138.5],     # Circle K, Põhja pst (linnahallaround.js)
        [-11288.5, 4478.5],    # Circle K, Haabersti (haabersti.js)
        [-2028.3, 6611.1],     # Circle K Peetri (peetrinorth.js)
        [-1663.9, 6908.2],     # Olerex Peetri (peetrisouth.js)
        [-1864.0, 6860.0],     # Neste by Peetri Selver (peetriselver.js)
        [-1140.5, 66.9],       # Neste by Pirita Selver (selver.js)
    ],
    'tartu': [
        [1763.2, 2629.0],      # Circle K, Narva mnt (narva2.js)
        [1649.8, 2351.8],      # Neste, Narva mnt (narva3.js)
        [566.5, 819.1],        # Olerex Aruküla tee (arukula.js)
        [559.9, -83.8],        # Circle K by road 3 (astelpaju.js)
        [-1122.0, 5147.4],     # Circle K Lääneringtee 31 (lounakeskus2.js)
        [-930.0, 5466.0],      # Alexela Lääneringtee 41 (lounakeskus3.js)
        [1977.0, 3155.0],      # Circle K Turu 6 (turu.js)
        [2887.0, -291.0],      # Terminal Nõlvakaare 2 (raadi4.js)
        [6135.0, -4810.0],     # Olerex Aovere (aovere2.js)
    ],
}
LINES = {'riga': [('bikernieki.json', 300)], 'hameenlinna': [], 'helsinki': [('thunder.json', 300)], 'rapla': [('rapla.json', 300)], 'parnu': [('audru.json', 900)], 'tallinn': [('pirita.json', 900)], 'tartu': [('track.json', 300), ('raadi.json', 300)]}


def line_pts():
    out = []
    for f, r in LINES[world.CITY]:
        d = json.load(open(os.path.join(ROOT, 'src', 'race', f)))
        out.append((np.array(d['pts'], float), r))
    return out


# (a city whose roofs on posts are houses like the others gives them itself, tools/riga/shops.py: [[[x, y, z], ...], ...] each roof's corners, its underside's and its top's)
GIVEN = json.load(open(os.environ['FUEL_ROOFS'])) if os.environ.get('FUEL_ROOFS') else None
cache = {}
def roofs(sx, sz):
    """The map's roofed areas (dark grey slabs) of one square: [(points (n, 3), ...)]"""
    if (sx, sz) in cache: return cache[(sx, sz)]
    out = []
    if GIVEN is not None:
        cache[(sx, sz)] = out = [np.array(p) for p in GIVEN if (sx, sz) == (int((p[0][0] - G0) // S), int((p[0][2] - G0) // S))]
        return out
    try:
        H, pq, nq, cq, kind, base = world.read_sector(sx, sz)
    except FileNotFoundError:
        cache[(sx, sz)] = out
        return out
    x0s, z0s = G0 + sx * S, G0 + sz * S
    P = np.stack([pq[:, 0] * 0.05 + x0s, pq[:, 1] * 0.01, pq[:, 2] * 0.05 + z0s], 1)
    col = (cq[:, 0] == CARPORT[0]) & (cq[:, 1] == CARPORT[1]) & (cq[:, 2] == CARPORT[2])
    for b in np.unique(base[::3][col[::3]]):
        m0 = np.flatnonzero((base == b) & col)
        m0 = m0[: len(m0) // 3 * 3]
        if len(m0) < 12: continue
        _, inv = np.unique(pq[m0], axis=0, return_inverse=True)
        inv = inv.reshape(-1, 3)
        g = coo_matrix((np.ones(len(inv) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(inv.max() + 1,) * 2)
        nc, lab = connected_components(g, directed=False)
        tl = lab[inv[:, 0]]
        for c in range(nc):
            sel = m0.reshape(-1, 3)[tl == c].ravel()
            if len(sel) < 12: continue
            out.append(P[sel])
    cache[(sx, sz)] = out
    return out


bcache = {}
def houses(sx, sz):
    if (sx, sz) not in bcache:
        try: bcache[(sx, sz)] = world.buildings(sx, sz)[0]
        except FileNotFoundError: bcache[(sx, sz)] = []
    return bcache[(sx, sz)]


def around(x, z, fn):
    sx, sz = int((x - G0) // S), int((z - G0) // S)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            yield from fn(sx + dx, sz + dz)


def main():
    sg = json.load(open(os.path.join(world.DATA, 'signs.json')))
    st = sg.get('stride', 9)
    pyl = []
    lists = list(sg['sectors'].values())
    # (Tallinn's suburbs ring: the squares that bring their own signs, sv/{sx}_{sz}.json)
    for f in sorted(glob.glob(os.path.join(world.DATA, 'sv', '*.json'))):
        own = json.load(open(f)).get('signs')
        if own: lists.append(own['list'])
    for a in lists:
        for i in range(0, len(a), st):
            if a[i] == 1 and a[i + 8] in STYLE_B:
                pyl.append((a[i + 1], a[i + 3], a[i + 4], STYLE_B[a[i + 8]]))
    lines = line_pts()
    hand = np.array(HAND[world.CITY], float)
    out, used, skipped = [], [], {'hand': 0, 'race': 0, 'twice': 0}
    for x, z, yaw, b in sorted(pyl):
        if any(math.hypot(x - u[0], z - u[1]) < 35 for u in used): skipped['twice'] += 1; continue
        if len(hand) and np.hypot(hand[:, 0] - x, hand[:, 1] - z).min() < 90: skipped['hand'] += 1; continue
        lap = any(np.hypot(L[:, 0] - x, L[:, 1] - z).min() < r for L, r in lines)
        used.append((x, z))
        e = {'b': b, 'p': [round(x, 2), round(z, 2), round(yaw, 1)]}
        if lap: e['lap'] = 1; skipped['race'] += 1
        # the canopy: the nearest roofed area of a forecourt's size
        best = None
        for P in around(x, z, roofs):
            r = MultiPoint([(q[0], q[2]) for q in P]).minimum_rotated_rectangle
            if r.geom_type != 'Polygon' or not 40 <= r.area <= 1100: continue
            d = r.distance(Point(x, z))
            if d > 40: continue
            if best is None or d < best[0]: best = (d, r, P)
        canopy = None
        if best:
            _, r, P = best
            c = list(r.exterior.coords)[:4]
            e1 = (c[1][0] - c[0][0], c[1][1] - c[0][1]); e2 = (c[2][0] - c[1][0], c[2][1] - c[1][1])
            if math.hypot(*e2) > math.hypot(*e1): e1, e2 = e2, e1
            L, W = math.hypot(*e1), math.hypot(*e2)
            cx, cz = r.centroid.x, r.centroid.y
            yawc = math.atan2(-e1[1], e1[0])
            e['c'] = [round(cx, 2), round(cz, 2), round(L, 2), round(W, 2), round(yawc, 4), round(float(P[:, 1].min()), 2), round(float(P[:, 1].max()), 2)]
            canopy = r
        # the shop: the nearest low building of a kiosk's to a small store's size
        ref = (canopy.centroid.x, canopy.centroid.y) if canopy else (x, z)
        shop = None
        for B in around(*ref, houses):
            if not (2.4 <= B['h'] <= 7.5 and 20 <= B['area'] <= 450): continue
            if max(math.hypot(w[2] - w[0], w[3] - w[1]) for w in B['walls']) > 32: continue      # (a warehouse, a long block)
            fp = MultiPoint([(w[0], w[1]) for w in B['walls']] + [(w[2], w[3]) for w in B['walls']]).convex_hull
            if canopy is not None and fp.intersection(canopy).area > 0.3 * min(fp.area, canopy.area): continue
            d = fp.distance(Point(*ref))
            if d > 18: continue
            if shop is None or d < shop[0]: shop = (d, B)
        if shop:
            B = shop[1]
            Wb = B['walls']
            top = B['base'] + min(B['eaves'], B['h'])
            ws = [[round(float(w[0]), 2), round(float(w[1]), 2), round(float(w[2]), 2), round(float(w[3]), 2), round(float(w[4]), 3), round(float(w[5]), 3)]
                  for w in Wb if math.hypot(w[2] - w[0], w[3] - w[1]) > 2.0 and B['base'] + w[6] >= top - 0.6]
            if ws: e['s'] = {'y': round(float(top), 2), 'w': ws[:24]}
        out.append(e)
    path = os.path.join(world.DATA, 'fuel.json')
    json.dump({'brands': BRANDS, 'st': out}, open(path, 'w'), separators=(',', ':'))
    n_c = sum(1 for e in out if 'c' in e); n_s = sum(1 for e in out if 's' in e)
    print(f'{world.CITY}: {len(out)} stations ({n_c} with a canopy, {n_s} with a shop), left out {skipped} (race: kept, marked lap); {os.path.getsize(path)} bytes')


if __name__ == '__main__':
    main()
