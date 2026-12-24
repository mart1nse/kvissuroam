"""The Central Market's canal side (tools/riga/blender/tirguskit.py): the great wall between the street and the low quay with its parapet, the two gates into the cellars
between their pairs of stairs, dark lean-to roofs over the quay, and the tram stop's three glass shelters.

    /tmp/bv/bin/python tools/riga/blender/tirgus6.py

The wall's line is the map's, its heights the laser scan's (the street 4.9 to 5.3, the quay 1.4, rising to the street at both ends), its look off photographs from
across the water. The canal, its own low wall, the rails and the platform are the city's.
"""
import math
import random

from riga import Kit, Site, dim
from tirguskit import AWN, FRUIT, bunch, finish
from warekit import hide

S = Site('tirgus6', (944.0, 826.0), 5.0); K = {n: Kit(S.y0) for n in ('w', 'wfine', 'e', 'efine')}
WALL, CAP, BAND, DARK, RUST, STEEL, PAVE = 0xe2dccc, 0xefeadd, 0xd3ccba, 0x4a5256, 0xa9705c, 0x5d676b, 0xcfc2b6
# the wall's face, west to east: x, z, the street's height, the quay's
LINE = [(849.6, 898.0, 4.95, 4.2), (851.4, 892.6, 4.9, 3.85), (856.4, 884.5, 4.9, 3.3), (862.9, 877.0, 4.9, 2.7), (870.0, 870.6, 4.95, 2.2), (878.4, 865.2, 5.0, 1.75), (894.4, 856.2, 5.1, 1.45), (900.5, 853.0, 5.1, 1.4), (921.4, 841.0, 5.2, 1.4), (928.6, 836.4, 5.25, 1.45),
        (931.6, 834.8, 5.25, 1.45), (939.5, 830.1, 5.25, 1.4), (952.3, 823.3, 5.2, 1.4), (971.6, 809.9, 5.1, 1.4), (974.2, 808.3, 5.1, 1.4), (981.4, 803.0, 5.05, 1.4), (998.4, 791.9, 4.95, 1.45), (1012.3, 782.0, 4.9, 2.2), (1023.2, 772.1, 4.8, 3.0), (1027.2, 768.1, 4.7, 3.4), (1036.2, 760.2, 4.65, 4.4)]
GATES = (9, 13); H = 1.02                                                             # (the pieces with a gate under them; the parapet's height over the street)
name = lambda x: 'w' if x < 944 else 'e'; MID = [((LINE[i][0] + LINE[i + 1][0]) / 2, (LINE[i][1] + LINE[i + 1][1]) / 2) for i in GATES]


def seg(i):
    (x0, z0, s0, l0), (x1, z1, s1, l1) = LINE[i], LINE[i + 1]; L = math.hypot(x1 - x0, z1 - z0); k = name((x0 + x1) / 2)
    return S.turn(K[k], (x0, z0), math.degrees(math.atan2(z1 - z0, x1 - x0)), K[k + 'fine']), L, lambda u: s0 + (s1 - s0) * u / L, lambda u: l0 + (l1 - l0) * u / L


def run(i):
    """One piece of the wall: its face with a band at the street's level, the parapet over it, a ledge of stone along its foot on the street's side."""
    t, L, up, lo = seg(i); n = max(1, round(L / 6.4)); gate = i in GATES; f = t.small()
    for j in range(n):
        a, b = L * j / n, L * (j + 1) / n; c = dim(WALL, (0.985, 1.01, 0.995)[(i + j) % 3]); q = lambda part, v, pa, pb, col, o: t.face(part, [(a, v, pa[0]), (b, v, pa[1]), (b, v, pb[1]), (a, v, pb[0])], col, o)
        ua, ub, la, lb = up(a), up(b), lo(a) - 0.5, lo(b) - 0.5; mid = lambda y0, y1, g: y0 + (y1 - y0) * g
        q('plaster', 0, (la, lb), (max(la, lo(a) + 0.55), max(lb, lo(b) + 0.55)), dim(c, 0.9), (0, -1, 0)); q('plaster', 0, (max(la, lo(a) + 0.55), max(lb, lo(b) + 0.55)), (ua - 0.1, ub - 0.1), c, (0, -1, 0))
        q('concrete', -0.12, (ua - 0.1, ub - 0.1), (ua + 0.12, ub + 0.12), BAND, (0, -1, 0)); t.face('concrete', [(a, 0, ua - 0.1), (b, 0, ub - 0.1), (b, -0.12, ub - 0.1), (a, -0.12, ua - 0.1)], dim(BAND, 0.8), (0, 0, -1)); t.face('concrete', [(a, 0, ua + 0.12), (b, 0, ub + 0.12), (b, -0.12, ub + 0.12), (a, -0.12, ua + 0.12)], BAND, (0, 0, 1))
        if not gate:
            q('plaster', 0, (ua + 0.12, ub + 0.12), (ua + H - 0.16, ub + H - 0.16), c, (0, -1, 0)); q('plaster', 0.34, (ua, ub), (ua + H - 0.16, ub + H - 0.16), dim(c, 0.99), (0, 1, 0))
            for v, o in ((-0.07, -1), (0.41, 1)): q('concrete', v, (ua + H - 0.16, ub + H - 0.16), (ua + H, ub + H), CAP, (0, o, 0))
            t.face('concrete', [(a, -0.07, ua + H), (b, -0.07, ub + H), (b, 0.41, ub + H), (a, 0.41, ua + H)], CAP, (0, 0, 1))
        y = 0.16; t.face('pavers', [(a, 0.0 if gate else 0.34, ua + y), (b, 0.0 if gate else 0.34, ub + y), (b, 2.3, ub + y), (a, 2.3, ua + y)], PAVE, (0, 0, 1)); t.face('granite', [(a, 2.3, ua + y), (b, 2.3, ub + y), (b, 2.6, ub + y), (a, 2.6, ua + y)], 0xd8d2c8, (0, 0, 1)); q('granite', 2.6, (ua - 0.4, ub - 0.4), (ua + y, ub + y), 0xcdc6bc, (0, 1, 0))
        if not gate and (j or i % 3 == 0): t.box('concrete', a - 0.3, a + 0.3, -0.24, 0, lo(a) - 0.5, up(a) - 0.1, dim(WALL, 1.02), 'bs'); f.box('concrete', a - 0.26, a + 0.26, -0.12, 0.45, up(a) + 0.12, up(a) + H + 0.1, CAP, 'b')
        m = (a + b) / 2; p = t.P(m, 0)
        if lo(a) < 2.4 and (i + j) % 2 == 0 and all(math.hypot(p[0] + S.o[0] - x, p[1] + S.o[1] - z) > 11 for x, z in MID): f.box('paint', m - 0.11, m + 0.11, -0.2, 0, lo(m) + 2.35, lo(m) + 2.75, DARK, 's'); f.box('lamp', m - 0.08, m + 0.08, -0.26, -0.03, lo(m) + 2.28, lo(m) + 2.36, 0xffdca6, 's', lit=True)
    W = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); S.slab([W(0, 0), W(L, 0), W(L, 2.6), W(0, 2.6)], [(*W(0, 0), up(0) + 0.16), (*W(L, 0), up(L) + 0.16), (*W(0, 2.6), up(0) + 0.16)])
    S.wall(W(0, 0.17), W(L, 0.17), top=max(up(0), up(L)) + H, both=True, half=0.2)


def flight(t, u0, g, y0, y1, w=1.35, gone=0.31):
    """A flight of stairs along the wall's face: from the landing at u0 down along u by g, its solid side and its rail."""
    n = round((y1 - y0) / 0.168); h = (y1 - y0) / n; f = t.small(); X = lambda i: u0 + g * gone * i; e = X(n)
    for i in range(n):
        a, b = sorted((X(i), X(i + 1))); y = y1 - h * (i + 1); t.face('granite', [(a, -w, y), (b, -w, y), (b, 0, y), (a, 0, y)], dim(0xd9d3c8, 0.96 + 0.04 * (i % 2)), (0, 0, 1)); t.face('granite', [(X(i), -w, y), (X(i), 0, y), (X(i), 0, y + h), (X(i), -w, y + h)], 0xc6bfb3, (g, 0, 0))
    t.face('plaster', [(X(0), -w, y0 - 0.5), (e, -w, y0 - 0.5), (e, -w, y0 + 0.02), (X(0), -w, y1)], dim(WALL, 0.97), (0, -1, 0)); t.bar('concrete', (X(0), -w - 0.03, y1 + 0.02), (e, -w - 0.03, y0 + 0.02), 0.1, 0.26, BAND)
    m = X(2.6); t.box('paint', m - 0.45, m + 0.45, -w - 0.06, -w, y0 - 0.1, y0 + 1.95, 0x8fa3a0, 'bs'); t.box('concrete', m - 0.6, m + 0.6, -w - 0.12, -w, y0 + 1.95, y0 + 2.12, CAP, 'bs')      # (a cellar's small door under it)
    for r, k in ((0.95, f), (0.62, f), (0.3, f)): k.bar('metal', (X(0), -w + 0.06, y1 + r), (e, -w + 0.06, y0 + r), 0.045, 0.045, STEEL)
    for i in range(0, 6): p = X(n * i / 5); y = y1 - (y1 - y0) * i / 5; f.box('metal', p - 0.03, p + 0.03, -w + 0.03, -w + 0.09, y, y + 0.97, STEEL, 'b')
    return e


for i in range(len(LINE) - 1): run(i)
for i in GATES:
    t, L, up, lo = seg(i); f = t.small(); m = L / 2; y1, y0 = up(m) + 0.16, lo(m); a, b, d = m - 2.1, m + 2.1, 1.5
    # the landing over the gate, its rail, the gate's posts and beam, its doors deep in the shade
    t.box('concrete', a, b, -d, 0, y1 - 0.42, y1, CAP, 's'); t.box('paint', a, b, -d - 0.05, -d, y1 - 0.62, y1 - 0.06, RUST, 's')
    for u in (a, b - 0.55): t.box('concrete', u, u + 0.55, -d, 0, y0 - 0.5, y1 - 0.42, dim(WALL, 1.02), 'bt'); t.box('concrete', u - 0.06, u + 0.61, -d - 0.08, 0, y0 + 2.7, y0 + 2.9, CAP, 'bs')
    t.face('sheet', [(a + 0.3, -d, y0 + 3.02), (b - 0.3, -d, y0 + 3.02), (b - 0.3, -d - 0.75, y0 + 2.68), (a + 0.3, -d - 0.75, y0 + 2.68)], DARK, (0, -0.4, 1)); t.face('sheet', [(a + 0.3, -d, y0 + 2.96), (b - 0.3, -d, y0 + 2.96), (b - 0.3, -d - 0.75, y0 + 2.62), (a + 0.3, -d - 0.75, y0 + 2.62)], DARK, (0, 0.3, -1))
    t.face('boards', [(a + 0.55, -0.35, y0 - 0.5), (b - 0.55, -0.35, y0 - 0.5), (b - 0.55, -0.35, y1 - 0.42), (a + 0.55, -0.35, y1 - 0.42)], 0x9c6f5e, (0, -1, 0)); f.box('paint', m - 0.03, m + 0.03, -0.39, -0.35, y0, y0 + 2.6, 0x6f5046, 'bts'); f.box('paint', a + 0.55, b - 0.55, -0.4, -0.35, y0 + 2.6, y0 + 2.72, 0x6f5046, 'ns')
    for r in (0.35, 0.68, 1.02): f.bar('metal', (a, -d + 0.06, y1 + r), (b, -d + 0.06, y1 + r), 0.045, 0.045, STEEL)
    for u in (a, m, b): f.box('metal', u - 0.03, u + 0.03, -d + 0.03, -d + 0.09, y1, y1 + 1.04, STEEL, 'b')
    f.box('lamp', m - 0.3, m + 0.3, -d - 0.3, -d - 0.1, y0 + 2.6, y0 + 2.64, 0xffdca6, 'tnsew', lit=True)
    e0, e1 = flight(t, a, -1, y0, y1, d), flight(t, b, 1, y0, y1, d); W = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); S.wall(W(e0, 0), W(e0, -d), W(e1, -d), W(e1, 0), top=y1 + 0.3, both=True); S.clear(W(e0, -d - 0.5), W(e1, -d - 0.5), W(e1, 0), W(e0, 0))
    for u in (0.2, L - 0.2): t.box('concrete', u - 0.25, u + 0.25, -0.1, 0.45, y1 - 0.1, y1 + 1.0, CAP, 'b')


def lean(x0, z0, x1, z1, y, seed):
    """A dark lean-to on the wall with its posts, crates and carts dry under it."""
    k = name((x0 + x1) / 2); t = S.turn(K[k], (x0, z0), math.degrees(math.atan2(z1 - z0, x1 - x0)), K[k + 'fine']); L = math.hypot(x1 - x0, z1 - z0); f = t.small(); r = random.Random(seed); n = round(L / 2.4)
    for i in range(n): a, b = L * i / n, L * (i + 1) / n; t.face('sheet', [(a, 0.1, y + 3.1), (b, 0.1, y + 3.1), (b, -2.5, y + 2.45), (a, -2.5, y + 2.45)], dim(0x6a7478, 0.97 + 0.06 * (i % 2)), (0, -0.25, 1)); t.face('paint', [(a, 0.1, y + 2.98), (b, 0.1, y + 2.98), (b, -2.45, y + 2.36), (a, -2.45, y + 2.36)], 0x8f8a80, (0, 0.25, -1))
    t.box('paint', 0, L, -2.54, -2.48, y + 2.28, y + 2.5, DARK, 'b')
    for i in range(n + 1): u = 0.1 + (L - 0.2) * i / n; t.box('metal', u - 0.05, u + 0.05, -2.45, -2.35, y - 0.3, y + 2.4, DARK, 'bt')
    for i in range(int(L / 1.5)):
        u = 0.9 + 1.5 * i
        if r.random() < 0.6: [f.box('boards', u - 0.5, u + 0.5, -1.15, -0.35, y + 0.42 * j, y + 0.42 * j + 0.38, dim(r.choice((0xd8b98a, 0xcfa878, 0xe0c79c)), r.uniform(0.94, 1.04)), 'b') for j in range(r.randint(1, 3))]
        else: f.box('sheet', u - 0.55, u + 0.55, -1.2, -0.4, y + 0.3, y + 1.15, r.choice((0x86b59c, 0x8fb0c8, 0xa9c0b4)), 'b'); f.box('paint', u - 0.6, u + 0.6, -1.25, -0.35, y + 1.15, y + 1.25, 0x5f7a70, 'b')
    W = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); S.wall(W(0, 0), W(0, -2.45), W(L, -2.45), W(L, 0), top=y + 2.4, both=True)


lean(953.5, 822.3, 962.4, 816.1, 1.4, 1); lean(986.4, 799.6, 995.4, 793.7, 1.4, 2); lean(901.4, 852.3, 909.2, 847.8, 1.4, 3)


# ---------------------------------------------------------------- the tram stop
def shelter(x, z, deg, y, L=3.9, w=1.75):
    """A shelter of dark steel and glass, open to the rails (+v), a bench in it, its flat roof with a line of light."""
    t = S.turn(K['e'], (x, z), deg, K['efine']); f = t.small(); h = L / 2; T = y + 2.5
    t.box('paint', -h - 0.15, h + 0.15, -w / 2 - 0.1, w / 2 + 0.35, T, T + 0.16, DARK, ''); t.box('lamp', -h + 0.3, h - 0.3, 0.2, 0.32, T - 0.02, T, 0xffe6bc, 'tnsew', lit=True)
    for u in (-h, -h / 3, h / 3, h): t.box('metal', u - 0.05, u + 0.05, -w / 2 - 0.05, -w / 2 + 0.05, y - 0.3, T, DARK, 'bt')
    for u in (-h, h): t.box('metal', u - 0.04, u + 0.04, w / 2 - 0.1, w / 2, y - 0.3, T, DARK, 'bt'); [t.box('metal', u - 0.03, u + 0.03, -w / 2, w / 2 - 0.1, y + q, y + q + 0.07, DARK, '') for q in (0.2, 2.3)]
    for a, b in ((-h, -h / 3), (-h / 3, h / 3), (h / 3, h)): t.face('glass', [(a + 0.05, -w / 2, y + 0.25), (b - 0.05, -w / 2, y + 0.25), (b - 0.05, -w / 2, T - 0.1), (a + 0.05, -w / 2, T - 0.1)], 0x9fb8c4, (0, -1, 0)); t.face('glass', [(a + 0.05, -w / 2 + 0.03, y + 0.25), (b - 0.05, -w / 2 + 0.03, y + 0.25), (b - 0.05, -w / 2 + 0.03, T - 0.1), (a + 0.05, -w / 2 + 0.03, T - 0.1)], 0xa9c0ca, (0, 1, 0))
    for u, o in ((-h, -1), (h, 1)):
        for e in (0, 0.02): t.face('glass', [(u - o * e, -w / 2, y + 0.27), (u - o * e, w / 2 - 0.1, y + 0.27), (u - o * e, w / 2 - 0.1, y + 2.3), (u - o * e, -w / 2, y + 2.3)], 0x9fb8c4, (o if e == 0 else -o, 0, 0))
    for j in range(3): f.box('wood', -h + 0.35, h - 0.35, -w / 2 + 0.16 + 0.13 * j, -w / 2 + 0.27 + 0.13 * j, y + 0.45, y + 0.5, 0xc49a78, 'b')
    for u in (-h + 0.6, h - 0.6): f.box('metal', u - 0.04, u + 0.04, -w / 2 + 0.16, -w / 2 + 0.53, y, y + 0.45, DARK, 'bt')
    W = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(t.P(u, v)); S.wall(W(-h, w / 2), W(-h, -w / 2), W(h, -w / 2), W(h, w / 2), top=T, both=True); S.clear(W(-h - 1, -w / 2 - 0.5), W(h + 1, -w / 2 - 0.5), W(h + 1, w / 2 + 0.5), W(-h - 1, w / 2 + 0.5))


for x, z in ((962.0, 820.5), (967.0, 817.0), (972.0, 813.5)): shelter(x, z, -35.0, 5.2)
t = S.turn(K['e'], (977.6, 811.0), -35.0, K['efine']); t.lathe('metal', 0, 0, [(0.05, 5.0), (0.05, 8.2)], 0xb9c2c4, 6); t.box('paint', -0.04, 0.04, 0.05, 0.75, 7.45, 8.1, 0x5f8fc6, ''); t.box('paint', -0.045, 0.045, 0.16, 0.64, 7.62, 7.94, 0xf6f4ee, ''); t.small().box('paint', -0.03, 0.03, 0.05, 0.5, 6.0, 7.3, 0xf4f1ea, ''); S.post(977.6, 811.0, 0.08, 8.0)
hide(S, (962.2, 820.2), (967.0, 817.1), (972.1, 813.6))
finish(S, K, reach=1.6, rays=20)
