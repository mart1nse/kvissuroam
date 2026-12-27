"""What stands and lies round the National Library (biblioteka.py calls it): the chequered terrace on the river's side with its raised beds and its two glass wedges, the steps and the ramp
to the entrance, the light wells' parapets, the bank and the walls towards the street, the footbridge over the lane, a row of crab apples in flower, flags, the red vase, and what a car
meets of the house itself."""
import math

import shapely
from shapely.geometry import Polygon, box as sbox

from flatwork import geoms, tris
from riga import M, dim, granite_wall
from types import SimpleNamespace as NS

from citypave import Pave
from meetkit import crown, sprigs
from squarekit import TALL, bench, bollard, flagpole, flight, gy
import squarekit

PALE, MID, COAL, CONC, WHITE, STEELY, WARM = 0xcbcac4, 0xa2a7a8, 0x575d62, 0xd2d2ce, 0xf4f5f3, 0xc2c8cb, 0xffe0ad
BLOSSOM = (0xf0b6c8, 0xe89ab4, 0xf6cdd8, 0xd98aa6)


def parasol(k, f, u, v, y, top, r, seed):
    """A tree trained to a flat round crown on a clear stem: a low lump of leaves for afar, sprays all round it near."""
    h = 0.78; c = (u, v, top - h); f.tube('wood', [(u, v, y), (u + 0.03, v, y + 1.3), (u, v, top - 1.35 * h)], 0.065, 0x8d8176, 5); k.lathe('wood', u, v, [(0.07, y), (0.05, top - h)], 0x8d8176, 4, False)
    for j in range(5): a = 1.2566 * j + seed; f.tube('wood', [(u, v, top - 2.2 * h), (u + 0.62 * r * math.cos(a), v + 0.62 * r * math.sin(a), top - 1.25 * h)], 0.022, 0x8d8176, 3)
    squarekit.clump(k, c, (0.9 * r, 0.9 * r, 0.82 * h), [dim(o, 0.84) for o in squarekit.LEAVES], seed, 9, 4, rough=0.28); sprigs(f, c, (r, r, h), 92, squarekit.LEAVES, 0.385, seed, hollow=0.72, wide=0.6)


def build(S, k, f, t, W):
    U = lambda x, z: ((x - S_o[0]) * t.c + (z - S_o[1]) * t.s, -(x - S_o[0]) * t.s + (z - S_o[1]) * t.c); S_o = W(0, 0); q = t.small(); g = lambda u, v: gy(*W(u, v))
    slab = lambda a, b, turned, size=1.9: ((b / size * 3, a / size * 3) if turned else (a / size * 3, b / size * 3))                 # (two long slabs to a square, their joints from the shared picture)

    # ------------------------------------------------ what a car meets of the house
    S.house(-24, -119, 1170, hide=True, r=110, reach=110); x, z = W(0, 0); S.free(x, z, 46.327, 96, 48); S.drop(-24, -195, 1080, -35, 1250)
    # (two gaps in it: the open bay by the terrace, and the entrance)
    rings = [[(33.4, -22.8), (33.4, -25.5), (18.4, -25.6), (-42.2, -33.2), (-68.0, -36.3), (-60.0, -35.3), (-60.0, -20.6)], [(-60.0, -18.0), (-60.0, -15.35), (-79.9, -15.35), (-79.9, 18.55), (85.7, 18.55), (85.7, -25.4), (36.14, -25.5), (36.14, -22.8)]]
    for ring in rings: S.wall(*[W(*p) for p in ring], top=40)
    S.clear(*[W(*p) for p in [(-88, 21.5), (88, 21.5), (88, -26), (18, -26.5), (-42, -34), (-70, -38), (-70, -16), (-88, -16)]])

    # ------------------------------------------------ paving: squares of pale and grey granite turn about
    # (over the city's own pavement the stones with their joints are for near by alone; under them lies a plain skin in their colours, whose material is drawn before
    # any paving from some 15 m on, where the joints are finer than a pixel: DEEP under the stones, or it would hide them close by)
    DEEP = 0.105

    def lay(K, part, P, c, uv=None): K.face(part, P, c, (0, 0, 1), uv=uv); K.f[-1].lift = 0.12 if part != 'floor' else 0.12 + DEEP

    def chequer(G, cell, deg=0.0, at=(0.0, 0.0), frame=True, cols=(PALE, MID), pick=lambda i, j: (i + j) % 2, dy=0.05):
        to = (lambda a, b: W(a, b)) if frame else (lambda a, b: (a, b)); h = {}

        def H(a, b):
            e = (round(a, 2), round(b, 2))
            if e not in h: h[e] = gy(*to(a, b)) + dy + (0.05 if frame and a > 80 else 0) + (0 if frame else city.up(a, b))
            return h[e]
        for G in geoms(G):
            x0, y0, x1, y1 = G.bounds
            for i in range(math.floor((x0 - at[0]) / cell), math.ceil((x1 - at[0]) / cell)):
                for j in range(math.floor((y0 - at[1]) / cell), math.ceil((y1 - at[1]) / cell)):
                    c = dim(cols[pick(i, j)], 0.97 + 0.06 * (((i * 7 + j * 5) % 9) / 9))
                    for w in geoms(G.intersection(sbox(at[0] + i * cell, at[1] + j * cell, at[0] + (i + 1) * cell, at[1] + (j + 1) * cell))):
                        if w.area < 0.02: continue
                        for T in tris(w):
                            lay(k if frame else f, 'panels', [(*S.uv(to(a, b)), H(a, b)) for a, b in T], c, [slab(a - at[0] - i * cell, b - at[1] - j * cell, (i + j) % 2) for a, b in T])
                            if not frame: lay(k, 'floor', [(*S.uv((a, b)), H(a, b) - DEEP) for a, b in T], c)
    BEDS = [(u, -41.5) for u in (-25.0, -3.5, 19.0, 44.6, 67.8)]; WEDGE = [(-17.9, -14.9), (30.4, 33.4)]
    beds = [sbox(u - 5.6, v - 2.3, u + 5.6, v + 2.3) for u, v in BEDS]; wedges = [sbox(a, -47.2, b, -37.0) for a, b in WEDGE]
    front = Polygon([(18.4, -25.8), (87.5, -25.8), (87.5, -38.0), (-44.0, -38.0), U(-122.0, 1107.5), U(-127.2, 1107.5), (-42.2, -33.4)])
    chequer(front, 1.9)
    back = sbox(-34, -50.0, 78, -38.0).difference(shapely.unary_union([*beds, *wedges])); chequer(back, 3.8, cols=(0xc4c5c1, 0xaeb2b2, 0x969b9e), pick=lambda i, j: (i // 2 * 5 + j * 3) % 7 % 3)
    # (the square before the house as far as the pavement of the avenue, and that one's tan stones, both over the city's own paving, which rises to its kerb there)
    city = Pave((-215, 1000, -80, 1125)); strip = shapely.unary_union([g.buffer(0.02) for kind, g in city.walks if kind == 'tarmac' and g.intersects(sbox(-155, 1050, -145, 1075).union(sbox(-190, 1085, -170, 1110)))]); kerbs = shapely.unary_union([e.buffer(0.16) for e in city.kerbs]); strip = strip.buffer(-0.04).intersection(Polygon([(-104 + 0.689 * a - 0.725 * b, 1030 + 0.725 * a + 0.689 * b) for a, b in ((40, 0), (-40, 0), (-40, 200), (40, 200))]))        # (up to the bus stop)
    chequer(Polygon([(-166.6, 1094.1), (-166.6, 1080.0), (-116.4, 1036.0), (-115.6, 1070.0), (-122.0, 1070.0), (-122.0, 1094.1)]).difference(strip), 1.9, frame=False, at=(-122.0, 1061.0), dy=0.045)
    for G in geoms(strip.difference(kerbs)):
        x0, z0, x1, z1 = G.bounds
        for i in range(math.floor(x0 / 2), math.ceil(x1 / 2)):
            for j in range(math.floor(z0 / 2), math.ceil(z1 / 2)):
                e0, e1 = (1.6 * round(e / 1.6) for e in (1.45 * (i - j), 1.378 * (i + j)))        # (its stones run along the avenue, counted anew in each square: whole stones only)
                A, B, C, D = ((2 * i + a, 2 * j + b) for a, b in ((0, 0), (2, 0), (2, 2), (0, 2)))        # (the ground's own two triangles there, B to D between them, or a stone is under the paving in the middle of a fold)
                for w in (w for half in ((A, B, D), (B, C, D)) for w in geoms(G.intersection(Polygon(half)))):
                    if w.area > 0.006:
                        c = dim(0xc8baa8, 0.97 + 0.06 * (((i * 7 + j * 5) % 9) / 9))
                        for T in tris(w):
                            P = [(*S.uv(p), gy(*p) + city.up(*p) + 0.045) for p in T]; lay(k, 'floor', [(a, b, y - DEEP) for a, b, y in P], c)
                            lay(f, 'pavers', P, c, [(0.725 * a - 0.725 * b - e0, 0.689 * a + 0.689 * b - e1) for a, b in T])

    # raised beds: a dark granite rim, lawn, a lamp's thin light under the rim's edge
    for (u, v), B in zip(BEDS, beds):
        y = min(g(u + a, v + b) for a in (-5.6, 5.6) for b in (-2.3, 2.3)); u0, v0, u1, v1 = B.bounds
        for a0, a1, b0, b1, sk in ((u0, u1, v0, v0 + 0.45, 'b'), (u0, u1, v1 - 0.45, v1, 'b'), (u0, u0 + 0.45, v0 + 0.45, v1 - 0.45, 'bns'), (u1 - 0.45, u1, v0 + 0.45, v1 - 0.45, 'bns')): t.box('slabs', a0, a1, b0, b1, y - 0.3, y + 0.5, COAL, sk)
        t.box('lawn', u0 + 0.45, u1 - 0.45, v0 + 0.45, v1 - 0.45, y, y + 0.44, 0xcfe6b4, 'bewns'); x, z = W(u, v); S.solid(x, z, 46.327, 5.6, 2.3, y + 0.75)
    # (three trees in each, their crowns kept flat and round, touching one another: the laser scan's own places)
    PARASOL = [(-28.8, -42.2), (-25.2, -42.2), (-21.6, -42.1), (-6.0, -41.8), (-2.7, -41.8), (0.8, -42.0), (16.4, -41.8), (19.8, -42.0), (23.3, -41.8), (42.6, -42.3), (46.0, -42.3), (49.6, -42.7), (65.0, -42.0), (68.5, -42.5), (72.0, -42.6)]
    S.clear(*[W(*p) for p in ((-32, -45.5), (75, -45.5), (75, -38.5), (-32, -38.5))])
    for i, (u, v) in enumerate(PARASOL):
        y = g(u, v) + 0.4; top = y + 4.0 + 0.12 * (i * 5 % 4); parasol(k, f, *S.uv(W(u, v)), y, top, 1.66 + 0.05 * (i * 7 % 4), 60 + i)
    # the masts that light the house at night: slim white poles, three on the terrace's edge and four on the lawn by the street
    for i, (u, v, top) in enumerate(((-26.2, -54.7, 16.8), (14.9, -54.7, 16.7), (60.8, -54.6, 16.9), (-50.3, 44.0, 16.2), (-17.7, 43.7, 16.2), (22.9, 43.9, 16.2), (59.7, 43.6, 16.2))):
        x, z = W(u, v); y = gy(x, z); m = 1 if v < 0 else -1; p = S.uv((x, z)); k.lathe('paint', *p, [(0.13, y - 0.1), (0.055, top)], 0xe4e8e8, 6, False); f.lathe('paint', *p, [(0.24, y - 0.05), (0.24, y + 0.05), (0.14, y + 0.09)], 0xaab0b2, 8); S.post(x, z, 0.16, top)
        t.bar('paint', (u - 0.5, v, top - 0.05), (u + 0.5, v, top - 0.05), 0.07, 0.07, 0xc8cecf)
        for a in (-0.42, 0.42):
            c = (u + a, v + 0.16 * m, top + 0.14); t.face('lamp', [(c[0] + e * 0.17, c[1] + m * (0.12 + 0.05 * h), c[2] + h * 0.13) for e, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0xfff0d2, (0, m, 0.2), lit=True)
            t.box('paint', c[0] - 0.2, c[0] + 0.2, c[1] - 0.14, c[1] + 0.1, c[2] - 0.17, c[2] + 0.17, 0x5b646a, 's' if m > 0 else 'n')
    # the two wedges of glass that light the rooms below: a concrete foot, a glass front to the north west, a stone back
    for a, b in WEDGE:
        lo, hi = -36.9, -47.1; y = 5.0; P = lambda u, v, h: (u, v, h); top = lambda v: 5.5 + (9.3 - 5.5) * (lo - v) / (lo - hi)
        t.box('panels', a, b, hi, lo, 4.6, 5.75, 0xc6c8c3, 'bt'); t.face('slabs', [(a - 0.2, lo + 0.3, 5.75), (b + 0.2, lo + 0.3, 5.75), (b + 0.2, hi - 0.35, top(hi) + 0.35), (a - 0.2, hi - 0.35, top(hi) + 0.35)], 0xdadcda, (0, 1, 1))
        for s, n in ((a, -1), (b, 1)):
            C = [(lo - 0.7, 5.75), (hi, 5.75), (hi, top(hi))]; t.face('curtain podium', [(s, *c) for c in C], 0xb4c6cc, (n, 0, 0), True, uv=[((lo - c[0]) / 1.9, (c[1] - 5.75) / 3.6) for c in C])
            for i in range(1, 6): v = lo + (hi - lo) * i / 5.3; q.box('paint', s - 0.05, s + 0.05, v - 0.05, v + 0.05, 5.75, top(v), 0x4a5258, 'bt')
            t.face('paint', [(s + 0.2 * n, lo + 0.3, 5.45), (s + 0.2 * n, hi - 0.35, top(hi)), (s + 0.2 * n, hi - 0.35, top(hi) + 0.35), (s + 0.2 * n, lo + 0.3, 5.75)], 0xe8eae8, (n, 0, 0))
        t.face('curtain podium', [(a, hi, 5.75), (b, hi, 5.75), (b, hi, top(hi)), (a, hi, top(hi))], 0xb4c6cc, (0, -1, 0), True, uv=[(0, 0), (2, 0), (2, 1), (0, 1)]); t.face('paint', [(a - 0.2, hi - 0.35, top(hi)), (b + 0.2, hi - 0.35, top(hi)), (b + 0.2, hi - 0.35, top(hi) + 0.35), (a - 0.2, hi - 0.35, top(hi) + 0.35)], 0xe8eae8, (0, -1, 0))
        x, z = W((a + b) / 2, (lo + hi) / 2); S.solid(x, z, 46.327, (b - a) / 2 + 0.1, (lo - hi) / 2 + 0.1, 9.4)
    for u in (-22, 6, 27, 56, 80): x, z = W(u, -34.5 if u != 27 else -36.2); bench(S, k, f, x, z, g(u, -34.5) + 0.05, 46.327)
    for u in range(-52, 90, 12): x, z = W(u, -50.6); y = gy(x, z); a, b = S.uv((x, z)); k.lathe('paint', a, b, [(0.1, y - 0.1), (0.08, y + 4.2)], 0x8a9196, 6, False); k.lathe('lamp', a, b, [(0.17, y + 4.2), (0.17, y + 4.75)], WARM, 8); f.lathe('paint', a, b, [(0.0, y + 4.75), (0.24, y + 4.78), (0.2, y + 4.86), (0.0, y + 4.9)], 0x8a9196, 8); S.post(x, z, 0.14, y + 4.8)

    # a cafe on the sunny end of the terrace, bowls of flowers by the steps
    for i, (u, v) in enumerate(((66.0, -31.0), (71.5, -33.2), (76.5, -30.6), (82.0, -33.0), (61.0, -33.6))):
        y = g(u, v) + 0.05; t.lathe('paint', u, v, [(0.03, y), (0.03, y + 2.75)], 0xd9dcda, 6, False); c = (0xf3ede0, 0xe9b7a4, 0xf3ede0, 0xb9d3cc, 0xe9b7a4)[i]; P = [(u + 1.75 * math.cos(math.pi * (e + 0.5) / 4), v + 1.75 * math.sin(math.pi * (e + 0.5) / 4)) for e in range(8)]
        for e in range(8): a, b = P[e], P[(e + 1) % 8]; m = ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v, 2.2); t.face('sheet', [(*a, y + 2.3), (*b, y + 2.3), (u, v, y + 2.85)], dim(c, 0.95 + 0.05 * (e % 2)), m); t.face('sheet', [(*a, y + 2.12), (*b, y + 2.12), (*b, y + 2.3), (*a, y + 2.3)], c, (m[0], m[1], 0))
        t.lathe('paint', u, v, [(0.26, y), (0.24, y + 0.05), (0.04, y + 0.08)], 0x8a9196, 8); q.lathe('wood', u, v, [(0.46, y + 0.72), (0.46, y + 0.76)], 0xc79a6c, 12); x, z = W(u, v); S.post(x, z, 0.55, y + TALL)
        for e in range(4):
            a = math.pi * (0.25 + e / 2) + 0.3 * i; cu, cv = u + 0.95 * math.cos(a), v + 0.95 * math.sin(a); R = t.turn((cu, cv), math.degrees(a)).small(); R.box('wood', -0.21, 0.21, -0.21, 0.21, y + 0.43, y + 0.46, 0xc79a6c, ''); R.box('wood', 0.18, 0.21, -0.21, 0.21, y + 0.62, y + 0.86, 0xc79a6c, '')
            for x, z in ((-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18)): R.box('paint', x - 0.015, x + 0.015, z - 0.015, z + 0.015, y, y + (0.86 if x > 0 else 0.43), 0x59626a, 'bt')
    for x, z, y in ((-124.0, 1098.8, 4.62), (-124.0, 1105.4, 5.15), (-124.2, 1090.4, None), (-124.2, 1076.0, None), (-124.2, 1064.0, None)): squarekit.bowl(S, k, f, x, z, gy(x, z) + 0.04 if y is None else y, 0.95, seed=int(-x + z), col=0xd8dad7, cols=(0xe89ab4, 0xf6cdd8, 0xf3ede0, 0x86a85a, 0x74984f))

    # (the map's own lamps on the terrace, bicycle racks and flagpoles: what stands here is this recipe's)
    S.plan['lamps'] = [[round(float(c), 2) for p in P for c in p] for P in ([W(-80, -16), W(-80, -47), W(-45, -57), W(90, -54), W(90, 21), W(-92, 21), W(-92, -16)], [(-128.0, 1074.0), (-116.0, 1074.0), (-116.0, 1081.0), (-128.0, 1081.0)], [(-116.5, 1054.5), (-111.5, 1054.5), (-111.5, 1064.5), (-116.5, 1064.5)])]

    # ------------------------------------------------ steps
    S.plan.setdefault('level', []); lay = lambda y, P: S.plan['level'].append([y, *[round(float(c), 1) for p in P for c in p]])
    a, b = W(28, -52.6), W(79, -52.6); lay(3.95, [W(27, -52.7), W(80, -52.7), W(80, -59.5), W(27, -59.5)]); flight(S, k, [a, b], -1, 3.2, 3.98, 4.88, COAL, rise=0.225, part='slabs')          # (long low steps of dark granite down to the lawn by the street)
    a, b = W(80.5, -50.4), W(90.0, -50.4); lay(3.3, [W(80, -52), W(91, -52), W(91, -57), W(80, -57)]); flight(S, k, [a, b], -1, 3.9, 3.35, 4.88, MID, part='stone')
    # (to the entrance, on lines that run east and west as the square does, not as the house)
    lay(3.4, [(-166, 1092.6), (-121.5, 1092.6), (-121.5, 1101.5), (-133, 1101.5), (-146, 1105), (-151, 1110), (-160, 1104)])
    lay(4.45, [(-135.5, 1101.4), (-120.9, 1101.4), (-120.9, 1104.6), (-135.5, 1104.6)])                # (the scan has the ground under the overhang higher than its floor)
    lay(4.6, [(-156.5, 1102.6), (-135.4, 1102.6), W(-59.3, -14.0), W(-71.0, -14.0), W(-71.0, -20.6)]); lay(4.2, [W(-84.6, -21.0), W(-70.9, -21.0), W(-70.9, -14.6), W(-84.6, -14.6)])
    lay(4.6, [W(19, -25.0), W(85, -25.0), W(85, -14.0), W(19, -14.0)])                                       # (and in the open bays of the river's front higher than their steps)
    flight(S, k, [(-161.6, 1097.6), (-122.0, 1097.6)], -1, 3.6, 3.68, 4.62, MID, part='stone')
    flight(S, k, [(-155.6, 1103.4), (-135.6, 1103.4)], -1, 3.3, 4.62, 5.5, MID, part='stone'); flight(S, k, [(-132.0, 1103.6), (-122.0, 1103.6)], -1, 2.6, 4.62, 5.15, MID, part='stone')
    def floor(P, y, c):
        poly = Polygon(P); x0, z0, x1, z1 = poly.bounds
        for i in range(math.floor(x0 / 3.8), math.ceil(x1 / 3.8)):
            for j in range(math.floor(z0 / 3.8), math.ceil(z1 / 3.8)):
                for w in geoms(poly.intersection(sbox(i * 3.8, j * 3.8, i * 3.8 + 3.8, j * 3.8 + 3.8))):
                    for T in tris(w): k.face('panels', [(*S.uv(p), y) for p in T], dim(c, 0.97 + 0.05 * ((i + j) % 2)), (0, 0, 1), uv=[slab(a - i * 3.8, b - j * 3.8, (i + j) % 2) for a, b in T])
        S.slab(P, y)
    floor([(-160.8, 1097.5), (-122.0, 1097.5), (-122.0, 1101.1), (-134.0, 1101.1), (-135.0, 1100.2), (-158.2, 1100.2)], 4.62, 0xb3b7b9)
    porch = [(-155.3, 1103.35), (-136.2, 1103.35), W(-60, -15.4), W(-68.4, -15.4), W(-68.4, -19.7)]; floor(porch, 5.5, 0x7b8186)
    for v in (-34.0, -30.5, -27.0, -23.5, -20.0, -16.5):                       # (pale strips let into it, under each row of lamps)
        for w in geoms(Polygon([S.uv(p) for p in porch]).intersection(sbox(-80, v - 0.11, -60, v + 0.11))): q.face('slabs', [(*p, 5.512) for p in list(w.exterior.coords)[:-1]][:4], 0xd2d0c8, (0, 0, 1)) if len(w.exterior.coords) == 5 else None
    floor([(-131.4, 1103.55), (-122.0, 1103.55), (-122.0, 1107.5), (-127.2, 1107.5)], 5.15, 0xb9bcbd)
    # the ramp along the great slope, a dark wall between it and the steps, a rail on its other side
    r0, r1 = -87.0, -68.4; ya, yb = max(g(u, v) for u in (r0, -85.5) for v in (-19.0, -17.8, -16.5)) + 0.06, 5.52; Y = lambda u: ya + (yb - ya) * (u - r0) / (r1 - r0); n = 8
    for i in range(n): a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n; t.face('panels', [(a, -19.7, Y(a)), (b, -19.7, Y(b)), (b, -16.1, Y(b)), (a, -16.1, Y(a))], dim(0x9a9ea2, 0.98 + 0.04 * (i % 2)), (0, 0, 1)); t.face('concrete', [(a, -16.05, 3.4), (b, -16.05, 3.4), (b, -16.05, Y(b)), (a, -16.05, Y(a))], CONC, (0, 1, 0))
    S.slab([W(r0, -19.7), W(r1, -19.7), W(r1, -16.0), W(r0, -16.0)], [(*W(r0, -19.7), ya), (*W(r1, -19.7), yb), (*W(r0, -16.0), ya)])
    for a, b in ((-87.0, -78.0), (-78.0, -69.0)): t.box('slabs', a, b, -20.25, -19.7, 3.2, 6.05 if b > -75 else 5.75, COAL, 'b' if a == -87.0 else 'bw')
    S.wall(W(-87.0, -20.0), W(-69.0, -20.0), top=6.4, half=0.27, both=True)
    for i in range(10): u = r0 + (r1 - r0) * i / 9; q.box('metal', u - 0.03, u + 0.03, -16.13, -16.07, Y(u), Y(u) + 0.95, STEELY, 'b')
    for h, w in ((0.95, 0.07), (0.6, 0.04), (0.3, 0.04)): t.bar('metal', (r0, -16.1, ya + h), (r1, -16.1, yb + h), w, w, STEELY) if h > 0.9 else q.bar('metal', (r0, -16.1, ya + h), (r1, -16.1, yb + h), w, w, STEELY)
    S.wall(W(r0, -16.1), W(r1, -16.1), top=6.5, both=True)
    for x in (-151.0, -145.0):                                         # (rails down the steps)
        for z0, y0, z1, y1 in ((1103.4, 5.5, 1100.0, 4.62), (1097.6, 4.62, 1093.9, 3.68)):
            a, b = S.uv((x, z0)), S.uv((x, z1)); f.tube('metal', [(*a, y0), (*a, y0 + 0.9), (*b, y1 + 0.9), (*b, y1)], 0.028, STEELY, 5)
    # the long bench wall between the square and the lawn, and three flags at the square's head
    granite_wall(S, k, [(-121.4, 1070.0), (-121.4, 1100.5)], 4.35, PALE, part='stone', t=0.6, coping=0.14)
    for i, (x, z) in enumerate(((-114.3, 1056.6), (-113.8, 1059.7), (-113.4, 1062.7))): flagpole(S, k, f, x, z, gy(x, z), 9.0, [(2, 0x9e3039), (1, 0xffffff), (2, 0x9e3039)], way=(1.0, 0.35), seed=i, w=2.6, d=1.3)
    for i in range(9):                                                         # (bicycle stands before the parapet)
        x, z = -178.5 + i * 1.5, 1098.6 - i * 1.4; a, b = S.uv((x, z)); y = gy(x, z); f.tube('metal', [(a - 0.28, b - 0.3, y), (a - 0.28, b - 0.3, y + 0.75), (a + 0.28, b + 0.3, y + 0.75), (a + 0.28, b + 0.3, y)], 0.03, STEELY, 5)

    # ------------------------------------------------ the light wells' parapets, the bank and the lane by the street
    def para(P, top, w=0.35, col=0xc9ccca, low=None, base=1.2):
        for (a, b) in zip(P, P[1:]):
            L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = max(1, round(L / 12)); R = t.turn(a, math.degrees(math.atan2(d[1], d[0])))
            for i in range(n):
                s0, s1 = L * i / n, L * (i + 1) / n; m = (a[0] + d[0] * (s0 + s1) / 2, a[1] + d[1] * (s0 + s1) / 2); gg = min(g(m[0] - d[1] * e, m[1] + d[0] * e) for e in (-1.2, 1.2)); R.box('panels', s0, s1, -w / 2, w / 2, max(gg - 0.6, top - 4.5), top, dim(col, 0.99 + 0.02 * (i % 2)), 'b' + ('w' if i else '') + ('e' if i < n - 1 else ''))
            S.wall(W(*a), W(*b), top=top, half=w / 2, both=True)
    para([(-83.4, 21.7), (-83.4, -15.9)], 5.0); para([(-88.4, 9.0), (-88.4, -20.0)], 5.35); para([(-83.4, 21.7), (26.0, 21.7)], 5.05); para([(34.0, 21.7), (88.1, 21.7), (88.1, -25.6)], 5.15)
    for u in range(-76, 86, 6):                                                # (white struts over the well)
        if not 25 < u < 35: q.box('paint', u - 0.12, u + 0.12, 18.6, 21.6, 4.5, 4.75, WHITE, 'ns')
    n = 14; bank = lambda u: ((-62.0 + 86.0 * u / n))
    for i in range(n):
        a, b = bank(i), bank(i + 1); t.face('lawn', [(a, 21.85, 4.95), (b, 21.85, 4.95), (b, 27.8, 4.45), (a, 27.8, 4.45)], 0xcfe6b4, (0, 0, 1))
        t.face('concrete', [(a, 27.95, g(a, 29.5) - 0.8), (b, 27.95, g(b, 29.5) - 0.8), (b, 27.95, 4.6), (a, 27.95, 4.6)], 0xc3c7c5, (0, 1, 0)); t.box('concrete', a, b, 27.7, 28.0, 4.4, 4.62, 0xd6d8d5, 'bews')
    t.face('concrete', [(-62.0, 21.7, 2.4), (-62.0, 27.95, 2.4), (-62.0, 27.95, 4.6), (-62.0, 21.7, 5.0)], 0xc3c7c5, (-1, 0, 0)); S.wall(W(-62.0, 21.7), W(-62.0, 27.9), W(26.0, 27.9), top=5.3)
    # (the lane's other wall, the yard under the ground behind the footbridge)
    def cut(P, top, out=1):
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1] * out, d[0] * out); n = max(1, round(L / 9))
            for i in range(n):
                p, r = ((a[0] + d[0] * L * e, a[1] + d[1] * L * e) for e in (i / n, (i + 1) / n)); lo = min(g(p[0] + o[0] * 2, p[1] + o[1] * 2), g(r[0] + o[0] * 2, r[1] + o[1] * 2)) - 0.7
                t.face('concrete', [(*p, lo), (*r, lo), (*r, top), (*p, top)], dim(0xc3c7c5, 0.98 + 0.03 * (i % 2)), (*o, 0)); c = [(e[0] - o[0] * w, e[1] - o[1] * w) for e, w in ((p, 0), (r, 0), (r, 0.35), (p, 0.35))]; t.face('concrete', [(*e, top) for e in c], 0xd6d8d5, (0, 0, 1))
                t.face('concrete', [(*c[2], top - 0.9), (*c[3], top - 0.9), (*c[3], top), (*c[2], top)], 0xc3c7c5, (-o[0], -o[1], 0))
                for w in (0.1,): q.bar('metal', (p[0] - o[0] * 0.17, p[1] - o[1] * 0.17, top + 0.55), (r[0] - o[0] * 0.17, r[1] - o[1] * 0.17, top + 0.55), 0.06, 0.06, STEELY); q.box('metal', p[0] - o[0] * 0.17 - 0.03, p[0] - o[0] * 0.17 + 0.03, p[1] - o[1] * 0.17 - 0.03, p[1] - o[1] * 0.17 + 0.03, top, top + 0.55, STEELY, 'bt')
            S.wall(W(*a), W(*b), top=top + 0.6, both=True)
    cut([(-22.0, 37.0), (26.0, 37.0)], 3.95, -1); cut([(34.0, 38.6), (59.6, 38.6), (59.6, 21.9)], 4.6, 1)
    # the footbridge over the lane to the door in the street's front, its steps down to the pavement (the scan has no ground under them: laid level)
    y = 6.0; e = 36.0; lay(2.45, [W(25.6, 40.6), W(34.4, 40.6), W(34.4, 47.6), W(25.6, 47.6)])
    for i in range(4):
        for j in range(8): t.face('panels', [(26.3 + 1.85 * (i + a), 18.6 + 2.175 * (j + b), y) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], (PALE, MID)[(i + j) % 2], (0, 0, 1))
    t.box('concrete', 26.0, 34.0, 18.6, e, y - 0.6, y - 0.01, CONC, 't'); S.slab([W(26.0, 18.6), W(34.0, 18.6), W(34.0, e + 0.1), W(26.0, e + 0.1)], y)
    a, b = W(26.0, e), W(34.0, e); flight(S, k, [a, b], 1, 6.6, 2.55, y, CONC, part='stone'); t.face('concrete', [(26.0, e + 0.3, -0.9), (34.0, e + 0.3, -0.9), (34.0, e + 0.3, y - 0.5), (26.0, e + 0.3, y - 0.5)], CONC, (0, -1, 0))
    for i in range(4):
        for j in range(2): t.face('panels', [(26.0 + 2.0 * (i + a), 42.6 + 1.8 * (j + b), 2.55) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], (PALE, MID)[(i + j) % 2], (0, 0, 1))
    for u in (26.0, 34.0):
        t.box('panels', u - 0.15, u + 0.15, 18.7, e + 0.2, y - 0.3, y + 1.0, 0xdfe1de, 'b'); S.wall(W(u, 18.7), W(u, e + 0.2), top=y + 1.2, low=y - 1.5, both=True); t.box('concrete', u - 0.18, u + 0.18, e + 0.25, e + 4.8, -0.9, 2.6, CONC, 'b')
        m = 1 if u < 30 else -1; t.bar('metal', (u + 0.12 * m, e + 0.3, y + 0.95), (u + 0.12 * m, e + 6.7, 3.5), 0.05, 0.05, STEELY)
        for i in range(5): v = e + 0.5 + 1.52 * i; q.box('metal', u + 0.12 * m - 0.025, u + 0.12 * m + 0.025, v - 0.025, v + 0.025, y - (v - e) * 3.45 / 6.6 - 0.05, y + 0.95 - (v - e - 0.3) * 3.45 / 6.4, STEELY, 'b')
    t.box('paint', 27.6, 32.4, 18.56, 18.72, y, y + 3.0, 0x39424a, 'bn'); t.face('curtain podium', [(27.8, 18.74, y + 0.1), (32.2, 18.74, y + 0.1), (32.2, 18.74, y + 2.85), (27.8, 18.74, y + 2.85)], 0xb4c6cc, (0, 1, 0), True, uv=[(0, 0), (3, 0), (3, 1), (0, 1)]); t.box('paint', 26.6, 33.4, 18.6, 20.6, y + 3.1, y + 3.35, WHITE, '')

    # the granite wall that holds the lawn up over the pavement, and the row of trees in flower on it
    for P in ([(-92.0, 32.0), (-90.6, 40.0), (-86.0, 45.4), (-80.0, 47.4), (-42.5, 47.4)], [(-23.5, 47.4), (25.4, 47.4)], [(36.0, 47.4), (80.0, 47.4), (88.0, 45.6), (93.5, 41.0), (96.6, 34.0)]): granite_wall(S, k, [W(*p) for p in P], 3.86, 0x757c82, part='slabs', t=0.5, coping=0.12, cc=0x9aa1a6)
    S.clear(*[W(*p) for p in ((-62, 38), (84, 38), (84, 44), (-62, 44))])
    for i, u in enumerate([-18.0, -11.0, -4.0, 3.0, 10.0, 17.0, 39.0, 44.5, 50.0, 55.5, 61.0, 66.5, 72.0, -60.0, -53.0, -46.5]):
        x, z = W(u, 42.6 - 0.35 * (i % 2)); y = gy(x, z); crown(NS(S=S, k=k, f=f), x, z, y, 4.4 + 0.5 * ((i * 5) % 4) / 3, 1.55, 40 + i, cols=BLOSSOM if i % 5 else (0xa8b86c, 0x93a85c, 0xe89ab4), bark=0x8a7468, leaves=262, size=0.222); S.post(x, z, 0.14, y + TALL)
    # the great red vase on the lawn at the north west corner
    x, z = -199.2, 1137.5; y = gy(x, z); a, b = S.uv((x, z)); k.lathe('stone', a, b, [(1.5, y - 0.2), (1.5, y + 0.25), (1.4, y + 0.3)], 0xc9ccca, 18)
    k.lathe('paint', a, b, [(0.62, y + 0.3), (0.7, y + 0.42), (1.0, y + 1.1), (1.24, y + 2.0), (1.27, y + 2.7), (1.08, y + 3.35), (0.7, y + 3.75), (0.6, y + 4.0), (0.72, y + 4.35), (0.95, y + 4.62), (0.9, y + 4.7), (0.6, y + 4.55), (0.0, y + 4.3)], 0xc4553c, 22, False)
    for h, r in ((1.55, 1.14), (3.05, 1.2)): f.lathe('paint', a, b, [(r, y + h - 0.06), (r + 0.05, y + h), (r, y + h + 0.06)], 0xd46a4c, 22, False)
    S.post(x, z, 1.35, y + 4.6)
