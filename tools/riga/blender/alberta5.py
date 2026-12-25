"""Strelnieku iela 4a round the corner of Alberta iela (Mikhail Eisenstein, 1905, the Stockholm School of Economics): white with sky-blue fields, two banded risalits under stepped
gables with crowned heads, the long balcony over the portal, the round relief over the gate, three flagpoles on its lawn. Measured on street photographs drawn square on to its wall
and the city's 3D model; the ornament is jugend.py's.

    nice -n 10 /tmp/bv/bin/python tools/riga/blender/alberta5.py
"""
import sys

from riga import *                                                 # noqa: F401,F403
from jugend import *                                               # noqa: F401,F403
from flatwork import gone, lighter
import parts

parts.hold(0.3)
O_ = (546.0, -842.0); S = Site('alberta5', O_, 2.4); k, f = Kit(2.4, 3), Kit(2.4, 5); T = S.turn(k, O_, 0, f); _o = outer
LV = (0x9d2235, 0x9d2235, 0xf6f3ee, 0x9d2235, 0x9d2235)


# ---------------------------------------------------------------- Strelnieku 4a
def h4a():
    C, W, BL, FOOT = 0xf5f3ea, 0xfffdf5, 0x62a4da, 0x8ea8c2; L = 25.1; c = 12.3; E = 23.7; fr = 0x4f6472
    F = front(S, T, (548.5, -853.9), (529.9, -837.0), E, C, seed=21); G = near(F); RI = (5.5, 19.05)
    # the two risalits, each a front of its own standing before the wall
    for m in RI:
        B = oriel(F, m, 4.5, 1.9, E, .75, C, 'box'); q = B.mid; h = q.L / 2
        q.win(h, 1.35, 5.2, 7.8, frame=fr, trans=.68, sill=0xdcd9cc, case=.14, cc=W); q.win(h, 1.3, 9.55, 12.0, frame=fr, trans=.7, sill=None, case=.12, cc=W); q.win(h, 1.25, 13.95, 16.6, (2, 3), 'round', .6, frame=fr, sill=None, case=.2, cc=W); q.win(h, 1.2, 18.1, 20.3, frame=fr, trans=.68, sill=None, case=.12, cc=W); q.win(h, 1.0, 3.0, 4.1, (2, 1), frame=fr, sill=None, curtain=False)
        for y, w, o in ((9.4, 4.4, .75), (13.75, 3.0, .75), (18.0, 1.9, .7)): balcony(q, h - w / 2, h + w / 2, y, o, W, brackets=(h - w / 2 + .3, h + w / 2 - .3), h=.9, bh=.95)
        for x in (.5, q.L - .5): courses(q, 3.4, 12.9, .5, W, x - .5, x + .5, .2, .13, .05); pilaster(q, x, .8, 13.7, 20.6, W, .12, 1, 'helmet', 1.0, 1.9); face(q, x, 11.6, 1.0, 'woman', W, .14)
        for x in (h - 1.05, h + 1.05): q.box('brick', x - .16, x + .16, 0, .02, 14.2, 20.5, BL, 'tb')
        face(q, h, 4.2, .8, 'scream', W, .05); face(q, h, 7.95, .8, 'woman', W, .05); face(q, h, 16.7, .8, 'medusa', W, .05); garland(q, h - .9, h + .9, 12.7, .35, W); courses(q, 3.4, 8.8, .5, C, 1.0, q.L - 1.0, .06, .1, .16)
        for y, h_, p in ((12.95, .4, .22), (8.95, .35, .2), (20.75, .4, .2)): B.ring(y, h_, p, W)
        B.ring(21.2, 1.0, .3, W); B.ring(22.3, .5, .75, W); n = 7
        for i in range(n): prism(near(q), .3 + (q.L - .6) * i / (n - 1) - .11, .3 + (q.L - .6) * i / (n - 1) + .11, [(.05, 21.5), (.3, 21.6), (.6, 22.0), (.6, 22.3), (.05, 22.3)], W)
        B.done(foot=0, top=.35, cp=.6); F.zone(0, 30, C)
        # its stepped gable
        H = _o(F, .75); N = F.dirs()[0]; Z = Polygon([(m - 2.3, 23.7), (m - 2.3, 24.9), (m - 1.75, 25.2), (m - 1.45, 26.3), (m - 1.45, 27.4), (m - .75, 27.7), (m - .75, 28.7), (m + .75, 28.7), (m + .75, 27.7), (m + 1.45, 27.4), (m + 1.45, 26.3), (m + 1.75, 25.2), (m + 2.3, 24.9), (m + 2.3, 23.7)]); A = arched(m, 1.0, 24.4, 25.5, 26.0, 8)
        fill(H, 'plaster', Z.difference(A), 0, C); fill(H, 'plaster', Z, -.9, C, 0, (-N[0], -N[1], 0)); rim(H, 'plaster', Z, -.9, 0, W); fill(H, 'glass', A, -.15, 0x46566a); rim(H, 'plaster', A, -.15, 0, W, inward=True); ring(H, m, 25.5, .74, .18, W, .1, 8, a0=0, a1=math.pi); face(H, m, 26.35, 1.1, 'medusa', W, .04, main=True); H.mould(m - 1.6, m + 1.6, 27.4, [(0, 0), (.2, .08), (.26, .22), (-.9, .28)], W); H.mould(m - .9, m + .9, 28.6, [(0, 0), (.16, .08), (.2, .2), (-.9, .26)], W); finial(H, m, -.45, 29.0, 1.3, W, 'helmet'); [finial(H, m + e * 1.95, -.45, 25.2, 1.0, W, 'helmet') for e in (-1, 1)]; [face(H, m + e * 1.6, 24.0, .9, 'woman', W, .03) for e in (-1, 1)]
        p = F.P(m, .37, 0); S.solid(p[0] + O_[0], p[1] + O_[1], math.degrees(math.atan2(F.d[1], F.d[0])), 2.25, .4, 24.0)
    # the middle: three axes over the portal
    for x in (9.25, c, 15.35):
        F.win(x, 1.15, 18.0, 20.0, frame=fr, trans=.68, sill=0xdcd9cc, case=.1, cc=W); F.win(x, 1.2, 13.7, 16.1, (2, 3), 'round', .58, frame=fr, sill=0xdcd9cc, case=.18, cc=W); F.win(x, 1.2, 9.55, 12.0, frame=fr, trans=.7, sill=None, case=.12, cc=W); ring(F, x, 15.5, 1.15, .16, W, .1, 10, a0=-.3, a1=math.pi + .3); face(F, x, 16.45, .85, 'medusa', W, .05); garland(F, x - .9, x + .9, 20.6, .35, W); face(F, x, 12.15, .7, 'woman', W, .05)
        for e in (-1, 1): F.box('brick', x + e * .95 - .2, x + e * .95 + .2, 0, .02, 16.6, 20.5, BL, 'tb'); F.box('brick', x + e * 1.0 - .2, x + e * 1.0 + .2, 0, .02, 13.2, 14.9, BL, 'tb')
        F.box('brick', x - .75, x + .75, 0, .02, 17.35, 17.85, BL, 'tb')
        if x != c: F.win(x, 1.25, 5.2, 7.5, frame=fr, trans=.68, sill=0xdcd9cc, case=.12, cc=W); F.win(x, 1.1, 2.9, 4.0, (2, 1), frame=fr, sill=None, curtain=False); face(F, x, 4.15, .8, 'scream', W, .05); balcony(F, x - 1.0, x + 1.0, 13.55, .1, W, h=.1, t=.2) if False else None
    balcony(F, c - 1.2, c + 1.2, 13.5, .8, W, brackets=(c - .8, c + .8), h=.85, bow=.2)
    for x in (10.8, 13.8): pilaster(F, x, .55, 13.3, 20.6, W, .12, 1, 'woman', .85, 1.8)
    balcony(F, 7.8, 16.8, 9.35, .95, W, brackets=(8.0, 9.4, 10.9, 13.7, 15.2, 16.6), h=.9, bh=1.1)
    F.door(c, 1.5, 2.5, 6.9, 'round', .74, col=0x6b4a38, kind='panel', leaves=2, light=.3, frame=0x6b4a38, depth=.5)
    for x in (c - 1.25, c + 1.25): p = F.P(x, .3, 0); k.lathe('plaster', p[0], p[1], [(.36, 2.2), (.36, 2.9), (.28, 3.0), (.24, 5.7), (.34, 5.9), (.4, 6.2), (.4, 6.4)], W, 10); F.box('plaster', x - .42, x + .42, 0, .62, 6.4, 6.62, W, ''); finial(F, x, .25, 6.7, .7, W, 'woman')
    ring(F, c, 6.15, 1.25, .3, W, .14, 9, a0=0, a1=math.pi); face(F, c, 7.0, .95, 'medusa', W, .14); garland(F, c - 1.6, c - .5, 7.8, .35, W); garland(F, c + .5, c + 1.6, 7.8, .35, W)
    # the narrow ends
    for x in (1.6, 23.15):
        F.win(x, 1.05, 18.1, 20.1, frame=fr, trans=.68, sill=0xdcd9cc, case=.1, cc=W); F.win(x, 1.05, 13.8, 16.1, (2, 3), 'round', .5, frame=fr, sill=0xdcd9cc, case=.16, cc=W); F.win(x, 1.05, 9.55, 11.9, frame=fr, trans=.7, sill=0xdcd9cc, case=.12, cc=W); face(F, x, 16.4, .8, 'medusa', W, .05); face(F, x, 12.1, .7, 'woman', W, .05); [F.box('brick', x + e * .85 - .16, x + e * .85 + .16, 0, .02, 13.2, 20.5, BL, 'tb') for e in (-1, 1)]
    F.door(1.3, 1.15, 2.4, 5.2, None, col=0x54636c, kind='panel', leaves=1, light=.25, frame=0x54636c, case=.12, cc=W); F.win(1.3, 1.0, 6.0, 7.6, (2, 2), 'round', .48, frame=fr, sill=0xdcd9cc, case=.12, cc=W)
    F.cut(23.15, 2.7, 2.3, 5.2, None, 0, .5, reveal=C); F.pane(F.o[-1], 21.8, 24.5, 2.3, 5.2, .5, 0x7a5642, 'boards'); gate(F, 23.15, 2.6, 2.4, 5.1, .42, 0x4b3a32); F.mould(21.6, 24.7, 5.3, [(0, 0), (.16, .06), (.22, .2), (0, .3)], W); medallion(F, 23.15, 7.0, 1.0, W, n=16, p=.14); face(F, 23.15, 6.45, 1.05, 'woman', W, .05)
    courses(F, 3.4, 8.85, .5, C, 0, L, .06, .1, .16); courses(F, 9.4, 12.6, .5, C, 0, L, .05, .1, .16); F.string(0, L, 12.95, W, .3, .2); F.string(0, L, 8.95, W, .3, .18); F.string(0, L, 20.75, W, .24, .14); eave(F, 0, L, 21.15, W, .8, 1.55, every=.72, bw=.22, bh=.75); F.string(0, L, E - .25, W, .24, .14)
    for x in (9.2, 10.8, 13.8, 15.4): urn(F, x, -.25, E + .05, 1.0, W)
    fill(F, 'plaster', Polygon([(10.9, E), (11.3, 24.6), *arch(11.3, 13.3, 24.8, .6, 6), (13.3, 24.6), (13.7, E)]), 0, W); fill(F, 'plaster', Polygon([(10.9, E), (11.3, 24.6), *arch(11.3, 13.3, 24.8, .6, 6), (13.3, 24.6), (13.7, E)]), -.4, W, 0, (-F.n[0], -F.n[1], 0)); face(F, c, 23.8, 1.2, 'medusa', W, .04, main=True)
    F.plinth(.95, FOOT, .1); F.pipe(24.95, 2.4, 21.0, 0xb8bfc2); F.done(); backing(F, 23.0, .35)
    # the poles before it, where the map has them (the city's own bare ones are left out there)
    S.plan['lamps'] = [[round(float(v), 2) for s_, o in ((3.4, 5.0), (10.4, 5.0), (10.4, 7.8), (3.4, 7.8)) for v in (F.P(s_, o, 0)[0] + O_[0], F.P(s_, o, 0)[1] + O_[1])]]
    for s_, cols in ((4.9, LV), (6.9, (0x2f5aa8, 0xf2c230, 0x2f5aa8)), (8.87, (0x2c4ea0,))): p = F.P(s_, 6.35, 0); flagpole(S, T, p[0] + O_[0], p[1] + O_[1], 11.5, cols, deg=20)


H4 = [(548.5, -854.5), (529.0, -837.0), (536, -829), (545, -819), (556, -814), (572, -828), (566, -836), (556, -846)]; A4 = ((548.5, -853.9), (529.9, -837.0))
h4a(); print('body', body(S, T, H4, [A4], 0xe8e6dc, 0x8f979b, down=under([A4], 23.0, .5), near_=2.2))
if __name__ == '__main__':
    gone(S, M, H4); print('main', sum(len(q.p) - 2 for q in k.f), 'fine', sum(len(q.p) - 2 for q in f.f), 'triangles', flush=True)
    if 'draft' not in sys.argv: shaded(k, f, 14); lighter(k, f)
    S.save(dict(main=k, fine=f))
