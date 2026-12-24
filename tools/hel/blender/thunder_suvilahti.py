"""Suvilahti, the old gas and power works the lap goes round (tools/hel/blender/blocks.py), after street photographs of 2023 to 2026 and the air photo of
2026: the power plant of 1909 with its barrel-vaulted hall and two brick chimneys, the cream gasholder under its dome, the steel frame of the other one,
the old halls and workshops by the road, the hand-made skate park with its painted walls, the containers, masts and the walls everybody paints on.
What is painted on them is the game's own.

    /tmp/bv/bin/python tools/hel/blender/thunder_suvilahti.py
"""
import json
import math
import os
import random

import thunder_things as things
from blocks import C, DARK, STEEL, WHITE, Block, Fr, Kit, M, Point, Polygon, Site, arch, box, dim, finish, mast, mixed, mural, over, stack, unary_union, hel
from shapely.geometry import LineString

S = Site('thundergas', (1545.0, 8095.0), 2.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
CREAM, TRIM, BLACK, OCHRE = 0xe6d8bd, 0xf0e8d8, 0x4a484c, 0xdcb679
SHAPE = json.load(open(os.path.join(hel.ROOT, 'src', 'world', 'hel', 'thunder-shape.json')))
ROAD = unary_union([Polygon([SHAPE['L'][i], SHAPE['L'][(i + 1) % len(SHAPE['L'])], SHAPE['R'][(i + 1) % len(SHAPE['L'])], SHAPE['R'][i]]).buffer(0.01) for i in range(len(SHAPE['L']))])
E31, N31 = (0.5214, -0.8533), (0.8533, 0.5214)                        # (along the old halls' fronts towards the north-east, and out of them)


def inside(w, polys, d=0.6): return any(p.contains(Point(w.mid[0] + w.n[0] * d, w.mid[1] + w.n[1] * d)) for p in polys)


def powerplant():
    A = Block(S, k, f, 288, 1426, 8043, r=130, simp=1.0); F = Fr(S, (1425.8, 8074.5), E31, (-N31[0], -N31[1]))      # (t goes in from the front)
    hall, vault = F.poly(0, 45, 0, 28), F.poly(45, 68.6, 0, 45.5); wing = A.poly.difference(hall.buffer(0.3)).difference(vault.buffer(0.3)); base = F.poly(-7.5, 0, 2, 27.5)
    wings = [g.simplify(0.5) for g in getattr(wing, 'geoms', [wing]) if g.area > 40 and not base.buffer(1).contains(g.centroid)]
    # the long hall: a band of low windows under the eaves, dark slits between its bays; a dark roof with a white clerestory
    H = Block(S, k, f, poly=hall, top=13.0); prof = [(-0.5, 12.9), (5.0, 15.1), (5.0, 16.4), (9.0, 17.2), (19.0, 17.2), (23.0, 16.4), (23.0, 15.1), (28.5, 12.9)]
    for w in H.sides():
        if w.looks(31): 
            n = 8; b = w.L / n; R = [(i * b + 0.7, (i + 1) * b - 0.7, 11.6, 12.6) for i in range(n)] + [(i * b - 0.3, i * b + 0.3, 5.2, 12.6) for i in range(1, n)] + [(i * b + b / 2 - 1.5, i * b + b / 2 + 1.5, 4.7, 5.8) for i in range(n)]
            w.wall('plaster', CREAM, R, depth=0.18, nx=3, frame=0x4e4a48, lo=0x59616c, hi=0x8d97a3, cell=1.6)
            for i in range(n): w.box('plaster', i * b + 0.45, i * b + 0.65, 0, 0.08, 4.0, 12.9, TRIM, ''); w.box('plaster', (i + 1) * b - 0.65, (i + 1) * b - 0.45, 0, 0.08, 4.0, 12.9, TRIM, '')
        elif w.looks(122): w.wall('plaster', CREAM, [(11.0, 17.0, 9.6, 15.0), (3.0, 5.2, 9.0, 12.0), (22.8, 25.0, 9.0, 12.0)], Z=Polygon([(0, w.y0), (w.L, w.y0), (w.L, 13.0), *[(q[0], q[1] + 0.25) for q in prof[::-1]], (0, 13.0)]).intersection(box(0, -9, w.L, 30)), depth=0.2, nx=4, ny=4, frame=0xe9e4d8)
        elif not inside(w, wings): w.wall('plaster', CREAM, w.grid(8.2, 1, 4, 5.6, 1.6, 3.4, 0.6, 0.8), depth=0.2, nx=2, ny=3, frame=0x4e4a48)
    for (a, y0), (b, y1) in zip(prof, prof[1:]): over(k, F, [(a, y0), (b, y1)], 0, 45, TRIM if a == b else BLACK, 'plaster' if a == b else 'metal')
    for t, q in ((4.98, -1), (23.02, 1)):                            # (its clerestory's little windows, both sides)
        for i in range(11): s = 2.2 + i * 4.05; k.face('glass', [F.P(s, t + q * 0.02, 15.5), F.P(s + 1.0, t + q * 0.02, 15.5), F.P(s + 1.0, t + q * 0.02, 16.1), F.P(s, t + q * 0.02, 16.1)], 0x59616c, F.way(0, q))
    for i in range(6):                                               # (three-cornered skylights on the slope)
        s = 5.0 + i * 7.0
        for a, b, o in ((-1.5, 0, -1), (0, 1.5, 1)): k.face('panes', [F.P(s + a, 0.9 if a else 0.4, 13.35 if a else 14.5), F.P(s + b, 0.9 if b else 0.4, 13.35 if b else 14.5), F.P(s + b, 4.4, 14.9), F.P(s + a, 4.4, 14.9)], 0xdfe6ea, F.way(o * 0.6, -0.2, 0.8), uv=[(0.1, 0.2), (0.9, 0.2), (0.9, 0.8), (0.1, 0.8)])
        k.face('plaster', [F.P(s - 1.6, 0.38, 13.1), F.P(s + 1.6, 0.38, 13.1), F.P(s, 0.38, 14.6)], TRIM, F.way(0, -1))
    # the vaulted hall: three great windows in its gable, a glass monitor along its crown, white ribs over black
    V = Block(S, k, f, poly=vault, top=14.6); Wd = 23.6; Y = 19.3
    for w in V.sides():
        if w.L < 26:
            front = w.looks(31); Z = Polygon([(0, w.y0), (w.L, w.y0), *[(p[0], p[1] + 0.2) for p in arch(w.L, Y - 14.6, 14.6)][::-1]])
            if front: R = [(c - 2.35, c + 2.35, y0, y1) for c in (5.2, 11.8, 18.4) for y0, y1 in ((3.8, 7.4), (8.2, 14.0))]; w.wall('plaster', CREAM, R, Z=Z, depth=0.3, nx=3, ny=2, frame=0xf0ece2, lo=0x4d545e, hi=0x7f8994, cell=1.6)
            else:
                w.wall('plaster', CREAM, [(6.2 + i * 2.3, 7.3 + i * 2.3, 5.0, 14.2) for i in range(5)], Z=Z, depth=0.35, nx=1, ny=4, frame=0x4e4a48, lo=0x4d545e, hi=0x7f8994)
            for a, b in zip(arch(w.L, Y - 14.6, 14.6), arch(w.L, Y - 14.6, 14.6)[1:]): k.face('plaster', [w.P(a[0], 0.25, a[1] - 0.35), w.P(b[0], 0.25, b[1] - 0.35), w.P(b[0], 0.25, b[1] + 0.35), w.P(a[0], 0.25, a[1] + 0.35)], TRIM, w.N); k.face('plaster', [w.P(a[0], 0.25, a[1] + 0.35), w.P(b[0], 0.25, b[1] + 0.35), w.P(b[0], -0.4, b[1] + 0.35), w.P(a[0], -0.4, a[1] + 0.35)], TRIM, (0, 0, 1))
        else:
            n = 8; b = w.L / n; w.wall('plaster', CREAM, [(i * b + 0.9, (i + 1) * b - 0.9, 12.6, 14.0) for i in range(n)], Z=w.zone(8.0), depth=0.2, nx=4, frame=0x4e4a48, lo=0x4d545e, hi=0x7f8994)
            if not inside(w, wings, 1.5): w.face('plaster', w.zone(-9, 8.0), w.tone(CREAM))
            for i in range(n + 1): w.pier(min(w.L - 0.4, max(0.4, i * b)), 0.7, 0.35, 11.0, 14.6, TRIM)
    A0 = [(45 + p[0], p[1]) for p in arch(Wd, Y - 14.6, 14.6, 14)]; over(k, F, A0, 0, 45.5, BLACK, 'metal', along='t')
    for i in range(9):
        t = 0.7 + i * 5.5
        for a, b in zip(A0, A0[1:]): m = (a[0] + b[0]) / 2 - 56.8; k.face('metal', [F.P(a[0], t - 0.3, a[1] + 0.1), F.P(b[0], t - 0.3, b[1] + 0.1), F.P(b[0], t + 0.3, b[1] + 0.1), F.P(a[0], t + 0.3, a[1] + 0.1)], 0xe5e2da, F.way(m / 12, 0, 1))
    c = 45 + Wd / 2; mon = [(c - 2.1, 19.0), (c - 2.1, 20.0), (c, 21.2), (c + 2.1, 20.0), (c + 2.1, 19.0)]
    for a, b in zip(mon, mon[1:]):
        for i in range(12): t = 1.0 + i * 3.6; k.face('panes', [F.P(a[0], t, a[1]), F.P(a[0], t + 3.6, a[1]), F.P(b[0], t + 3.6, b[1]), F.P(b[0], t, b[1])], 0xd9e4ea, F.way((a[0] + b[0]) / 2 - c, 0, 1.0), lit=True, uv=[(0.08, 0.2), (0.92, 0.2), (0.92, 0.8), (0.08, 0.8)])
    for t, q in ((1.0, -1), (44.2, 1)): k.face('plaster', [F.P(p[0], t, p[1]) for p in mon], TRIM, F.way(0, q))
    # the lower wings with their tall windows
    for g in wings:
        W = Block(S, k, f, poly=g, top=11.8)
        for w in W.sides():
            if w.L < 1.2 or inside(w, [hall, vault, *[q for q in wings if q is not g]], 1.0): continue
            w.wall('plaster', CREAM, [*w.grid(4.0, 1, 3.5, 3.5, 1.35, 1.9, 0.2, 0.5), *w.grid(7.6, 1, 3.5, 3.5, 1.35, 2.6, 0.3, 0.5)] if w.L > 3 else [], depth=0.16, nx=2, ny=3, frame=0x4e4a48, lo=0x59616c, hi=0x8d97a3); w.line(7.1, 0.18, 0.08, TRIM)
            if w.looks(-60) and w.L > 40:
                w.box('metal', 8, 26, -1.2, -1.1, 12.1, 12.2, 0x3b3b40, ''); w.sign(17, 12.6, 'CIRCUS', 2.2, 0xf6f3ec, depth=0.2, o=-1.1)
                for i in range(10): k.bar('metal', w.P(8 + i * 2, -1.2, 11.8), w.P(8 + i * 2, -1.2, 14.6), 0.08, 0.08, 0x3b3b40, skip='az')
        W.roof(0x6c6862); W.coping(0xb9c4bd, 0.3, 0.25)
    # the low house under the chimneys, and the two of them
    L = Block(S, k, f, poly=base, top=7.0)
    for w in L.sides(): w.wall('plaster', CREAM, w.grid(3.4, 1, 3.4, 2.6, 1.7, 1.3, 1.3, 0.6), depth=0.15, nx=3, frame=0x59564f)
    L.skirt(3.2, 7.0, 9.0, 0x625f5c, 'metal', 0.4); L.roof(0x625f5c, 9.0, 'metal', poly=L.poly.buffer(-3.1, join_style=2))
    for x, z, h in ((1418.8, 8079.0, 63.5), (1397.9, 8067.6, 62.0)):
        u, v = S.uv((x, z)); q = 3.3; tone = lambda u, v, y: mixed(0xa85a45, 0x8a4a3c, min(1, max(0, (y - 40) / 24)))
        stack(k, u, v, [(4.4, 6.5), (3.1, 10.0), (2.75, 14.0), (2.15, 38.0), (1.65, h)], tone, bands=[(y, 0x8c8078) for y in range(18, int(h) - 1, 5)]); f.bar('metal', (u + 3.0, v, 9), (u + 1.75, v, h), 0.4, 0.05, 0x77706a)


def gasholders():
    # the cream one: thirty-six sides with pilasters, slits, an arched crown, a black dome and its lantern
    S.house(298, 1536, 8012, hide=True, r=75); c, r = (1536.3, 8013.0), 21.7; G = Block(S, k, f, poly=Polygon([(c[0] + r * math.cos(math.radians(i * 10 - 5)), c[1] + r * math.sin(math.radians(i * 10 - 5))) for i in range(36)]), y0=1.5, top=25.0)
    for i, w in enumerate(G.sides()):
        g = 6.0; w.face('brick', w.zone(-9, g), w.tone(0xa35843)); w.wall('plaster', dim(CREAM, 0.99), [(w.L / 2 - 0.42, w.L / 2 + 0.42, 9.0, 19.5)] if i % 2 else [], Z=w.zone(g), depth=0.3, nx=1, ny=8, frame=0x4e4a48, lo=0x3f444c, hi=0x6b737d, cell=0.84)
        w.line(g - 0.1, 0.35, 0.18, TRIM); w.pier(0.0, 0.9, 0.3, g, 25.6, TRIM); w.line(21.6, 0.3, 0.16, TRIM); w.line(24.6, 0.5, 0.4, TRIM)
        for j in range(5): s = (j + 0.5) * w.L / 5; f.face('plaster', [w.P(s + 0.26 * math.cos(math.pi * q / 6), 0.02, 23.4 + 0.45 * math.sin(math.pi * q / 6)) for q in range(7)] + [w.P(s - 0.26, 0.02, 22.4), w.P(s + 0.26, 0.02, 22.4)], 0xb79f7c, w.N)
    u, v = S.uv(c); R = 21.9; prof = [(R, 25.1)] + [(R * math.cos(a) , 25.1 + 9.0 * math.sin(a)) for a in [math.radians(q) for q in range(10, 81, 10)]]; n = 36
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda a, r, y: (u + r * math.cos(a), v + r * math.sin(a), y); k.face('metal', [q(a, r0, y0), q(b, r0, y0), q(b, r1, y1), q(a, r1, y1)], mixed(0x57555b, 0x6a686d, (i % 2) * 0.6), (math.cos((a + b) / 2) * (y1 - y0), math.sin((a + b) / 2) * (y1 - y0), r0 - r1))
    k.lathe('metal', u, v, [(4.4, 33.2), (4.0, 33.6), (3.4, 33.6), (3.4, 35.4), (3.9, 35.6), (1.6, 36.8), (0.0, 37.1)], 0x55535a, 14)
    for i in range(14): a = 2 * math.pi * (i + 0.5) / 14; k.face('panes', [(u + 3.33 * math.cos(a) - 0.5 * math.sin(a), v + 3.33 * math.sin(a) + 0.5 * math.cos(a), 34.0), (u + 3.33 * math.cos(a) + 0.5 * math.sin(a), v + 3.33 * math.sin(a) - 0.5 * math.cos(a), 34.0), (u + 3.33 * math.cos(a) + 0.5 * math.sin(a), v + 3.33 * math.sin(a) - 0.5 * math.cos(a), 35.2), (u + 3.33 * math.cos(a) - 0.5 * math.sin(a), v + 3.33 * math.sin(a) + 0.5 * math.cos(a), 35.2)], 0x9aa5b2, (math.cos(a), math.sin(a), 0), uv=[(0.1, 0.2), (0.9, 0.2), (0.9, 0.8), (0.1, 0.8)])
    # the steel one: a black tank of plates, fourteen posts, three rings of girders with their walks, crossed rods
    c, r, n = (1513.5, 8060.0), 26.0, 14; g = M.ground(*c); u, v = S.uv(c); y0, Y = g - 0.6, (g + 10.0, g + 20.3, g + 29.6, g + 38.2); q = lambda i, r, y: (u + r * math.cos(2 * math.pi * (i + 0.3) / n), v + r * math.sin(2 * math.pi * (i + 0.3) / n), y)
    IRON, RUST = 0x6d6a69, 0x8b6a57; m = 56
    for i in range(m):
        for rr, o in ((r, 1), (r - 0.4, -1)):
            a, b = [(u + rr * math.cos(2 * math.pi * j / m), v + rr * math.sin(2 * math.pi * j / m)) for j in (i, i + 1)]; N = (o * math.cos(2 * math.pi * (i + 0.5) / m), o * math.sin(2 * math.pi * (i + 0.5) / m), 0)
            for j in range(4): h0, h1 = y0 + (Y[0] - y0) * j / 4, y0 + (Y[0] - y0) * (j + 1) / 4; k.face('metal', [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], mixed(0x3c3b40, 0x8f8b88, 0.0 if j < 3 or (i * 7) % 5 else 0.55), N)
    k.lathe('metal', u, v, [(r - 0.6, Y[0]), (r + 1.0, Y[0]), (r + 1.0, Y[0] + 0.18), (r - 0.6, Y[0] + 0.2)], IRON, m, cap=False); k.lathe('metal', u, v, [(r - 0.6, y0 + 0.8), (0.0, y0 + 0.9)], 0x8f8779, m, cap=False)
    C.rail(f, S, [(c[0] + (r + 0.95) * math.cos(2 * math.pi * j / 42), c[1] + (r + 0.95) * math.sin(2 * math.pi * j / 42)) for j in range(42)], Y[0] + 0.2, 1.1, IRON, 2)
    for i in range(n):
        k.bar('metal', q(i, r + 0.3, y0), q(i, r + 0.3, g + 40.6), 0.62, 0.5, mixed(IRON, RUST, (i * 5 % 7) / 9), skip='a'); k.bar('metal', q(i, r + 0.3, Y[3] - 0.5), q(i, r + 0.3, Y[3] + 1.0), 1.0, 1.0, IRON)
        for y in Y[1:]:
            for d, w in ((0.0, 0.3), (-1.1, 0.2)): k.bar('metal', q(i, r + 0.3, y + d), q(i + 1, r + 0.3, y + d), w, 0.16, IRON if y != Y[3] else mixed(IRON, 0x9a9896, 0.3), skip='az')
            for j in range(6):
                P = lambda t, h: tuple(a + (b - a) * t for a, b in zip(q(i, r + 0.3, y + h), q(i + 1, r + 0.3, y + h))); f.bar('metal', P(j / 6, -1.1 * (j % 2)), P((j + 1) / 6, -1.1 * ((j + 1) % 2)), 0.08, 0.08, IRON, skip='az')
            if y != Y[3]: k.face('metal', [q(i, r - 0.5, y + 0.1), q(i + 1, r - 0.5, y + 0.1), q(i + 1, r + 0.9, y + 0.1), q(i, r + 0.9, y + 0.1)], IRON, (0, 0, 1)); k.face('metal', [q(i, r - 0.5, y + 0.05), q(i + 1, r - 0.5, y + 0.05), q(i + 1, r + 0.9, y + 0.05), q(i, r + 0.9, y + 0.05)], dim(IRON, 0.7), (0, 0, -1)); [f.bar('metal', q(i, r + 0.9, y + h), q(i + 1, r + 0.9, y + h), 0.05, 0.05, IRON, skip='az') for h in (0.6, 1.15)]
        for a, b in zip(Y, Y[1:]): k.bar('metal', q(i, r + 0.3, a + 0.2), q(i + 1, r + 0.3, b - 1.1), 0.09, 0.09, IRON, skip='az'); k.bar('metal', q(i + 1, r + 0.3, a + 0.2), q(i, r + 0.3, b - 1.1), 0.09, 0.09, IRON, skip='az')


def hall303():
    """Ochre plaster coming off, white pilasters, arched lights over pairs of windows; a black roof broken in two with a monitor."""
    B = Block(S, k, f, 303, 1575, 8055, simp=1.0, top=13.4); worn = lambda c: (lambda u, v, y: mixed(c, 0xc9c0b2, 0.5 + 0.5 * math.sin(u * 1.7 + y * 2.3) * math.sin(v * 1.3 - y * 1.1 + u * 0.6)) if math.sin(u * 0.9 + v * 1.1) + math.sin(y * 1.9 + u) > 0.7 else c)
    long = [w for w in B.sides() if w.L > 28]; L = max(w.L for w in long); W = max(w.L for w in B.sides() if w.L < 25); prof = [(-0.45, 13.3), (1.6, 15.6), (7.4, 17.4), (7.4, 18.4), (W / 2, 18.9), (W - 7.4, 18.4), (W - 7.4, 17.4), (W - 1.6, 15.6), (W + 0.45, 13.3)]
    for w in B.sides():
        if w.L < 3: w.face('plaster', w.poly, w.tone(OCHRE)); continue
        n = 6 if w.L > 28 else 3; b = w.L / n; R = [(i * b + b / 2 + d - 0.45, i * b + b / 2 + d + 0.45, y0, y1) for i in range(n) for d in (-0.75, 0.75) for y0, y1 in ((4.2, 5.9), (7.2, 9.0))]
        Z = None if w.L > 28 else Polygon([(0, w.y0), (w.L, w.y0), *[(q[0] * w.L / W, q[1] + 0.2) for q in prof[1:-1]][::-1]]).union(box(0, w.y0, w.L, 13.4))
        w.wall('plaster', OCHRE, R, Z=Z, depth=0.2, nx=1, ny=4, frame=0xe6dfd0, lo=0x4d545e, hi=0x8d97a3, cell=1.0)
        for i in range(n):
            c = (i + 0.5) * b; A = [w.P(p[0], 0.02, p[1]) for p in arch(2.5, 1.2, 10.4, 10, c - 1.25)]; k.face('glass', A, 0x59616c, w.N); f.bar('metal', w.P(c, 0.05, 10.4), w.P(c, 0.05, 11.6), 0.06, 0.06, 0xe6dfd0); f.bar('metal', w.P(c - 1.2, 0.05, 10.42), w.P(c + 1.2, 0.05, 10.42), 0.08, 0.08, 0xe6dfd0)
        for i in range(n + 1): s = min(w.L - 0.45, max(0.45, i * b)); w.pier(s, 0.9, 0.14, w.g - 0.5, 13.0, TRIM)
        w.line(12.5, 0.8, 0.16, TRIM); w.box('stone', 0, w.L, 0, 0.18, w.g - 0.5, w.g + 0.6, 0xa39c90, 'b')
        for i in range(5):                                           # (where the plaster is off)
            r = random.Random(f'{w.deg:.0f}{i}'); s, y, a, h = r.uniform(1, w.L - 1), r.uniform(5, 12), r.uniform(0.6, 1.8), r.uniform(0.4, 1.2); q = [w.P(min(w.L, max(0, s + a * math.cos(t) * r.uniform(0.6, 1.1))), 0.012, y + h * math.sin(t) * r.uniform(0.6, 1.1)) for t in [j * math.pi / 5 for j in range(10)]]; [k.face('plaster', [w.P(s, 0.012, y), q[j], q[(j + 1) % 10]], 0xd3cbbd, w.N) for j in range(10)]
    w = long[0]; F = Fr(S, w.at(0), w.t, (-w.n[0], -w.n[1]))
    for a, b in zip(prof, prof[1:]): over(k, F, [a, b], 0, L, TRIM if a[0] == b[0] else BLACK, 'plaster' if a[0] == b[0] else 'metal')


def old301():
    """The two old workshops end to end, each under a flat arch: grey and ochre plaster half gone, a red brick foot."""
    B = Block(S, k, f, 301, 1628, 8085, simp=1.0, top=11.6); F = Fr(S, (1609.7, 8066.5), (0.848, 0.530), (-0.530, 0.848)); GREY = 0xcbc3b4; parts_ = [(0.0, 24.6, 16.0), (24.6, 52.0, 21.2)]
    for j, (s0, s1, t1) in enumerate(parts_):
        t0 = 0.0 if j == 0 else -1.2; P = F.poly(s0, s1, t0, t1); A = Block(S, k, f, poly=P, top=11.0); w1 = t1 - t0
        for w in A.sides():
            gable = abs(w.L - w1) < 0.4
            if gable:
                Z = Polygon([(0, w.y0), (w.L, w.y0), *[(p[0], p[1] + 0.25) for p in arch(w.L, 3.6, 11.0)][::-1]])
                R = [(w.L * 0.3 - 0.9, w.L * 0.3 + 0.9, 8.2, 11.0), (w.L * 0.42, w.L * 0.42 + 1.8, w.g + 0.1, w.g + 2.7)] if w.looks(32) else [(w.L / 2 + d - 1.1, w.L / 2 + d + 1.1, 6.0, 10.4) for d in (-4.2, 0, 4.2)]
                w.wall('plaster', lambda u, v, y: mixed(GREY, OCHRE, min(1, max(0, 0.5 + math.sin(u * 0.8 + y * 1.1) * 0.7))), R, Z=Z, depth=0.14, nx=2, ny=3, frame=0x6d625a, lo=0x59616c, hi=0x8d97a3, reveal=0xb9b0a1)
                C_ = [(p[0], p[1] + 0.25) for p in arch(w.L, 3.6, 11.0)]
                for a, b in zip(C_, C_[1:]): k.face('plaster', [w.P(a[0], 0.3, a[1] - 0.3), w.P(b[0], 0.3, b[1] - 0.3), w.P(b[0], 0.3, b[1] + 0.1), w.P(a[0], 0.3, a[1] + 0.1)], 0xd9d1c1, w.N); k.face('metal', [w.P(a[0], 0.3, a[1] + 0.1), w.P(b[0], 0.3, b[1] + 0.1), w.P(b[0], -0.6, b[1] + 0.1), w.P(a[0], -0.6, a[1] + 0.1)], 0x8b8781, (0, 0, 1)); k.face('plaster', [w.P(a[0], 0.3, a[1] - 0.3), w.P(b[0], 0.3, b[1] - 0.3), w.P(b[0], 0, b[1] - 0.3), w.P(a[0], 0, a[1] - 0.3)], 0x9a9184, (0, 0, -1))
                if w.looks(32): awn = w.L * 0.42 + 0.9; w.box('metal', awn - 1.3, awn + 1.3, 0, 1.0, w.g + 2.9, w.g + 3.02, 0x8d8a84, ''); w.pipe(w.L - 0.7, w.g, 11.0, 0xb9b4aa)
                for i in range(9): r = random.Random(f'g{j}{w.deg:.0f}{i}'); s, y, a, h = r.uniform(1.5, w.L - 1.5), r.uniform(5, 11.5), r.uniform(0.7, 2.2), r.uniform(0.4, 1.3); q = [w.P(min(w.L, max(0, s + a * math.cos(t) * r.uniform(0.55, 1.1))), 0.012, y + h * math.sin(t) * r.uniform(0.55, 1.1)) for t in [e * math.pi / 5 for e in range(10)]]; col = r.choice((0xd9d2c4, 0xd6a96a, 0xbfb6a6)); [k.face('plaster', [w.P(s, 0.012, y), q[e], q[(e + 1) % 10]], col, w.N) for e in range(10)]
            else:
                n = max(2, round(w.L / 3.9)); b = w.L / n; w.wall('plaster', 0xd9cfbc, [((i + 0.5) * b - 0.75, (i + 0.5) * b + 0.75, 5.6, 9.8) for i in range(n)], depth=0.2, nx=2, ny=4, frame=0x6d625a, lo=0x59616c, hi=0x8d97a3)
                for i in range(n + 1): w.pier(min(w.L - 0.3, max(0.3, i * b)), 0.6, 0.16, w.g - 0.5, 10.8, 0xe3dac9)
            w.box('brick', 0, w.L, 0, 0.1, w.g - 0.6, w.g + 0.9, 0xb0604c, 'b')
        over(k, F, [(t0 + p[0], p[1]) for p in arch(w1, 3.6, 11.0, 12)], s0, s1, 0x5d5b5d, 'metal')
    u, v = S.uv(F.xz(30, 9)); k.box('metal', u - 0.6, u + 0.6, v - 0.6, v + 0.6, 14, 17.2, 0x5a5552)


def yellow(base, x, z, blind):
    """The long yellow workshops by the road: a grey tin edge, blind windows, the works' own black poster boards."""
    B = Block(S, k, f, base, x, z, simp=0.8, top=10.6 if base == 288 else 11.4); col = 0xdcbb7c
    for w in B.sides():
        if w.L < 2: w.face('plaster', w.poly, w.tone(col)); continue
        shut = blind(w); up = w.grid(6.6, 1, 3.4, 3.5, 1.7, 2.1, 0.8, 0.9); low = w.grid(w.g + 1.0, 1, 3, 3.5, 1.5, 1.1, 0.4, 0.9); w.wall('plaster', col, up if shut else up + low, depth=0.1 if shut else 0.16, nx=2, ny=2, kind='panes', frame=0xa8895a if shut else 0x6d625a, lo=0x59616c, hi=0x9aa5b2)
        if shut:
            for r in up: w.face('plaster', box(r[0] + 0.08, r[2] + 0.08, r[1] - 0.08, r[3] - 0.08), dim(col, 0.95), -0.03)
            n = 4; s0 = w.L * 0.55
            for i in range(n):
                a = s0 + i * 2.2; w.box('metal', a, a + 2.1, 0, 0.08, w.g + 0.7, w.g + 2.9, 0x2f2e33, ''); f.face('paint', [w.P(a + 0.12, 0.1, w.g + 0.8), w.P(a + 1.98, 0.1, w.g + 0.8), w.P(a + 1.98, 0.1, w.g + 2.8), w.P(a + 0.12, 0.1, w.g + 2.8)], 0x232227 if i != 2 else 0xcfa83f, w.N)
                if i != 2: w.small(lambda: w.sign(a + 1.05, w.g + 1.75, 'SUVILAHTI', 0.24, 0xe9e6df, depth=0.01, o=0.11))
                mural(f, w.P, w.N, a + 0.2, a + 1.9, w.g + 0.85, w.g + 1.6, seed=f'{base}{i}', o=0.11)
            for s in (w.L - 1.1, w.L - 2.3): q = w.P(s, 0.35, 9.7); f.lathe('metal', q[0], q[1], [(0.05, 9.5), (0.3, 9.9), (0.32, 9.92), (0.06, 9.6)], 0x8f8f8d, 10)
        w.box('metal', 0, w.L, -0.2, 0.3, B.top - 0.35, B.top + 0.12, 0x9ea3a5, '')
    B.roof(0x8a867f)


def boxes():
    """Two windowless concrete halls of the net company by the shore road, and the long wall before them that is painted anew each week."""
    for base in (357, 352):
        B = Block(S, k, f, base, 1415, 8140, simp=0.8)
        for w in B.sides():
            w.face('panels', w.poly, w.tone(0xbdbab4))
            for i in range(int(w.L / 1.4)): w.small(lambda: w.box('concrete', i * 1.4 + 0.6, i * 1.4 + 0.75, 0, 0.12, w.g, B.top - 0.3, 0xcac7c0, 'b'))
        B.roof(0x9a968f); B.coping(0x8f9496, 0.35, 0.1)
    paintwall([(1411.5, 8165.0), (1433.0, 8129.5)], 2.7, 'a')


def paintwall(line, h, seed, cap=0xb9b4ab, solid=True):
    for i, (a, b) in enumerate(zip(line, line[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0]); g = [M.ground(a[0] + e[0] * L * j / 8, a[1] + e[1] * L * j / 8) for j in range(9)]; y0, y1 = min(g) - 0.5, max(g) + h; F = Fr(S, a, e, n); m = max(g) - 0.0
        for q in (1, -1):
            P = lambda s, o, y, q=q: F.P(s, q * (0.13 + o), y); k.face('concrete', [P(0, 0, y0), P(L, 0, y0), P(L, 0, y1), P(0, 0, y1)], 0xb5b0a7, F.way(0, q)); mural(k, P, F.way(0, q), 0.15, L - 0.15, m + 0.12, y1 - 0.08, seed=f'{seed}{i}{q}', near=f)
        k.face('concrete', [F.P(0, -0.2, y1), F.P(L, -0.2, y1), F.P(L, 0.2, y1), F.P(0, 0.2, y1)], cap, (0, 0, 1)); [k.face('concrete', [F.P(s, -0.13, y0), F.P(s, 0.13, y0), F.P(s, 0.13, y1), F.P(s, -0.13, y1)], cap, F.way(o, 0)) for s, o in ((0, -1), (L, 1))]
        if solid: S.wall(a, b, top=y1, both=True)


def skatepark():
    """The skate park its users built: walls of old concrete under one slab, quarter pipes and a bowl of pale concrete inside, a fence of old bicycle frames
    along its edge."""
    P = Polygon([(1634, 8157), (1652, 8159), (1658, 8172), (1653, 8197), (1640, 8198), (1622, 8189), (1613, 8180), (1626, 8165)]).difference(ROAD.buffer(3.6)); P = max(getattr(P, 'geoms', [P]), key=lambda g: g.area).simplify(0.8); P = hel_orient(P)
    c = list(P.exterior.coords); g = max(M.ground(*q) for q in c); r = random.Random(4); top = g + 1.75; paintwall(c, 1.75, 'sk')
    In = lambda d: max(getattr(P.buffer(-d, join_style=2), 'geoms', [P.buffer(-d, join_style=2)]), key=lambda g: g.area)
    from blocks import C as CT
    ring = [(1.5, top), (2.0, g + 1.05), (2.7, g + 0.55), (3.6, g + 0.22), (4.8, g + 0.1)]                     # (a deck a stride and a half wide round it, then a quarter pipe down)
    for t in CT.traps(P.difference(In(1.5))): k.face('concrete', [(*S.uv(q), top) for q in t], 0xd9d3ca, (0, 0, 1))
    A = orient_like(P.buffer(-1.5, join_style=2).simplify(0.3)); pts = lambda d: [inset(P, i, d) for i in range(len(c) - 1)]
    for (d0, y0), (d1, y1) in zip(ring, ring[1:]):
        a, b = pts(d0), pts(d1)
        for i in range(len(a)):
            j = (i + 1) % len(a); q = [(*S.uv(a[i]), y0), (*S.uv(a[j]), y0), (*S.uv(b[j]), y1), (*S.uv(b[i]), y1)]; h = r.choice((0xe6dfd4, 0xf0d9e4, 0xd6e6ea, 0xeee3c4)); k.face('concrete', q, h, (0, 0, 1))
    F = Polygon(pts(4.8)); F = F if F.is_valid else F.buffer(0)
    for t in CT.traps(F): k.face('concrete', [(*S.uv(q), g + 0.1) for q in t], lambda u, v, y: mixed(0xdfd8cd, 0xe9c9d3, 0.5 + 0.5 * math.sin(u * 0.7) * math.sin(v * 0.8)), (0, 0, 1))
    m = F.centroid
    for x, z, a, L_, W_, h in ((m.x - 3, m.y - 4, 0.5, 6, 3.2, 0.9), (m.x + 5, m.y + 6, 2.0, 5, 2.4, 0.7), (m.x - 1, m.y + 9, 1.2, 4.5, 1.2, 0.5)):    # (ledges and a pyramid)
        e = (math.cos(a), math.sin(a)); Q = Fr(S, (x, z), e, (-e[1], e[0])); lo, hi = g + 0.1, g + 0.1 + h; o = [(-L_ / 2, -W_ / 2), (L_ / 2, -W_ / 2), (L_ / 2, W_ / 2), (-L_ / 2, W_ / 2)]; t = [(p[0] * 0.55, p[1] * 0.55) for p in o]; col = r.choice((0x7ad0c4, 0xee9fbe, 0xf3d57e)); k.face('concrete', [Q.P(*p, hi) for p in t], 0xe9e3d9, (0, 0, 1)); [k.face('concrete', [Q.P(*o[i], lo), Q.P(*o[(i + 1) % 4], lo), Q.P(*t[(i + 1) % 4], hi), Q.P(*t[i], hi)], col, Q.way((o[i][0] + o[(i + 1) % 4][0]) / L_, (o[i][1] + o[(i + 1) % 4][1]) / W_, 0.4)) for i in range(4)]
    for i in range(len(c) - 1):                                      # (old bicycle frames welded one to the other, wheels among them)
        a, b = c[i], c[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0]); Q = Fr(S, a, e, n); s = 0.8
        if (a[1] + b[1]) / 2 > 8185: continue
        while s < L - 1.6:
            h = top + r.uniform(0.5, 1.5); col = r.choice((0x9b4a3e, 0x5a6d8f, 0x6e6a68, 0xb9b4ab, 0x7c8f6a)); p = [(s, h - 0.4), (s + 0.55, h - 0.5), (s + 1.15, h + 0.12), (s + 0.4, h + 0.2)]; q = lambda i: Q.P(p[i][0], 0.0, p[i][1])
            for x, y in ((0, 1), (1, 2), (2, 3), (3, 0), (3, 1)): f.tube('metal', [q(x), q(y)], 0.025, col, 4)
            f.tube('metal', [Q.P(s + 0.4, 0, top - 0.05), q(3)], 0.03, 0x6e5a50, 4)
            if r.random() < 0.5: o = (s + 1.3, h + 0.2); f.tube('metal', [Q.P(o[0] + 0.33 * math.cos(t * math.pi / 5), 0, o[1] + 0.33 * math.sin(t * math.pi / 5)) for t in range(11)], 0.02, 0x3d3c40, 4); [f.bar('metal', Q.P(o[0] - 0.32 * math.cos(t), 0, o[1] - 0.32 * math.sin(t)), Q.P(o[0] + 0.32 * math.cos(t), 0, o[1] + 0.32 * math.sin(t)), 0.012, 0.012, 0x9a9896) for t in (0.2, 1.2, 2.3)]
            s += r.uniform(1.1, 1.9)
    q = max(c, key=lambda p: p[0] * 0.6 - p[1]); x, z = q[0] + 1.6, q[1] - 1.0; mast(S, k, f, x, z, 44.0, w=1.7, col=0x9c8d86, crown=False); S.post(x, z, 0.9, M.ground(x, z) + 5)


def hel_orient(P):
    from shapely.geometry.polygon import orient
    return orient(P, 1)


orient_like = hel_orient


def inset(P, i, d):
    """Corner i of P moved in by d from both its sides (P's corners turn against the clock in x, z)."""
    c = list(P.exterior.coords)[:-1]; a, b, e = c[i - 1], c[i], c[(i + 1) % len(c)]
    def nrm(p, q): L = math.hypot(q[0] - p[0], q[1] - p[1]); return (-(q[1] - p[1]) / L, (q[0] - p[0]) / L)
    m, n = nrm(a, b), nrm(b, e); g = 1 + m[0] * n[0] + m[1] * n[1]; g = max(g, 0.35); return (b[0] + d * (m[0] + n[0]) / g, b[1] + d * (m[1] + n[1]) / g)


def container(x, z, deg, col, seed, long=6.1):
    """A shipping container, its long sides painted over."""
    a = math.radians(deg); Q = Fr(S, (x, z), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))); g = min(M.ground(*Q.xz(s, t)) for s in (-long / 2, long / 2) for t in (-1.2, 1.2)); h = g + 2.6; l = long / 2
    for s0, t0, s1, t1, N in ((-l, -1.22, l, -1.22, Q.way(0, -1)), (l, 1.22, -l, 1.22, Q.way(0, 1)), (l, -1.22, l, 1.22, Q.way(1, 0)), (-l, 1.22, -l, -1.22, Q.way(-1, 0))):
        L = math.hypot(s1 - s0, t1 - t0); P = lambda s, o, y: Q.P(s0 + (s1 - s0) * s / L + (o if N == Q.way(1, 0) else -o if N == Q.way(-1, 0) else 0), t0 + (t1 - t0) * s / L + (o if N == Q.way(0, 1) else -o if N == Q.way(0, -1) else 0), y)
        k.face('metal', [P(0, 0, g - 0.3), P(L, 0, g - 0.3), P(L, 0, h), P(0, 0, h)], col, N)
        if L > 3: mural(k, P, N, 0.2, L - 0.2, g + 0.2, h - 0.25, seed=seed, near=f)
        for i in range(int(L / 0.28)): f.face('metal', [P(0.14 + i * 0.28, 0.09, g + 0.15), P(0.22 + i * 0.28, 0.09, g + 0.15), P(0.22 + i * 0.28, 0.09, h - 0.15), P(0.14 + i * 0.28, 0.09, h - 0.15)], dim(col, 0.92), N) if L < 3 else None
        for y in (g, h - 0.12): k.bar('metal', P(0, 0.02, y + 0.06), P(L, 0.02, y + 0.06), 0.12, 0.14, dim(col, 0.85), skip='az')
    k.face('metal', [Q.P(*p, h) for p in ((-l, -1.22), (l, -1.22), (l, 1.22), (-l, 1.22))], dim(col, 0.95), (0, 0, 1)); S.wall(*[Q.xz(*p) for p in ((-l, -1.22), (-l, 1.22), (l, 1.22), (l, -1.22), (-l, -1.22))], top=h, both=True)


def yard():
    container(1672.5, 8095.5, 12, 0x5f86b0, 'c1', 12.2); container(1701, 8088, -8, 0x7d8f86, 'c2')
    for x, z, h in ((1441.5, 8089.0, 27.0), (1594.0, 8098.0, 26.0)): mast(S, k, f, x, z, h)
    for x, z, s in ((1697.0, 8103.5, 1.5), (1694.2, 8104.6, 1.0)):      # (boulders on the mound, painted too)
        u, v = S.uv((x, z)); g = M.ground(x, z); r = random.Random(x); m = 9; R = [[(u + s * w * r.uniform(0.85, 1.1) * math.cos(2 * math.pi * i / m), v + s * w * r.uniform(0.85, 1.1) * math.sin(2 * math.pi * i / m), g + s * h) for i in range(m)] for w, h in ((1.15, -0.3), (1.1, 0.35), (0.75, 0.85))] + [[(u, v, g + s * 1.0)] * m]
        for a, b in zip(R, R[1:]):
            for i in range(m): j = (i + 1) % m; k.face('stone', [a[i], a[j], b[j], b[i]][:3 if b[0] == b[1] else 4], r.choice((0xe2806a, 0xf0c25c, 0x7ab8c4, 0xd9d3ca, 0xb48cc4, 0xc9c2b8)), (a[i][0] + a[j][0] - 2 * u, a[i][1] + a[j][1] - 2 * v, s))
    for x, z in ((1487, 8118), (1540, 8150), (1583, 8112)):             # (lamp masts with four heads on a crossbar)
        u, v = S.uv((x, z)); g = M.ground(x, z); k.lathe('metal', u, v, [(0.16, g - 0.2), (0.13, g + 8), (0.09, g + 16.5)], 0xaeb0b0, 8); k.bar('metal', (u - 2.0, v + 0.5, g + 16.4), (u + 2.0, v - 0.5, g + 16.4), 0.1, 0.1, 0x9a9c9c); [k.bar('metal', (u + e, v - e / 4 - 0.25, g + 16.7), (u + e, v - e / 4 + 0.35, g + 16.9), 0.5, 0.16, 0x55565a) for e in (-1.9, -1.1, 1.1, 1.9)]
        S.post(x, z, 0.2, g + 6)


powerplant(); gasholders(); hall303(); old301(); yellow(305, 1625, 8122, lambda w: w.looks(32) or w.looks(122)); yellow(288, 1605, 8156, lambda w: w.looks(32)); boxes(); skatepark(); yard()
things.gasworks(S, k, f)
finish(S, k, f)
