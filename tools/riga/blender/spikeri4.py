"""The Spikeri quarter by Riga's Central Market, its western half: the long warehouses of golden brick with red strips and cross gables along the tram street, the tall one with
an outside stair, the one with the brown roof, the one on the square; the round brick pavilion, the stone rings of the square's flower beds, its lamps (warekit.store).

    /tmp/bv/bin/python tools/riga/blender/spikeri4.py
"""
import math
import random

from riga import Kit, Site, dim
import fronts
from parts import hold
from tirguskit import finish, foot, near, soft
from warekit import BLACK, BUFF, RED, gate, ground, hide, small, store

S = Site('spikeri4', (1005.0, 1046.0), 5.0); K = {n: Kit(S.y0) for n in ('main', 'mainfine')}
ZINC, ZINC2, DARKROOF, UMBER = 0xa9bbc2, 0xb9c8cd, 0x656b78, 0x8a6a66
BEDS = ((1039.0, 1039.0, 2.1), (1032.5, 1047.0, 3.3), (1023.0, 1056.5, 3.1), (1020.0, 1065.8, 4.4), (1011.5, 1070.7, 3.2), (1008.4, 1079.5, 3.3))


def tram():
    """The two along the tram street."""
    store(S, K, (960.6, 1016.6), 18.0, (-19.1, 19.1), (-6.3, 6.3), 15.55, 19.3, ZINC, ZINC2, n=[(-10.5, 18.1), (10.8, 18.1)], s=[(-10.6, 18.1), (10.8, 18.1)], seed=1, gates=(1, 3))
    store(S, K, (1009.5, 1032.4), 18.0, (-20.3, 20.4), (-6.3, 6.3), 15.5, 19.3, ZINC, ZINC2, n=[(-12.2, 18.0), (12.5, 18.0)], s=[(-12.3, 18.0), (7.7, 18.0)], seed=2, gates=(1, 4))


def tall():
    """The high one across, its lower wing, the steel stair up its end."""
    q = S.turn(K['main'], (963.9, 1046.5), 17.9); c = lambda u, v: (q.P(u, v)[0] + S.o[0], q.P(u, v)[1] + S.o[1])
    w = store(S, K, c(9.63, -1.25), -51.2, (-9.2, 9.2), (-7.1, 7.1), 15.6, 20.1, DARKROOF, ZINC, s=[(5.2, 17.7), (-3.4, 17.7)], h=2.7, seed=3, lights=3)
    store(S, K, c(-9.2, -3.0), 26.0, (-11.0, 10.0), (-5.6, 5.4), 11.7, 15.0, DARKROOF, DARKROOF, n=[(-3.0, 14.0)], s=[(-3.6, 14.0), (4.4, 14.0)], h=2.3, rows=((1.3, 2.5), (4.4, 5.5)), seed=4, lights=4, ends='w')
    t, f = w.t, w.t.small(); gy = w.ground(-9.5, 0); u, y = -9.2, gy + 5.4; I = 0x8d989e          # (from the first floor's side window down along the wall)
    t.box('metal', u - 1.25, u, 3.0, 5.4, y - 0.12, y, I, ''); n = 14
    for j in range(n): v = 3.0 - 7.6 * (j + 0.5) / n; f.box('metal', u - 1.2, u - 0.15, v - 0.26, v + 0.02, y - 5.4 * (j + 1) / (n + 1) - 0.05, y - 5.4 * (j + 1) / (n + 1), I, '')
    for x in (u - 1.22, u - 0.12): t.bar('metal', (x, 3.0, y - 0.1), (x, -4.6, gy + 0.1), 0.06, 0.24, I)
    for d in (0.5, 0.98): f.bar('metal', (u - 1.22, 3.0, y + d), (u - 1.22, -4.6, gy + d + 0.1), 0.045, 0.045, I); f.bar('metal', (u - 1.22, 3.0, y + d), (u - 1.22, 5.4, y + d), 0.045, 0.045, I); f.bar('metal', (u - 1.22, 5.4, y + d), (u, 5.4, y + d), 0.045, 0.045, I)
    for v in (5.36, 3.0, 0.5, -2.0, -4.5): h = y if v >= 3 else gy + 0.1 + 5.3 * (v + 4.6) / 7.6; f.box('metal', u - 1.25, u - 1.19, v - 0.03, v + 0.03, h - 0.1, h + 1.0, I, '')
    [t.box('metal', u - 1.25, u - 1.15, v - 0.05, v + 0.05, gy - 0.1, y - 0.1, I, 'bt') for v in (5.2, 3.1)]
    r = w.out; S.wall(*[r(*p) for p in ((-9.2, -4.7), (-10.5, -4.7), (-10.5, 5.5), (-9.2, 5.5))], top=gy + 2.2)


def square():
    """The one with the brown roof and the one on the square, their gable ends to it."""
    store(S, K, (1000.0, 1060.1), -51.3, (-14.6, 12.6), (-7.0, 7.0), 15.0, 19.1, DARKROOF, UMBER, n=[(-2.8, 16.9)], s=[(-6.2, 16.9), (7.6, 16.9)], h=2.9, seed=5, lights=4)
    store(S, K, (1051.2, 1072.5), 18.0, (-15.7, 17.9), (-7.8, 7.8), 15.9, 20.3, ZINC, ZINC2, n=[(-5.3, 18.2), (9.9, 18.2)], s=[(-3.0, 18.2), (9.6, 18.2)], h=3.1, rows=((1.3, 2.7), (5.0, 6.4), (8.0, 9.1)), seed=6, gates=(0, 2))


def pavilion():
    """The round one: eighteen flat bays of pale brick, a band of windows under the eave, an arched way in, a low cone of a roof."""
    x, z, r, n = 1069.3, 1052.2, 5.3, 20; gy = ground(x, z, 4.7); t = S.turn(K['main'], (x, z), 0.0, K['mainfine']); C, eave = 0xf6e3ac, gy + 4.35; P = lambda a, r=r: (r * math.cos(a), r * math.sin(a)); A = [2 * math.pi * i / n - 2.2 for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(A, A[1:])):
        p, q = P(b), P(a); F = t.front(p, q, eave, gy - 0.5, C, part='brick', proud=0.0, yg=lambda s: gy, foot=0.94, seed=i, lit=1.0); L = F.L
        if i == 0: gate(F, L / 2, 1.2, 2.9, 0.55, BLACK, 0.0, kind='glass', leaves=2, depth=0.4)
        elif i % 5 != 3: o = F.cut(L / 2, L - 0.34, gy + 2.55, gy + 3.45, depth=0.18); F.glaze(o, 0.18, None, i % 3 == 1, False); F.bars(o, 0.18, 0.1, BLACK, [], [], 0.08)
        F.box('brick', 0, L, 0, 0.07, gy + 2.3, gy + 2.44, dim(C, 0.94), ''); F.box('brick', 0, L, 0, 0.1, eave - 0.6, eave - 0.42, dim(C, 0.96), ''); F.plinth(0.35, 0xcfc6b8, 0.06, 'concrete'); F.done(ends='', cap=False)
        e, f = P(a, r + 0.5), P(b, r + 0.5); m = (math.cos((a + b) / 2), math.sin((a + b) / 2)); t.face('paint', [(*e, eave), (*f, eave), (0, 0, gy + 5.95)], dim(ZINC, 0.96 + 0.05 * (i % 2)), (m[0] * 0.3, m[1] * 0.3, 1)); t.face('paint', [(*e, eave - 0.18), (*f, eave - 0.18), (*f, eave), (*e, eave)], dim(ZINC, 0.75), (*m, 0)); t.face('wood', [(*e, eave - 0.17), (*f, eave - 0.17), (*P(b), eave - 0.1), (*P(a), eave - 0.1)], 0x8f745c, (0, 0, -1))
    Q = [(x + P(a)[0], z + P(a)[1]) for a in A[::2]]; S.wall(*Q[::-1], top=eave); S.clear(*[(x + P(a, r + 1)[0], z + P(a, r + 1)[1]) for a in A[:-1:2]])


def tuft(t, u, v, y, tip, r):
    """A clump of tall grass or lavender: blades that part from its foot, dark below and lit at their tips."""
    hold(0.5); n = 17
    for i in range(n):
        a, e, l = 2.4 * i + r.uniform(-0.2, 0.2), (0.07 + 0.36 * math.sqrt(i / n)) * r.uniform(0.8, 1.2), (0.78 - 0.34 * i / n) * r.uniform(0.85, 1.15); c, d = math.cos(a), math.sin(a); f, w = 0.05 + 0.05 * i / n, 0.036
        A, B, C = ((*t.P(u + f * c - w * d, v + f * d + w * c), y), (*t.P(u + f * c + w * d, v + f * d - w * c), y), (*t.P(u + e * c, v + e * d), y + l)); N = [t.D((c * 0.4, d * 0.4, 0.85))] * 3; g = dim(0x7d9c5a, r.uniform(0.85, 1.05)); q = [soft(g), soft(g), soft(dim(tip, r.uniform(0.92, 1.08)))]
        t.k._smooth('plaster', [A, B, C], N, q); t.k._smooth('plaster', [B, A, C], N, q)
    hold(1.0)


def beds():
    """Rings of pale stone with grass and flowers in them, a seat of wood on their sunny side, the square's lamps like flat hats."""
    for i, (x, z, r) in enumerate(BEDS):
        gy = ground(x, z, 5.0); t = S.turn(K['main'], (x, z), 0.0, K['mainfine']); n = 16; A = [2 * math.pi * j / n for j in range(n + 1)]; h = gy + 0.52; p = lambda a, r: (r * math.cos(a), r * math.sin(a))
        for j, (a, b) in enumerate(zip(A, A[1:])):
            m = (math.cos((a + b) / 2), math.sin((a + b) / 2)); wood = 2 <= j <= 6; R0, R1 = r - 0.42, r
            t.face('concrete', [(*p(a, R1 + 0.0), gy - 0.3), (*p(b, R1), gy - 0.3), (*p(b, R1 + 0.08), h), (*p(a, R1 + 0.08), h)], 0xe6dfd2, (*m, 0)); t.face('boards' if wood else 'concrete', [(*p(a, R1 + 0.08), h), (*p(b, R1 + 0.08), h), (*p(b, R0), h), (*p(a, R0), h)], 0xc79a6b if wood else 0xf0eadf, (0, 0, 1)); t.face('concrete', [(*p(a, R0), h), (*p(b, R0), h), (*p(b, R0), h - 0.2), (*p(a, R0), h - 0.2)], 0xd8d0c2, (-m[0], -m[1], 0))
            t.face('paint', [(*p(a, R0), h - 0.12), (*p(b, R0), h - 0.12), (0, 0, h + 0.05)], 0x86a864, (0, 0, 1))
        q = random.Random(40 + i); m = max(5, round((r - 0.5) ** 2 * 1.5)); F = t.small()                # (clumps of grass and lavender over it, thicker on one side)
        for j in range(m): b, e = 2.4 * j + i, (r - 0.85) * math.sqrt((j + 0.6) / m); tuft(F, e * math.cos(b) * 0.94 + 0.05 * r, e * math.sin(b) * 0.94, h - 0.1, (0xb9a0e4, 0xefdca4, 0xb9a0e4, 0xf0a8bc)[(j * 3 + i) % 4], q)
        S.wall(*[(x + p(a, r)[0], z + p(a, r)[1]) for a in A[::-2]], top=h); S.clear(*[(x + p(a, r + 0.3)[0], z + p(a, r + 0.3)[1]) for a in A[:-1:2]])
        a = 0.9 + i; u, v = p(a, r + 1.5); g = ground(x + u, z + v, 5.0); t.box('metal', u - 0.06, u + 0.06, v - 0.06, v + 0.06, g, g + 4.3, 0x5a6066, 'bt'); [t.face('metal', [(u, v, g + 4.48), (u + 0.62 * math.cos(c), v + 0.62 * math.sin(c), g + 4.34), (u + 0.62 * math.cos(c + math.pi / 4), v + 0.62 * math.sin(c + math.pi / 4), g + 4.34)], 0x5a6066, (0, 0, 1)) for c in [math.pi / 4 * q for q in range(8)]]
        t.face('lamp', [(u - 0.3, v - 0.3, g + 4.31), (u + 0.3, v - 0.3, g + 4.31), (u + 0.3, v + 0.3, g + 4.31), (u - 0.3, v + 0.3, g + 4.31)], 0xffe2b0, (0, 0, -1), lit=True); S.post(x + u, z + v, 0.12, g + 4.0)


if __name__ == '__main__':
    for part in (tram, tall, square, pavilion, beds): n0 = [len(k.f) for k in K.values()]; part(); print(part.__name__, *[len(k.f) - n for k, n in zip(K.values(), n0)], flush=True)
    for q in ((1012.4, 1051.7, 38.7, 2.4, 1.0), (983.7, 1042.5, -51.3, 1.0, 2.5)): S.free(*q[:3], q[3] + 0.8, q[4] + 0.8)          # (where the map's house reaches past this one)
    hide(S, (960.6, 1016.6), (1009.5, 1032.4), (963.9, 1046.5), (1000.0, 1060.1), (1051.2, 1072.5), (1069.3, 1052.2)); finish(S, K)
