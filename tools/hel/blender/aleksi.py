"""Aleksanterinkatu's Empire houses along the south side of Senate Square (tools/hel/blender/palace.py): the merchant's house with four columns over its
arches, its two neighbours, and across Katariinankatu the double house of a sugar merchant. Their street fronts only; roofs and yards are the houses' own recipes.

    /tmp/bv/bin/python tools/hel/blender/aleksi.py
"""
from hel import WHITE, Kit, Site, dim
from palace import palace, portico, storey

S = Site('aleksi', (380.0, 10007.0), 5.5); k, f = Kit(S.y0), Kit(S.y0)
GREY = 0x8b8580; EAVE = 19.15


def row(col, y0=5.75, eave=EAVE, w=1.3, hood='flat', case=0.2, gf=None, stone=True):
    h = eave - y0; q = lambda t: y0 + h * t
    return [storey(y0, y0 + 0.95, q(0.275), w, stone=dim(col, 0.99) if stone else False, case=0.0, depth=0.3) if gf is None else gf,
            storey(q(0.375), q(0.45), q(0.645), w, hood=hood, case=case, string=(0.42, 0.18)), storey(q(0.735), q(0.75), q(0.86), w - 0.05, case=0.0, string=(0.26, 0.12), panes=(2, 2), depth=0.3)]


A, B = (443.6, 10006.4), (372.05, 10007.5); C1, C2, C3 = 0xe09c40, 0xdba566, 0xeab63c
at0 = lambda s: (A[0] + (B[0] - A[0]) * s / 71.56, A[1] + (B[1] - A[1]) * s / 71.56)
R1, R2, R3 = row(C1), row(C2, case=0.16), row(C3, case=0.14, hood=None)
y1 = R1[1]['y']
T, at, n = palace(S, k, f, at0(0), at0(30.6), 5.75, EAVE, C1, [(0, 9.55, 0, 3), (9.55, 21.05, 2.0, 3, dict(hi=1, m=0.5, doors={0: (None, 2.3, 9.2), 1: (None, 2.3, 9.2), 2: (None, 2.3, 9.2)})), (9.55, 21.05, 0.1, 3, dict(lo=1, m=0.5, hood={1: 'fan'})), (21.05, 30.6, 0, 3)], R1, gran=GREY, seed=2, ent=1.55, out=0.6, pipes=(9.3, 21.3, 30.4), sill=WHITE)
portico(S, k, f, at, n, 9.55, 21.05, 0.4, 2.3, y1, EAVE - 1.55, 4, 0.42, order='ionic', gable=2.5, ent=1.55, field=C1, inset=0.6, back=5.0, out=0.6)
palace(S, k, f, at0(30.6), at0(52.2), 5.75, EAVE, C2, [(0, 21.6, 0, 7, dict(doors={1: (None, 1.4, 8.9), 5: (None, 1.4, 8.9)}))], R2, gran=GREY, seed=4, ent=1.5, out=0.55, pipes=(21.4,), sill=WHITE)
palace(S, k, f, at0(52.2), at0(71.56), 5.75, EAVE, C3, [(0, 19.36, 0, 6, dict(doors={3: (None, 1.45, 9.0), 5: (None, 1.45, 9.0)}, hood={1: 'flat'}))], R3, gran=GREY, seed=6, ent=1.5, out=0.55, sill=WHITE)
# across Katariinankatu: cream with two shop fronts between flat pillars, and its yellow other half
a, b = (362.2, 10007.55), (315.05, 10008.7); L = 47.16; q = lambda s: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L); E2 = 16.85; K1, K2 = 0xf0e6c8, 0xe4c468
R4, R5 = row(K1, 6.3, E2, case=0.1, hood=None, stone=False), row(K2, 6.3, E2, case=0.18, hood=None, stone=False)
palace(S, k, f, q(0), q(21.6), 6.3, E2, K1, [(0, 21.6, 0, 8, dict(doors={3: (None, 1.4, 9.1)}))], R4, gran=GREY, seed=8, ent=1.2, out=0.5, sill=WHITE)
t = S.turn(k, S.o, 0, f)
for s0, s1 in ((0.35, 7.9), (13.7, 21.2)):                                                # (the shops' white pillars and beam)
    F = t.front(S.uv(q(s0)), S.uv(q(s1)), 9.95, 6.0, WHITE, proud=0.42)
    for e in (0.3, (s1 - s0) * 0.345, (s1 - s0) * 0.655, s1 - s0 - 0.3): F.box('plaster', e - 0.22, e + 0.22, -0.12, 0.05, 5.6, 9.3, WHITE, 'b')
    F.box('plaster', 0, s1 - s0, -0.12, 0.1, 9.3, 9.75, WHITE, ''); F.mould(0, s1 - s0, 9.75, [(0.0, 0), (0.12, 0.04), (0.3, 0.12), (0.3, 0.2), (-0.1, 0.28)], WHITE)
palace(S, k, f, q(21.6), q(L), 6.3, E2, K2, [(0, L - 21.6, 0, 7, dict(doors={0: (None, 1.8, 9.1), 3: (None, 1.5, 9.1), 6: (None, 1.8, 9.1)}))], R5, gran=GREY, seed=10, ent=1.2, out=0.5, sill=WHITE, pipes=(0.2,), door=0x5d5a55)
k.shade(1.8, 26, 0.7, others=[f]); f.shade(0.7, 14, 0.6, others=[k])
S.save({'main': k, 'fine': f})
