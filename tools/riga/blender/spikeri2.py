"""The warehouses beside Riga's Central Market, the four painted ones along Pragas iela (tools/riga/blender/warekit.py): the pinkish one with its iron stair, the pale
yellow market office with the red roof, the yellow hall with tall steel windows and the city's arms, and the hostel with turrets on its gables and a stone stair.

    /tmp/bv/bin/python tools/riga/blender/spikeri2.py
"""
import math

from riga import Kit, Site, dim
import fronts
from parts import hold
from tirguskit import finish, foot, near
from warekit import DARK, EDGE, FRAME, gate, GLASS, hide, pil, pipes, shops, sign, slopes, small, trio, Ware

S = Site('spikeri2', (1150.0, 848.0), 5.0); K = {n: Kit(S.y0) for n in ('main', 'mainfine')}
SHEET, SLATE, ZINC, REDROOF = 0xaab4ba, 0x6f767d, 0xc3cacd, 0xb55f50


def bars(F, s0, s1, o, y, h=1.0, col=0x4c5358, every=0.24):
    """A railing before a front, o out."""
    G = near(F); G.box('metal', s0, s1, o - 0.03, o, y + h - 0.05, y + h, col, ''); n = max(2, round((s1 - s0) / every))
    for i in range(n + 1): s = s0 + (s1 - s0) * i / n; G.box('metal', s - 0.014, s + 0.014, o - 0.026, o - 0.004, y, y + h - 0.05, col, 'tb')


def pinkish():
    """E: pinkish plaster, pale strips and a band of three lines, small barred windows, a grey-green gate; iron landings on its gable."""
    P, C = 0xecc7ae, 0xf3e8d6; hold(0.6); w = Ware(S, K, (1128.3, 896.5), -51.0, (-20.9, 17.2), (-4.8, 8.9), (14.9, 15.0), 2.2, 18.2, P, SLATE, seed=1, trim=C, roof2=ZINC)
    def band(F, a, b, gy):
        for y, h, p in ((4.55, 0.2, 0.05), (4.85, 0.2, 0.08), (5.15, 0.3, 0.12)): F.box('plaster', a, b, 0, p, gy + y, gy + y + h, C, '')
    for side in 'ns':
        F = w.front(side); gy, L = F.gy, F.L; y1 = F.top[0][1]; n = 6; d = L / n; band(F, 0, L, gy); F.box('plaster', 0, L, 0, 0.12, y1 - 0.55, y1 - 0.02, C, 't')
        for i in range(n + 1): pil(F, min(L - 0.45, max(0.45, d * i)), y1 - 0.2, 0.9, C, 0.14)
        for i in range(n):
            m = d * (i + 0.5)
            for e in (-1.75, 0, 1.75): small(F, m + e, 0.62, gy + 7.0, gy + 8.15, sill=C, nx=2, ny=3, blind=dim(P, 0.8) if (i * 3 + int(e)) % 5 == 0 else None)
            if i == (0 if side == 'n' else 4): gate(F, m + 0.6, 2.9, 2.9, 0.4, 0xb9c9bd, 0.0, leaves=2, depth=0.18); small(F, m - 1.9, 0.72, gy + 1.5, gy + 3.0, sill=C, nx=3, ny=3)
            elif i == 3: small(F, m, 1.5, gy + 6.2, gy + 8.1, None, 0, nx=2, ny=2) if False else gate(F, m, 1.2, 2.3, 0, 0x8d9f98, 0.0, leaves=1, depth=0.2); [small(F, m + e, 0.6, gy + 1.5, gy + 2.7, sill=C, blind=dim(P, 0.8)) for e in (-1.9, 1.9)]
            else: [small(F, m + e, 0.6, gy + 1.5, gy + 2.7, sill=C, nx=2, ny=3, blind=dim(P, 0.8) if (i + e) % 2 > 1 else None) for e in (-1.5, 1.5)]
        foot(F, 0.45, 0.07, 0xc9b9ac); pipes(F, [d * 1.0 + 0.65, d * 4 + 0.65], y1 - 0.1, 0xe2cfbf); w.close(F, [gy + 4.0])
    for side in 'we':
        F = w.front(side, par=0.4); gy, L = F.gy, F.L; band(F, 0, L, gy); m = L / 2
        for s in (0.45, m - 2.0, m + 2.0, L - 0.45): pil(F, s, F.topat(s) - 0.7, 0.8, C, 0.14)
        for s in (2.9, L - 2.9): small(F, s, 0.72, gy + 6.7, gy + 8.0, sill=C); small(F, s, 0.72, gy + 1.5, gy + 2.9, sill=C, blind=dim(P, 0.8) if s < m else None)
        small(F, m, 0.8, gy + 10.0, gy + 11.3, 'round', 0.4, sill=C)
        gate(F, m, 1.7, 2.6, 0.3, 0x8d9f98, 0.0, depth=0.22); o = F.cut(m, 1.5, gy + 5.75, gy + 8.0, depth=0.25); F.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.25, 0x8a9a94, 'boards')
        if side == 'w':                                                                # (its landing, and the iron ladder up to it)
            G = near(F); F.box('metal', m - 1.3, m + 2.6, 0.02, 1.15, gy + 5.62, gy + 5.72, 0x55605c, ''); bars(F, m - 1.3, m + 2.6, 1.15, gy + 5.72); [G.k.bar('metal', G.P(s, 0.0, gy + 4.5), G.P(s, 1.1, gy + 5.6), 0.06, 0.06, 0x55605c) for s in (m - 1.2, m + 2.5)]
            [G.box('metal', s, s + 0.05, 0.62, 0.67, gy + 0.4, gy + 9.4, 0x55605c, '') for s in (m + 1.85, m + 2.35)]; [G.box('metal', m + 1.9, m + 2.35, 0.63, 0.66, gy + 0.6 + 0.4 * i, gy + 0.63 + 0.4 * i, 0x55605c, '') for i in range(22)]
        foot(F, 0.45, 0.07, 0xc9b9ac); w.crest(F, C, block=(0.9, 0.5), ends=False); F.done(rows=[gy + 4.0], ends='', cap=False)
    w.roof(par=(0.4, 0.4)); w.chimney(3.5, 1.0, 1.0, 2.2, 1.2, 0x9aa1a6); w.walls(); hold(1.0)
    shops(S, w.t.turn((7.9, -4.8)), 19.4, 3.3, w.ground(8, -7), 2.7, 3.7, 7, 0xe6d3bd, SLATE); shops(S, w.t.turn((17.2, 2.0), 90), 10.5, 2.9, w.ground(19, 2), 2.7, 3.8, 8, porch=5.0)


def office():
    """F: the pale yellow one under the red roof: shop windows below, a tall arched stair window up its gable, cornices that stop short of it, the flag."""
    Y, C = 0xf2dfa8, 0xf5ead0; hold(0.7); w = Ware(S, K, (1139.7, 841.0), -51.0, (-18.8, 18.8), (-6.9, 6.9), (15.6, 15.6), 0.1, 20.4, Y, REDROOF, seed=2, trim=C, over=0.6); GR = 0xaeb2b4
    for side in 'we':
        F = w.front(side, lit=0.45); gy, L = F.gy, F.L; m = L / 2; T = F.top
        was, fronts.N_ARC = fronts.N_ARC, 8; o = F.cut(m, 1.5, gy + 4.7, gy + 12.2, 'round', 0.75, 0.35); fronts.N_ARC = was; F.glaze(o, 0.35, GLASS, False, False); F.bars(o, 0.35, 0.24, DARK, [(m - 0.25, 0.05), (m + 0.25, 0.05)], [(gy + 4.7 + 7.5 * i / 8, 0.12 if i % 2 == 0 else 0.05) for i in range(1, 8)], 0.1)
        for h in (-1, 1):
            c = m + h * 4.35; trio(F, c, 2.5, gy + 6.3, gy + 8.2, sill=C); small(F, c + h * 0.6, 1.1, gy + 9.75, gy + 10.35, None, 0, nx=2, ny=1, depth=0.18); trio(F, c + h * 0.1, 2.7, gy + 1.0, gy + 3.9, lit=True)
            a, b = sorted((m + h * 1.75, m + h * (L / 2))); F.mould(a, b, gy + 8.8, EDGE, C); F.mould(a, b, gy + 10.65, EDGE, C)
        for y, p in ((3.95, 0.24), (4.35, 0.12)): F.box('plaster', 0, m - 1.0, 0, p, gy + y, gy + y + 0.16, C, ''); F.box('plaster', m + 1.0, L, 0, p, gy + y, gy + y + 0.16, C, '')
        F.box('plaster', m - 1.7, m + 1.7, 0, 1.0, gy + 3.75, gy + 3.95, C, ''); gate(F, m - 0.1, 1.35, 2.75, 0, 0x3a3f45, 0.0, kind='glass', leaves=2, depth=0.35); F.plinth(0.75, GR, 0.07, 'plaster'); near(F).lantern(m + 1.25, gy + 2.6)
        if side == 'w': k = F.kf; a, b = F.P(m + 2.35, 0.02, gy + 2.9), F.P(m + 2.35, 1.5, gy + 4.9); k.bar('metal', a, b, 0.05, 0.05, 0xe9e4d8); [F.k.face('sheet', [F.P(m + 2.35, 0.55 + q0 * 0.9, gy + 3.6 + q0 * 1.25), F.P(m + 2.35, 0.55 + q1 * 0.9, gy + 3.6 + q1 * 1.25), F.P(m + 2.37, 0.62 + q1 * 0.9 * 0.96, gy + 2.55 + q1 * 1.25), F.P(m + 2.37, 0.62 + q0 * 0.9 * 0.96, gy + 2.55 + q0 * 1.25)], c, (*[g * x for x in F.d], 0)) for g in (-1, 1) for q0, q1, c in ((0, 0.4, 0xa3404c), (0.4, 0.6, 0xf6f1ea), (0.6, 1.0, 0xa3404c))]
        w.close(F)
    for side in 'ns':
        F = w.front(side, lit=0.3); gy, L = F.gy, F.L; y1 = F.top[0][1]; n = 9; d = L / n
        for i in range(n):
            s = d * (i + 0.5); trio(F, s, 2.0, gy + 6.3, gy + 8.2, sill=C); small(F, s, 1.1, gy + 9.4, gy + 10.1, None, 0, nx=2, ny=1, depth=0.18)
            if i % 4 == 2: gate(F, s, 1.5, 2.7, 0, 0x8b8f8c, 0.0, kind='glass', depth=0.25)
            else: trio(F, s, 2.4, gy + 1.1, gy + 3.5, lit=i % 2 == 0)
        F.mould(0, L, gy + 8.8, EDGE, C); F.mould(0, L, y1 - 0.62, EDGE, C); F.box('plaster', 0, L, 0, 0.2, gy + 4.15, gy + 4.33, C, ''); F.plinth(0.75, GR, 0.07, 'plaster'); pipes(F, [0.4, L - 0.4], y1 - 0.1, 0xb9bec0); w.close(F)
    w.roof(soffit=0xe7dcc2); [w.chimney(u, v, 1.3, 1.1, 0.7, 0xc98f78) for u, v in ((-9.0, -1.6), (4.0, 1.8), (12.0, -1.6))]; w.walls(); hold(1.0)
    for i in range(6): t = w.t.turn((-13.0 + 3.0 * i, 3.4)); y = 20.4 - w.sl[1] * 3.3; t.box('paint', -0.45, 0.45, -0.6, 0.6, y - 0.4, y + 0.12, 0x8a4c44, 'b'); t.face('glass', [(-0.4, -0.55, y + 0.14), (0.4, -0.55, y + 0.14), (0.4, 0.55, y + 0.14), (-0.4, 0.55, y + 0.14)], 0x7d93a3, (0, 0, 1))


def arms(F, s, y, h):
    """The city's arms in relief: a wall with two towers and its gate, the keys crossed and a cross over them."""
    c = 0x9a6a60; G = near(F); w = h * 1.05
    G.box('plaster', s - w / 2, s + w / 2, 0, 0.1, y, y + h * 0.42, c, ''); [G.box('plaster', s + g * w * 0.36 - w * 0.13, s + g * w * 0.36 + w * 0.13, 0, 0.16, y, y + h * 0.62, dim(c, 1.06), '') for g in (-1, 1)]
    [G.box('plaster', s + g * w * 0.36 + e * w * 0.1 - w * 0.03, s + g * w * 0.36 + e * w * 0.1 + w * 0.03, 0, 0.16, y + h * 0.62, y + h * 0.7, dim(c, 1.06), '') for g in (-1, 1) for e in (-1, 0, 1)]; G.box('plaster', s - w * 0.09, s + w * 0.09, 0.1, 0.12, y + h * 0.02, y + h * 0.28, dim(c, 0.6), '')
    for g in (-1, 1): G.k.bar('plaster', G.P(s - g * w * 0.2, 0.06, y + h * 0.5), G.P(s + g * w * 0.2, 0.06, y + h * 0.86), 0.06, 0.05, 0xb98a5c)
    G.box('plaster', s - 0.03, s + 0.03, 0, 0.08, y + h * 0.84, y + h * 1.04, c, ''); G.box('plaster', s - 0.09, s + 0.09, 0, 0.08, y + h * 0.92, y + h * 0.97, c, '')


def hall():
    """H: the yellow hall: a wide pale cornice that breaks off on the gables, tall steel windows, the stair window with the arms over a thin canopy."""
    Y, C, GR = 0xf3d07a, 0xf6ecd4, 0xb9bab4; hold(0.6); w = Ware(S, K, (1164.3, 860.2), -51.0, (-19.6, 18.4), (-10.1, 5.0), (13.6, 13.4), -2.9, 18.5, Y, SLATE, seed=3, trim=C, over=0.45, verge=0.25)
    for side in 'ns':
        F = w.front(side, lit=0.15); gy, L = F.gy, F.L; y1 = F.top[0][1]; n = 9; d = L / n; F.box('plaster', 0, L, 0, 0.1, y1 - 1.5, y1 - 0.5, C, ''); F.mould(0, L, y1 - 0.62, EDGE, C)
        for i in range(n): s = d * (i + 0.5); o = F.cut(s, 1.65, gy + 2.3, gy + 6.3, depth=0.25); F.glaze(o, 0.25, dim(GLASS, 0.9), False, False); F.bars(o, 0.25, 0.17, 0x4d4038, [(o['s0'] + 1.65 * j / 4, 0.08 if j == 2 else 0.04) for j in (1, 2, 3)], [(gy + 2.3 + 4.0 * j / 8, 0.09 if j in (2, 6) else 0.04) for j in range(1, 8)], 0.09); F.box('plaster', s - 0.95, s + 0.95, 0, 0.1, gy + 2.18, gy + 2.3, C, '')
        F.plinth(0.8, GR, 0.08, 'plaster'); pipes(F, [0.4, L - 0.4], y1 - 0.15, 0x5b4f48); w.close(F)
    for side in 'we':
        F = w.front(side, lit=0.2); gy, L = F.gy, F.L; m = w.s(side, w.vr); yc = w.top[0]
        for a, b in ((0, m - 1.55), (m + 1.55, L)): F.box('plaster', a, b, 0, 0.1, yc - 1.5, yc - 0.5, C, ''); F.mould(a, b, yc - 0.62, EDGE, C)
        o = F.cut(m, 1.7, gy + 9.1, gy + 11.0, 'round', 0.3, 0.3); F.glaze(o, 0.3, DARK, False, False); F.bars(o, 0.3, 0.2, 0x4d4038, [(m, 0.08)], [(gy + 10.0, 0.08)], 0.09); F.quad('plaster', [(m - 1.0, 0.03, gy + 7.6), (m + 1.0, 0.03, gy + 7.6), (m + 1.0, 0.03, gy + 9.0), (m - 1.0, 0.03, gy + 9.0)], C, F.dirs()[0]); arms(F, m, gy + 7.7, 1.1)
        o = F.cut(m, 1.9, gy + 4.35, gy + 7.5, depth=0.3); F.glaze(o, 0.3, GLASS, False, False); F.bars(o, 0.3, 0.2, 0x4d4038, [(m - 0.95 + 1.9 * j / 5, 0.045) for j in range(1, 5)], [(gy + 4.35 + 3.15 * j / 6, 0.09 if j == 2 else 0.045) for j in range(1, 6)], 0.09)
        F.box('metal', m - 2.7, m + 2.7, 0, 1.25, gy + 3.85, gy + 4.02, 0x5b4a42, ''); F.box('plaster', m - 2.6, m + 2.6, 0, 1.15, gy + 3.78, gy + 3.85, C, ''); gate(F, m, 2.6, 3.4, 0, 0x4d3f38, 0.0, kind='glass', leaves=4, depth=0.5, frame=0x4d3f38)
        if side == 'e': gate(F, 2.2, 1.0, 2.2, 0, 0x6d5648, 0.0, leaves=1, depth=0.2)
        small(F, L - 3.2, 1.1, gy + 4.6, gy + 6.0, None, 0, nx=2, ny=3, depth=0.2); F.plinth(0.8, GR, 0.08, 'plaster'); w.close(F)
    w.roof(soffit=0xe7dcc2); w.chimney(9.0, -1.0, 2.2, 1.5, 0.9, 0xb9674a); w.walls(); hold(1.0)
    # the yellow kiosks at its corner towards the square
    hold(0.3)
    for u, v, dg, a, h in ((23.6, 7.6, 90, 2.6, 0), (23.6, 2.0, 90, 2.4, 1)):
        t = w.t.turn((u, v), dg); g = w.ground(u, v)
        for p, q in (((a, -1.4), (-a, -1.4)), ((-a, 1.4), (a, 1.4)), ((-a, -1.4), (-a, 1.4)), ((a, 1.4), (a, -1.4))):
            F = t.front(p, q, g + 2.75, g - 0.3, 0xffd34a, proud=0.0, yg=lambda s: g, foot=0.96, seed=5, lit=1.0); L = F.L
            if L > 3: gate(F, 0.8, 0.9, 2.05, 0, 0xf4efe6, 0.0, kind='glass', leaves=1, depth=0.08, frame=0xf4efe6); o = F.cut(L / 2 + 0.7, L - 2.6, g + 0.9, g + 2.1, depth=0.1); F.glaze(o, 0.1, lit=True, curtain=False); F.bars(o, 0.1, 0.03, 0xf4efe6, [(L / 2 + 0.7, 0.06)], [], 0.07)
            F.done(ends='', cap=False)
        t.box('paint', -a - 0.35, a + 0.35, -1.75, 1.75, g + 2.75, g + 2.95, 0x6b4a3e, ''); r = lambda q: (t.P(*q)[0] + S.o[0], t.P(*q)[1] + S.o[1]); S.wall(*[r(q) for q in ((-a, -1.4), (-a, 1.4), (a, 1.4), (a, -1.4), (-a, -1.4))], top=g + 2.7)
    hold(1.0)


def hostel():
    """I: pale plaster with white strips, brick-red teeth under its string, small niches on heavy sills, turrets over its gables, a stone stair up one end."""
    P, C, R = 0xf0d6c0, 0xf6eee0, 0xcf9a72; hold(0.7); w = Ware(S, K, (1172.6, 800.2), -51.0, (-18.9, 18.8), (-6.9, 6.9), (15.4, 15.4), 0.0, 20.0, P, SLATE, seed=4, trim=C, flush=0.45, over=0.35)
    def niche(F, s, y, a=0.55, h=1.15, glass=False): small(F, s, a, y, y + h, 'seg', 0.13, blind=None if glass else dim(P, 0.94), nx=2, ny=3, depth=0.22); F.box('plaster', s - a / 2 - 0.2, s + a / 2 + 0.2, 0, 0.2, y - 0.16, y, R, ''); G = near(F); [G.box('plaster', s + e - 0.07, s + e + 0.07, 0, 0.13, y - 0.3, y - 0.16, R, '') for e in (-0.2, 0.2)]
    def cross(F, s, y): sign(F, s, y, 0.34, 'cross', dim(P, 0.7))
    for side in 'ns':
        G3 = [(0.0, 2.75, 19.0)] if side == 'n' else [(-12.6, 2.9, 19.0), (0.0, 2.9, 19.0), (12.7, 2.9, 19.0)]; F = w.front(side, gables=G3, lit=0.3); gy, L = F.gy, F.L; y1 = F.top[0][1]; X = lambda u: w.s(side, u)
        E = sorted({0.45, L - 0.45, *[X(u) + e for u, h, _ in G3 for e in (-h + 0.3, h - 0.3)], *([X(-9.6), X(9.6)] if side == 'n' else [])})
        for s in E: pil(F, s, y1 - 0.05, 0.8, C, 0.14)
        run = [0.0, *[X(u) + e for u, h, _ in sorted(G3, key=lambda g: X(g[0])) for e in (-h, h)], L]
        for a, b in zip(run[::2], run[1::2]): F.box('plaster', a, b, 0, 0.22, y1 - 0.36, y1 - 0.02, C, 't'); near(F).dentils(a, b, y1 - 0.6, R, 0.24, 0.13, 0.17, 0.16, 'plaster'); F.box('plaster', a, b, 0, 0.08, y1 - 0.78, y1 - 0.6, R, '')
        F.box('plaster', 0, L, 0, 0.12, gy + 5.5, gy + 5.66, R, ''); near(F).dentils(0, L, gy + 5.28, R, 0.22, 0.13, 0.17, 0.09, 'plaster')
        for u, h, pk in G3:
            m = X(u); door = side == 's' or True; small(F, m, 1.25, gy + 9.4, gy + 11.4, 'round', 0.5, sill=R, nx=2, ny=3, depth=0.3); small(F, m, 1.15, gy + 6.4, gy + 8.2, 'seg', 0.25, sill=R, nx=2, ny=3, depth=0.3); gate(F, m, 1.9, 2.8, 0.4, 0x3a3f45, 0.0, kind='glass', leaves=2, depth=0.35); [cross(F, m + e, gy + 9.3) for e in (-1.55, 1.55)]
            for i in range(6): a, b = (math.pi * (0.16 + 0.68 * j / 6) for j in (i, i + 1)); q = lambda a, o: (m - math.cos(a) * 1.75, o, gy + 2.75 + math.sin(a) * 0.75); F.quad('sheet', [q(a, 0), q(b, 0), q(b, 1.2), q(a, 1.2)], 0x55766a, (-math.cos(a) * F.d[0], -math.cos(a) * F.d[1], 1)); F.quad('sheet', [q(a, 1.2), q(b, 1.2), (q(b, 0)[0], 1.2, gy + 3.05), (q(a, 0)[0], 1.2, gy + 3.05)], 0x6a8a7d, F.dirs()[0])
        S_ = [s for i, (a, b) in enumerate(zip(E, E[1:])) if b - a > 4.4 or not any(a < X(u) < b for u, _, _ in G3) for k in [max(1, round((b - a) / 3.4))] for s in [a + (b - a) * (j + 0.5) / k for j in range(k)] if not any(abs(s - X(u)) < 2.4 for u, _, _ in G3)]
        for i, s in enumerate(S_): niche(F, s, gy + 7.0, 0.75, 1.35, True); niche(F, s, gy + 2.2, 0.5, 1.05)
        foot(F, 0.4, 0.07, 0xcfc4b8); pipes(F, [E[1] + 0.6, E[-2] - 0.6], y1 - 0.1, 0x9b6a58); w.crest(F, C, block=(0.95, 0.95), tc=C); w.close(F, [gy + 4.75, y1 - 1.3])
    for side in 'we':
        F = w.front(side, par=0.5, lit=0.3); gy, L = F.gy, F.L; m = L / 2
        for s in (0.55, L - 0.55): pil(F, s, F.topat(s) - 0.2, 1.1, C, 0.16); near(F).box('plaster', s - 0.35, s + 0.35, 0.16, 0.2, gy + 8.4, gy + 9.6, dim(C, 0.94), ''); cross(F, s, gy + 8.0)
        F.box('plaster', 0, L, 0, 0.12, gy + 5.5, gy + 5.66, R, ''); near(F).dentils(0, L, gy + 5.28, R, 0.22, 0.13, 0.17, 0.09, 'plaster'); slopes(F, 0.4, 0.14, R, 'plaster', drop=0.35)
        small(F, m, 0.95, gy + 9.4, gy + 11.0, 'seg', 0.2, sill=R); small(F, m, 0.95, gy + 12.0, gy + 13.2, 'round', 0.45, sill=R); [niche(F, s, gy + 8.0, 0.5, 1.0) for s in (3.3, L - 3.3)]; niche(F, 3.0, gy + 2.2); niche(F, L - 3.0, gy + 2.2)
        if side == 'e':                                                                # (the stone stair along it, on iron brackets, to a door upstairs)
            o = F.cut(9.2, 1.1, gy + 6.4, gy + 8.7, 'seg', 0.2, 0.25); F.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.25, 0x5b4f48, 'boards'); n = 20; a0, a1, H = 1.4, 8.5, 6.3; ST = 0xb3aca2
            for i in range(n): s = a0 + (a1 - a0) * i / n; y = gy + H * (i + 1) / n; F.box('concrete', s, s + (a1 - a0) / n, 0.02, 1.25, y - (0.34 if i > 5 else H * (i + 1) / n + 0.4), y, ST, 'b' if i < 6 else '')
            F.box('concrete', a1, a1 + 1.9, 0.02, 1.25, gy + H - 0.2, gy + H, ST, ''); G = near(F); [G.k.bar('metal', G.P(s, 0.02, y - 1.3), G.P(s, 1.15, y - 0.3), 0.08, 0.08, FRAME) for s, y in ((4.4, gy + 3.0), (6.4, gy + 4.7), (8.6, gy + 6.2), (10.2, gy + 6.2))]
            for i in range(0, n + 1, 1): s = a0 + (a1 - a0) * i / n; y = gy + H * i / n; G.box('metal', s - 0.014, s + 0.014, 1.2, 1.23, y, y + 1.05, FRAME, 'tb')
            G.k.bar('metal', G.P(a0, 1.215, gy + 1.05), G.P(a1, 1.215, gy + H + 1.05), 0.05, 0.05, FRAME); bars(F, a1, a1 + 1.9, 1.23, gy + H); a, b = [w.t.P(*p) for p in ((w.U[1], w.V[1] - 1.4), (w.U[1] + 1.25, w.V[1] - 1.4))]
            r = w.out; u, v = w.U[1], w.V[1]; S.wall(r(u, v - 6.5), r(u, v - a0), r(u + 1.25, v - a0), r(u + 1.25, v - 6.5), r(u, v - 6.5), top=gy + 3.5)
        else: gate(F, m, 1.6, 2.6, 0.35, 0x8d9f98, 0.0, depth=0.25)
        foot(F, 0.4, 0.07, 0xcfc4b8); w.crest(F, C, block=(1.05, 0.9), tc=C); F.done(rows=[gy + 4.75], ends='', cap=False)
    w.roof(n=[(0.0, 2.75, 19.0)], s=[(-12.6, 2.9, 19.0), (0.0, 2.9, 19.0), (12.7, 2.9, 19.0)], par=(0.5, 0.5)); [w.chimney(u, 1.0, 1.2) for u in (-6.0, 6.5)]; w.walls(); hold(1.0)


if __name__ == '__main__':
    for part in (pinkish, office, hall, hostel): n0 = [len(k.f) for k in K.values()]; part(); print(part.__name__, *[len(k.f) - n for k, n in zip(K.values(), n0)], flush=True)
    for q in ((1135.2, 876.7, 38.0, 1.7, 1.4), (1139.4, 879.3, 41.6, 3.0, 1.5), (1146.9, 885.1, 41.0, 2.6, 1.5)): S.free(*q[:3], q[3] + 0.8, q[4] + 0.8)          # (the map's kiosks beside its end: the row of shops there is theirs)
    hide(S, (1128.0, 885.7), (1135.0, 875.6), (1139.4, 879.3), (1146.9, 885.1), (1128.3, 896.5), (1139.7, 841.0), (1164.3, 860.2), (1172.6, 800.2)); finish(S, K)
