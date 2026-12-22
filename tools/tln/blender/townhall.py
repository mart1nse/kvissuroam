"""Tallinn's town hall whole (oldtown.py's `hall`): its real arcade under vaults, the parapet, the gables, the tiled roof and
the tower with Old Thomas. Heights and places from the lidar (tower 4.5 m across, its crown at 50 to 54 m, the gallery at
58, the spire's end at 77.5 over the sea, the ground at 14) and from square-on street photos of each side."""
import math

import mapdata as M
from fronts import Front
from parts import Kit, dim, mixed

NE, NW, SW, SE = (-5686.1, 2966.95), (-5721.4, 2955.55), (-5726.1, 2970.15), (-5691.4, 2981.4)
TOWER = (-5690.82, 2974.36)
LIME, ASH, TILE, COPPER, IRON, GOLD = 0xd6ccb8, 0xe0d8c6, 0xa8604a, 0x566a62, 0x37343c, 0xe6c46a


def hall(PL):
    k = Kit(PL.y0, 21, fine={'rubble': 0.55}); uv = PL.uv; PL.house(1325, -5705, 2968, LIME, hide=True)

    def wall(a, b, top, y0=None, **o):
        A, B = uv(a), uv(b); L = math.hypot(B[0] - A[0], B[1] - A[1]); d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
        yg = lambda s: M.ground(a[0] + d[0] * s - d[1] * 0.6, a[1] + d[1] * s + d[0] * 0.6)
        return Front(k, A, B, top, min(yg(L * i / 8) for i in range(9)) - 0.5 if y0 is None else y0, o.pop('col', LIME), part=o.pop('part', 'rubble'), proud=0.0, yg=yg, **o)

    # ---------------------------------------------------------------- the front on the square
    f = wall(NE, NW, 28.95, seed=31, lit=.25); gy = f.yg; L = f.L; N, E, W = f.dirs()
    A = (2.1, 5.9, 9.5, 13.2, 16.8, 20.5, 24.2, 27.7); T, BACK = 0.85, 4.45                       # (the wall's thickness, the arcade's back)
    for s in A:
        o = f.cut(s, 2.55, gy(s) - 0.02, 18.35, 'point', 1.8, T, reveal=None, floor=False); f.casing(o, .24, ASH, .04, 'ashlar')
    B = [0.55, *[(p + q) / 2 for p, q in zip(A, A[1:])], 29.35]
    for i, s in enumerate(B):                                                                     # the piers' caps and feet
        s0 = A[i - 1] + 1.275 if i else 0.0; s1 = A[i] - 1.275 if i < 8 else 29.6
        for a0, a1, o0 in ((s0 - .06, s1 + .06, -T),): f.box('ashlar', a0, a1, o0, .06, 16.42, 16.6, ASH, ''); f.box('ashlar', a0 + .03, a1 - .03, -T, .035, 16.36, 16.42, dim(ASH, .94), '')
        f.box('ashlar', s0 - .05, s1 + .05, -T, .07, min(gy(s0), gy(s1)) - .4, max(gy(s0), gy(s1)) + .32, dim(ASH, .92), '')
    # the arcade: its floor of flags, its white back wall with doors, its vaults
    P = f.P
    for i in range(8):
        a, b = B[i], B[i + 1]; g0, g1 = gy(a) + .04, gy(b) + .04
        for j in range(3):
            o0, o1 = .02 - (BACK + .02) * j / 3, .02 - (BACK + .02) * (j + 1) / 3
            f.quad('flags', [(a, o0, g0), (b, o0, g1), (b, o1, g1), (a, o1, g0)], 0xb9b2a6, (0, 0, 1))
        n, m, hs, ht = 8, 6, 16.45, 18.75; d0, d1 = -T, -BACK
        def rise(t): t = abs(2 * t - 1); return math.sqrt(max(0, 1 - t ** 2.2))                    # (a pointed barrel's height, 0 to 1 over its width)
        V = [[(a + (b - a) * p / n, d0 + (d1 - d0) * q / m, hs + (ht - hs) * max(rise(p / n), rise(q / m))) for q in range(m + 1)] for p in range(n + 1)]
        for p in range(n):
            for q in range(m):
                c = [V[p][q], V[p + 1][q], V[p + 1][q + 1], V[p][q + 1]]
                for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])): f.quad('plaster', tri, 0xe6e0d2, (0, 0, -1))
        # (over the arches' heads, inside)
        for p in range(n):
            x0, x1 = V[p][0], V[p + 1][0]; r = f.o[i]
            y = lambda s: f.headat(r, s) if r['s0'] < s < r['s1'] else 16.45
            if x0[2] > y(x0[0]) + .02 or x1[2] > y(x1[0]) + .02: f.quad('plaster', [(x0[0], d0 - .01, y(x0[0])), (x1[0], d0 - .01, y(x1[0])), (x1[0], d0 - .01, x1[2]), (x0[0], d0 - .01, x0[2])], 0xddd6c8, tuple(-e for e in N))
    na, nb = f.P(0, -BACK, 0), f.P(29.35, -BACK, 0)
    b = Front(k, na[:2], nb[:2], 18.8, 13.0, 0xe9e3d5, proud=0.0, yg=gy, seed=32)
    for s, w, y1 in ((1.75, .95, 15.95), (5.95, .95, 15.8), (27.0, .9, 16.6)): b.door(s, w, gy(s) + .06, y1, head='round', rise=.42, col=0x6b4a3a, kind='plank', leaves=1, depth=.3, case=.14, cc=0xcfc7b8, cp=.02)
    for s in (6.6, 12.9, 16.4, 19.6): b.win(s, .55, 17.05, 17.75, panes=(2, 2), frame=0x5a4c40, sill=None, depth=.25, bar=.025, mull=.04, lit=True, curtain=False) if s != 6.6 else None
    b.door(20.0, 1.4, gy(20) + .06, 16.05, head='seg', rise=.25, col=0x5b4338, kind='plank', depth=.35, case=.12, cc=0xcfc7b8); b.win(24.1, 1.25, 15.75, 17.8, panes=(4, 5), head='round', rise=.6, frame=0x5a4c40, depth=.3, lit=True, curtain=False, sill=0xcfc7b8)
    for s in (9.8, 13.7, 22.3): b.box('wood', s - .5, s + .5, 0, .06, 15.4, 16.7, 0x4b423c, ''); b.box('sheet', s - .43, s + .43, .06, .065, 15.48, 16.62, (0xd8cfc0, 0xc4b0a4, 0xb9c4c6)[int(s) % 3], '')
    for s in (4.0, 11.5, 18.6): b.box('stone', s - 1.0, s + 1.0, .02, .42, gy(s) - .1, gy(s) + .5, 0xc0b8a9, '')        # (stone benches)
    b.done(ends=''); q0, q1 = f.P(29.35, -T, 0), f.P(29.35, -BACK, 0)
    k.face('plaster', [(*q0[:2], 13.4), (*q1[:2], 13.4), (*q1[:2], 18.8), (*q0[:2], 18.8)], 0xe2dccd, tuple(-e for e in E))
    for s in (3.98, 11.35, 18.65, 26.0): p = f.P(s, -2.6, 0); k.tube('metal', [(p[0], p[1], 18.4), (p[0], p[1], 17.75)], .015, IRON, 4); k.lathe('lamp', p[0], p[1], [(.08, 17.3), (.15, 17.65)], 0xffdca2, 6); k.lathe('metal', p[0], p[1], [(.19, 17.65), (.03, 17.85)], IRON, 6)
    # the hall's windows: small ones east, tall pairs with leaded lights west, all in pale stone, deep in the wall
    G = dict(frame=0x6b5445, fw=.05, mull=.07, bar=.025, depth=.42, case=.2, cc=ASH, cp=.02, sill=0xcfc6b4)
    for s in (3.1, 6.3, 11.4, 16.4): f.win(s, .74, 20.5, 22.55, panes=(2, 5), **G)
    f.win(13.8, .76, 20.5, 23.4, panes=(2, 7), **G)
    for s in (20.8, 22.8, 26.2, 28.2, 31.6): f.win(s, 1.1, 20.2, 23.2, panes=(4, 8), **{**G, 'mull': .1})
    # the doors at its west end: the small one, the great portal in its stepped jambs
    f.door(31.2, 1.05, gy(31.2) + .12, 16.75, head='point', rise=.75, col=0x6a4636, kind='plank', leaves=1, depth=.5, case=.2, cc=ASH, steps=1); f.win(31.15, .34, 17.45, 18.05, panes=(1, 2), depth=.35, frame=0x6b5445, sill=None, lit=False, curtain=False)
    y0 = gy(34.2) + .32; o = f.door(34.2, 1.7, y0, 18.0, head='point', rise=1.3, col=0x5f3f33, kind='panel', leaves=2, depth=.75, steps=2)
    for w, p in ((.16, .03), (.34, .07), (.5, .11)): f.casing(dict(o, s0=o['s0'] - w + .16, s1=o['s1'] + w - .16, w=o['w'] + 2 * w - .32, arc=[(o['s'] + (a - o['s']) * (1 + (w - .16) / (o['w'] / 2)), o['sp'] + (y - o['sp']) * (1 + (w - .16) / 1.3)) for a, y in o['arc']]), .16, dim(ASH, 1 - p), p, 'ashlar')
    f.box('stone', 33.85, 34.55, 0, .08, 19.55, 20.4, 0xc9b98f, ''); f.box('stone', 34.0, 34.4, .08, .13, 19.7, 20.25, 0x9fb0c4, '')
    # the shrine's niche, the clock, the wall anchors
    f.box('wood', 14.5, 15.3, 0, .3, 18.15, 19.35, 0x5b4a40, 'w'); f.box('wood', 14.45, 15.35, 0, .34, 18.05, 18.17, 0x4b3d35, ''); f.box('plaster', 14.56, 15.24, 0, .02, 18.17, 19.35, 0x2f3a4a, '')
    k.lathe('stone', *f.P(14.9, .14, 0)[:2], [(.1, 18.18), (.11, 18.6), (.15, 18.75), (.07, 18.92), (.09, 19.05), (.02, 19.15)], 0xd9cba4, 8)
    for e in (-1, 1): f.quad('metal', [(14.9 + e * .56, 0, 19.3), (14.9, 0, 20.0), (14.9, .42, 20.0), (14.9 + e * .56, .42, 19.3)], 0x5d6f66, (e * f.d[0], e * f.d[1], .7)); f.quad('wood', [(14.9, .33, 19.35), (14.9 + e * .5, .33, 19.35), (14.9, .33, 19.95)], 0x6b5748, N)
    cs, cy = 16.6, 25.85; R = lambda r, t, o: (cs + r * math.sin(t), o, cy + r * math.cos(t))
    for i in range(20):
        t0, t1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
        f.quad('metal', [(cs, .06, cy), R(.56, t0, .06), R(.56, t1, .06)], 0x4f78a8, N); f.quad('metal', [R(.56, t0, .07), R(.56, t1, .07), R(.68, t1, .07), R(.68, t0, .07)], 0x3f5f8c, N); f.quad('metal', [R(.68, t0, .07), R(.68, t1, .07), R(.68, t1, 0), R(.68, t0, 0)], 0x3a5478, (math.sin(t0) * f.d[0], math.sin(t0) * f.d[1], math.cos(t0)))
    for i in range(12): t = math.pi * i / 6; q = lambda r, w: (cs + r * math.sin(t) + w * math.cos(t), .085, cy + r * math.cos(t) - w * math.sin(t)); f.quad('metal', [q(.46, -.025), q(.46, .025), q(.63, .025), q(.63, -.025)], GOLD, N)
    for t, l, w in ((2.2, .3, .035), (5.5, .48, .026)): q = lambda r, e: (cs + r * math.sin(t) + e * math.cos(t), .1, cy + r * math.cos(t) - e * math.sin(t)); f.quad('metal', [q(-.06, -w), q(-.06, w), q(l, w * .4), q(l, -w * .4)], GOLD, N)
    for s in (5.7, 12.2, 18.4, 24.6, 30.6): f.box('metal', s - .03, s + .03, 0, .05, 26.1, 26.95, IRON, '')
    # the parapet: a string, merlons with a slit each under tin, the dragons that spit the rain
    f.string(0, L, 27.5, ASH, .2, .12, 'ashlar')
    def crown(g, a0, a1):
        n = round((a1 - a0) / 2.3); p = (a1 - a0) / n
        for i in range(n):
            s0, s1 = a0 + p * i + .35, a0 + p * (i + 1) - .35; m = (s0 + s1) / 2
            g.box('rubble', s0, s1, -.45, 0, 28.95, 29.72, LIME, 'b'); g.quad('rubble', [(s0, -.45, 28.95), (s1, -.45, 28.95), (s1, -.45, 29.72), (s0, -.45, 29.72)], LIME, tuple(-e for e in g.dirs()[0]))
            g.box('metal', s0 - .06, s1 + .06, -.52, .07, 29.72, 29.78, 0x6d7674, ''); g.box('metal', m - .06, m + .06, 0, .012, 29.05, 29.55, 0x3a3740, 'b')
        g.quad('metal', [(0, 0, 28.95), (g.L, 0, 28.95), (g.L, -.45, 28.97), (0, -.45, 28.97)], 0x8b8f8a, (0, 0, 1)); g.quad('rubble', [(0, -.45, 28.0), (g.L, -.45, 28.0), (g.L, -.45, 28.97), (0, -.45, 28.97)], dim(LIME, .9), tuple(-e for e in g.dirs()[0]))
    crown(f, .2, L - .2)
    for s in (9.8, 24.3):
        k.tube('metal', [f.P(s, 0, 27.95), f.P(s, .35, 28.05), f.P(s, .7, 28.3), f.P(s, .95, 28.55), f.P(s, 1.2, 28.5)], .11, 0x6f9a86, 7); k.tube('metal', [f.P(s, 1.1, 28.55), f.P(s, 1.55, 28.32)], .075, 0x6f9a86, 6); k.tube('metal', [f.P(s, .95, 28.6), f.P(s, .8, 28.95)], .05, 0x6f9a86, 5)
        for e in (-1, 1): f.quad('metal', [(s, .4, 28.1), (s + e * .55, .25, 28.65), (s + e * .1, .8, 28.4)], 0x5f8675, (0, 0, 1)); f.quad('metal', [(s, .4, 28.09), (s + e * .55, .25, 28.64), (s + e * .1, .8, 28.39)], 0x4d6e60, (0, 0, -1))
        k.lathe('metal', *f.P(s, .98, 0)[:2], [(.09, 28.66), (.13, 28.82)], GOLD, 6, cap=False)
    f.done(ends='')
    # flags on the parapet: Estonia's, Tallinn's
    for s, cols in ((17.1, (0x3f7fc6, 0x2a2930, 0xf4f3ee)), (19.5, (0x3f7fc6, 0xf4f3ee) * 3)):
        k.bar('metal', f.P(s, .1, 27.9), f.P(s, .1, 33.2), .06, .06, 0xe6e2da); n = len(cols); h = 1.05 / n
        for j, c in enumerate(cols):
            for i in range(5):
                w = lambda t: .12 * math.sin(t * 5.2) * t; t0, t1 = i / 5, (i + 1) / 5; y = 33.05 - h * j
                q = [f.P(s + .04 + 1.6 * t0, .1 + w(t0), y - .25 * t0), f.P(s + .04 + 1.6 * t1, .1 + w(t1), y - .25 * t1), f.P(s + .04 + 1.6 * t1, .1 + w(t1), y - h - .25 * t1), f.P(s + .04 + 1.6 * t0, .1 + w(t0), y - h - .25 * t0)]
                k.face('sheet', q, c, N)
    # ---------------------------------------------------------------- the east gable with the arcade's end and the tower's foot
    e = wall(SE, NE, [(0, 29.4), (.95, 29.4), (7.55, 40.55), (14.45, 29.4), (15.39, 29.75)], seed=33)
    m = e.L - (T + BACK) / 2; o = e.cut(m, 2.5, gy(0) - .02, 18.35, 'point', 1.8, .55, floor=False); e.casing(o, .24, ASH, .04, 'ashlar'); e.quad('flags', [(m - 1.3, .02, gy(0) + .03), (m + 1.3, .02, gy(0) + .03), (m + 1.3, -.6, gy(0) + .03), (m - 1.3, -.6, gy(0) + .03)], 0xb9b2a6, (0, 0, 1))
    for s, w in ((m - 1.25, -1), (m + 1.25, 1)): e.box('ashlar', *sorted((s - .04 * w, s + .3 * w)), -.55, .06, 16.42, 16.6, ASH, '')
    for s in (1.3, 5.25): e.win(s, .2, 27.3, 27.85, panes=(1, 1), depth=.3, sill=None, frame=LIME, fw=.01, lit=False, curtain=False)
    e.door(3.7, 1.0, 23.7, 25.55, head='seg', rise=.12, col=0x7d6a58, leaves=1, kind='plank', depth=.08, case=.12, cc=dim(LIME, .95)); e.lantern(2.3, 18.2)
    e.box('stone', .02, 1.4, 0, .75, 24.85, 25.1, 0xe6dfd0, ''); e.box('wood', .1, 1.3, 0, .65, 24.3, 24.85, 0x4b3d35, 'w')
    e.copings(0x6f7a72, .14, .12, -.5, 'metal'); e.plinth(.35, 0xbdb4a2, .08); e.done(ends='l')
    ts = (uv(TOWER)[0] - e.a[0]) * e.d[0] + (uv(TOWER)[1] - e.a[1]) * e.d[1]
    for s0, s1, o1, y0, y1 in ((ts - .98, ts + .98, .16, 20.75, 22.5), (ts - .95, ts + .95, .32, 22.7, 24)): e.box('rubble', s0, s1, 0, o1, y0, y1, LIME, 'b')
    for y, p in ((20.6, .2), (22.5, .38)): e.box('ashlar', ts - 1.02, ts + 1.02, 0, p, y, y + .2, ASH, '')
    # ---------------------------------------------------------------- the west gable: windows, the hoist's hatch, two guards' booths
    w = wall(NW, SW, [(0, 29.75), (.9, 29.4), (7.35, 40.4), (8.25, 40.4), (14.45, 29.4), (15.34, 29.4)], seed=34)
    for s in (3.95, 9.95): w.win(s, .8, 20.1, 23.1, panes=(2, 7), **G)
    w.door(8.0, 1.2, 28.6, 30.4, head='seg', rise=.3, col=0x7a5040, kind='plank', leaves=2, depth=.3, case=.16, cc=ASH); k.bar('wood', w.P(8.0, -.2, 32.4), w.P(8.0, 1.5, 32.6), .2, .24, 0x4b3d35); k.bar('wood', w.P(8.0, .05, 31.2), w.P(8.0, 1.1, 32.45), .14, .14, 0x4b3d35)
    w.win(7.75, .36, 35.6, 36.4, panes=(1, 2), depth=.3, sill=None, lit=False, curtain=False, frame=0x5a4c40); w.win(7.75, .12, 33.7, 34.4, panes=(1, 1), fw=.01, depth=.3, sill=None, lit=False, curtain=False)
    for s in (4.0, 11.7): w.win(s, .28, 28.75, 29.05, panes=(1, 1), fw=.01, depth=.3, sill=None, lit=False, curtain=False)
    w.copings(0x6f7a72, .14, .12, -.5, 'metal', only=lambda a, y0, b, y1: abs(y1 - y0) > 1); w.plinth(.4, 0xbdb4a2, .08); w.done(ends='r')
    c = w.P(7.8, -.25, 0); k.lathe('plaster', c[0], c[1], [(.62, 39.9), (.62, 40.9), (.76, 40.95), (.76, 41.1)], 0xe6dfd0, 8); k.lathe('metal', c[0], c[1], [(.8, 41.1), (.7, 41.35), (.35, 41.7), (.1, 42.1), (.03, 43.2)], COPPER, 8)
    for (bx, bz), s in (((-5722.75, 2958.65), .9), ((-5725.45, 2967.6), .9)):
        u, v = uv((bx, bz)); g = M.ground(bx - 2.2, bz) ; R0 = 2.25; th = math.atan2(w.n[1], w.n[0])
        ring = [(u + R0 / math.cos(math.pi / 8) * math.cos(th + (i - .5) * math.pi / 4), v + R0 / math.cos(math.pi / 8) * math.sin(th + (i - .5) * math.pi / 4)) for i in range(9)]
        for i in range(-2, 3):
            q = Front(k, ring[(i + 1) % 8], ring[i % 8], 17.65, g - .5, 0xf0dcae, proud=0.0, yg=lambda s, g=g: g, seed=40 + i)
            if i == 0: q.door(q.L / 2, 1.3, g + .05, g + 2.25, col=0x767a56, leaves=2, kind='plank', depth=.08, case=.1, cc=0xf4ecd6)
            elif abs(i) == 1: q.win(q.L / 2, .7, g + 1.0, g + 2.1, panes=(2, 3), depth=.1, case=.08, cc=0xf4ecd6)
            q.cornice(0, q.L, 17.4, 0xf4ecd6, .26, .2, ends=False); q.plinth(.3, 0xb3aa9a, .05); q.done(ends='')
        ogee(k, u, v, th, [(2.6, 17.66), (2.35, 17.95), (1.95, 18.35), (1.6, 18.8), (1.1, 19.25), (.45, 19.6), (.12, 19.9), (.05, 20.5)], 0x4a5058)
    for g in (e, w):                                                                              # (the gables' backs, over the roof)
        for (s0, y0), (s1, y1) in zip(g.top, g.top[1:]):
            if s1 - s0 > .1: g.quad('rubble', [(s0, -.5, y0 - 1.6), (s1, -.5, y1 - 1.6), (s1, -.5, y1), (s0, -.5, y0)], dim(LIME, .92), tuple(-q for q in g.dirs()[0]))
    # ---------------------------------------------------------------- the back, on the lane
    h = wall(SW, SE, 28.95, seed=35, lit=.15)
    for s in (4.5, 8.2, 12.0, 17.0, 20.6, 25.5, 29.3, 33.0): h.win(s, 1.0, 20.2, 22.9, panes=(4, 7), **G)
    for s in (6.3, 14.4, 22.6, 31.0): h.win(s, .8, 15.9, 17.1, panes=(2, 3), **{**G, 'case': .14})
    h.door(18.8, 1.5, h.yg(18.8) + .15, 17.0, head='point', rise=.9, col=0x5f3f33, kind='plank', depth=.5, case=.3, cc=ASH, steps=1); h.string(0, h.L, 27.5, ASH, .2, .12, 'ashlar'); crown(h, .2, h.L - .2); h.plinth(.4, 0xbdb4a2, .08); h.done(ends='')
    # ---------------------------------------------------------------- the roof: red pantiles in white mortar up to the ridge
    D = 15.35; ridge = 39.75; mid = -D / 2; n = 10; low = 28.25
    for sgn, o0, g in ((1, -.55, f), (-1, -.55, h)):
        for i in range(n):
            for j in range(3):
                a, b2 = .35 + (g.L - .7) * i / n, .35 + (g.L - .7) * (i + 1) / n; t0, t1 = j / 3, (j + 1) / 3; q = lambda s, t: (s, o0 + (mid - o0) * t, low + (ridge - low) * t)
                f_ = g.quad('pantiles', [q(a, t0), q(b2, t0), q(b2, t1), q(a, t1)], lambda u, v, y: dim(TILE, .94 + .1 * ((math.sin(u * 1.1 + v * .7) + math.sin(u * .37 - v * 1.3)) / 4 + .5)), (g.n[0], g.n[1], .66))
    r0, r1 = f.P(.4, mid, ridge + .03), f.P(L - .4, mid, ridge + .03); k.tube('pantiles', [r0, r1], .15, TILE, 7)
    for s_ in (-.15, .15): k.tube('plaster', [f.P(.4, mid + s_, ridge - .06), f.P(L - .4, mid + s_, ridge - .06)], .05, 0xe9e2d6, 5)
    for s, o_, y0, y1, w_, d_ in ((12.6, mid, 39.2, 41.6, .75, .6), (22.4, mid + .2, 39.0, 41.4, .8, .6), (33.6, -2.9, 30.6, 33.6, 1.0, .9)):
        f.box('plaster', s - w_ / 2, s + w_ / 2, o_ - d_ / 2, o_ + d_ / 2, y0, y1, 0xece6da, 'b'); N2 = tuple(-q for q in N); f.quad('plaster', [(s - w_ / 2, o_ - d_ / 2, y0 - 1), (s + w_ / 2, o_ - d_ / 2, y0 - 1), (s + w_ / 2, o_ - d_ / 2, y1), (s - w_ / 2, o_ - d_ / 2, y1)], 0xdcd6ca, N2)
        f.box('plaster', s - w_ / 2 - .08, s + w_ / 2 + .08, o_ - d_ / 2 - .08, o_ + d_ / 2 + .08, y1 - .3, y1 - .16, 0xf2ece0, ''); f.box('metal', s - w_ / 2 - .05, s + w_ / 2 + .05, o_ - d_ / 2 - .05, o_ + d_ / 2 + .05, y1, y1 + .05, 0x6d7674, '')
    tower(k, *uv(TOWER), math.atan2(e.n[1], e.n[0]))
    k.shade(2.2, 36, .8)
    return k


def ogee(k, u, v, th, prof, col, part='metal', n=8, turn=.5):
    """A roof or a shaft of n flat sides: prof [(half its width across the flats, y)...]."""
    c = math.cos(math.pi / n)
    for i in range(n):
        a0, a1 = th + (i - turn) * 2 * math.pi / n, th + (i + 1 - turn) * 2 * math.pi / n; m = (a0 + a1) / 2
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            p = lambda r, a, y: (u + r / c * math.cos(a), v + r / c * math.sin(a), y)
            k.face(part, [p(r0, a0, y0), p(r0, a1, y0), p(r1, a1, y1), p(r1, a0, y1)] if r1 > .02 else [p(r0, a0, y0), p(r0, a1, y0), (u, v, y1)], col, (math.cos(m) * (y1 - y0 or .01), math.sin(m) * (y1 - y0 or .01), r0 - r1))


def tower(k, u, v, th):
    RS, RC = 2.25, 2.88; c8 = math.cos(math.pi / 8)
    ring = lambda r, i: (u + r / c8 * math.cos(th + (i - .5) * math.pi / 4), v + r / c8 * math.sin(th + (i - .5) * math.pi / 4))
    side = lambda r, i: (ring(r, i + 1), ring(r, i))                                             # (side i as seen from without: left end, right end)
    ogee(k, u, v, th, [(RS, 23.9), (RS, 30), (RS, 36), (RS, 42), (RS, 47), (RS, 51.2)], 0xe0d8c8, 'rubble')
    for i in range(8):
        # its slits: a tier under the crown all round, more down the side over the lane
        a, b = side(RS, i); d = ((b[0] - a[0]), (b[1] - a[1])); l = math.hypot(*d); d = (d[0] / l, d[1] / l); n = (-d[1], d[0])
        q = lambda s, o, y: (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o, y)
        for y0, y1, w in [(47.5, 48.9, .34), *([(31.6, 32.1, .24), (34.6, 35.1, .24), (37.6, 38.1, .24), (40.5, 41.0, .24), (43.6, 44.1, .24)] if i == 0 else [(42.8, 43.9, .28)] if i % 2 == 0 else [])]:
            k.face('metal', [q(l / 2 - w / 2, .012, y0), q(l / 2 + w / 2, .012, y0), q(l / 2 + w / 2, .012, y1), q(l / 2 - w / 2, .012, y1)], 0x3a3f50, (n[0], n[1], 0))
            for s0, s1, z0, z1 in ((l / 2 - w / 2 - .1, l / 2 - w / 2, y0 - .1, y1 + .1), (l / 2 + w / 2, l / 2 + w / 2 + .1, y0 - .1, y1 + .1), (l / 2 - w / 2, l / 2 + w / 2, y1, y1 + .1), (l / 2 - w / 2, l / 2 + w / 2, y0 - .1, y0)): k.face('ashlar', [q(s0, .035, z0), q(s1, .035, z0), q(s1, .035, z1), q(s0, .035, z1)], 0xd2c9b7, (n[0], n[1], 0))
        # the crown on its arches
        g = Front(k, *side(RC, i), 53.3, 49.4, 0xebe4d5, proud=0.0, yg=lambda s: 40, foot=1.0, seed=50 + i)
        g.cut(g.L / 2, g.L * .72, 49.4, 51.0, 'point', 1.0, RC - RS, floor=False)
        for s in (g.L * .28, g.L * .72): g.win(s, .3, 51.75, 52.55, panes=(1, 2), depth=.22, frame=0x4a4742, fw=.03, sill=None, lit=False, curtain=False)
        g.string(0, g.L, 51.3, 0xd9d1c0, .16, .08); g.cornice(0, g.L, 52.95, 0xf0eadc, .4, .26, ends=False); g.done(ends='')
        a0, a1 = g.P(0, 0, 49.4), g.P(g.L * .14, 0, 49.4); b0 = ring(RS + .02, i + 1)
        for x0, x1, r in ((0, g.L * .14, ring(RS + .02, i + 1)), (g.L * .86, g.L, ring(RS + .02, i))):    # (each arch's foot comes back to the shaft)
            k.face('plaster', [g.P(x0, 0, 49.4), g.P(x1, 0, 49.4), (r[0], r[1], 48.7)], 0xd9d1c0, (g.n[0], g.n[1], -1)); k.face('plaster', [g.P(x0 if x0 else x1, 0, 49.4), g.P(x0 if x0 else x1, -(RC - RS), 49.4), (r[0], r[1], 48.7)], 0xcfc7b6, (g.d[0] * (1 if not x0 else -1), g.d[1] * (1 if not x0 else -1), -.3))
    # the copper skirt, the gallery behind its rail, two open lanterns and their bulbs, the needle
    ogee(k, u, v, th, [(3.18, 53.32), (3.2, 53.42), (2.75, 54.05), (2.4, 54.8), (2.18, 55.6), (2.12, 56.05), (2.2, 56.1), (2.2, 56.25)], COPPER); ogee(k, u, v, th, [(2.2, 56.25), (1.4, 56.27)], 0x4a5a54)
    for i in range(8):
        p, q = ring(2.1, i), ring(2.1, i + 1)
        for y in (56.75, 57.35): k.bar('metal', (*p, y), (*q, y), .05, .05, 0x3f4c47)
        for t in range(5): s = t / 5; x = (p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s); k.bar('metal', (*x, 56.25), (*x, 57.35), .045 if t else .09, .045 if t else .09, 0x3f4c47)
        for R0, y0, yt, col, w0, wy0, wy1 in ((1.38, 56.2, 61.5, 0x5d7168, .52, 58.3, 60.5), (.74, 66.0, 69.5, 0x5d7168, .46, 66.9, 68.9)):
            g = Front(k, *side(R0, i), yt, y0, col, part='metal', proud=0.0, yg=lambda s: 40, foot=1.0); o = g.cut(g.L / 2, g.L * w0, wy0, wy1, 'round', g.L * w0 * .5, .12); g.pane(o, o['s0'], o['s1'], wy0, wy1, .12, 0x2f3540, 'metal'); g.casing(o, .06, 0x7f988c, .03, 'metal'); g.done(ends='')
    ogee(k, u, v, th, [(1.42, 61.5), (1.72, 61.72), (1.72, 61.86), (1.6, 61.95), (1.74, 62.5), (1.7, 63.2), (1.42, 64.1), (1.08, 64.9), (.86, 65.5), (.8, 66.0)], COPPER)
    ogee(k, u, v, th, [(.76, 69.5), (.98, 69.66), (.98, 69.78), (.86, 69.85), (.98, 70.3), (.92, 70.9), (.62, 71.6), (.34, 72.2), (.18, 72.9), (.07, 74.0), (.045, 75.7)], COPPER)
    k.lathe('metal', u, v, [(.03, 73.3), (.2, 73.42), (.28, 73.62), (.2, 73.82), (.03, 73.94)], GOLD, 10)
    # Old Thomas on the needle's end, the town's guard and weather vane since 1530: boots, coat, moustache, hat, sword, his banner
    a = th + 2.4; d = (math.cos(a), math.sin(a)); s = (-d[1], d[0]); at = lambda x, z, y: (u + d[0] * x + s[0] * z, v + d[1] * x + s[1] * z, y); C = 0x46524f
    k.lathe('metal', u, v, [(.03, 75.6), (.16, 75.68), (.03, 75.8)], GOLD, 8)
    for z in (-.1, .1): k.tube('metal', [at(.12 * (1 if z > 0 else -1), z, 75.75), at(.02, z, 76.15), at(0, z * .8, 76.5)], .075, C, 6)
    k.lathe('metal', u, v, [(.25, 76.42), (.2, 76.62), (.17, 76.72), (.23, 77.0), (.12, 77.14)], C, 8); k.lathe('metal', u, v, [(.06, 77.1), (.12, 77.22), (.12, 77.34), (.05, 77.42)], 0x7a6a55, 8, cap=False); k.lathe('metal', u, v, [(.2, 77.38), (.12, 77.44), (.1, 77.56), (.02, 77.6)], C, 8)
    k.tube('metal', [at(0, .2, 77.02), at(.22, .3, 76.8), at(.36, .22, 76.98)], .05, C, 5); k.tube('metal', [at(0, -.2, 77.02), at(.02, -.32, 76.76), at(.12, -.24, 76.6)], .05, C, 5); k.bar('metal', at(.36, .22, 76.1), at(.36, .22, 78.0), .035, .035, C); k.bar('metal', at(.25, -.26, 76.7), at(-.5, -.3, 76.25), .03, .03, GOLD)
    for out in (1, -1): k.face('metal', [at(.36, .22, 77.35), at(1.2, .25, 77.3), at(1.02, .24, 77.6), at(1.2, .25, 77.92), at(.36, .22, 77.95)][:4], mixed(C, GOLD, .4), (s[0] * out, s[1] * out, 0)); k.face('metal', [at(.36, .22, 77.35), at(1.2, .25, 77.92), at(.36, .22, 77.95)], mixed(C, GOLD, .4), (s[0] * out, s[1] * out, 0))
