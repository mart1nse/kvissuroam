"""The Central Market's square (tools/riga/blender/tirguskit.py): the long rows of kiosks under dark tiles with their awnings and flower sellers, the fields of small white
umbrellas between the fourth hall and the meat pavilion, the round yellow tent, benches round a tree and a small paved place.

    /tmp/bv/bin/python tools/riga/blender/tirgus5.py

Every row's place, length, way and height is off the city's 3D model; what each looks like off street photographs.
"""
import math
import random

from riga import Kit, Site, dim
from tirguskit import AWN, FRUIT, bunch, finish, heap, umbrella
from warekit import hide

S = Site('tirgus5', (1118.0, 798.0), 5.0); K = {n: Kit(S.y0) for n in ('a', 'afine', 'b', 'bfine')}
W0 = S.turn(K['a'], S.o, 0.0, K['afine'])
BOARD, TILE, CREAM, GREEN, RED, INK, IRON = 0xc4aa8c, 0x968c86, 0xf4e8cc, 0x86b59c, 0xe08a78, 0x5c6469, 0x7f8a8e
FLOW = (0xf0a0b4, 0xf6d26a, 0xffffff, 0xd98acb, 0xf08a6c, 0xb9a0e4)


def kiosks(k, x, z, L, w, deg, gy, eave, ridge, seed, aw=(CREAM, CREAM), kind=('flower', 'goods'), roof=TILE, hip=True, body=None):
    """A row of kiosks, its middle at (x, z), its length along deg. aw: the awning's colour on its -v and +v side (None: none there); kind: what each side sells."""
    t = S.turn(K[k], (x, z), deg, K[k + 'fine']); f = t.small(); r = random.Random(seed); h, d = L / 2, w / 2; o = 0.32; bw = d - 0.12; rh = min(d, h) if hip else 0; n = max(1, round(L / 2.9)); m = L / n; body = body or BOARD
    for g in (-1, 1):                                                                 # the roof: tiles in strips, a gutter board, the ends hipped
        for i in range(max(1, n // 2)):
            q = max(1, n // 2); a, b = -h - o + (L + 2 * o) * i / q, -h - o + (L + 2 * o) * (i + 1) / q; e = lambda s: min(max(s, -h - o + rh), h + o - rh)
            t.face('pantiles', [(a, g * (d + o), eave), (b, g * (d + o), eave), (e(b), 0, ridge), (e(a), 0, ridge)], dim(roof, r.uniform(0.95, 1.05)), (0, g * (ridge - eave), d))
        t.face('paint', [(-h - o, g * (d + o), eave), (h + o, g * (d + o), eave), (h + o, g * (d + o), eave - 0.2), (-h - o, g * (d + o), eave - 0.2)], dim(roof, 0.82), (0, g, 0))
        t.face('pantiles' if hip else 'boards', [(g * (h + o), -d - o, eave), (g * (h + o), d + o, eave), (g * (h + o - rh), 0, ridge)], dim(roof, 0.97) if hip else body, (g, 0, 0.8 if hip else 0)); t.face('paint', [(g * (h + o), -d - o, eave), (g * (h + o), d + o, eave), (g * (h + o), d + o, eave - 0.2), (g * (h + o), -d - o, eave - 0.2)], dim(roof, 0.82), (g, 0, 0))
        t.face('panels', [(g * (h - 0.1), -bw, gy - 0.6), (g * (h - 0.1), bw, gy - 0.6), (g * (h - 0.1), bw, eave), (g * (h - 0.1), -bw, eave)], dim(body, 0.98), (g, 0, 0))
    t.face('paint', [(-h - o, -d - o, eave - 0.19), (h + o, -d - o, eave - 0.19), (h + o, d + o, eave - 0.19), (-h - o, d + o, eave - 0.19)], 0xcdbfae, (0, 0, -1))
    for g, c, what in ((-1, aw[0], kind[0]), (1, aw[1], kind[1])):
        q = t.turn((g * h, g * bw), 0 if g < 0 else 180); s = q.small(); wall = lambda part, pts, col, **o_: q.face(part, [(x_, 0, y) for x_, y in pts], col, (0, -1, 0), **o_)
        for i in range(n):
            a, b = m * i, m * (i + 1); s0, s1 = a + 0.12, b - 0.12; op = what != 'shut' and r.random() < (0.85 if what == 'flower' else 0.6); y0, y1 = gy + (0.35 if op else 0.8), eave - 0.45
            wall('panels', [(a, gy - 0.6), (b, gy - 0.6), (b, y0), (a, y0)], body); wall('panels', [(a, y1), (b, y1), (b, eave), (a, eave)], dim(body, 0.96))
            for p, e in ((a, s0), (s1, b)): wall('panels', [(p, y0), (e, y0), (e, y1), (p, y1)], dim(body, 1.05))
            if op:
                wall('lamp', [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], r.choice((0xffdca6, 0xffe6bc, 0xfbd9b0)), lit=True)
                for j in range(3): y = y0 + 0.42 + 0.5 * j; s.box('paint', s0, s1, -0.1, 0, y, y + 0.05, dim(body, 0.8), 's'); [s.box('plaster', s0 + (s1 - s0) * (e + 0.12) / 4, s0 + (s1 - s0) * (e + 0.88) / 4, -0.09, 0, y + 0.05, y + r.uniform(0.2, 0.4), r.choice(FLOW if what == 'flower' else AWN + FRUIT), 'sb') for e in range(4)]
            elif r.random() < 0.5: wall('glass', [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], 0x74899a); s.box('paint', (s0 + s1) / 2 - 0.03, (s0 + s1) / 2 + 0.03, -0.05, 0, y0, y1, dim(body, 1.2), 'bts')
            else: wall('sheet', [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], r.choice((0xc7d3d6, 0xd8cdbd, 0xa9c0b4)))
            if c:
                p, e = eave - 0.32, eave - 0.78; col = dim(c, r.uniform(0.96, 1.03)); out = 1.35
                q.face('sheet', [(a + 0.03, 0, p), (b - 0.03, 0, p), (b - 0.03, -out, e), (a + 0.03, -out, e)], col, (0, -0.4, 1)); q.face('sheet', [(a + 0.03, -out, e), (b - 0.03, -out, e), (b - 0.03, -out, e - 0.2), (a + 0.03, -out, e - 0.2)], dim(col, 0.94), (0, -1, 0))
                s.face('sheet', [(a + 0.03, -out, e - 0.12), (b - 0.03, -out, e - 0.12), (b - 0.03, -out - 0.01, e - 0.2), (a + 0.03, -out - 0.01, e - 0.2)], dim(GREEN if c == CREAM else CREAM, 1.0), (0, -1, 0))
            if op and what == 'flower':
                q.box('wood', s0, s1, -0.62, -0.12, gy - 0.2, gy + 0.32, 0xb99a7c, 'bs'); [bunch(s, s0 + (s1 - s0) * (e + 0.5) / 3, -0.36, gy + 0.32, r.choice(FLOW), 0.24, 0.62, seed * 9 + i * 3 + e) for e in range(3)]
                for e in range(1 + i % 2): bunch(s, s0 + (s1 - s0) * (e + 0.6) / 2.2, -0.95, gy, r.choice(FLOW), 0.23, 0.66, seed * 11 + i * 3 + e, pot=0xf2ede2)
            elif op and what == 'fruit':
                q.box('boards', s0, s1, -0.8, -0.1, gy - 0.2, gy + 0.62, 0xb99a7c, 'bts'); [heap(s, s0 + (s1 - s0) * (e + 0.5) / 3, -0.45, (s1 - s0) / 3 * 0.95, 0.66, gy + 0.64, FRUIT[(i + e // 2 + seed) % 9], 0.24, seed * 17 + i * 3 + e, n=3, m=2) for e in range(3)]
    R = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); e0, e1 = (0.65 if kind[0] in ('flower', 'fruit') else 0, 0.65 if kind[1] in ('flower', 'fruit') else 0)
    S.wall(R(-h, -bw - e0), R(-h, bw + e1), R(h, bw + e1), R(h, -bw - e0), R(-h, -bw - e0), top=eave)


# the rows across the square: flowers and garlands to the warehouses, clothes to the meat pavilion
kiosks('b', 1134.9, 799.0, 42.2, 5.1, -51.0, 5.35, 8.12, 9.1, 1, kind=('goods', 'flower'), aw=(GREEN, CREAM)); kiosks('b', 1150.8, 797.3, 21.2, 5.1, -51.0, 5.15, 7.85, 8.75, 2, kind=('flower', 'flower'))
kiosks('b', 1159.1, 769.0, 27.2, 5.1, -51.0, 5.25, 8.0, 8.95, 3, kind=('goods', 'flower'), aw=(GREEN, CREAM)); kiosks('b', 1168.0, 777.3, 24.7, 5.3, -51.0, 5.0, 7.75, 8.7, 4, kind=('flower', 'goods'), aw=(CREAM, RED))
kiosks('b', 1174.1, 750.3, 15.2, 5.2, -51.0, 5.15, 8.0, 8.9, 5, kind=('goods', 'goods'), aw=(CREAM, GREEN)); kiosks('b', 1183.3, 758.2, 15.2, 5.3, -51.0, 4.95, 7.75, 8.7, 6, kind=('goods', 'goods'), aw=(GREEN, RED))
kiosks('b', 1134.8, 816.8, 18.4, 5.1, -51.0, 5.25, 7.95, 8.85, 7, kind=('flower', 'goods'), aw=(CREAM, RED)); kiosks('b', 1121.4, 830.7, 12.1, 5.0, -37.0, 5.2, 7.95, 8.9, 8, kind=('fruit', 'goods'), aw=(CREAM, GREEN)); kiosks('b', 1114.1, 823.6, 9.2, 5.1, -37.0, 5.35, 8.15, 9.1, 9, kind=('fruit', 'flower'), aw=(CREAM, GREEN))
kiosks('b', 1112.4, 811.7, 8.2, 3.7, -37.0, 5.3, 8.6, 9.3, 10, kind=('goods', 'goods'), aw=(None, None), body=0xd8cdbd); kiosks('b', 1107.4, 829.0, 5.5, 3.6, 51.0, 5.25, 7.75, 8.4, 11, kind=('fruit', 'goods'), aw=(CREAM, CREAM)); kiosks('b', 1113.4, 836.4, 5.2, 3.4, 49.0, 5.2, 7.65, 8.3, 12, kind=('goods', 'fruit'), aw=(CREAM, CREAM))
# the two long lines beside the fourth hall, and the one by the meat pavilion's end
kiosks('a', 1063.5, 804.2, 30.2, 3.1, 53.1, 5.15, 7.7, 8.1, 21, kind=('fruit', 'shut'), aw=(0x8fd0c4, None), roof=0xa39a96, hip=False); kiosks('a', 1079.6, 826.0, 20.8, 3.1, 53.1, 5.25, 7.65, 8.05, 22, kind=('fruit', 'shut'), aw=(0xf2b3a2, None), roof=0xa39a96, hip=False)
kiosks('a', 1092.5, 843.2, 17.0, 3.0, 53.1, 5.3, 7.65, 8.05, 23, kind=('fruit', 'shut'), aw=(0x8fd0c4, None), roof=0xa39a96, hip=False); kiosks('a', 1082.9, 796.9, 18.6, 3.2, 53.1, 5.2, 7.5, 7.95, 24, kind=('goods', 'goods'), aw=(None, 0xf2b3a2), roof=0xa39a96, hip=False)

# the fields of small umbrellas: four in a row, their tables under them
r = random.Random(8); PALE_ = (0xf4f1ea, 0xf4f1ea, 0xf4f1ea, 0xe6ecee, 0xf4b8a6, 0x9fd4cb, 0xf4f1ea)
for i, (x, z, nx, nz, gy) in enumerate(((1062.4, 785.3, 4, 4, 4.95), (1070.2, 795.4, 4, 3, 5.12), (1077.0, 804.3, 4, 3, 5.2), (1091.2, 822.6, 4, 3, 5.27), (1098.2, 831.4, 4, 3, 5.25), (1105.3, 840.6, 4, 3, 5.2))):
    t = S.turn(K['a'], (x, z), -37.0, K['afine']); f = t.small()
    for a in range(nx):
        for b in range(nz):
            u, v = (a - (nx - 1) / 2) * 2.72 + r.uniform(-0.12, 0.12), (b - (nz - 1) / 2) * 2.85 + r.uniform(-0.12, 0.12); umbrella(t, u, v, gy, 1.72, r.choice(PALE_), 2.2 + r.uniform(0, 0.18), 45 + r.uniform(-4, 4)); g = -1 if b % 2 else 1
            f.box('boards', u - 1.05, u + 1.05, v - 0.4, v + 0.4, gy - 0.15, gy + 0.72, r.choice((0xc9b79a, 0xa9bcc4, 0xb9c9b4)), 'b')
            for c in range(3):
                col = r.choice(FRUIT[:6] + AWN)
                if r.random() < 0.2: bunch(f, u - 0.68 + 0.68 * c, v, gy + 0.72, r.choice(FLOW), 0.2, 0.5, i * 50 + a * 9 + b * 3 + c)
                else: f.box('plaster', u - 1.0 + 0.68 * c, u - 0.4 + 0.68 * c, v - 0.34, v + 0.34, gy + 0.72, gy + 0.72 + r.uniform(0.08, 0.2), col, 'b')
    for b in range(nz):                                                                # (a car gets no further than a line of tables)
        v = (b - (nz - 1) / 2) * 2.85; h = nx * 1.36 - 0.3; R = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); S.wall(R(-h, v - 0.4), R(-h, v + 0.4), R(h, v + 0.4), R(h, v - 0.4), R(-h, v - 0.4), top=gy + 1.1)

# the round yellow tent and the turquoise one beside it
t = S.turn(K['a'], (1137.1, 777.2), 0, K['afine']); n = 16
for i in range(n):
    a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = lambda q, e: (e * math.cos(q), e * math.sin(q)); c = 0xf6d27a if i % 2 else 0xfbeecb; o = p((a + b) / 2, 1)
    t.face('sheet', [(*p(a, 4.9), 8.0), (*p(b, 4.9), 8.0), (*p(b, 1.0), 9.9), (*p(a, 1.0), 9.9)], c, (o[0] * 0.45, o[1] * 0.45, 1)); t.face('sheet', [(*p(a, 1.0), 9.9), (*p(b, 1.0), 9.9), (0, 0, 10.75)], c, (o[0] * 0.8, o[1] * 0.8, 1)); t.face('sheet', [(*p(a, 4.9), 8.0), (*p(b, 4.9), 8.0), (*p(b, 4.95), 7.6), (*p(a, 4.95), 7.6)], dim(c, 0.95), (*o, 0))
    if i % 2 == 0: x, z = p(a, 4.6); t.box('metal', x - 0.05, x + 0.05, z - 0.05, z + 0.05, 5.0, 8.05, 0xe9e4d8, 'bt')
    q = t.turn(p((a + b) / 2, 3.6), math.degrees((a + b) / 2) + 90)
    if i % 4 != 3: q.box('boards', -0.62, 0.62, -0.42, 0.42, 5.0, 5.95, 0xc9a884, 'b'); [bunch(q.small(), -0.35 + 0.7 * e, 0, 5.95, FLOW[(i + e) % 6], 0.24, 0.62, 300 + i * 2 + e) for e in range(2)]
t.box('metal', -0.08, 0.08, -0.08, 0.08, 5.0, 10.9, 0xe9e4d8, 'b'); t.lathe('paint', 0, 0, [(0.0, 10.85), (0.16, 11.0), (0.0, 11.2)], 0xf6d27a, 6); ring = [(1137.1 + 4.0 * math.cos(-2 * math.pi * i / 10), 777.2 + 4.0 * math.sin(-2 * math.pi * i / 10)) for i in range(11)]; S.wall(*ring, top=8.4)
t = S.turn(K['a'], (1129.8, 784.2), 25, K['afine']); umbrella(t, 0, 0, 5.2, 3.3, 0x7fcabf, 2.6, 45); t.box('boards', -1.6, 1.6, -0.5, 0.5, 5.0, 5.95, 0xc9a884, 'b'); [heap(t.small(), -1.2 + 0.6 * i, 0, 0.56, 0.9, 5.97, FRUIT[i], 0.2, 400 + i) for i in range(5)]; q = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); S.wall(q(-1.6, -0.5), q(-1.6, 0.5), q(1.6, 0.5), q(1.6, -0.5), q(-1.6, -0.5), top=7.2)


def bench(t, u, v, deg, L, y, back=True, wide=0.9):
    """A long bench of brown slats on iron feet."""
    q = t.turn((u, v), deg); f = q.small()
    for i in range(3): q.box('wood', -L / 2, L / 2, -wide / 2 + wide * i / 3 + 0.02, -wide / 2 + wide * (i + 1) / 3 - 0.02, y + 0.42, y + 0.48, dim(0xb4937a, 0.96 + 0.05 * i), 'b')
    if back: [q.box('wood', -L / 2, L / 2, wide / 2, wide / 2 + 0.05, y + 0.6 + 0.2 * i, y + 0.74 + 0.2 * i, 0xb4937a, '') for i in range(2)]
    for x in (-L / 2 + 0.25, L / 2 - 0.25): q.box('metal', x - 0.04, x + 0.04, -wide / 2, wide / 2 + (0.05 if back else 0), y - 0.1, y + (0.98 if back else 0.42), IRON, 'bt')
    R = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(q.P(u, v)); S.wall(R(-L / 2, 0), R(L / 2, 0), top=y + 0.95, both=True, half=0.3)


# the small round place with its bowl of flowers, water tap and six benches, a step of stone round it
X, Z = 1083.9, 814.3; t = S.turn(K['a'], (X, Z), 0, K['afine']); f = t.small(); Y = 5.33; n = 20; ang = lambda i: 2 * math.pi * i / n
for i in range(n):
    a, b = ang(i), ang(i + 1); p = lambda q, e: (e * math.cos(q), e * math.sin(q)); o = p((a + b) / 2, 1)
    for e0, e1, c, part in ((0, 2.3, 0xd9c7b8, 'setts'), (2.3, 4.6, 0xc9a99a if i % 2 else 0xd8cfc6, 'pavers'), (4.6, 5.0, 0xe2ddd4, 'granite')): t.face(part, [q for q in ((*p(a, e0), Y), (*p(b, e0), Y), (*p(b, e1), Y), (*p(a, e1), Y))][(1 if e0 == 0 else 0):], c, (0, 0, 1))
    t.face('granite', [(*p(a, 5.0), Y), (*p(b, 5.0), Y), (*p(b, 5.0), 4.8), (*p(a, 5.0), 4.8)], 0xd2ccc2, (*o, 0))
S.slab([(X + 5.0 * math.cos(ang(i)), Z + 5.0 * math.sin(ang(i))) for i in range(n)], Y); S.clear(*[(X + 5.4 * math.cos(ang(i)), Z + 5.4 * math.sin(ang(i))) for i in range(0, n, 2)])
t.lathe('granite', 0, 0, [(0.9, Y), (1.0, Y + 0.12), (0.7, Y + 0.3), (1.15, Y + 0.72), (1.2, Y + 0.84), (1.05, Y + 0.86), (0.95, Y + 0.76), (0.0, Y + 0.78)], 0xdcd3c6, 14); [bunch(f, 0.62 * math.cos(1.05 * i), 0.62 * math.sin(1.05 * i), Y + 0.5, FLOW[i % 6], 0.3, 0.75, 500 + i) for i in range(6)]; bunch(f, 0, 0, Y + 0.55, FLOW[1], 0.36, 1.05, 510); S.post(X, Z, 1.15, Y + 0.95)
for i in range(6): a = 2 * math.pi * (i + 0.5) / 6; bench(t, 3.2 * math.cos(a), 3.2 * math.sin(a), math.degrees(a) - 90, 1.9, Y, wide=0.5)
t.box('metal', 3.6, 3.76, -0.6, -0.44, Y, Y + 1.05, 0x6f9fc6, 'b'); f.bar('metal', (3.6, -0.52, Y + 0.92), (3.38, -0.52, Y + 0.86), 0.04, 0.04, 0xc6ced0, '')
Q = S.turn(K['b'], (1107.8, 806.0), -37.0, K['bfine'])
for i in range(4): bench(Q, -2.6 + 1.75 * i, 0.55, 0, 1.6, 5.2, wide=0.45); bench(Q, -2.6 + 1.75 * i, -0.55, 180, 1.6, 5.2, wide=0.45)
Q = S.turn(K['b'], (1162.5, 789.0), -51.0, K['bfine']); bench(Q, 0, 0, 0, 5.2, 5.02, False, 1.5); bench(Q, -6.6, 0, 0, 5.2, 5.05, False, 1.5); Q = S.turn(K['b'], (1178.0, 768.6), -51.0, K['bfine']); bench(Q, 0, 0, 0, 5.2, 4.95, False, 1.5)      # (the long brown decks to sit on)


def lamp(k, x, z, y, deg, h=8.6, arms=2):
    """A tall grey lamp, its arms bent over the square."""
    t = S.turn(K[k], (x, z), deg, K[k + 'fine']); t.lathe('metal', 0, 0, [(0.13, y - 0.4), (0.11, y + 1.2), (0.07, y + 1.25), (0.055, y + h)], 0xaab4b8, 6, cap=False)
    for g in ((1, -1) if arms == 2 else (1,)): t.bar('metal', (0, 0, y + h - 0.05), (g * 0.9, 0, y + h + 0.35), 0.06, 0.06, 0xaab4b8, ''); t.box('metal', g * 0.8, g * 1.5, -0.14, 0.14, y + h + 0.3, y + h + 0.42, 0xb9c2c6, ''); t.box('lamp', g * 0.86, g * 1.44, -0.1, 0.1, y + h + 0.27, y + h + 0.3, 0xffe6bc, 'tnsew', lit=True)
    S.post(x, z, 0.15, y + h)


for x, z, y, d in ((1119.5, 801.5, 5.25, -37), (1125.0, 787.5, 5.25, -37), (1144.6, 783.8, 5.25, 50), (1151.0, 811.0, 5.0, 50), (1088.6, 811.2, 5.2, 50), (1165.0, 760.0, 5.2, 50)): lamp('b' if x > 1100 else 'a', x, z, y, d)
for q in ((1196.3, 740.0, 38.9, 2.5, 10.5), (1110.3, 812.4, -36.1, 4.2, 2.9), (1097.1, 796.1, -36.8, 7.2, 1.7), (1174.3, 737.5, -37.3, 7.3, 1.5), (1185.0, 737.6, -48.6, 5.7, 1.4), (1072.1, 782.2, 53.2, 5.4, 1.6), (1097.4, 815.5, 51.7, 9.5, 1.5), (1108.9, 853.7, -42.1, 2.6, 1.6)): S.free(*q[:3], q[3] + 0.8, q[4] + 0.8)          # (the map's kiosks that are gone or shorter by now, solid to a car without this)
hide(S, (1134.9, 798.8), (1159.0, 768.7), (1167.2, 776.2), (1196.3, 740.0), (1150.6, 796.9), (1134.7, 816.6), (1174.1, 750.0), (1182.5, 757.2), (1121.3, 830.5), (1111.1, 811.8), (1114.1, 823.3), (1110.9, 785.8), (1077.4, 804.0), (1070.1, 794.9), (1062.8, 785.2), (1091.1, 822.0), (1098.1, 831.0), (1105.8, 840.2), (1097.4, 815.5), (1083.4, 796.7), (1072.1, 782.2), (1063.0, 803.0), (1086.9, 834.4), (1107.6, 828.5), (1113.7, 836.1), (1108.9, 853.7), (1160.3, 748.2), (1185.0, 737.6))
finish(S, K, reach=1.4, rays=18)
