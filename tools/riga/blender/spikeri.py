"""The warehouses beside Riga's Central Market, the four along the tram street and Pupolu iela (tools/riga/blender/warekit.py): the long yellow one with its cross
gables, the brick one with the orange house at its head, the terracotta one with grey pilaster strips, and the tall brick one with a loading platform.

    /tmp/bv/bin/python tools/riga/blender/spikeri.py
"""
from riga import Kit, Site, dim
from parts import hold
from tirguskit import finish, foot, near
from warekit import BRICK, CREAM, DARK, FRAME, GLASS, GREY, Ware, frieze, gate, hide, pil, pipes, sign, slopes, small

S = Site('spikeri', (1072.0, 966.0), 5.0); K = {n: Kit(S.y0) for n in ('main', 'mainfine')}
SHEET, RUST, SLATE, ZINC = 0xaab4ba, 0xa8705e, 0x6f767d, 0xc3cacd


def yellow():
    """A: ochre plaster, cream strips, two cross gables on each side, lean-tos towards the market."""
    Y, C = 0xf0ca7c, 0xf6efdd; hold(0.55); w = Ware(S, K, (990.5, 974.8), 18.0, (-33.4, 32.4), (-5.8, 8.8), (15.2, 15.5), 1.5, 19.4, Y, SHEET, seed=1, trim=C); g = [(-17.3, 4.2, 18.9), (15.5, 4.6, 18.9)]
    for side in 'ns':
        F = w.front(side, gables=g, lit=0.2); gy = F.gy; X = lambda u: w.s(side, u); L = F.L; y1 = w.top[0 if side == 'n' else 1]; low = side == 'n'; GATES = (-24.5, -10.4, 7.1, 23.2)
        strips = [-33.0, -27.6, -21.5, -13.1, -7.6, -2.2, 3.4, 10.9, 20.1, 26.2, 32.0]
        for u in strips: pil(F, X(u), y1 - 0.1, 0.8 if abs(u) < 32 else 0.8, C, 0.11)
        F.string(0, L, gy + 5.95, C, 0.2, 0.1); F.box('plaster', 0, L, 0, 0.14, y1 - 0.42, y1 - 0.02, C, 't')
        for a, b in zip(strips, strips[1:]):
            m, d = (a + b) / 2, b - a; two = d > 5; gab = any(abs(m - q[0]) < 1.5 for q in g)
            for u in ((m - d * 0.23, m + d * 0.23) if two else (m,)):
                small(F, X(u), 0.95, gy + 7.0, gy + 8.7, sill=C, nx=2, ny=3)
                if not low or gab or not (-21.7 < u < 20.4): small(F, X(u), 0.95, gy + 3.8, gy + 5.3, sill=C, nx=2, ny=3)
                if not low and min(abs(u - q) for q in GATES) > 2.2: small(F, X(u), 0.8, gy + 1.2, gy + 2.3, sill=C, nx=2, ny=2)
        for uc, h, pk in g:                                                            # (the gables: three strips that rise to the slope, a window between each two)
            for q, t in ((-1.45, pk - 1.0), (1.45, pk - 1.0), (-h + 0.1, y1 + 0.2), (h - 0.1, y1 + 0.2)): F.box('plaster', X(uc) + q - 0.28, X(uc) + q + 0.28, 0, 0.11, y1 - 0.42, t - (0.8 if abs(q) < 2 else 0), C, 'b')
            small(F, X(uc), 0.8, y1 + 0.35, y1 + 1.7, 'round', 0.4, sill=C); slopes(F, 0.4, 0.13, C, 'plaster')
        if not low:
            for u in GATES: gate(F, X(u), 2.6, 3.1, 0.55, 0x8aa39c, 0.3, C)
        foot(F, 0.6, 0.08, 0xc2b6a4); pipes(F, [X(u) for u in (-27.0, -12.5, 10.3, 26.8)], y1 - 0.1, 0xe0b45e); w.close(F)
    for side in 'we':
        F = w.front(side, lit=0.4); gy, L = F.gy, F.L; m = w.s(side, w.vr)
        for s in (0.4, m - 2.1, m + 2.1, L - 0.4): pil(F, s, min(F.topat(s) - 0.5, 99), 0.8 if s < 1 or s > L - 1 else 0.55, C, 0.11)
        F.string(0, L, gy + 5.95, C, 0.2, 0.1); slopes(F, 0.45, 0.14, C, 'plaster')
        for s, d in ((m, 1.15), (2.6, 1.15), (L - 2.6, 1.15)): small(F, s, d, gy + 7.2, gy + 8.9, sill=C); small(F, s, 1.5 if s != m else 1.15, gy + 3.7, gy + 5.2, sill=C, nx=3)
        small(F, m, 0.9, gy + 10.6, gy + 12.1, 'round', 0.45, sill=C); d = 2.6 if side == 'w' else L - 2.6; gate(F, d, 1.8, 2.7, 0, 0x6d5a50, 0.0, kind='glass', leaves=2, depth=0.25)
        n = 7                                                                          # (the bowed canopy of dark sheet over its door)
        import math
        for i in range(n): a, b = (math.pi * (0.2 + 0.6 * j / n) for j in (i, i + 1)); q = lambda a, o: (d - math.cos(a) * 1.9, o, gy + 2.35 + math.sin(a) * 0.95); F.quad('sheet', [q(a, 0), q(b, 0), q(b, 1.15), q(a, 1.15)], 0x59616a, (-math.cos(a) * F.d[0], -math.cos(a) * F.d[1], 1)); F.quad('sheet', [q(a, 1.15), q(b, 1.15), (q(b, 0)[0], 1.15, q(b, 0)[2] - 0.12), (q(a, 0)[0], 1.15, q(a, 0)[2] - 0.12)], 0x6a727a, F.dirs()[0])
        small(F, L - d, 1.3, gy + 1.3, gy + 2.7, sill=C, nx=3); near(F).lantern(m, gy + 3.2); foot(F, 0.6, 0.08, 0xc2b6a4); w.close(F)
    tone = lambda j, i, u: dim(RUST if (j * 7 + i * 3) % 11 in (2, 3, 7) else SHEET, 0.95 + 0.08 * ((j * 5 + i) % 3) / 2)
    w.roof(n=g, s=g, brackets=1.4, tone=tone); [w.chimney(u, 2.6, 1.3) for u in (-24.0, -4.0, 8.0, 24.0)]; w.walls()
    def lean(F, L):
        n = round(L / 3.4); gy = F.gy
        for i in range(n):
            s = L * (i + 0.5) / n
            if i % 4 == 1: gate(F, s, 1.5, 2.5, 0, 0x6d5a50, 0.0, kind='glass', depth=0.22)
            else: small(F, s, 1.5, gy + 1.5, gy + 2.7, None, 0, nx=3, ny=2, sill=C, depth=0.2, lit=i % 3 == 0)
        foot(F, 0.5, 0.07, 0xc2b6a4)
        for s in (0.3, L - 0.3): pil(F, s, F.top[0][1], 0.5, C, 0.08)
    w.shed(-21.7, -2.9, -9.0, -5.8, 9.0, 9.9, Y, SLATE, lean); w.shed(2.3, 20.4, -9.0, -5.8, 9.0, 9.9, Y, SLATE, lean)
    # the porch between them, a small gable of its own
    t = w.t; gy = 5.2; F = t.front((2.2, -9.9), (-2.8, -9.9), [(0, 9.9), (2.5, 11.5), (5.0, 9.9)], gy - 0.6, Y, proud=0.0, yg=lambda s: gy, foot=0.93, seed=5, lit=1.0); gate(F, 2.5, 2.6, 3.0, 0.5, case=0.28, cc=C, kind='glass', leaves=4); [pil(F, s, 9.9, 0.5, C, 0.08) for s in (0.3, 4.7)]; small(F, 2.5, 0.8, gy + 4.1, gy + 5.1, 'round', 0.4, sill=C); F.done(ends='', cap=False)
    for u, h in ((2.2, 1), (-2.8, -1)): t.face('plaster', [(u, -9.9, gy - 0.6), (u, -5.8, gy - 0.6), (u, -5.8, 9.9), (u, -9.9, 9.9)], dim(Y, 0.97), (h, 0, 0)); t.face('paint', [(u + h * 0.35, -10.3, 9.72), (u + h * 0.35, -5.8, 9.72), (-0.3, -5.8, 11.68), (-0.3, -10.3, 11.68)], dim(RUST, 1.0), (h * 0.6, 0, 1)); t.face('paint', [(u + h * 0.35, -10.3, 9.56), (-0.3, -10.3, 11.5), (-0.3, -10.3, 11.68), (u + h * 0.35, -10.3, 9.72)], C, (0, -1, 0))
    w.walls(top=9.9, U=(-2.8, 2.2), V=(-9.9, -5.8)); hold(1.0)


def brick():
    """B: raw brick with small windows, diamonds and arched gates; at its head the orange house towards the tram street."""
    O, C = 0xe39a68, BRICK; w = Ware(S, K, (1055.7, 983.5), -51.3, (-14.4, 25.9), (-2.4, 11.3), (14.0, 14.0), 4.6, 17.8, BRICK, ZINC, 'brick', seed=2, trim=0xe6d9c6); P = dim(BRICK, 1.08)
    for side in 'nse':
        F = w.front(side); gy, L = F.gy, F.L; long = side != 'e'; y1 = F.top[0][1]
        if long:
            n = 9; frieze(F, y1 - 0.95, 0.8, P, p=0.16); F.string(0, L, gy + 5.0, P, 0.24, 0.1, 'brick'); d = L / n
            for i in range(n + 1): pil(F, min(L - 0.4, max(0.4, d * i)), y1 - 0.3, 0.75, P, 0.12, part='brick') if i % 3 == 0 else None
            for i in range(n):
                s = d * (i + 0.5); small(F, s, 0.75, gy + 6.3, gy + 7.4, arch=P)
                if i in (1, 4, 7): gate(F, s, 2.5, 3.2, 0.55, 0x6f6a62, 0.34, P)
                else: small(F, s, 0.7, gy + 2.4, gy + 3.5, arch=P)
                if i % 3 != 1: sign(F, s, gy + 4.35, 0.36)
        else:
            slopes(F, 0.5, 0.15, P); F.string(0, L, gy + 5.0, P, 0.24, 0.1, 'brick'); F.string(0, L, gy + 8.5, P, 0.24, 0.1, 'brick'); gate(F, L / 2, 2.9, 3.4, 0.6, 0x6f6a62, 0.34, P)
            for s in (2.4, L - 2.4): small(F, s, 0.8, gy + 2.2, gy + 3.4, arch=P); small(F, s, 0.85, gy + 6.1, gy + 7.5, arch=P)
            small(F, L / 2, 0.85, gy + 6.1, gy + 7.5, arch=P); small(F, L / 2 + 0.5, 0.9, gy + 9.4, gy + 10.7, 'round', 0.45, arch=None); [sign(F, s, gy + 9.4, 0.42) for s in (L / 2 - 3.2, L / 2 + 4.0)]; [pil(F, s, F.topat(s) - 0.6, 0.75, P, 0.12, part='brick') for s in (0.4, L - 0.4)]
        foot(F, 0.55, 0.1, 0xb9aea0); w.close(F)
        if long: pipes(F, [L * 0.34, L * 0.67], y1 - 0.1)
    w.roof(brackets=0, step=5); w.walls(); [w.chimney(u, 5.6, 1.2) for u in (0.0, 14.0)]
    # the low brick rooms along its back
    def back(F, L):
        for i in range(8): small(F, L * (i + 0.5) / 8, 1.1, F.gy + 1.4, F.gy + 2.6, None, 0, sill=0xd8cdbb, ny=2) if i % 3 else gate(F, L * (i + 0.5) / 8, 1.6, 2.5, 0, 0x8195a0, 0)
    w.shed(-9.0, 25.4, 14.3, 11.3, 8.8, 9.9, BRICK, SLATE, back, side=1)
    # the orange house: brick corners, light blue doors, a balcony
    hold(0.5); q = Ware(S, K, (1034.0, 991.2), 18.0, (0.0, 19.0), (-7.4, 7.4), (14.0, 14.0), 0.0, 17.8, O, ZINC, seed=3, trim=P, gy=5.0); B, BL = BRICK, 0xa9c6de
    for side in 'nsw':
        F = q.front(side); gy, L = F.gy, F.L; y1 = F.top[0][1]; F.zone(F.y0, 40, B, 'brick', 0, 1.0); F.zone(F.y0, 40, B, 'brick', L - 1.0, L)
        for s in (0.5, L - 0.5): pil(F, s, F.topat(s) - 0.65, 1.0, B, 0.14, part='brick')
        F.box('brick', 0, L, 0, 0.12, gy - 0.6, gy + 0.55, B, 'b')
        if side == 'w':
            slopes(F, 0.7, 0.2, B, 'brick', every=0.5); m = L / 2
            for s, a, b, d in ((m - 3.4, 4.6, 6.8, 1.35), (m + 3.4, 4.6, 6.8, 1.35)): small(F, s, d, gy + a, gy + b, None, 0, blind=None, nx=3, ny=3, sill=0xe8ded0)
            o = F.cut(m, 1.5, gy + 4.7, gy + 7.2, depth=0.2); F.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.2, BL, 'boards'); F.box('concrete', m - 1.2, m + 1.2, 0, 1.0, gy + 4.5, gy + 4.66, 0xd9d2c8, '')
            G = near(F); [G.box('metal', *e, gy + 4.66, gy + 5.6, 0x7fa4c4, 'b') for e in ((m - 1.2, m - 1.16, 0, 1.0), (m + 1.16, m + 1.2, 0, 1.0))]; G.box('metal', m - 1.2, m + 1.2, 0.96, 1.0, gy + 5.56, gy + 5.62, 0x7fa4c4, ''); [G.box('metal', m - 1.16 + 0.23 * i - 0.012, m - 1.16 + 0.23 * i + 0.012, 0.97, 0.995, gy + 4.66, gy + 5.56, 0x7fa4c4, 'tb') for i in range(1, 10)]
            for s in (m - 4.4, m, m + 4.4): gate(F, s, 2.1, 2.9, 0, BL, 0.0, depth=0.22)
            small(F, m, 1.3, gy + 9.2, gy + 10.5, None, 0, nx=6, ny=6, frame=0xcfd4d6); sign(F, m - 2.5, gy + 9.4, 0.3, 'round')
        else:
            frieze(F, y1 - 0.9, 0.75, B, p=0.2, part='brick'); n = 5
            for i in range(n):
                s = 1.0 + (L - 2.0) * (i + 0.5) / n; small(F, s, 1.5, gy + 6.0, gy + 7.2, None, 0, nx=4, ny=3, sill=0xe8ded0)
                if side == 's': small(F, s, 1.5, gy + 3.4, gy + 4.6, None, 0, nx=4, ny=3, sill=0xe8ded0)
                if i % 2 == 0 or side == 'n': gate(F, s, 2.0, 3.0 if side == 's' else 4.4, 0, BL, 0.0, depth=0.22) if side == 'n' or i % 2 == 0 else None
        q.close(F)
    q.close(q.front('e')); q.roof(brackets=0); q.walls(); hold(1.0)
    F = w.t.front((-14.4, 0.0), (-14.4, 11.3), 13.9, 4.4, BRICK, part='brick', proud=0.0, yg=lambda s: 5.0, foot=0.93, seed=9); small(F, 8.6, 0.8, 8.0, 9.2); F.done(ends='', cap=False)
    w.t.face('brick', [(-14.4, w.V[0], 13.9), (-14.4, w.V[1], 13.9), (-14.4, w.vr, 17.6)], BRICK, (-1, 0, 0))
    # the small white house before it
    t = S.turn(K['main'], (1046.1, 969.6), -51.7, K['mainfine']); W0 = 0xf0ece2
    for a, b in (((4.0, -3.0), (-4.0, -3.0)), ((-4.0, 3.0), (4.0, 3.0)), ((-4.0, -3.0), (-4.0, 3.0)), ((4.0, 3.0), (4.0, -3.0))):
        F = t.front(a, b, 8.35, 4.5, W0, proud=0.0, yg=lambda s: 5.1, foot=0.94, seed=11, lit=0.3); L = F.L
        for i in range(round(L / 2.6)): s = L * (i + 0.5) / round(L / 2.6); small(F, s, 0.9, 7.0, 7.7, None, 0, nx=2, ny=1, depth=0.14, frame=0xc7d6dc) if i != 1 else gate(F, s, 1.0, 2.1, 0, 0x9fb9c9, 0.0, leaves=1, depth=0.14)
        foot(F, 0.4, 0.06, 0xc2bcb2); F.done(ends='', cap=False)
    for pts, o in (([(-4.4, -3.4, 8.3), (4.4, -3.4, 8.3), (1.2, 0, 9.8), (-1.2, 0, 9.8)], (0, -1, 2)), ([(4.4, 3.4, 8.3), (-4.4, 3.4, 8.3), (-1.2, 0, 9.8), (1.2, 0, 9.8)], (0, 1, 2)), ([(-4.4, 3.4, 8.3), (-4.4, -3.4, 8.3), (-1.2, 0, 9.8)], (-1, 0, 2)), ([(4.4, -3.4, 8.3), (4.4, 3.4, 8.3), (1.2, 0, 9.8)], (1, 0, 2))): t.face('paint', pts, dim(SLATE, 1.05), o)
    t.box('paint', -4.4, 4.4, -3.4, 3.4, 8.16, 8.3, dim(SLATE, 0.9), 't'); S.wall(*[(t.P(*p)[0] + S.o[0], t.P(*p)[1] + S.o[1]) for p in ((-4, -3), (-4, 3), (4, 3), (4, -3), (-4, -3))], top=8.2)


def terracotta():
    """C: terracotta plaster, grey pilaster strips, arched doors in pale casings, a wide gable over the middle of each long side."""
    T, C = 0xdb7448, 0xdcd8cc; hold(0.35); w = Ware(S, K, (1096.1, 940.1), -51.0, (-19.1, 19.0), (-6.9, 6.7), (12.45, 12.45), 0.0, 16.7, T, ZINC, seed=4, trim=C, over=0.8, roof2=0x8f969b); g = [(0.4, 6.6, 16.6)]
    for side in 'ns':
        F = w.front(side, gables=g, lit=0.35); gy, L = F.gy, F.L; y1 = F.top[0][1]; X = lambda u: w.s(side, u); E = [0.45, 4.6, L / 2 - 4.9, L / 2 + 4.9, L - 4.6, L - 0.45]
        for s in E: pil(F, s, y1 - 0.25, 0.9, C, 0.13)
        F.string(0, L, gy + 5.45, C, 0.26, 0.17); [F.box('plaster', a, b, 0, 0.13, y1 - 0.5, y1 - 0.02, C, 't') for a, b in ((0, L / 2 - 6.4), (L / 2 + 6.4, L))]
        for c in (4.6 + (L / 2 - 9.5) / 2, L / 2, L - 4.6 - (L / 2 - 9.5) / 2):
            for h in (-1, 1):
                for e in (1.95, 2.95): small(F, c + h * e, 0.62, gy + 3.3, gy + 5.15, None, 0, nx=1, ny=3, frame=0xe8e4da, depth=0.24)
                small(F, c + h * 2.45, 0.42, gy + 1.25, gy + 2.5, 'seg', 0.12, nx=1, ny=1, depth=0.24, blind=dim(T, 0.62))
            small(F, c, 1.35, gy + 3.55, gy + 5.15, None, 0, nx=2, ny=2, frame=0xe8e4da, depth=0.24); gate(F, c, 1.75, 2.95, 0.6, case=0.32, cc=0xe9e4d8, kind='glass', leaves=2, depth=0.35, frame=0x5a5f5c)
        for s in (2.5, L - 2.5): sign(F, s, gy + 4.4, 0.75, 'cross', dim(T, 0.55)); small(F, s, 0.42, gy + 1.25, gy + 2.5, 'seg', 0.12, nx=1, ny=1, depth=0.24, blind=dim(T, 0.62))
        m = X(0.4); [small(F, m + e, 0.95, gy + 6.5, gy + 8.4, 'seg', 0.14, sill=C, frame=0xe8e4da) for e in (-0.8, 0.8)]; [sign(F, m + e, gy + 7.6, 0.38, 'round') for e in (-3.0, 3.0)]; slopes(F, 0.36, 0.13, C, 'plaster')
        foot(F, 0.5, 0.08, 0xc9b7a8); pipes(F, [0.95, L / 2 - 5.6, L / 2 + 5.6, L - 0.95], y1 - 0.1, 0x55524f); w.close(F)
    for side in 'we':
        F = w.front(side, lit=0.4); gy, L = F.gy, F.L; f = 1 if side == 'e' else -1; X = lambda s: s if f > 0 else L - s
        for s in (0.45, L - 0.45): pil(F, s, F.topat(s) - 0.3, 0.9, C, 0.13)
        F.string(0, L, gy + 5.45, C, 0.26, 0.17); gate(F, X(3.0), 2.6, 3.0, 0.65, case=0.4, cc=0xe9e4d8, kind='glass', leaves=3, depth=0.4, frame=0x4a4144); small(F, X(9.6), 0.5, gy + 1.5, gy + 2.7, 'seg', 0.14, nx=1, ny=2, depth=0.24, blind=dim(T, 0.62)); gate(F, X(7.0), 1.1, 2.3, 0.3, 0x5b4a44, 0.2, 0xe9e4d8, leaves=1)
        sign(F, X(5.6), gy + 4.4, 0.42); sign(F, X(9.9), gy + 4.4, 0.36, 'round'); small(F, X(4.6), 1.35, gy + 6.4, gy + 8.0, 'seg', 0.18, nx=2, ny=3, sill=C, frame=0xe8e4da); small(F, X(9.0), 0.55, gy + 6.4, gy + 7.6, 'seg', 0.1, nx=1, ny=2, sill=C, frame=0xe8e4da); small(F, L / 2, 0.8, gy + 9.0, gy + 10.0, 'round', 0.4, sill=C, frame=0xe8e4da)
        slopes(F, 0.4, 0.13, C, 'plaster'); foot(F, 0.5, 0.08, 0xc9b7a8); w.close(F)
    w.roof(n=g, s=g, brackets=1.25); w.chimney(-9.0, 1.4, 1.2); w.chimney(10.0, 1.4, 1.2); w.walls(); hold(1.0)


def tall(w, side, rows, n, P, base=None, gates=(), doors=0x5e5a55, wide=0.85, strings=(), piers=0, first=None):
    """A long side of raw brick: rows of small windows under flat arches, strings with teeth between them, gates or low windows at the foot."""
    F = w.front(side, lit=0.05); gy, L = F.gy, F.L; y1 = F.top[0][1]; d = L / n; frieze(F, y1 - 1.0, 0.85, P, p=0.18)
    for y in strings: F.box('brick', 0, L, 0, 0.1, gy + y, gy + y + 0.26, P, ''); near(F).dentils(0, L, gy + y - 0.2, P, 0.2, 0.16, 0.3, 0.09, 'brick')
    for i in range(piers + 1 if piers else 0): pil(F, min(L - 0.45, max(0.45, L * i / piers)), y1 - 0.3, 0.8, P, 0.13, part='brick')
    for i in range(n):
        s = d * (i + 0.5)
        for a, b in rows: small(F, s, wide, gy + a, gy + b, arch=P, sill=0xcdb9a6, ny=3)
        if i in gates: gate(F, s, 2.2, 3.2, 0.5, doors, 0.3, P)
        elif first: small(F, s, wide * 0.9, gy + first[0], gy + first[1], arch=P, ny=2)
    foot(F, 0.6, 0.1, 0xb5a99b); w.close(F); return F


def gable(w, side, rows, P, par=0.0, doors=0x5e5a55, strings=(), door=True, extra=None):
    F = w.front(side, par=par, lit=0.05); gy, L = F.gy, F.L; slopes(F, 0.55, 0.16, P) if not par else None
    for y in strings: F.box('brick', 0, L, 0, 0.1, gy + y, gy + y + 0.26, P, ''); near(F).dentils(0, L, gy + y - 0.2, P, 0.2, 0.16, 0.3, 0.09, 'brick')
    for s in (0.45, L - 0.45): pil(F, s, F.topat(s) - 0.5 - par, 0.9, P, 0.13, part='brick')
    for a, b, k in rows:
        for i in range(k): s = L / 2 + (i - (k - 1) / 2) * 2.6; small(F, s, 0.9, gy + a, gy + b, arch=P, sill=0xcdb9a6) if gy + b + 0.4 < F.topat(s - 0.5) and gy + b + 0.4 < F.topat(s + 0.5) else None
    if door: gate(F, L / 2, 2.4, 3.2, 0.55, doors, 0.32, P)
    if extra: extra(F)
    foot(F, 0.6, 0.1, 0xb5a99b); w.close(F)


def four_floors():
    """D: the tall one: raw brick, three rows of small windows over a dark roof on posts with its loading platform."""
    P = dim(BRICK, 1.1); w = Ware(S, K, (1125.3, 963.7), -51.0, (-19.0, 18.4), (-4.0, 9.2), (19.2, 19.4), 2.7, 21.8, BRICK, SHEET, 'brick', seed=6, trim=0xdcd2c2, roof2=ZINC); R = ((6.6, 7.8), (9.4, 10.6), (11.7, 12.8))
    tall(w, 'n', R, 9, P, gates=(1, 3, 5, 7), strings=(5.7, 8.7), first=(1.9, 3.0)); tall(w, 's', R, 9, P, gates=(2, 6), strings=(5.7, 8.7), first=(1.6, 2.8), piers=3)
    gable(w, 'w', ((6.6, 7.8, 4), (9.4, 10.6, 4), (12.2, 13.4, 3)), P, 0.45, strings=(5.7, 8.7)); gable(w, 'e', ((6.6, 7.8, 4), (9.4, 10.6, 4), (12.2, 13.4, 3)), P, 0.45, strings=(5.7, 8.7))
    tone = lambda j, i, u: dim(RUST if (j * 5 + i) % 9 in (1, 5) else ZINC, 0.94 + 0.08 * ((j * 3 + i) % 3) / 2); w.roof(par=(0.45, 0.45), tone=tone); w.walls(); w.dock(-6.3, 15.4, -9.8, -4.0, 9.4, 10.6, SLATE, stairs=(-3.0, 11.0))
    # the raised attic at its back
    t = w.t; t.box('brick', -2.0, 6.4, 3.0, 9.35, 17.8, 23.3, dim(BRICK, 0.98), 'bt'); t.box('paint', -2.3, 6.7, 2.7, 9.7, 23.3, 23.6, ZINC, ''); F = t.front((-2.0, 9.36), (6.4, 9.36), 23.3, 19.0, BRICK, part='brick', proud=0.0, yg=lambda s: 5.0, foot=1.0, seed=8); [small(F, s, 1.0, 20.6, 22.0, arch=P) for s in (1.6, 4.2, 6.8)]; F.done(ends='', cap=False); [w.chimney(u, 1.6, 1.2) for u in (-12.0, 11.0)]


if __name__ == '__main__':
    for part in (yellow, brick, terracotta, four_floors): n0 = [len(k.f) for k in K.values()]; part(); print(part.__name__, *[len(k.f) - n for k, n in zip(K.values(), n0)], flush=True)
    for q in ((1052.5, 1002.3, -16.7, 2.7, 2.6), (1113.2, 969.9, 39.2, 0.8, 3.3)): S.free(*q[:3], q[3] + 0.8, q[4] + 0.8)          # (where the map's house reaches past this one)
    hide(S, (990.5, 974.8), (1055.7, 983.5), (1096.1, 940.1), (1125.3, 963.7), (1046.1, 969.6)); finish(S, K)
