"""Salu tilts (1976), the Island Bridge: two broad concrete bridges on the way over Zakusala and Lucavsala. Under the overhang of the first one on both sides runs a
gallery for those who walk, its walls dark red, a grey rail along its parapet; over it a wide road, a guard rail down the middle, lamp posts at the edges.

    /tmp/bv/bin/python tools/riga/blender/salu.py         (after a change of vectors.json's decks)

The deck, the galleries' floor (3.9 m under it) and the piers are the laser scan's; the lamps and the trolley wires' poles are the city's own.
"""
from bridgekit import *

CONC, PALE, RAIL = 0xccc8be, 0xd8d4ca, 0xb5b3ab
RED_ = 0x85323a

A = Bridge('salu', (1722.44, 1609.97), (1353.9, 2031.56), [(1530.2, 1829.8), (1552.4, 1825.3)])
Z = Bridge('salu', (1211.08, 2194.83), (1062.55, 2364.63), [(1130.9, 2286.5), (1142.6, 2294.2)])


def common(B, S, m, f, a, b, mid):
    T = m.steps(a, b, 9.3); L, R = B.left, B.right
    if a == B.s0: B.take(S)
    full = T
    for i, (side, e) in enumerate(((L, 1), (R, -1))):
        T = B.side(m, i, a, b, 9.3); r = lambda s: side(s) + e * 0.14
        if not T: continue
        m.rib('concrete', T, lambda s: side(s) + e * 0.32, 0.64, 0, 0.24, PALE, 't' + 'lr')
        m.rib('paint', T, r, 0.12, 1.24, 1.33, RAIL); m.rib('paint', T, r, 0.05, 0.42, 0.48, RAIL, 'lr'); balusters(f, T, r, 0.42, 1.25, 0.3, 0.05, RAIL)
        s = math.ceil(T[0] / 3.0) * 3.0
        while s < T[-1]: f.post('paint', s, r(s), 0.2, 1.24, 0.1, 0.1, dim(RAIL, 0.9), top=False); s += 3.0
        guard(m, f, T, B.rail(i, 0.66), e, h=0.86, step=3.0)
    T = full
    for e in (-1, 1): guard(m, f, T, lambda s: mid(s) + e * 0.22, e, step=4.0)
    m.wall(T, mid, top=1.0, half=0.3)
    for s, e in ((B.s0, -1), (B.s1, 1)):
        if a <= s <= b: g = min(B.ground(s, o) for o in (L(s), -4, 4, R(s))); end(m, s, e, L, R, min(g, B.Y(s, 0) - 3) - 0.8, CONC)
    return T, L, R


for S, m, f, a, b in A.pieces(145, at=-2.0):
    T, L, R = common(A, S, m, f, a, b, lambda s: -2.35 - 1.1 * s / 560)
    # the road's slab over the galleries, the box in the middle, red where one walks past it
    shell(m, T, L, R, [(0, 0), (0, 0.5), (0.3, 0.6), (3.5, 0.95)], CONC, lip=PALE, under=0.95)
    IN = (max(a, 14.0), min(b, 546.0)); G = m.steps(*IN, 9.3); H = 3.75
    for side, e in ((L, 1), (R, -1)):
        q = lambda d, u: (lambda s: m.P(s, side(s) + e * d, -u, A.Y(s, side(s))))
        m.strip('paint', G, q(3.5, 0.9), q(3.7, H), RED_, m.way(0, -e)); m.strip('concrete', G, q(0.75, H), q(3.7, H), CONC, (0, 0, 1)); m.strip('concrete', G, q(0.75, H + 0.35), q(4.6, H + 0.55), dim(CONC, 0.9), (0, 0, -1))
        m.strip('paint', G, q(0.95, H), q(0.95, H - 1.0), RED_, m.way(0, e)); m.strip('concrete', G, q(0.72, H + 0.35), q(0.72, H - 1.0), PALE, m.way(0, -e)); m.strip('concrete', G, q(0.72, H - 1.0), q(0.95, H - 1.0), PALE, (0, 0, 1))
        for u0, u1, w in ((H - 1.36, H - 1.28, (0, 0, 1)), (H - 1.36, H - 1.28, m.way(0, -e))): m.strip('paint', G, q(0.72, u1 if w[2] else u1), q(0.84 if w[2] else 0.72, u1 if w[2] else u0), RAIL, w)
        s = math.ceil(IN[0] / 2.5) * 2.5
        while s < IN[1]: f.post('paint', s, side(s) + e * 0.8, -(H - 1.0), -(H - 1.3), 0.07, 0.07, RAIL, y=A.Y(s, side(s)), top=False); s += 2.5
        s = math.ceil(IN[0] / 28) * 28.0                                     # (a tie of concrete the gallery hangs on, a lamp by each)
        while s < IN[1]: m.box('concrete', s - 0.25, s + 0.25, *sorted((side(s) + e * 0.72, side(s) + e * 1.0)), A.Y(s, side(s)) - H, A.Y(s, side(s)) - 0.55, PALE, 'tb'); m.box('lamp', s + 6.0, s + 7.1, *sorted((side(s) + e * 3.2, side(s) + e * 3.45)), A.Y(s, side(s)) - 1.32, A.Y(s, side(s)) - 1.2, 0xfff0d0, 't'); s += 28.0
        for s, w in ((14.0, -1), (546.0, 1)):
            if a <= s <= b: m.k.face('concrete', [q(0.72, H + 0.35)(s), q(4.6, H + 0.55)(s), q(3.6, 0.9)(s), q(3.5, 0.9)(s)], CONC, m.way(w))
    m.strip('concrete', T, lambda s: m.P(s, L(s) + 4.6, -4.3, A.Y(s, 0)), lambda s: m.P(s, R(s) - 4.6, -4.3, A.Y(s, 0)), dim(CONC, 0.92), (0, 0, -1))
    for side, e in ((L, 1), (R, -1)):
        for t in ([p for p in ((a, 14.0), (546.0, b)) if a <= p[0] < p[1] <= b and p[1] - p[0] < 20]): m.strip('concrete', m.steps(*t, 9), lambda s: m.P(s, side(s) + e * 3.6, -0.9, A.Y(s, 0)), lambda s: m.P(s, side(s) + e * 4.6, -4.3, A.Y(s, 0)), CONC, m.way(0, -e))
    for s in piers(A):
        if not a <= s < b: continue
        y = A.Y(s, 0) - 4.3; c = (L(s) + R(s)) / 2; g = bed(A, s, (c - 6, c, c + 6))
        m.prism('concrete', hexagon(s, c - 6.2, c + 6.2, 2.6, 1.0), g, y - 1.5, CONC, grow=0.3, top=False)
        for e in (-1, 1):                                                    # (its head runs out to both sides)
            q = [(c, y - 1.5), (c + e * 7.0, y - 1.5), (c + e * 10.6, y - 0.55), (c + e * 10.6, y + 0.1), (c, y + 0.1)]
            for w in (-1, 1): m.k.face('concrete', [m.P(s + w * 1.45, o, 0, h) for o, h in q], PALE, m.way(w))
            for (o0, h0), (o1, h1) in zip(q[:-2], q[1:-1]): m.k.face('concrete', [m.P(s - 1.45, o0, 0, h0), m.P(s + 1.45, o0, 0, h0), m.P(s + 1.45, o1, 0, h1), m.P(s - 1.45, o1, 0, h1)], dim(CONC, 0.92), m.way(0, e * max(0.05, h1 - h0), -abs(o1 - o0)))

Z.first = len(A.sites) + 1
for S, m, f, a, b in Z.pieces(140, at=-2.0):
    T, L, R = common(Z, S, m, f, a, b, lambda s: -2.7)
    shell(m, T, L, R, [(0, 0), (0, 0.45), (0.3, 0.55), (2.4, 0.8), (3.2, 1.75)], CONC, lip=PALE, under=0.92)
    for s in piers(Z):
        if not a <= s < b: continue
        y = Z.Y(s, 0) - 1.75; c = (L(s) + R(s)) / 2; g = bed(Z, s, (c - 9, c, c + 9))
        m.box('concrete', s - 0.75, s + 0.75, L(s) + 2.2, R(s) - 2.2, y - 1.0, y + 0.05, PALE, 't')
        for i in range(5): o = L(s) + 3.6 + (R(s) - L(s) - 7.2) * i / 4; m.k.lathe('concrete', *m.P(s, o, 0, 0)[:2], [(0.62, g), (0.62, y - 1.0)], CONC, 10, False)
A.save(); Z.save()
