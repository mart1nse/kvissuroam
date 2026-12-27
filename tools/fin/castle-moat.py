#!/usr/bin/env python3
"""The moat round Häme Castle, with water in it (27 Dec 2026).

Martin, with a picture from the air: "around häme castle, there should be water in the trench around it and bridges over it?" The bake had the trench as the laser
flight has it, a grassy hollow on nodes 2 m apart, 4.5 m wide at the water, and none of the water: the national map keeps it as a pond of its own.

- WATER is that map's outline (Topographic Database, National Land Survey of Finland, CC BY 4.0), in the game's metres: first the castle's bank from the lake in the
  north west round to the lake in the east, then the outer one back. It joins the lake at both ends and stands at the lake's height.
- The ground is LEFT WHOLE over the trench in the map square, as high as its banks (nodes 2 m apart, a phone's drawing 4 m, make no wall and would have drawn the banks
  down for metres to each side), and what is dug out of it is src/world/hml/moat.json, which the game (src/world/hml/moat.js) and the stones' recipe
  (tools/hel/blender/linnanvalli.py) both read: `cut`, quads a little wider than the water, down to `bed`, and `edge`, their outline, where the stone walls stand. What a wheel
  is on there is water, and no tree stands in it.
- vectors.json: the water, and BRIDGES: seven, each from solid ground to solid ground, their tops off the laser flight. What they look like is the recipe's.

    python3 tools/fin/castle-moat.py [check]          (a few seconds; it may run again as often as one likes)

After any bake of square 4_1 or 5_1 or of the bridges, then the recipe."""
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
OUT = os.path.join(ROOT, 'src/world/hml/moat.json')
check = 'check' in sys.argv
WATER = [
    (2228.34, -30.8), (2190.49, 39.21), (2196.74, 51.33), (2174.07, 74.22), (2161.69, 67.58), (2115.03, 92), (2113.97, 95.96), (2115.42, 98.26),
    (2119.11, 101.65), (2134.88, 111.81), (2178.43, 141.36), (2182.56, 149.2), (2208.83, 216.21), (2213.03, 219.17), (2216.79, 217.69),
    (2226.25, 214.49), (2235.75, 211.28), (2248.62, 247.61), (2251.8, 248.29), (2254.53, 246.99), (2298.1, 211.58), (2306.49, 208.19),
    (2362.02, 207.84), (2364.02, 206.59), (2364.18, 203.76), (2352.65, 171.54), (2343.61, 174.54), (2342.48, 168.47), (2384.15, 153.66),
    (2387.25, 159.2), (2382.89, 160.53), (2356.65, 169.12), (2369.04, 204.42), (2367.91, 208.09), (2365.25, 211.65), (2362.18, 212.78),
    (2361.06, 213.2), (2347.28, 214.01), (2305.4, 215.65), (2304.25, 216.42), (2301.68, 218.16), (2260.15, 251.31), (2253.82, 253.52),
    (2250.11, 253.41), (2246.59, 252.28), (2244.65, 249.02), (2241.02, 239.16), (2232.53, 216.57), (2225.71, 219.62), (2214.86, 223.59),
    (2210.11, 221.85), (2205.63, 218.37), (2179.17, 150.7), (2172.04, 143.42), (2112.99, 101.68), (2110.43, 97.31), (2110.05, 93.16),
    (2114.01, 87.53), (2177.83, 55.92), (2180.28, 51.72), (2225.1, -31.84), (2228.34, -30.8),]
INNER = 29                              # how many of its points are the castle's bank
LEVEL, BED = -20.02, -21.3
SET = (0.9, 0.5)                        # m from the water's edge to the top of the stones: the castle's side, the outer
TOP = (-17.9, -18.9)                    # how high they stand where the ground goes on higher
REACH = 3.2                             # m from there to where the map's own ground is whole again
# name, half width, its middle line with the top's height (x, z, y), off the laser flight; it is laid smooth through these
BRIDGES = [
    ('Linnan rantasilta', 1.8, [(2214.1, -27.9, None), (2221.3, -24.4, -17.6), (2229.4, -20.5, None)]),
    ('Linnan pitkä silta', 2.2, [(2170.8, 47.0, None), (2181.0, 57.2, -14.35), (2190.7, 67.0, None)]),
    ('Linnan itäsilta', 1.8, [(2382.1, 165.6, None), (2379.0, 158.7, -18.25), (2375.6, 151.2, None)]),
    ('Linnan eteläsilta', 2.2, [(2301.2, 206.4, None), (2303.6, 215.4, -17.35), (2305.7, 223.7, None)]),
    ('Vankilan kivisilta', 2.3, [(2170.6, 150.9, None), (2177.9, 146.2, -16.72), (2185.4, 141.5, None)]),
    ('Vallin kävelysilta', 1.4, [(2229.8, 222.6, None), (2237.4, 219.8, -17.5), (2244.8, 217.2, None)]),
    ('Pihan kivisilta', 2.1, [(2342.8, 179.2, None), (2355.2, 174.7, -17.72), (2367.0, 170.4, None)]),
]
OLD = {'silta'}                         # (the bake's own over the moat, by their places)


def main():
    meta = json.load(open(f'{HML}/meta.json')); G0, SIZE, Q, OFF = meta['sector']['grid0'], meta['sector']['size'], meta['height']['scale'], meta['height']['offset']
    V = json.load(open(f'{HML}/vectors.json')); squares = {}
    for sq in ((4, 1), (5, 1), (4, 0)):
        raw = bytearray(gzip.decompress(open(f'{HML}/sec/{sq[0]}_{sq[1]}.kvs', 'rb').read())); hn, sn = struct.unpack('<2I', raw[4:12])
        squares[sq] = dict(raw=raw, H=np.frombuffer(raw, '<u2', hn * hn, 32).reshape(hn, hn) * Q + OFF, S=np.frombuffer(raw, 'u1', sn * sn, 32 + hn * hn * 2).reshape(sn, sn).copy())
    res, cell = SIZE / (hn - 1), SIZE / sn

    def height(x, z):
        s = squares.get((int((x - G0) // SIZE), int((z - G0) // SIZE)))
        if s is None: raise SystemExit(f'({x}, {z}) lies in a square that is not read')
        u, v = ((x - G0) % SIZE) / res, ((z - G0) % SIZE) / res; i, j = int(u), int(v); H = s['H']; u -= i; v -= j
        return float((H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v)

    # ---- the water and what is cut out for it and its walls
    ring = Polygon(WATER); assert ring.is_valid
    inner, outer = LineString(WATER[:INNER]), LineString(WATER[INNER:])
    ends = [LineString([WATER[INNER - 1], WATER[INNER]]), LineString([WATER[-1], WATER[0]])]
    lake = unary_union([Polygon(p['outer']).buffer(0) for w in V['water'] if len(w['polys'][0]['outer']) > 1500 and abs(w['level'] - LEVEL) < 0.01 for p in w['polys']])
    dug = unary_union([ring, inner.buffer(SET[0], join_style='mitre', cap_style='flat'), outer.buffer(SET[1], join_style='mitre', cap_style='flat')]).buffer(0)
    dug = Polygon(dug.exterior).simplify(0.06); P = list(dug.exterior.coords)[:-1]
    if not dug.exterior.is_ccw: P = P[::-1]
    side = lambda p: 2 if min(e.distance(p) for e in ends) < 0.4 and lake.distance(p) < 1.2 else 0 if inner.distance(p) - SET[0] < outer.distance(p) - SET[1] else 1

    def beside(x, z, line, set_, top):                   # how high the bank stands at one side of the trench, seen from a point in it or near it
        q = line.interpolate(line.project(Point(x, z))); mx, mz = ring_way(q); y = height(q.x + mx * (set_ + REACH), q.y + mz * (set_ + REACH))
        return min(top, y)

    def ring_way(q):                                     # from the water's edge straight away from the water
        t = [ring.exterior.interpolate((ring.exterior.project(q) + d) % ring.exterior.length) for d in (-0.6, 0.6)]; dx, dz = t[1].x - t[0].x, t[1].y - t[0].y; l = math.hypot(dx, dz) or 1
        n = (dz / l, -dx / l); return (-n[0], -n[1]) if ring.contains(Point(q.x + n[0] * 0.2, q.y + n[1] * 0.2)) else n

    edge = [[round(v, 3) for v in (*a, *b)] + [side(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))] for a, b in zip(P, P[1:] + P[:1])]

    # the cut in quads: triangles, two and two where they make a convex one
    tri = [t for t in ears(P)]; quads = []; used = set()
    for i, t in enumerate(tri):
        if i in used: continue
        best = None
        for j in range(i + 1, len(tri)):
            if j in used: continue
            com = [p for p in t if p in tri[j]]
            if len(com) != 2: continue
            a = next(p for p in t if p not in com); b = next(p for p in tri[j] if p not in com); q = [a, com[0], b, com[1]]
            if convex(q): best = (j, q); break
        if best: used.add(best[0]); quads.append(best[1])
        else: a, b, c = t; quads.append([a, b, ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), c])
    area = sum(Polygon(q).area for q in quads); assert abs(area - dug.area) < 0.5, (area, dug.area)

    # ---- the squares: heights, what a wheel is on, trees
    said = []
    for (sx, sz), s in squares.items():
        ox, oz = G0 + sx * SIZE, G0 + sz * SIZE; nx, nz = np.meshgrid(ox + np.arange(hn) * res, oz + np.arange(hn) * res); H = s['H'].copy()
        cx, cz = np.meshgrid(ox + (np.arange(sn) + 0.5) * cell, oz + (np.arange(sn) + 0.5) * cell); S = s['S']; wet = contains_xy(dug, cx, cz); n = int((S[wet] != 4).sum())
        if n:                                            # (a second run finds its own ground there and leaves it)
            for j, i in zip(*np.nonzero(contains_xy(dug.buffer(REACH), nx, nz))):
                x, z = float(nx[j, i]), float(nz[j, i]); p = Point(x, z)
                if lake.contains(p): continue
                di, do = inner.distance(p) - SET[0], outer.distance(p) - SET[1]
                if dug.contains(p): di, do = max(di, 0) + 0.01, max(do, 0) + 0.01; H[j, i] = (beside(x, z, inner, SET[0], TOP[0]) * do + beside(x, z, outer, SET[1], TOP[1]) * di) / (di + do); continue
                k = 0 if di < do else 1; d = dug.exterior.distance(p); y = beside(x, z, (inner, outer)[k], SET[k], TOP[k]); H[j, i] = max(H[j, i], y)
            S[wet] = 4
        verge = contains_xy(outer.buffer(SET[1] + 2.2), cx, cz) & ~contains_xy(dug, cx, cz) & ~contains_xy(unary_union([LineString([p[:2] for p in b[2]]).buffer(b[1] + 1.6, cap_style='flat') for b in BRIDGES]), cx, cz)
        g = int(((S != 0) & (S != 4) & verge).sum()); S[verge & (S != 4)] = 0          # (a strip of grass between the street and the water, the rail in it)
        new = np.clip(np.round((H - OFF) / Q), 0, 65535).astype('<u2'); old = np.round((s['H'] - OFF) / Q).astype('<u2')
        said.append(f'{sx}_{sz}: {int((new != old).sum())} nodes, {n} m2 of water, {g} m2 of verge')
        if check or (not (new != old).any() and not n and not g): continue
        raw = s['raw']; raw[32:32 + hn * hn * 2] = new.tobytes(); raw[32 + hn * hn * 2:32 + hn * hn * 2 + sn * sn] = S.tobytes()
        open(f'{HML}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(bytes(raw), 9, mtime=0)); s['H'] = new * Q + OFF

    # ---- the water and the bridges
    V['water'] = [w for w in V['water'] if not w.get('moat')] + [dict(level=LEVEL, river=False, moat=1, polys=[dict(outer=[list(p) for p in WATER], holes=[])])]
    names = {b[0] for b in BRIDGES}; over = dug.buffer(1)
    gone = [d for d in V['decks'] if d.get('n') in names or (d.get('n') in OLD and LineString([p[:2] for p in d['pts']]).intersects(over))]
    V['decks'] = [d for d in V['decks'] if not any(d is g for g in gone)]
    lines = [LineString([p[:2] for p in d['pts']]) for d in gone]
    V['roads'] = [r for r in V['roads'] if not (r.get('e') == 1 and (r.get('moat') or any(LineString(r['pts']).hausdorff_distance(l) < 1.0 for l in lines)))]
    for name, hw, pts in BRIDGES:
        L = LineString([p[:2] for p in pts]); y = [height(p[0], p[1]) if p[2] is None else p[2] for p in pts]; S_ = [0, L.project(Point(pts[1][:2])), L.length]
        n = max(6, round(L.length / 1.9)); row = []
        for i in range(n + 1):
            t = L.length * i / n; q = L.interpolate(t); a, m, b = y; u = t / L.length; um = S_[1] / S_[2]
            c = (m - a - (b - a) * um) / (um * (um - 1)); v = a + (b - a) * u + c * u * (u - 1)              # (one even bow through the three heights)
            row.append([round(q.x, 2), round(q.y, 2), round(v, 2), round(v, 2)])
        V['decks'].append(dict(k=1, hw=hw, pts=row, rs=[3] * len(row), b='girder', n=name, land=1))
        V['roads'].append(dict(name='', type='Muu tee', w=round(2 * hw - 0.8, 1), e=1, moat=1, pts=[[round(q[0], 1), round(q[1], 1)] for q in (row[0], row[-1])]))
        d = [dug.distance(Point(row[i][:2])) for i in (0, -1)]
        print(f' {name}: {L.length:.1f} m, y {row[0][2]} .. {max(r[2] for r in row)} .. {row[-1][2]}, its ends {d[0]:.1f} and {d[1]:.1f} m past the cut, {len(gone)} old')
    print(' ' + '; '.join(said)); print(f' water {ring.area:.0f} m2, cut in {len(quads)} quads, {len(edge)} sides')
    if check: return
    json.dump(V, open(f'{HML}/vectors.json', 'w'), separators=(',', ':'), ensure_ascii=True)
    r2 = lambda p: [round(v, 3) for v in p]
    rows = lambda L: '[\n' + ',\n'.join('  ' + json.dumps(q, separators=(',', ':')) for q in L) + ']'
    with open(OUT, 'w') as fh: fh.write(f'{{"level": {LEVEL}, "bed": {BED}, \n "ring": {json.dumps([list(map(float, p)) for p in WATER], separators=(",", ":"))},\n "cut": {rows([[v for p in q for v in r2(p)] for q in quads])},\n "edge": {rows(edge)}}}\n')


def convex(q):
    s = [(q[(i + 1) % 4][0] - q[i][0]) * (q[(i + 2) % 4][1] - q[(i + 1) % 4][1]) - (q[(i + 1) % 4][1] - q[i][1]) * (q[(i + 2) % 4][0] - q[(i + 1) % 4][0]) for i in range(4)]
    return min(s) > 0.05 or max(s) < -0.05


def ears(P):
    """An outline's triangles, the best shaped ear first."""
    P = list(P); out = []
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(P) > 3:
        best = None
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; t = turn(a, b, c)
            if t <= 1e-9 or any(turn(a, b, p) >= 0 and turn(b, c, p) >= 0 and turn(c, a, p) >= 0 for p in P if p not in (a, b, c)): continue
            l = max(math.dist(a, b), math.dist(b, c), math.dist(c, a)); q = t / l / l
            if best is None or q > best[0]: best = (q, i, (a, b, c))
        out.append(best[2]); P.pop(best[1])
    return out + [tuple(P)]


main()
