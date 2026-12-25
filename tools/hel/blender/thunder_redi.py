"""Kalasatama's shopping block beside the lap and the houses over it (tools/hel/blender/blocks.py), after street photographs of 2024: a foot of pale stone,
copper-red sheet above it, bodies of pale green sheet stepping out under the white towers, the shops' lit names on its corners; and north of it the
white stone office with its windows set to and fro. Two places: `thunderredi`, `thunderkesko`.

    /tmp/bv/bin/python tools/hel/blender/thunder_redi.py
"""
import json
import math
import os
import random

from shapely.geometry import LineString, Point

import hel
import thunder_things as things
from blocks import C, DARK, STEEL, WHITE, Block, Fr, Kit, M, Polygon, Site, box, dim, finish, flag, orient, unary_union

RED, DEEP, GREEN, STONE = 0xa35a43, 0x6f4039, 0x97c0ae, 0xc6bcad


def crown(B, h=3.4, col=0xdfe3e6):
    """The white frame round a tower's roof."""
    k = B.k; c = list(orient(B.poly.buffer(0.5, join_style=2), 1).exterior.coords)
    for a, b in zip(c, c[1:]):
        L = math.dist(a, b)
        if L < 0.5: continue
        n = max(1, round(L / 3.2)); q = lambda t, y: (*B.S.uv((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)), y)
        for y in (B.top + h, B.top + h * 0.45): k.bar('metal', q(0, y), q(1, y), 0.3, 0.22, col)
        for i in range(n): k.bar('metal', q(i / n, B.top - 0.2), q(i / n, B.top + h), 0.2, 0.2, col, skip='az')


def tower(B, y0, seed, row=3.15, square=(), col=0xeef0f0, foot=4.6):
    """A white tower: a storey a row, its glass in a band cut by posts of uneven width; the sides in `square` have windows one by one."""
    r = random.Random(seed); n = int((B.top - y0 - foot - 0.8) / row)
    for w in B.sides(y0=y0, shortest=0.8):
        if w.L < 4: w.face('panels', w.poly, col); continue
        fine = w.seen(150)
        if any(w.looks(q) for q in square):
            w.wall('panels', col, w.grid(y0 + foot, n, row, 3.3, 2.0, 1.65, 0.75, 1.2), depth=0.18, frame=None, lo=0x8295ab, hi=0xb9c8d6, cell=2.2); w.pane(2.2, w.L * 0.45, y0 + 1.5, y0 + 2.8, 0.03, 1, None, lo=0x5f7285, hi=0x9fb0bf, cell=2.6); continue
        w.face('panels', w.zone(y0, y0 + foot + 0.5), w.tone(col, 1.0)); w.pane(w.L * 0.1, w.L * 0.62, y0 + 1.7, y0 + 2.9, 0.03, 1, None, lo=0x5f7285, hi=0x9fb0bf, cell=3.0)
        for j in range(n):
            y = y0 + foot + 0.5 + j * row; w.pane(0, w.L, y, min(B.top, y + row), -0.12, j + seed, None, cell=3.4 if fine else 6.5, lo=0x7288a0, hi=0xaebfd0)
            w.line(y + row - 0.72, 0.72, 0.1, col, 'plaster') if fine else w.face('plaster', box(0, y + row - 0.72, w.L, y + row), col, 0.05)
            s = r.uniform(0.0, 1.6)
            while s < w.L - 0.3:
                d = r.choice((0.45, 0.5, 0.6, 1.3)) if fine else 0.9; w.face('plaster', box(s, y, min(w.L, s + d), y + row - 0.7), col, 0.06); s += d + r.choice((2.2, 3.1, 3.1, 4.6)) * (1.0 if fine else 1.7)
        for s in (0.3, w.L - 0.3): w.box('plaster', s - 0.3, s + 0.3, 0, 0.1, y0 + foot, B.top, col, 'b')
        w.face('plaster', w.zone(y0 + foot + 0.5 + n * row), col, 0.05)
    B.roof(0x8d8c8c); crown(B)


def sheet(w, y0, y1, col, step=0.42, o=0.0):
    """Corrugated sheet lying level, its ribs from near only."""
    w.face('metal', w.zone(y0, y1), w.tone(col, 0.96), o)
    if w.seen(70): [w.f.face('metal', [w.P(0, o + 0.02, y), w.P(w.L, o + 0.02, y), w.P(w.L, o + 0.02, y + step * 0.32), w.P(0, o + 0.02, y + step * 0.32)], dim(col, 0.8), w.N) for y in [y0 + step * (i + 0.5) for i in range(int((y1 - y0) / step))]]


def names(w, s, y, list_, col=0xf4e9e2):
    """Lit names one under another: [(text, height, colour)...], y the top one's foot."""
    for t, h, c in list_: w.sign(s, y, t, h, c, depth=0.12, o=0.1); y -= h + 0.85


WAY = []                                                             # (the motorway's way through the block, from side to side)


def through(S, k, f, B):
    """Itäväylä goes through the block on its bridge, 12 to 14 m up, under the block's roof (24 Dec 2026: it ended at the block's wall): the block's sides
    without it, and its way through: pale panels with a line of light, a dark ceiling, a lintel over each mouth, a floor between the two bridges."""
    D = [d for d in json.load(open(os.path.join(hel.ROOT, 'public', 'data', 'hel', 'vectors.json')))['decks'] if d['n'].startswith('Itäväyl') and any(1780 < p[0] < 2060 and 7990 < p[1] < 8110 for p in d['pts'])]
    U = unary_union([LineString([p[:2] for p in d['pts']]).buffer(max(d.get('ws') or [d['hw']]) + 0.9, cap_style=2) for d in D]).buffer(2.0, join_style=2).buffer(-2.0, join_style=2); WAY.append(U.simplify(0.3)); way = WAY[0].intersection(Polygon(B.poly.exterior))
    way = max(getattr(way, 'geoms', [way]), key=lambda g: g.area); rest = B.poly.difference(WAY[0].buffer(0.01)); out = []; low, roof = 10.7, B.top - 0.75
    for p in getattr(rest, 'geoms', [rest]):
        if p.area < 40: continue
        for w in Block(S, k, f, poly=p, y0=B.y0, top=B.top).sides():
            if B.poly.exterior.distance(Point(*w.mid)) > 0.4 and WAY[0].distance(Point(*w.mid)) < 0.5:
                w.face('concrete', w.zone(low, B.top), 0xb9b6ae); w.box('metal', 0, w.L, 0, 0.1, low + 1.9, low + 2.5, 0x8d9094, ''); w.box('metal', 0, w.L, 0, 0.12, roof - 1.0, roof - 0.62, 0x4a4f56, '')
                n = max(1, round(w.L / 8))
                for i in range(n): a = (i + 0.2) / n * w.L; w.f.face('metal', [w.P(a, 0.14, roof - 0.92), w.P(a + w.L / n * 0.6, 0.14, roof - 0.92), w.P(a + w.L / n * 0.6, 0.14, roof - 0.7), w.P(a, 0.14, roof - 0.7)], 0xffe6b8, w.N, lit=True)
            else: out.append(w)
    for y0, y1, col in ((B.y0, low, 0x8f8a82), (roof, B.top, DEEP)):              # (under the bridges and over them: the block's own walls)
        for w in Block(S, k, f, poly=way, y0=y0, top=y1).sides():
            if B.poly.exterior.distance(Point(*w.mid)) < 0.4: w.face('concrete' if y0 < roof else 'metal', w.poly, w.tone(col))
    B.roof(0x5a5854, y=low, poly=way)
    for c in C.traps(way): k.face('concrete', [(*S.uv(p), roof) for p in c], 0x5b5a5a, (0, 0, -1))
    c = list(way.minimum_rotated_rectangle.exterior.coords); a, b = max(zip(c, c[1:]), key=lambda q: math.dist(*q)); t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); L = math.dist(a, b)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); mid = way.centroid; m = max(1, round(L / 24))
    for i in range(-1, m + 1):                                       # (free for a car on the bridges; under them the block is as solid as it was)
        s = (i + 0.5) / m * L; q = way.minimum_rotated_rectangle.centroid; x, z = q.x + u[0] * (s - L / 2), q.y + u[1] * (s - L / 2); n = (-u[1], u[0])
        cut = WAY[0].intersection(LineString([(x - n[0] * 40, z - n[1] * 40), (x + n[0] * 40, z + n[1] * 40)])); g = max(getattr(cut, 'geoms', [cut]), key=lambda h: h.length)
        x, z = g.centroid.x, g.centroid.y; S.free(x, z, t, L / m / 2 + 0.5, g.length / 2 + 0.6)
        if 0 <= i < m: S.solid(x, z, t, L / m / 2 + 0.2, g.length / 2 - 0.2, low)
    return out


def mall():
    S = Site('thunderredi', (1935.0, 8045.0), 3.0); k, f = Kit(S.y0), Kit(S.y0, seed=5); B = Block(S, k, f, 223, 1860, 8050, r=130, simp=0.8); r = random.Random(9); sides = through(S, k, f, B)
    for w in sides:
        near = w.seen(75) and w.L > 5; g = w.g; low = g + 5.0
        w.face('ashlar', w.zone(w.y0, low), w.tone(STONE))
        if not near:
            sheet(w, low, B.top, RED if w.looks(-166, 60) or w.looks(121, 30) else 0x8f7d74)
            if w.L > 8: [w.pane(a, a + 1.2, low + 3.5 + (i % 3) * 2.6, low + 5.7 + (i % 3) * 2.6, 0.03, i, None, lo=0x5f7285, hi=0x9fb0bf) for i, a in enumerate([3 + 7.5 * i for i in range(int((w.L - 4) / 7.5))])]
            continue
        sheet(w, low, B.top, RED); s = 1.4; i = 0
        while s < w.L - 3.4:                                         # (along the pavement: glass, doors of plain steel, louvres, stone between)
            t = i % 4; d = (4.6, 1.9, 2.4, 1.2)[t]; d = min(d, w.L - 1 - s)
            if t == 0: w.pane(s, s + d, g + 0.35, g + 3.9, 0.03, i, DARK, 3, 2, lo=0x4a5a60, hi=0x8fb0a8, cell=2.4)
            elif t == 1: w.box('metal', s, s + d, 0, 0.05, g - 0.3, g + 2.5, 0xa9a7a3, 'b')
            elif t == 2: w.box('metal', s, s + d, 0, 0.05, g + 1.4, g + 2.7, 0x7d7a77, ''); w.slats(s, s + d, g + 1.4, g + 2.7, 0.07, 7, 0xa09c98)
            else: w.box('metal', s, s + d, 0, 0.06, g + 2.0, g + 3.0, 0xe4e1da, '')
            s += d + (1.6, 1.2, 2.2, 2.8)[t]; i += 1
        w.box('metal', 0, w.L, 0, 0.28, low - 0.12, low + 0.12, DEEP, '')
        for a, y, h in ((0.13, 3.0, 2.6), (0.3, 1.6, 1.7), (0.52, 4.4, 2.8), (0.68, 1.6, 1.8), (0.86, 6.4, 2.6)):
            if w.L > 14: s = a * w.L; w.pane(s, s + 1.15, low + y, low + y + h, 0.04, r.randrange(9), 0x5b3a33, lo=0x4a5a70, hi=0xa5b7c8)
    B.roof(0xbdb3a4); B.coping(DEEP, 0.4, 0.12)
    # the towers, those over the street on their bodies of green sheet
    A = Block(S, k, f, 351, 1848, 8072, simp=0.8); P = orient(A.poly.buffer(1.4, join_style=2), -1)
    for z0, z1, y0 in ((8040, 8060.5, 9.6), (8060.5, 8071, 13.4), (8071, 8100, 17.2)):
        G = Block(S, k, f, poly=P.intersection(box(1800, z0, 1900, z1)).difference(WAY[0]), y0=y0, top=24.0)
        for w in G.sides():
            sheet(w, w.y0, 24.0, GREEN)
            if w.looks(-157) and w.L > 6:
                for i, (a, y, d, h) in enumerate(((0.2, 1.6, 0.8, 3.0), (0.36, 2.0, 0.8, 3.0), (0.62, 0.9, 1.1, 2.6))): w.pane(a * w.L, a * w.L + d, w.y0 + y, w.y0 + y + h, 0.04, i, 0x5c6f6a, lo=0x4a5a70, hi=0xa5b7c8)
                w.box('metal', w.L * 0.45, w.L * 0.86, 0, 0.06, 20.2, 22.6, 0x7f8d8c, ''); w.slats(w.L * 0.45, w.L * 0.86, 20.2, 22.6, 0.08, 10, 0xa5b2b0)
        G.roof(0x9aa8a2); k.face('metal', [(*S.uv(p), y0) for p in list(G.poly.exterior.coords)[:-1]], dim(GREEN, 0.7), (0, 0, -1))
    tower(A, 23.8, 1)
    N = Block(S, k, f, 306, 1872, 7978, simp=0.8); G = Block(S, k, f, poly=N.poly.buffer(1.5, join_style=2).union(box(1858, 7962, 1872, 7986)).convex_hull, y0=9.8, top=24.4)
    for w in G.sides():
        sheet(w, 9.8, 24.4, GREEN)
        if w.L > 12: w.pane(w.L * 0.2, w.L * 0.3, 13.0, 16.2, 0.04, 2, 0x5c6f6a, lo=0x4a5a70, hi=0xa5b7c8); w.pane(w.L * 0.55, w.L * 0.61, 17.0, 20.2, 0.04, 3, 0x5c6f6a, lo=0x4a5a70, hi=0xa5b7c8)
    G.roof(0x9aa8a2); k.face('metal', [(*S.uv(p), 9.8) for p in list(G.poly.exterior.coords)[:-1]], dim(GREEN, 0.7), (0, 0, -1))
    tower(N, 24.2, 2, square=(-162, -67))
    for q, b, x, z in ((3, 321, 1916, 7973), (4, 331, 1966, 7992), (5, 305, 2029, 8021)): T = Block(S, k, f, b, x, z, simp=0.8, r=60); tower(T, 19.6 if b != 305 else T.y0, q)
    # its two corners of names
    W = Block(S, k, f, poly=Polygon([(1831.4, 8084.8), (1827.2, 8101.0), (1839.6, 8108.6), (1846.0, 8090.0)]), y0=5.4, top=27.0)
    for w in W.sides():
        sheet(w, 5.4, 27.0, DEEP)
        if w.looks(-166): w.sign(w.L / 2, 23.0, 'REDI', 2.5, 0xff6a3c, depth=0.25, o=0.15); names(w, w.L * 0.5, 20.6, (('SUPERMARKET', 0.7, 0xf6efe6), ('K-MARKET', 0.7, 0xf6efe6), ('DRESSMANN', 0.6, 0xf3a0a0), ('STADIUM', 0.7, 0xf6efe6), ('CUBUS', 0.7, 0xf6efe6))); w.box('metal', w.L * 0.2, w.L * 0.8, 0, 0.14, 10.0, 14.0, 0x6b6470, ''); names(w, w.L * 0.5, 8.2, (('S-MARKET', 0.8, 0x7fb4ff), ('TOKMANNI', 0.9, 0xff5b52)))
        if w.looks(121): w.sign(w.L / 2, 23.0, 'REDI', 2.5, 0xff6a3c, depth=0.25, o=0.15); w.box('metal', 0.6, w.L - 0.6, 0, 0.5, 27.0, 28.6, 0x6fae98, 'b')
    W.roof(0x8d8c8c)
    for w in sides:
        if w.looks(-76) and w.L > 60:                                 # (north, at the street's corner)
            e = (lambda s: s) if w.at(0)[0] < w.at(w.L)[0] else (lambda s: w.L - s); c = e(7.5)
            w.box('metal', c - 6.6, c + 6.6, 0, 0.1, w.g + 5.1, B.top - 0.3, DEEP, ''); names(w, c, B.top - 3.0, (('H&M', 1.7, 0xff4a4a), ('TOKMANNI', 1.1, 0xff5b52), ('WEEKDAY', 0.7, 0x7fe0d0), ('GIGANTTI', 0.8, 0xf6efe6)))
            w.box('metal', c - 5.6, c + 5.6, 0.1, 0.2, w.g + 5.8, w.g + 8.6, 0x59606e, ''); names(w, c, w.g + 5.9, (('JYSK', 1.0, 0xbfd8ff),))
        if w.looks(-166) and w.near(1860, 7975, 12): e = (lambda s: s) if w.at(0)[1] > w.at(w.L)[1] else (lambda s: w.L - s); c = e(6.5); w.box('metal', c - 6.4, c + 6.4, 0, 0.12, w.g + 5.1, B.top + 1.2, DEEP, ''); w.sign(c, B.top - 2.2, 'REDI', 2.5, 0xff6a3c, depth=0.25, o=0.2)
        if w.looks(-179) and w.L > 10: w.box('glass', 0.8, w.L - 0.8, 0, 0.1, w.g, w.g + 4.4, 0x9a7a55, ''); w.sign(w.L / 2, w.g + 3.2, 'REDI', 1.3, 0xff6a3c, depth=0.2, o=0.2)
    # yellow sheds of punched sheet on both sides of the station
    for x, z, d, a, b in ((1850.2, 7966.0, 104, 15.0, 4.2), (1811.5, 7957.0, 104, 9.0, 4.0)):
        a_, g = math.radians(d), M.ground(x, z); F = Fr(S, (x, z), (math.cos(a_), math.sin(a_)), (-math.sin(a_), math.cos(a_)))
        for (p, q), (u, v), n in (((-a / 2, -b / 2), (a / 2, -b / 2), F.way(0, -1)), ((a / 2, -b / 2), (a / 2, b / 2), F.way(1, 0)), ((a / 2, b / 2), (-a / 2, b / 2), F.way(0, 1)), ((-a / 2, b / 2), (-a / 2, -b / 2), F.way(-1, 0))):
            k.face('concrete', [F.P(p, q, g - 0.5), F.P(u, v, g - 0.5), F.P(u, v, g + 0.7), F.P(p, q, g + 0.7)], 0xb7b3ac, n); k.face('punched', [F.P(p, q, g + 0.7), F.P(u, v, g + 0.7), F.P(u, v, g + 5.0), F.P(p, q, g + 5.0)], 0xffdb26, n); L = math.dist((p, q), (u, v)); m = round(L / 1.25)
            for i in range(m + 1): t = i / m; f.bar('metal', F.P(p + (u - p) * t, q + (v - q) * t, g + 0.7), F.P(p + (u - p) * t, q + (v - q) * t, g + 5.05), 0.07, 0.07, 0xf6c418, skip='az')
        k.face('metal', [F.P(-a / 2, -b / 2, g + 5.0), F.P(a / 2, -b / 2, g + 5.0), F.P(a / 2, b / 2, g + 5.0), F.P(-a / 2, b / 2, g + 5.0)], 0xe6b91c, (0, 0, 1)); S.wall(F.xz(-a / 2, 0), F.xz(a / 2, 0), top=g + 5, half=b / 2, both=True)
    things.redi(S, k, f)
    finish(S, k, f, rays=14)


def kesko():
    S = Site('thunderkesko', (1918.0, 7878.0), 3.0); k, f = Kit(S.y0), Kit(S.y0, seed=5); B = Block(S, k, f, 311, 1918, 7877, r=130, simp=0.8); col = 0xe9e4db
    for w in B.sides():
        g = w.g; n = max(1, round(w.L / 4.3)); b = w.L / n; R = []
        for j in range(5):
            for i in range(n):
                s = (i + (0.28 if j % 2 else 0.5)) * b; d = min(3.0, b - 0.7) / 2
                if s - d > 0.35 and s + d < w.L - 0.35: R.append((s - d, s + d, g + 6.9 + j * 3.2, g + 9.1 + j * 3.2))
        w.wall('ashlar', col, R + [((i + 0.5) * b - 1.55, (i + 0.5) * b + 1.55, g + 0.25, g + 5.0) for i in range(n) if b > 3.5], depth=0.4, frame=0x6a625a, cell=2.2, lo=0x7f98ac, hi=0xb9cbd8)
        if w.seen():
            for j in range(6): w.box('plaster', 0, w.L, 0, 0.05, g + 5.95 + j * 3.2, g + 6.1 + j * 3.2, dim(col, 0.93), '')
    B.roof(0xa3a19d); B.coping(0xf0ece4, 0.4, 0.1)
    U = B.upper(9, B.top - 0.1, B.top + 3.4)
    for w in U.sides(): w.face('metal', w.poly, w.tone(0x9aa2a8))
    U.roof(0x8d8c8c)
    for t in (0.12, 0.3, 0.46): x, z = 1900 + (1871.9 - 1900) * (1 - t) + 1.2, 7811 + (7926.6 - 7811) * (1 - t); flag(S, f, x, z, B.top, 5.0, 0xe8813c, None, 0.5)
    finish(S, k, f, rays=14)


mall(); kesko()
