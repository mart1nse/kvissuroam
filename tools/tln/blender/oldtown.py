"""Raekoja plats, Tallinn: the houses round the square and the town hall, measured on street photos of 2018 to 2026
(tools/tln/elevation.py: every house's windows, doors and cornices read off to about 10 cm) over the map's own walls and roofs.

    /tmp/bv/bin/python tools/tln/blender/oldtown.py          (a Python 3.13 with bpy 5.3.1, shapely)

-> public/data/tln/bake/oldtown.bin: north, east, west (the fronts, a hand before the map's walls) and hall (whole: the
map's own front wall is left out there, src/world/tln/raeplats.js, so its arcade is a real one, 4 m deep).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fronts import Front
from parts import Kit, dim
from place import Place

PL = Place('oldtown', (-5712.0, 2930.0), 14.0)
WHITE, STONE, IRON = 0xf1ece0, 0xc9c3b6, 0x3a3740


def row(f, ss, w, y0, y1, **o):
    for s in ss: f.win(s, w, y0, y1, **o)


def eyebrow(f, s, o, y, w=1.1, h=0.62, col=0x8a5a4a):
    """A low half round window lying in a roof."""
    k = f.k; pts = [(s - w / 2 * math.cos(math.pi * i / 8), y + h * math.sin(math.pi * i / 8)) for i in range(9)]
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        f.quad('glass', [(a, o, y), (b, o, y), (b, o, yb), (a, o, ya)] if ya > y + .01 and yb > y + .01 else [(a, o, y), (b, o, y), (b, o, yb)] if ya <= y + .01 else [(a, o, y), (b, o, y), (a, o, ya)], 0x46566a, f.dirs()[0])
        m = (a + b) / 2 - s; g = 1.14
        p = [(s + (x - s) * g, y + (q - y) * g) for x, q in ((a, ya), (b, yb))]
        f.quad('metal', [(a, o + .02, ya), (b, o + .02, yb), (p[1][0], o + .02, p[1][1]), (p[0][0], o + .02, p[0][1])], 0xd9d4c8, f.dirs()[0])
        f.quad('metal', [(p[0][0], o + .02, p[0][1]), (p[1][0], o + .02, p[1][1]), (p[1][0], o - 1.3, p[1][1]), (p[0][0], o - 1.3, p[0][1])], col, (m * f.d[0], m * f.d[1], 0.6))


def chimney(f, s, o, y0, y1, w=0.9, d=0.7, col=0xe6e0d4, pots=2):
    f.box('plaster', s - w / 2, s + w / 2, o - d / 2, o + d / 2, y0, y1, col, 'b'); f.box('plaster', s - w / 2 - .07, s + w / 2 + .07, o - d / 2 - .07, o + d / 2 + .07, y1 - .28, y1 - .14, col, '')
    N, E, W = f.dirs()
    f.quad('plaster', [(s - w / 2, o - d / 2 - .01, y0), (s + w / 2, o - d / 2 - .01, y0), (s + w / 2, o - d / 2 - .01, y1), (s - w / 2, o - d / 2 - .01, y1)], col, tuple(-q for q in N))
    for i in range(pots): f.box('plaster', s - w / 2 + w * (i + .5) / pots - .12, s - w / 2 + w * (i + .5) / pots + .12, o - .12, o + .12, y1, y1 + .3, 0xa8604c, 'b')


# ------------------------------------------------------------------------------------------------ the north side
def north():
    k = Kit(PL.y0, 11)
    # 1: the long cream house with the steep gable (Raekoja plats 14 to 16): grey stone below, an oak oriel, a corner turret
    a, b = (-5751.9, 2901.7), (-5713.2, 2896.4); f = PL.front(k, a, (-5720.85, 2897.46), [(0, 28.8), (8.6, 44.1), (15.4, 31.9), (31.33, 31.9)], 0xe9dfc6, seed=3)
    f.zone(f.y0, 20.75, 0xb6b3aa, 'ashlar')
    G = dict(frame=0xf4f1e8, cc=0xa8a69c, cp=0.05, case=0.13, sill=0x9c9a90, depth=0.17, bar=0.035)
    f.win(8.7, 1.15, 36.6, 38.0, panes=(3, 3), **G)
    row(f, (7.4, 10.2), 1.85, 32.7, 34.6, panes=(4, 3), **G); row(f, (4.75, 7.45, 10.1, 12.8), 1.8, 29.35, 31.2, panes=(4, 3), **G)
    f.string(3.4, 14.2, 29.05, 0xa8a69c, .16, .12)
    row(f, (18.5, 21.8, 25.1, 28.5), 1.9, 29.45, 30.75, panes=(4, 2), **G)
    D = (3.5, 7.15, 10.7, 14.25, 21.6, 25.35, 29.2)
    row(f, D, 1.75, 25.45, 27.55, panes=(4, 3), **G); row(f, (*D, 17.75), 1.75, 21.35, 24.0, panes=(4, 4), **G)
    f.cornice(16.4, f.L, 28.55, 0x9a988e, .42, .42); f.string(0, f.L, 20.72, 0xc9c6bc, .28, .16, 'stone')
    f.copings(0x8d8b82, .16, .16, only=lambda s0, y0, s1, y1: abs(y1 - y0) > 1)
    f.quoins(0, 1, 20.75, 28.6, 0xd9cfb6)
    # the oriel: oak, on a bracket, its little roof
    for i, (s0, s1, o0, o1) in enumerate(((16.35, 16.95, 0, .85), (16.95, 18.65, .85, .85), (18.65, 19.25, .85, 0))):
        oak = 0x6a4a3c; q = lambda y, e: (s0, o0 * e, y); r = lambda y, e: (s1, o1 * e, y); n = (f.n[0] * (s1 - s0) - f.d[0] * (o1 - o0), f.n[1] * (s1 - s0) - f.d[1] * (o1 - o0), 0)
        for y0, y1, e0, e1, c, p in ((24.1, 24.65, .25, 1, dim(oak, .8), 'wood'), (24.65, 25.7, 1, 1, oak, 'wood'), (25.7, 27.25, .97, .97, 0x46566a, 'glass'), (27.25, 27.6, 1, 1, oak, 'wood'), (27.6, 27.75, 1.12, 1.12, dim(oak, .8), 'wood'), (27.75, 28.3, 1.12, .2, 0x8a4a40, 'metal')):
            f.quad(p, [q(y0, e0), r(y0, e0), r(y1, e1), q(y1, e1)], c, (n[0], n[1], .7 if p == 'metal' else -.5 if e0 < e1 else 0))
        for t in ((0, 1) if i != 1 else (0, .25, .5, .75, 1)):
            s, oo = s0 + (s1 - s0) * t, o0 + (o1 - o0) * t; f.box('wood', s - .05, s + .05, max(0, oo - .06), oo + .02, 25.65, 27.3, oak, 'bt')
    # the turret at the corner, on a corbel, under a tiled cap
    c = f.P(.35, .1, 0); k.lathe('plaster', c[0], c[1], [(.1, 20.9), (.45, 21.4), (.95, 21.9), (.95, 24.1), (1.12, 24.2), (1.12, 24.35)], 0xe9dfc6, 14, cap=False); k.lathe('pantiles', c[0], c[1], [(1.15, 24.33), (.9, 24.75), (.35, 25.15), (.03, 25.6)], 0x9a5a48, 14)
    for q in range(5):
        t = math.atan2(f.n[1], f.n[0]) + (q - 2) * .62; e = (-math.sin(t), math.cos(t)); m = (c[0] + math.cos(t) * .94, c[1] + math.sin(t) * .94)
        k.face('glass', [(m[0] + e[0] * w, m[1] + e[1] * w, y) for w, y in ((-.17, 22.3), (.17, 22.3), (.17, 23.7), (-.17, 23.7))], 0x46566a, (math.cos(t), math.sin(t), 0))
        for w0, w1, y0, y1 in ((-.23, -.17, 22.22, 23.78), (.17, .23, 22.22, 23.78), (-.17, .17, 23.7, 23.78), (-.17, .17, 22.22, 22.3)):
            k.face('plaster', [(m[0] + e[0] * w + math.cos(t) * .025, m[1] + e[1] * w + math.sin(t) * .025, y) for w, y in ((w0, y0), (w1, y0), (w1, y1), (w0, y1))], WHITE, (math.cos(t), math.sin(t), 0))
    # the ground floor: the arched stone portal, shops with awnings
    gy = f.yg
    f.door(9.0, 1.7, gy(9) + .1, 19.1, head='round', rise=.85, col=0x5b3f35, light=.0, case=.42, cc=0x9f9d93, cp=.18, steps=1); f.hood(7.3, 10.7, 19.85, 'seg', 0x9f9d93, .3)
    f.shop(4.9, 3.2, gy(5), 19.5, 3, frame=0x3b3a3c); f.shop(12.6, 3.3, gy(12.6), 19.4, 3); f.shop(17.8, 3.4, gy(17.8), 19.6, 3); f.shop(21.6, 2.7, gy(21.6), 19.4, 2); f.shop(25.4, 2.9, gy(25.4), 19.4, 3); f.shop(29.2, 2.9, gy(29.2), 19.5, 3)
    f.awning(10.9, 14.3, 19.6, 0xa04658, 1.0, .5); f.awning(27.6, 30.8, 19.75, 0x3f7a68, 1.2, .8)
    f.sign(17.8, 19.95, 'MOLLY MALONES', .42, 0xe2c27a, .06); f.sign(29.2, 20.0, 'BEER HOUSE', .3, 0xe8e2d2, .05)
    for s in (2.6, 11.0, 23.3): f.lantern(s, 18.6)
    f.pipe(23.45, gy(23) + .1, 28.7, 0x8f8d86); f.plinth(.55, 0x8d8b84, .07)
    # dormers in the red roof, their windows in pairs
    for s in (18.5, 23.55, 28.45):
        f.box('metal', s - 1.35, s + 1.35, -2.2, -.35, 31.95, 33.25, 0x93463f, 'b'); f.box('metal', s - 1.5, s + 1.5, -2.4, -.2, 33.25, 33.38, 0x7c3a36, '')
        for e in (-.65, .65):
            for q in (-.26, .26): f.box('metal', s + e + q - .24, s + e + q + .24, -.35, -.32, 32.1, 33.05, 0xf1eee6, 'b'); f.box('glass', s + e + q - .19, s + e + q + .19, -.33, -.31, 32.15, 33.0, 0x4a5f73, 'b')
    f.done()
    # 2: the apricot house beside it: dark pilasters, a round headed gable, grey green stone below
    g = PL.front(k, (-5720.85, 2897.46), b, [(0, 35.6), (2.15, 35.6), (2.15, 38.3), (5.55, 38.3), (5.55, 35.6), (7.72, 35.6)], 0xe8c69e, seed=5)
    g.zone(g.y0, 21.1, 0x9fa196, 'ashlar'); H = dict(frame=0xf4f1e8, cc=0xf0e2c6, case=.12, sill=0xa9a294, depth=.16)
    row(g, (2.65, 5.35), 1.65, 21.4, 23.95, panes=(4, 4), **H); row(g, (2.65, 5.35), 1.65, 25.4, 27.35, panes=(4, 3), **H); row(g, (2.65, 5.35), 1.65, 29.0, 30.65, panes=(4, 3), **H)
    g.win(3.95, 1.4, 32.5, 34.1, panes=(4, 3), **H); g.win(3.95, .4, 36.3, 36.9, panes=(1, 1), sill=None, mull=.03, lit=False, curtain=False)
    g.string(0, g.L, 21.0, 0xb9baae, .3, .18, 'stone'); g.string(0, g.L, 28.55, 0x8f7d6b, .24, .16); g.cornice(0, g.L, 31.75, 0x8f7d6b, .4, .34)
    for s in (.75, 2.45, 5.25, 6.95): g.pilaster(s - .17, s + .17, 32.2, 35.4 if s in (.75, 6.95) else 38.1, 0x8f7d6b, .1); g.box('plaster', s - .16, s + .16, 0, .24, 31.2, 31.75, 0x8f7d6b, 't')
    for s0, s1, y in ((-.05, 2.15, 35.6), (5.55, 7.78, 35.6), (2.0, 5.7, 38.3)): g.cornice(s0, s1, y - .1, 0x8f7d6b, .3, .24)
    P = [(3.85 - 1.35 * math.cos(math.pi * i / 10), 38.5 + 1.15 * math.sin(math.pi * i / 10)) for i in range(11)]
    for (a0, ya), (b0, yb) in zip(P, P[1:]):
        g.quad('metal', [(a0, .1, 38.5), (b0, .1, 38.5), (b0, .1, yb), (a0, .1, ya)] if min(ya, yb) > 38.51 else ([(a0, .1, 38.5), (b0, .1, 38.5), (b0, .1, yb)] if yb > ya else [(a0, .1, 38.5), (b0, .1, 38.5), (a0, .1, ya)]), 0x6d706c, g.dirs()[0])
        m = (a0 + b0) / 2 - 3.85; g.quad('metal', [(a0, .1, ya), (b0, .1, yb), (b0, -1.2, yb), (a0, -1.2, ya)], 0x5d605e, (m * g.d[0], m * g.d[1], .8))
    g.shop(4.0, 3.0, g.yg(4), 19.7, 3); g.door(7.0, .95, g.yg(7) + .1, 18.0, col=0x4c4a48, leaves=1, light=.2, case=.1, cc=0xb9baae); g.shop(1.2, 1.6, g.yg(1), 19.6, 2)
    g.sign(4.0, 20.15, 'KAFE', .5, 0x2f2f33, .06); g.lantern(6.3, 18.0); g.plinth(.5, 0x85867d); g.done()
    PL.roof(k, 1481, -5733, 2885, 0x9a5046, wall=0xe9dfc6, over=.12, gut=None)
    # 3: the pink house on the corner (Mad Murphy's): rusticated pilasters, a heavy cornice, a hipped roof
    a, b = (-5707.4, 2896.0), (-5684.8, 2891.5); f = PL.front(k, a, b, 29.1, 0xe9cfc2, seed=8); gy = f.yg; C = 0xefe8d8
    S = (2.8, 7.0, 9.4, 13.65, 16.0, 20.2); T = dict(w=1.3, frame=0xf6f3ea, trans=.64, case=.16, cc=C, sill=0xc3bcae, depth=.16)
    row(f, S, y0=24.95, y1=27.0, panes=(2, 3), **T); row(f, S, y0=20.65, y1=22.95, panes=(2, 3), head='seg', rise=.16, **T); row(f, S, y0=17.0, y1=19.1, panes=(2, 3), **T)
    for s0, s1 in ((0.0, 1.05), (4.4, 5.5), (17.6, 18.8), (21.5, f.L)): f.pilaster(s0, s1, gy((s0 + s1) / 2) + .1, 27.9, C, .09, rust=.36)
    f.pilaster(10.9, 12.1, 25.1, 27.9, C, .09, rust=.36); f.box('plaster', 10.95, 12.05, 0, .16, 23.75, 24.95, dim(C, .94), ''); f.box('stone', 11.15, 11.85, .16, .19, 23.95, 24.75, 0x9fb0a4, '')
    f.string(0, f.L, 27.75, C, .2, .12); f.cornice(-.25, f.L + .25, 28.1, 0xd9d3c4, 1.05, .62)
    for s, w in ((3.0, 2.2), (8.1, 3.8), (14.9, 3.7), (20.1, 2.1)): f.shop(s, w, gy(s), gy(s) + 2.35, max(2, round(w / 1.1)), frame=0x4b4843, riser=.4)
    f.sign(8.2, 19.55, "Mad Murphy's", .42, 0xa8584e, .05); f.sign(14.9, 19.6, 'Irish Pub & Grill', .36, 0xa8584e, .05)
    for s in (5.0, 18.2): f.lantern(s, 17.2)
    f.pipe(-.02, gy(0) + .1, 28.5, 0xd8d2c6); f.pipe(f.L - .1, gy(f.L) + .1, 28.5, 0xd8d2c6); f.plinth(.4, 0xb3a99c); f.done()
    # its long dormer, grey green, seven windows under a felt roof
    f.box('wood', 6.1, 17.35, -3.2, -.45, 29.2, 31.15, 0xa9b5a9, 'b'); f.box('metal', 5.9, 17.55, -3.4, -.2, 31.15, 31.3, 0x6f746f, '')
    for s in (6.95, 8.35, 10.3, 11.45, 12.6, 14.5, 15.9): f.box('metal', s - .52, s + .52, -.45, -.41, 29.55, 30.95, 0xf1eee6, 'b'); [f.box('glass', s + q - .21, s + q + .21, -.42, -.4, 29.62, 30.88, 0x56687c, 'b') for q in (-.24, .24)]
    for s in (7.8, 11.4, 15.2): eyebrow(f, s, -2.4, 31.5, 1.0, .4, 0x7d5548)
    PL.roof(k, 1400, -5697, 2884, 0x8f5648, over=.05, gut=None)
    # 4: the town hall pharmacy (Raeapteek, since 1422): cream walls, leaded windows in rows of four, a bay, round dormers
    a, b = (-5684.8, 2891.5), (-5660.4, 2888.16); f = PL.front(k, a, b, [(0, 21.75), (24.63, 20.85)], 0xefe7cf, seed=9); gy = f.yg
    L4 = dict(panes=(4, 5), frame=0x4a4742, fw=.05, mull=.09, bar=.03, sill=0xc9c2b2, depth=.2, lit=None, curtain=False)
    f.win(.95, 1.5, 19.05, 20.85, **{**L4, 'panes': (4, 5)}); f.win(4.7, 3.0, 18.95, 20.8, **{**L4, 'panes': (8, 5)}); f.win(11.8, 3.0, 18.7, 20.35, **{**L4, 'panes': (8, 5)}); f.win(15.8, 3.0, 18.65, 20.3, **{**L4, 'panes': (8, 5)}); f.win(21.5, 1.5, 18.55, 20.15, **L4)
    f.win(4.7, 3.0, 16.25, 17.9, **{**L4, 'panes': (8, 5)}); f.win(21.6, 1.4, 15.7, 17.0, **L4)
    f.door(3.65, .95, gy(3.6) + .12, 15.95, col=0x7a4b36, leaves=1, light=.25, case=.08, cc=0xd9d0ba, steps=1); f.win(6.3, .5, 14.15, 14.55, panes=(2, 1), frame=0x4a4742, sill=None, lit=False, curtain=False)
    # (the passage at its left end, barred by a gate)
    f.door(1.1, 1.9, gy(1) + .02, 16.0, head='round', rise=.8, col=0x4b3a34, kind='plank', depth=.5, case=.25, cc=0xcac3b4, cp=.04)
    # the bay of the shop: three rows of four under a tiled lean-to
    s0, s1, oo = 9.1, 18.9, .75; yb = 15.55
    f.box('plaster', s0, s1, 0, oo, min(gy(s0), gy(s1)) - .5, yb, 0xeae1c8, ''); f.box('plaster', s0, s1, 0, oo, 17.45, 18.0, 0xeae1c8, 'b')
    f.box('plaster', s0 - .06, s1 + .06, oo, oo + .1, yb - .12, yb, 0xd9d0ba, '')
    for i in range(3):
        c = s0 + (s1 - s0) * (i + .5) / 3; w = 2.75
        f.box('plaster', c - (s1 - s0) / 6, c - w / 2, 0, oo, yb, 17.45, 0xeae1c8, 'bt'); f.box('plaster', c + w / 2, c + (s1 - s0) / 6, 0, oo, yb, 17.45, 0xeae1c8, 'bt')
        for j in range(4):
            a0 = c - w / 2 + w * j / 4 + .05; a1 = a0 + w / 4 - .1; lit = j % 3 != 1
            for (q0, q1, kk) in ((yb, 16.5, .6), (16.5, 17.45, .8)): f.quad('lamp' if lit else 'glass', [(a0, oo - .16, q0), (a1, oo - .16, q0), (a1, oo - .16, q1), (a0, oo - .16, q1)], dim(0xffd29a, kk) if lit else 0x46566a, f.dirs()[0], lit)
            for r in range(1, 5): f.box('metal', a0, a1, oo - .15, oo - .125, yb + 1.9 * r / 5 - .012, yb + 1.9 * r / 5 + .012, 0x4a4742, 'lr')
            for m in (a0 - .05, a1): f.box('wood', m, m + .05 if m == a1 else a0, oo - .16, oo - .06, yb, 17.45, 0x5a4c40, 'bt')
            f.box('metal', (a0 + a1) / 2 - .012, (a0 + a1) / 2 + .012, oo - .15, oo - .125, yb, 17.45, 0x4a4742, 'bt')
    f.quad('pantiles', [(s0 - .2, 0.02, 18.62), (s1 + .2, 0.02, 18.62), (s1 + .2, oo + .28, 17.98), (s0 - .2, oo + .28, 17.98)], 0xa05c49, (f.n[0], f.n[1], 1.4)); f.box('plaster', s0 - .2, s1 + .2, oo + .1, oo + .26, 17.9, 17.98, 0xcfc6b0, '')
    f.door(20.2, 1.1, gy(20.2) + .1, 15.3, col=0x5b3f35, leaves=1, light=.2, case=.1, cc=0xd9d0ba, steps=1)
    f.sign(7.7, 16.35, 'Apteek', .3, 0x3a3835, .05); f.box('metal', 6.6, 8.8, .02, .05, 16.72, 16.76, 0x3a3835, '')
    P = f.P(7.7, .08, 17.15); k.lathe('metal', P[0], P[1], [(.02, 16.85), (.16, 16.9), (.05, 17.0), (.05, 17.15), (.3, 17.35), (.33, 17.5)], 0x3a3835, 10); k.tube('metal', [f.P(7.85, .1, 17.2), f.P(8.15, .12, 17.35), f.P(7.95, .12, 17.55), f.P(7.5, .12, 17.7), f.P(7.45, .12, 17.9), f.P(7.75, .12, 17.95)], .03, 0x3a3835, 5)
    f.lantern(2.55, 16.3); f.pipe(10.0, 18.6, 21.4, 0xe6dfcd)
    f.quad('metal', [(0, .02, 21.95), (f.L, .02, 21.05), (f.L, .5, 20.72), (0, .5, 21.62)], 0xc08a76, (f.n[0], f.n[1], 1.5)); f.quad('metal', [(0, .5, 21.62), (f.L, .5, 20.72), (f.L, .5, 20.6), (0, .5, 21.5)], 0xa87866, f.dirs()[0]); f.quad('plaster', [(0, 0, 21.5), (f.L, 0, 20.6), (f.L, .5, 20.6), (0, .5, 21.5)], 0xd9d2bf, (0, 0, -1))
    # round windows standing in the roof (a white drum each, six spokes)
    for s in (4.0, 8.9, 14.9, 20.4):
        y = 22.85 - s * .035; c = f.P(s, -.75, 0); ax = (f.n[0], f.n[1])
        def ring(r, o): return [f.P(s + r * math.cos(2 * math.pi * q / 14), o, y + r * math.sin(2 * math.pi * q / 14)) for q in range(14)]
        A, B, C2 = ring(.6, -.35), ring(.6, -1.6), ring(.47, -.35); I = ring(.47, -.42)
        for q in range(14):
            r = (q + 1) % 14; t = 2 * math.pi * (q + .5) / 14; up = (math.cos(t) * f.d[0], math.cos(t) * f.d[1], math.sin(t))
            k.face('plaster', [A[q], A[r], B[r], B[q]], WHITE, up); k.face('plaster', [A[q], A[r], C2[r], C2[q]], WHITE, f.dirs()[0]); k.face('plaster', [C2[q], C2[r], I[r], I[q]], dim(WHITE, .8), tuple(-e for e in up))
            k.face('glass', [f.P(s, -.42, y), I[q], I[r]], 0x3d4a5e, f.dirs()[0])
        for q in range(3): t = math.pi * q / 3 + math.pi / 6; k.bar('metal', f.P(s - .46 * math.cos(t), -.4, y - .46 * math.sin(t)), f.P(s + .46 * math.cos(t), -.4, y + .46 * math.sin(t)), .03, .03, WHITE)
        f.box('metal', s - .75, s + .75, -.5, -.15, y - .72, y - .62, 0xc08a76, '')
    for s, y in ((8.3, 28.0), (14.9, 28.8), (17.9, 27.6)): chimney(f, s, -5.4, 25.2, y, 1.0, .8)
    f.plinth(.35, 0xc3bba8); f.done(ends='l')
    PL.roof(k, 1266, -5671, 2884, 0xa35f4a, over=.0, gut=None)
    k.shade(1.5, 32, .78, others=())
    return k


# ------------------------------------------------------------------------------------------------ the east side
def east():
    k = Kit(PL.y0, 12)
    # 1: the narrow grey house with white boards along its gable
    f = PL.front(k, (-5664.7, 2893.0), (-5665.27, 2897.4), [(0, 23.3), (1.7, 27.05), (2.0, 27.05), (4.43, 22.9)], 0x8b8d92, seed=2, lit=.2); gy = f.yg
    R = dict(frame=0xa8584e, case=.13, cc=WHITE, sill=None, depth=.14, bar=.03)
    row(f, (.95, 2.75), 1.4, 18.95, 20.65, panes=(4, 3), **R); row(f, (1.15, 2.3), .75, 21.7, 22.5, panes=(3, 2), **R); f.win(1.75, .45, 24.2, 24.7, panes=(2, 2), **R)
    f.door(1.25, 1.25, gy(1) + .1, 16.4, head='round', rise=.62, col=0x4b3a34, leaves=2, case=.26, cc=WHITE); f.win(3.1, 1.1, 14.75, 16.8, panes=(4, 4), **{**R, 'sill': 0x9a9a9a})
    f.string(.3, 4.1, 22.95, WHITE, .16, .08); f.string(1.0, 2.9, 25.0, WHITE, .12, .07); f.copings(WHITE, .2, .22, only=lambda *a: abs(a[3] - a[1]) > .5); f.lantern(2.25, 16.6); f.plinth(.4, 0x77787c); f.done()
    PL.roof(k, 1106, -5658, 2896, 0x9a5a48, over=.1, gut=None)
    # 2: the pale pink house (Maharaja): seven windows with blind ovals over them, corner stones, red hatches in the roof
    f = PL.front(k, (-5665.27, 2897.4), (-5667.3, 2913.1), [(0, 23.5), (15.83, 23.65)], 0xe5d0c6, seed=4); gy = f.yg
    S = [1.25 + 2.2 * i for i in range(7)]; T = dict(frame=0x7a4a42, case=.12, cc=WHITE, sill=0xc3bcae, depth=.15, trans=.62)
    row(f, S, 1.3, 18.7, 20.6, panes=(4, 3), **T)
    for i, s in enumerate(S):
        if i == 5: f.box('wood', s - .62, s + .62, 0, .05, 21.4, 22.65, 0x7f3f3c, ''); f.box('wood', s - .02, s + .02, .05, .06, 21.4, 22.65, 0x5c2f2e, ''); continue
        c = [(s + .62 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), 21.95 + .52 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t))) for t in (2 * math.pi * q / 16 for q in range(16))]
        for q in range(16): f.quad('plaster', [(s, .03, 21.95), (c[q][0], .03, c[q][1]), (c[(q + 1) % 16][0], .03, c[(q + 1) % 16][1])], 0xf0e8dd, f.dirs()[0])
    f.win(.95, 1.2, 15.95, 17.4, panes=(2, 2), **T); f.box('wood', .4, 1.7, 0, .08, gy(1) - .3, 15.0, 0x7f3f3c, ''); f.box('stone', .2, 1.9, 0, .5, 15.0, 15.12, STONE, '')
    f.door(3.65, 1.3, gy(3.6) + .1, 16.7, col=0x8c5a50, leaves=2, light=.18, case=.22, cc=WHITE, steps=1, hood='flat'); row(f, (6.05, 8.0, 10.1), 1.1, 14.45, 16.3, panes=(2, 3), **T)
    f.door(12.35, .95, gy(12.4) + .1, 16.4, col=0x8c5a50, leaves=1, light=.2, case=.12, cc=WHITE, steps=1); f.win(14.5, 1.25, 14.5, 16.6, panes=(2, 3), **T)
    f.quoins(0, 1, gy(.3) + .2, 22.9, WHITE); f.quoins(f.L, -1, gy(f.L) + .2, 22.9, WHITE); f.cornice(-.1, f.L + .1, 22.95, WHITE, .62, .42)
    f.sign(3.7, 17.75, 'MAHARAJA', .34, 0x9a6a5e, .05); f.sign(12.4, 16.95, 'Suveniirid', .3, 0x6b5a52, .05); f.lantern(14.9, 17.3); f.pipe(f.L - .12, gy(f.L) + .1, 23.2, 0xd9cfc4); f.plinth(.4, 0xbfb0a6); f.done()
    for s in (3.9, 12.6):                                                                       # the hatches
        f.box('wood', s - .7, s + .7, -1.9, -.3, 23.6, 25.6, 0x9a4b44, 'b'); f.quad('wood', [(s - .7, -.3, 25.6), (s + .7, -.3, 25.6), (s, -.3, 26.9)], 0x9a4b44, f.dirs()[0])
        for e in (-1, 1): f.quad('pantiles', [(s + e * .85, -.15, 25.42), (s, -.15, 27.02), (s, -3.1, 27.02), (s + e * .85, -3.1, 25.42)], 0x8a4f44, (e * f.d[0], e * f.d[1], .6))
        f.box('wood', s - .45, s + .45, -.3, -.26, 23.9, 25.5, 0x7f3f3c, '')
    PL.roof(k, 1071, -5659, 2906, 0x74504a, over=.35, gut=None)
    # 3: the yellow house of the theatre: an attic with a low pediment and swags, a green canopy over its doors
    f = PL.front(k, (-5667.3, 2913.1), (-5669.68, 2926.09), [(0, 28.25), (3.05, 28.25), (3.05, 29.1), (6.5, 29.95), (9.95, 29.1), (9.95, 28.25), (13.2, 28.25)], 0xe9cf9f, seed=6); gy = f.yg
    S = (2.2, 5.1, 8.05, 10.95); T = dict(w=1.25, frame=0xf4f1e8, sill=0xc3b48e, depth=.16, trans=.62, case=.1, cc=0xf0ddb4)
    row(f, S, y0=23.75, y1=25.6, panes=(2, 3), **T); row(f, S, y0=19.05, y1=21.4, panes=(2, 4), **T)
    for s in S: f.hood(s - .95, s + .95, 22.05, 'flat', 0xf0ddb4, .2)
    f.string(0, f.L, 18.5, 0xf0ddb4, .24, .14); f.cornice(-.15, f.L + .15, 26.75, 0xf0e2c0, .85, .5)
    for s0, s1, y in ((0, 3.05, 28.25), (9.95, f.L, 28.25)): f.string(s0, s1, y - .12, 0xf0e2c0, .2, .12)
    f.copings(0xf0e2c0, .16, .16, only=lambda s0, y0, s1, y1: abs(y1 - y0) > .5 and s1 - s0 > 1)
    f.box('plaster', 6.15, 6.85, 0, .1, 28.1, 29.2, 0xb39a6c, '')                                # (the arms and the swags)
    for e in (-1, 1): k.tube('plaster', [f.P(6.5 + e * x, .06, y) for x, y in ((.9, 28.95), (1.15, 28.55), (1.5, 28.45), (1.85, 28.6), (2.05, 28.95))], .1, 0xb39a6c, 6)
    k.bar('metal', f.P(6.5, -.2, 29.9), f.P(6.5, -.2, 33.6), .05, .05, 0xe6e2da)
    f.win(2.2, 1.4, 15.05, 17.35, panes=(2, 3), **{q: v for q, v in T.items() if q != 'w'}); f.win(10.95, 1.4, 15.05, 17.35, panes=(2, 3), **{q: v for q, v in T.items() if q != 'w'})
    f.door(5.4, 1.5, gy(5.4) + .1, 17.2, col=0x5c7f6c, leaves=2, light=.24, kind='glass', frame=0x5c7f6c, steps=1); f.door(7.7, 1.5, gy(7.7) + .1, 17.2, col=0x5c7f6c, leaves=2, light=.24, kind='glass', frame=0x5c7f6c, steps=1)
    for s in (3.9, 9.3): f.box('wood', s - .4, s + .4, 0, .07, 15.4, 16.7, 0x4f4a44, ''); f.box('plaster', s - .32, s + .32, .07, .08, 15.48, 16.62, 0xe9e4d8, '')
    for s0, s1, y0, y1 in ((2.9, 6.55, 17.75, 18.35), (6.55, 10.2, 18.35, 17.75)):                # the canopy: green sheet on iron
        f.quad('metal', [(s0, 0, y0 + .1), (s1, 0, y1 + .1), (s1, 1.9, y1 - .15), (s0, 1.9, y0 - .15)], 0x6f9a86, (0, 0, 1)); f.quad('metal', [(s0, 0, y0 + .06), (s1, 0, y1 + .06), (s1, 1.88, y1 - .2), (s0, 1.88, y0 - .2)], 0x54705f, (0, 0, -1)); f.quad('metal', [(s0, 1.9, y0 - .15), (s1, 1.9, y1 - .15), (s1, 1.9, y1 - .36), (s0, 1.9, y0 - .36)], 0x5c7f6c, f.dirs()[0])
    for s in (3.0, 10.1): k.bar('metal', f.P(s, 0, 16.9), f.P(s, 1.8, 17.55), .04, .04, 0x4a5c52)
    f.lantern(12.6, 16.7); f.lantern(.7, 16.7); f.plinth(.6, 0xb9ab8c); f.done()
    PL.roof(k, 888, -5661, 2920, 0x7c5a52, over=.0, gut=None)
    # 4: the red house with the pointed gable and its scrolls (Troika)
    f = PL.front(k, (-5669.68, 2926.09), (-5670.9, 2932.7), [(0, 26.3), (2.0, 26.3), (2.0, 26.9), (3.85, 30.8), (5.85, 26.9), (5.85, 25.1), (6.72, 25.1)], 0xcf7a70, seed=7); gy = f.yg
    T = dict(frame=0xf2ede2, case=.1, cc=0xe0a097, sill=0xb0665e, depth=.15)
    f.win(.95, .9, 22.55, 24.15, panes=(2, 3), **T); f.win(4.35, 2.1, 22.55, 24.15, panes=(4, 3), **T); f.win(.95, .85, 19.2, 20.6, panes=(2, 3), **T); f.win(4.35, 1.8, 19.2, 20.6, panes=(4, 3), **T)
    f.win(3.95, .7, 26.75, 27.4, panes=(1, 1), head='round', rise=.35, frame=0xe0a097, sill=None, lit=False, curtain=False, case=.16, cc=0xe0a097)
    for s in (2.0, 5.85):                                                                        # the scrolls at the gable's foot
        c = [f.P(s + (.42 - .042 * q) * math.cos(-math.pi / 2 + q * .7), .12, 25.95 + (.42 - .042 * q) * math.sin(-math.pi / 2 + q * .7)) for q in range(10)]; k.tube('plaster', c, .07, 0xe8d6c8, 6); f.box('plaster', s - .3, s + .3, 0, .06, 25.65, 26.25, 0xe0b8ac, '')
    f.sign(3.4, 21.15, 'TROIKA', .78, 0x4a2f2c, .08, space=1.1); f.copings(0xe8d6c8, .12, .12, only=lambda *a: abs(a[3] - a[1]) > 1 and a[2] - a[0] > .5)
    f.door(1.2, 1.35, gy(1) + .1, 16.6, head='round', rise=.65, col=0x5b3f35, kind='plank', case=.24, cc=0xd9c2a8, steps=1); f.shop(4.4, 2.9, gy(4.4), 16.9, 3); f.awning(2.8, 6.1, 17.4, 0x8d3f44, 1.3, .6); f.sign(4.4, 17.7, 'BAAR', .3, 0xe2c27a)
    f.pipe(.02, gy(0) + .1, 25.9, 0x9a5a52); f.plinth(.5, 0x8f6a62); f.done()
    PL.roof(k, 1409, -5663, 2930, 0x9a5a48, over=.0, gut=None)
    # 5: the tall pale gable (Tudengimaja): a hoist's hatch in a niche, nine windows
    f = PL.front(k, (-5670.9, 2932.7), (-5672.4, 2941.2), [(0, 25.9), (.35, 25.9), (3.55, 31.7), (3.55, 32.5), (5.0, 32.5), (5.0, 31.7), (8.2, 25.6), (8.63, 25.6)], 0xbccac6, seed=10); gy = f.yg
    T = dict(frame=0xf6f4ee, case=.13, cc=0xeef0ea, sill=0xc6cdc8, depth=.15); S = (1.6, 4.2, 6.9)
    row(f, (2.95, 5.5), 1.25, 24.15, 25.8, panes=(4, 3), **T); row(f, S, 1.3, 20.7, 22.75, panes=(4, 4), **T); row(f, S, 1.3, 17.25, 19.5, panes=(4, 4), **T)
    f.door(4.25, 1.05, 26.3, 28.0, head='round', rise=.5, col=0xd6d2c2, leaves=2, depth=.22, case=.12, cc=0xeef0ea, kind='plank'); f.win(4.25, .4, 28.75, 29.25, panes=(1, 1), head='round', rise=.2, sill=None, lit=False, curtain=False)
    f.sign(4.2, 23.2, 'Tudengimaja', .5, 0x6f7a78, .04); f.copings(0xe6e6de, .16, .16, only=lambda *a: abs(a[3] - a[1]) > 1); f.box('plaster', 3.45, 5.1, -.35, .2, 32.45, 32.62, 0xe6e6de, ''); f.box('plaster', 3.9, 4.65, -.3, .1, 32.62, 33.1, 0xe6e6de, 'b')
    f.door(6.8, 1.2, gy(6.8) + .1, 16.4, col=0x4d5c5a, leaves=2, light=.2, case=.16, cc=0xeef0ea, steps=1); f.shop(4.1, 2.0, gy(4.1), 16.4, 2); f.shop(1.5, 1.9, gy(1.5), 16.4, 2); f.lantern(5.6, 16.4); f.plinth(.5, 0x9aa5a2); f.done()
    PL.roof(k, 910, -5664, 2938, 0x86504a, over=.0, gut=None)
    # 6: Kaerajaan: twelve windows between white lines, a storey of its own over the middle, a dark red sheet roof
    f = PL.front(k, (-5672.4, 2941.2), (-5674.1, 2955.9), 25.05, 0xd8cdbf, seed=12); gy = f.yg
    S = (1.25, 3.4, 5.65, 8.35, 10.7, 12.8); T = dict(frame=0x8b8984, case=.19, cc=WHITE, cp=.045, sill=0xd9d3c6, depth=.15, trans=.66)
    row(f, S, 1.15, 22.55, 23.95, panes=(2, 2), **{**T, 'trans': None}); row(f, S, 1.15, 18.95, 21.05, panes=(2, 3), **T)
    f.string(0, f.L, 21.5, WHITE, .3, .06); f.pilaster(6.75, 7.2, 18.3, 25, WHITE, .06, cap=False); f.cornice(-.05, f.L + .05, 24.75, WHITE, .42, .36); f.string(0, f.L, 18.2, WHITE, .16, .1); f.string(.2, f.L - .2, 17.1, WHITE, .3, .16)
    f.sign(3.9, 17.6, 'RESTORAN', .24, 0x57524c, .05, space=1.3); f.sign(10.0, 17.6, 'KAERAJAAN', .36, 0x57524c, .06, space=1.35)
    f.shop(3.1, 5.0, gy(3.1), 16.9, 4, frame=0x3a3735); f.shop(10.9, 5.2, gy(10.9), 16.9, 4, frame=0x3a3735); f.door(7.05, 1.3, gy(7) + .1, 16.7, col=0x5b4a40, leaves=2, light=.25, case=.18, cc=WHITE, steps=1, hood='flat')
    f.plinth(.35, 0xb3a99c); f.done()
    g = PL.front(k, (-5672.86, 2945.16), (-5673.54, 2950.98), 28.55, 0xd8cdbf, cut=False, seed=13); g.y0 = 25.2; g.yg = lambda s: 20
    row(g, (1.55, 4.3), 1.3, 25.65, 27.0, panes=(2, 2), **{**T, 'trans': None}); g.pilaster(2.75, 3.1, 25.3, 27.4, WHITE, .06, cap=False); g.cornice(-.12, g.L + .12, 27.35, WHITE, .4, .34); g.cornice(-.02, g.L + .02, 28.75, WHITE, .4, .34)
    for s in (1.5, 4.35): g.box('plaster', s - 1.15, s + 1.15, 0, .05, 27.95, 28.6, 0xe6ded2, '')
    g.done(ends='lr'); g.box('plaster', 0, g.L, -4.5, 0, 28.5, 29.05, 0xd8cdbf, 'bw'); g.box('metal', -.15, g.L + .15, -4.6, .3, 29.1, 29.2, 0x7d4a48, ''); chimney(g, 4.7, -2.2, 29.1, 30.4, 1.1, .8, pots=0)
    for e in (0, g.L): g.quad('plaster', [(e, 0, 25), (e, -4.5, 25), (e, -4.5, 29.1), (e, 0, 29.1)], 0xcfc4b6, (g.d[0] * (1 if e else -1), g.d[1] * (1 if e else -1), 0))
    for s in (3.0, 11.4): eyebrow(f, s, -1.2, 25.9, 1.0, .5, 0x7d4a48)
    PL.roof(k, 1346, -5665, 2948, 0x7d4a48, part='metal', over=.0, gut=None, ridge=None)
    # 7: Hopneri maja, pale yellow: the archway, a dormer storey, a tiled roof with white ridges; its rounded end
    f = PL.front(k, (-5674.1, 2955.9), (-5675.4, 2970.45), 23.55, 0xeedfae, seed=14); gy = f.yg
    T = dict(frame=0x8b8984, case=.18, cc=WHITE, cp=.04, sill=0xd9d3c6, depth=.16, trans=.64); S = (2.75, 5.6, 7.5, 9.4)
    row(f, S, 1.2, 20.1, 22.1, panes=(2, 3), **T); row(f, S, 1.2, 16.65, 18.65, panes=(2, 3), **T); row(f, (12.05,), 1.2, 20.1, 22.1, panes=(2, 3), **T); row(f, (12.05,), 1.2, 16.65, 18.65, panes=(2, 3), **T)
    f.door(2.3, 2.3, gy(2.3) - .05, 15.75, head='round', rise=1.05, col=0x3a322e, leaves=2, kind='plank', depth=.7, case=.24, cc=0xb9b2a2, cp=.04)
    f.shop(5.85, 1.15, gy(5.9) + .35, 15.45, 2, riser=.3, frame=0x5a544c); f.door(7.65, 1.2, gy(7.6) + .08, 15.55, col=0x4d463e, leaves=2, light=.22, kind='glass', frame=0x5a544c); f.shop(9.5, 1.15, gy(9.5) + .35, 15.45, 2, riser=.3, frame=0x5a544c); f.door(12.0, 1.35, gy(12) + .08, 15.75, col=0x6c7258, leaves=2, light=.24, case=.08, cc=0xd9cfae, steps=1)
    f.pilaster(4.0, 4.6, gy(4) + .5, 23, WHITE, .05, cap=False); f.cornice(-.05, f.L, 23.0, WHITE, .55, .4)
    f.sign(7.2, 19.1, 'Hopneri maja', .52, 0x33302c, .06); f.band(10.75, f.L, 19.45, .1, .06, 0x5c564c); f.band(10.75, f.L, 18.95, .1, .06, 0x5c564c)
    for s in (11.3, 13.4): f.box('stone', s - .2, s + .2, 0, .06, 19.08, 19.42, 0x4f4b45, '')
    f.lantern(.35, 16.4); f.pipe(.1, gy(0) + .1, 23.1, IRON); f.pipe(10.5, gy(10.5) + .1, 23.1, IRON); f.plinth(.55, 0x9a958a); f.done(ends='l')
    g = PL.front(k, (-5674.45, 2959.8), (-5675.1, 2967.0), 25.95, 0xeedfae, cut=False, seed=15); g.y0 = 23.3; g.yg = lambda s: 18
    row(g, (1.55, 3.6, 5.6), 1.2, 24.0, 25.3, panes=(2, 2), **{**T, 'trans': None}); g.cornice(-.1, g.L + .1, 25.75, WHITE, .5, .42); g.done()
    for e in (0, g.L): g.quad('plaster', [(e, 0, 23.2), (e, -3.4, 23.2), (e, -3.4, 26.1), (e, 0, 26.1)], 0xe0d2a6, (g.d[0] * (1 if e else -1), g.d[1] * (1 if e else -1), 0))
    g.quad('pantiles', [(-.3, .42, 26.2), (g.L + .3, .42, 26.2), (g.L + .3, -3.6, 27.1), (-.3, -3.6, 27.1)], 0xa35f4a, (0, 0, 1))
    chimney(g, 1.0, -4.6, 25.9, 28.6, .9, .7); chimney(g, 5.0, -5.2, 26, 28.0, .7, .6, pots=1)
    # (round the corner into Vanaturu kael, in the map's own short walls)
    P = [(-5675.4, 2970.45), (-5675.25, 2973.45), (-5674.85, 2975.2), (-5674.0, 2977.7), (-5673.5, 2978.6)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        h = PL.front(k, p, q, 23.55, 0xeedfae, seed=20 + i); h.cornice(0, h.L, 23.0, WHITE, .55, .4, ends=False); h.band(0, h.L, 19.45, .1, .06, 0x5c564c); h.band(0, h.L, 18.95, .1, .06, 0x5c564c)
        if i in (0, 2): row(h, (h.L / 2,), 1.15, 20.1, 22.1, panes=(2, 3), **T); row(h, (h.L / 2,), 1.15, 16.65, 18.65, panes=(2, 3), **T); (h.win(h.L / 2, 1.1, 14.4, 15.9, panes=(2, 2), **{**T, 'trans': None, 'case': .08}) if i else h.door(h.L / 2, 1.0, h.yg(1) + .1, 15.6, col=0x5b4a40, leaves=1, light=.2, case=.08, cc=0xd9cfae))
        h.plinth(.55, 0x9a958a); h.done(ends='')
    PL.roof(k, 1119, -5667, 2965, 0xa35f4a, over=.3)
    k.shade(1.5, 32, .78)
    return k


# ------------------------------------------------------------------------------------------------ the west side
def west():
    k = Kit(PL.y0, 13)
    # 1: the blue green house: white pilasters, a pediment over the middle, two shops under blue awnings
    f = PL.front(k, (-5748.45, 2958.6), (-5754.25, 2943.35), [(0, 25.1), (4.5, 25.1), (4.5, 27.55), (7.95, 28.85), (11.55, 27.55), (11.55, 24.8), (16.31, 24.8)], 0xb0cbc2, seed=21); gy = f.yg
    S = (2.25, 4.75, 8.05, 11.3, 13.65); T = dict(frame=0x6d6a62, case=.17, cc=WHITE, cp=.05, sill=WHITE, depth=.16)
    row(f, S, 1.3, 20.95, 22.95, panes=(4, 4), **T)
    for s in S: f.box('plaster', s - .72, s + .72, 0, .05, 20.05, 20.72, 0xc6d9d1, '')
    for s0, s1 in ((.15, 1.15), (6.1, 6.75), (9.4, 10.05), (14.75, 15.7)): f.pilaster(s0, s1, gy(s0) + .3, 23.9, WHITE, .07)
    f.cornice(-.1, f.L, 23.95, WHITE, 1.0, .6)
    f.door(8.05, 1.15, 25.15, 26.5, col=0xcfd8d2, leaves=2, depth=.12, case=.1, cc=WHITE)
    for s in (5.95, 10.15): f.box('plaster', s - .75, s + .75, 0, .05, 25.6, 26.5, WHITE, '')
    f.string(4.4, 11.65, 27.35, WHITE, .24, .2); f.copings(WHITE, .18, .24, only=lambda *a: a[2] - a[0] > 3 and abs(a[3] - a[1]) > 1)
    for s, e in ((4.5, -1), (11.55, 1)): k.tube('plaster', [f.P(s + e * x, .06, y) for x, y in ((.02, 26.9), (.12, 26.4), (.1, 26.0), (.3, 25.55), (.65, 25.3), (.6, 25.1))], .13, WHITE, 6)
    for s in (2.3, 13.5): eyebrow(f, s, -.7, 25.45, 1.25, .75, 0x9a5a48)
    f.shop(3.55, 3.7, gy(3.5), 19.15, 3, frame=0x4b4843, riser=.6); f.shop(12.55, 3.7, gy(12.5), 19.15, 3, frame=0x4b4843, riser=.6); f.door(8.05, 1.35, gy(8) + .15, 19.05, col=0x86463c, leaves=2, light=.22, case=.16, cc=WHITE, steps=2)
    for s in (3.5, 12.55): f.awning(s - 2.2, s + 2.2, 19.75, 0x46648e, .9, .35)
    f.lantern(6.4, 17.6); f.pipe(f.L - .05, gy(f.L) + .1, 24.6, 0x4e5a58); f.pipe(.02, gy(0) + .1, 24.8, 0x4e5a58); f.plinth(.5, 0xa9b0aa); f.done()
    PL.roof(k, 1505, -5756, 2953, 0xa35f4a, over=.0, gut=None)
    # 2: the white house with the gable (Vana Eesti): a recessed low bay at its left
    f = PL.front(k, (-5754.25, 2943.1), (-5758.75, 2931.35), [(0, 24.8), (1.85, 24.8), (1.85, 28.4), (6.0, 30.6), (10.35, 28.4), (10.35, 24.9), (12.58, 24.9)], 0xe9ebe7, seed=22); gy = f.yg
    T = dict(frame=0x77756e, case=.12, cc=WHITE, sill=0xc9c8c2, depth=.16, trans=.62); S = (3.5, 6.05, 8.6)
    row(f, S, 1.15, 25.45, 27.35, panes=(2, 3), **T); row(f, (1.05, *S, 11.4), 1.15, 21.85, 23.7, panes=(2, 3), **T); row(f, (*S, 11.4), 1.1, 18.9, 20.45, panes=(2, 2), **{**T, 'trans': None})
    f.win(6.05, 1.1, 28.95, 29.5, panes=(4, 1), head='round', rise=.5, sill=None, frame=0x77756e, case=.12, cc=WHITE); f.cornice(1.75, 10.45, 28.05, WHITE, .45, .4); f.copings(WHITE, .2, .3, only=lambda *a: a[2] - a[0] > 3 and abs(a[3] - a[1]) > 1); f.cornice(0, 1.85, 24.5, WHITE, .4, .32); f.cornice(10.35, f.L, 24.55, WHITE, .4, .32)
    f.sign(6.05, 24.15, 'VANA EESTI', .4, 0x7d7a74, .05); f.sign(1.0, 21.0, 'PIZZERIA', .28, 0x5d5a55, .05); f.string(0, f.L, 18.2, WHITE, .2, .1)
    for s in (2.2, 4.8, 7.35, 10.0): P = f.P(s, .02, 0); f.box('plaster', s - .2, s + .2, 0, .06, 19.5, 19.9, WHITE, '')
    f.door(1.0, 1.2, gy(1) + .1, 18.6, col=0x5b3f35, leaves=2, light=.2, case=.16, cc=WHITE, steps=1); f.shop(4.4, 3.3, gy(4.4), 18.0, 3); f.shop(8.6, 3.2, gy(8.6), 18.0, 3); f.door(11.4, 1.2, gy(11.4) + .1, 17.9, col=0x5b3f35, leaves=2, light=.25, kind='glass', frame=0x5a544c, case=.12, cc=WHITE)
    f.awning(.3, 1.7, 19.1, 0x4b4843, .8, .3); f.lantern(2.6, 17.4); f.pipe(1.8, gy(1.8) + .1, 24.6, 0x9a988f); f.pipe(10.4, gy(10.4) + .1, 24.6, 0x9a988f); f.plinth(.5, 0xb9b9b2); f.done()
    PL.roof(k, 1606, -5763, 2939, 0x9a5a48, over=.0, gut=None)
    # 3: the big house of 1900 or so (St. Petersbourg side): grey courses below, pediments, balconies, a toothed cornice
    f = PL.front(k, (-5755.8, 2927.4), (-5759.85, 2903.5), 33.0, 0xe0dec4, seed=23); gy = f.yg; W = 0xf0eee0
    f.zone(f.y0, 20.0, 0xb3b5ac, 'ashlar'); S = (2.1, 5.5, 8.0, 10.5, 14.0, 16.7, 19.5, 22.4); T = dict(frame=0xe6e4da, sill=0xcfcdbc, depth=.17, trans=.7)
    row(f, S, 1.15, 21.95, 24.2, panes=(2, 3), case=.2, cc=W, cp=.07, hood='tri', **T); row(f, S, 1.15, 26.15, 28.3, panes=(2, 3), case=.2, cc=W, cp=.07, hood='seg', **T)
    row(f, S, 1.2, 31.0, 32.35, panes=(2, 2), case=.08, cc=W, **{**T, 'trans': None})
    f.string(0, f.L, 25.75, W, .18, .1); f.string(0, f.L, 21.35, W, .26, .16); f.string(0, f.L, 20.0, 0xc6c7bd, .3, .2, 'stone'); f.cornice(-.1, f.L, 30.15, W, .7, .62); f.dentils(0, f.L, 29.95, W, .22, .16, .17, .2); f.cornice(-.05, f.L, 32.75, W, .4, .34)
    for s0, s1 in ((.05, .75), (12.05, 12.85), (23.5, 24.15)): f.pilaster(s0, s1, 21.6, 29.9, W, .08)
    for s0, s1 in ((15.7, 20.5), (21.4, 23.4)):                                                    # the balconies
        f.box('stone', s0, s1, 0, 1.05, 25.35, 25.55, W, ''); n = round((s1 - s0) / .16)
        for i in range(n + 1): f.box('metal', s0 + (s1 - s0) * i / n - .012, s0 + (s1 - s0) * i / n + .012, .98, 1.0, 25.55, 26.45, IRON, 'bt')
        f.box('metal', s0 - .02, s1 + .02, .96, 1.03, 26.45, 26.5, IRON, ''); [f.box('metal', e - .015, e + .015, 0, 1.0, y, y + .04, IRON, '') for e in (s0, s1) for y in (25.6, 26.0, 26.46)]
        for s in (s0 + .35, s1 - .35): f.quad('stone', [(s, 0, 24.7), (s, .8, 25.35), (s, 0, 25.35)], W, f.dirs()[1]); f.quad('stone', [(s, 0, 24.7), (s, .8, 25.35), (s, 0, 25.35)], W, f.dirs()[2])
    f.door(1.9, 1.7, gy(1.9) + .12, 19.1, head='round', rise=.85, col=0x9a6a44, leaves=2, case=.24, cc=0xc6c7bd, cp=.08, steps=1); f.box('plaster', .7, 3.1, 0, .06, 20.35, 21.1, 0xe9e8dc, ''); f.sign(1.9, 20.5, 'DOM', .42, 0x57564f, .04, o=.06, space=1.4)
    for s, w in ((5.3, 1.6), (7.9, 1.5), (10.4, 1.6), (13.9, 1.7), (16.7, 1.5), (19.5, 1.5), (22.3, 1.7)): f.shop(s, w, gy(s), 19.05, 2, riser=.8, frame=0x55544e)
    f.lantern(3.6, 18.0); f.lantern(12.2, 18.0); f.pipe(9.25, gy(9) + .1, 32.9, 0xb9b7a4); f.plinth(.6, 0x94958d); f.done()
    for s in (5.1, 9.2, 12.0, 15.6, 19.2, 22.0):
        f.box('wood', s - .95, s + .95, -2.6, -.5, 33.3, 34.95, 0xc3cdbf, 'b'); f.box('metal', s - 1.08, s + 1.08, -2.7, -.3, 34.95, 35.08, 0x7a807a, '')
        for q in (-.42, .42): f.box('metal', s + q - .38, s + q + .38, -.5, -.46, 33.65, 34.75, 0xf1eee6, 'b'); f.box('glass', s + q - .31, s + q + .31, -.47, -.45, 33.72, 34.68, 0x4a5f73, 'b')
    PL.roof(k, 1593, -5765, 2915, 0x9a5248, over=.1, gut=None)
    k.shade(1.5, 32, .78)
    return k


if __name__ == '__main__':
    want = sys.argv[1:] or ['north', 'east', 'west', 'hall']; kits = {}
    if 'hall' in want:
        from townhall import hall
        kits['hall'] = hall(PL)
    for q in ('north', 'east', 'west'):
        if q in want: kits[q] = globals()[q]()
    PL.save(kits, None if len(want) == 4 else 'oldtown-try')
