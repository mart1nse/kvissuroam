"""Alberta iela 2a, 2 and 4 (Mikhail Eisenstein, 1904 to 1906): the false storey with the sky in its windows and the two sphinxes, the house with the two bays and the helmeted
heads, the house with the lions, the three keyhole windows and the great elliptical one. Measured on street photographs drawn square on to their walls (tools/tln/elevation.py's way)
and the city's 3D model; the ornament is jugend.py's. Freshly painted, as Riga's restored fronts are.

    nice -n 10 /tmp/bv/bin/python tools/riga/blender/alberta1.py
"""
import sys

from riga import *                                                 # noqa: F401,F403
from jugend import *                                               # noqa: F401,F403
from flatwork import gone, lighter
import parts

parts.hold(0.28)                                   # (the evening light bleaches a pastel: paint keeps its colour in the game only so)
O_ = (731.0, -820.0); S = Site('alberta1', O_, 2.8); k, f = Kit(2.8, 3), Kit(2.8, 5); T = S.turn(k, O_, 0, f)


def attic(F, x, w, y0, y1):                                         # a window with nothing behind it but the sky
    o = F.cut(x, w, y0, y1, 'round', w / 2, 0.3); G = near(F); F.sill(x - w / 2 - .2, x + w / 2 + .2, y0, dim(F.col, .95), .14, .1); return o


_o = outer


# ---------------------------------------------------------------- 2a
def h2a():
    C, W, RED, FOOT, BL = 0xeaddb6, 0xf5ecd2, 0xc23a40, 0xb9c0c2, 0x23407c; P6 = (4.75, 7.48, 10.2, 12.9, 15.65, 18.38); A5 = (6.15, 8.85, 11.55, 14.25, 17.05); L = 22.83
    top = [(0, 21.0), (.85, 21.0), (.85, 21.35), (4.15, 21.35)]
    for i, p in enumerate(P6): top += [(p - .58, 23.05) if i else (4.15, 23.4), *[(p + .57 * math.cos(math.pi * (1 - j / 6)), 23.45 + .6 * math.sin(math.pi * j / 6)) for j in range(7)], (p + .58, 23.05) if i < 5 else (18.96, 23.4)]
    top += [(19.05, 21.35), (22.2, 21.35), (22.2, 21.0), (L, 21.0)]
    F = front(S, T, (742.1, -814.6), (762.9, -805.2), top, C, seed=2); G = near(F); fr = 0x5b463c
    for x in A5:
        attic(F, x, 1.0, 20.65, 22.05); ring(F, x, 21.55, .78, .2, W, .08, 7, a0=0, a1=math.pi); F.box('plaster', x - .66, x + .66, -.3, .08, 23.05, 23.42, C, 'b'); F.box('plaster', x - .42, x + .42, -.3, .06, 23.42, 23.85, W, 'b'); leaves(F, x, 22.6, 1.5, .7, W); gem(G, x, 23.6, .4, .3, W, .08, o=.06)
        F.win(x, 1.0, 17.35, 19.4, frame=fr, trans=.68, sill=0xcfc6b2); F.win(x, 1.0, 13.7, 15.7, frame=fr, trans=.7, sill=None); F.win(x, 1.0, 9.98, 12.02, frame=fr, panes=(2, 1), sill=0xcfc6b2)
        F.mould(x - .85, x + .85, 13.52, [(0, 0), (.1, .03), (.16, .1), (.16, .16), (0, .19)], W); panel(F, x - .68, x + .68, 12.1, 13.5, W, None, .06, .06, 'medusa'); garland(F, x - .55, x + .55, 20.35, .45, W, .08)
        panel(F, x - .62, x + .62, 16.05, 17.1, W, None, .045, .05, 'waves'); face(F, x, 15.95, .55, 'woman', W, .04)
        for e in (-1, 1): curl(F, [(x + e * .62, 15.9), (x + e * .78, 15.6), (x + e * .7, 15.2), (x + e * .84, 15.0)], W, .05, 2)
    for p in P6:
        F.box('plaster', p - .33, p + .33, 0, .1, 13.0, 21.7, W, ''); F.box('brick', p - .13, p + .13, .1, .115, 14.8, 18.45, RED, 'tb'); F.box('plaster', p - .27, p + .27, .1, .2, 18.5, 18.78, W, ''); F.box('plaster', p - .24, p + .24, .1, .17, 14.55, 14.78, W, ''); drop(_o(F, .1), p, 14.55, 13.1, .3, W)
        medallion(_o(F, .1), p, 20.42, .3, W, n=10); ring(F, p, 23.42, .6, .16, W, .12, 7, a0=0, a1=math.pi); panel(F, p - .5, p + .5, 21.7, 22.25, W, None, .16, .08); F.box('plaster', p - .5, p + .5, 0, .16, 21.65, 22.3, W, ''); face(F, p, 22.62, 1.15, 'helmet', W, .02); garland(_o(F, .16), p - .4, p + .4, 22.2, .25, W, .06, 4)
        for dx in (-.42, 0, .42): G.box('paint', p + dx - .07, p + dx + .07, 0, .02, 11.98, 12.12, BL, 'b')
    # the two side bays
    for m, e in ((2.5, -1), (20.45, 1)):
        eave(F, m - 1.65, m + 1.65, 20.35, W, .8, 1.0, at=(m - .5, m + .5), bh=.75, bw=.26); drop(F, m, 20.35, 19.5, .5, W); garland(F, m - 1.3, m + 1.3, 20.2, .35, W, .08)
        for y0, y1 in ((17.35, 19.35), (13.85, 15.8), (10.0, 12.0)):
            F.win(m, .9, y0, y1, frame=fr, trans=.68, sill=None)
            for d in (-1, 1): F.win(m + d * .82, .36, y0, y1, frame=fr, panes=(1, 2), sill=None, curtain=False); F.box('plaster', m + d * .55 - .07, m + d * .55 + .07, 0, .1, y0, y1, W, ''); F.box('plaster', m + d * 1.18 - .09, m + d * 1.18 + .09, 0, .16, y0 - .1, y1 + .15, W, '')
        F.win(m, 1.2, 6.4, 8.2, frame=fr, head='round', rise=.6, case=.12, cc=W); balcony(F, m - 1.25, m + 1.25, 16.95, .85, W, brackets=(m - .55, m + .55), bow=.45, h=.85, rail='belly'); balcony(F, m - 1.4, m + 1.4, 9.05, .95, W, brackets=(m - .7, m + .7), bow=.3, h=.95, bh=.9)
        for d in (-1, 1): urn(F, m + d * 1.4, .2, 17.0, 1.15, W); console(F, m + d * 1.4, 16.95, .9, .35, W, .26); urn(F, m + d * 1.55, .2, 9.1, 1.2, W)
        panel(F, m - .9, m + .9, 12.1, 13.5, W, None, .06, .06, 'woman'); F.string(m - .95, m + .95, 13.6, W, .2, .14); F.win(m, .8, 3.5, 4.2, frame=fr, panes=(3, 1), sill=None, curtain=False)
    # the ground floor: the way through under its arch, the two doors, the women, the sphinxes
    F.cut(11.45, 2.55, 3.0, 5.55, None, 0, 1.6, reveal=dim(C, .9)); F.pane(F.o[-1], 10.17, 12.73, 3.0, 5.55, 1.6, 0x55504e, 'wood'); gate(F, 11.45, 2.5, 3.0, 5.4, 1.55, 0x4c5a50)
    o = F.cut(11.45, 2.55, 6.0, 8.45, 'round', 1.27, .3); F.glaze(o, .3, lit=True, curtain=False); F.bars(o, .3, .24, fr, [(10.75, .06), (12.15, .06)], [(7.15, .1)], .08); F.casing(o, .24, W, .12); F.box('plaster', 10.15, 12.75, 0, .14, 5.6, 5.95, W, ''); face(F, 11.45, 8.35, 1.0, 'medusa', W, .1); garland(F, 10.3, 11.0, 9.1, .3, W); garland(F, 11.9, 12.6, 9.1, .3, W)
    for x in (8.65, 14.2): F.door(x, 1.15, 3.05, 5.5, None, col=0x9fb1a4, kind='glass', leaves=2, light=.2, frame=0x7f9488, case=.1, cc=W); F.win(x, 1.1, 6.05, 7.85, (2, 2), 'round', .55, frame=fr, case=.14, cc=W, sill=0xcfc6b2); panel(F, x - .6, x + .6, 8.1, 8.75, W, None, .05, .05, 'leaves'); F.box('plaster', x - .7, x + .7, 0, .2, 5.6, 5.85, W, '')
    for x in (6.0, 16.9): F.win(x, 1.0, 6.2, 8.4, frame=fr, trans=.68, sill=0xcfc6b2, case=.12, cc=W); face(F, x, 8.5, .6, 'woman', W, .04); garland(F, x - .8, x + .8, 8.85, .35, W, .08)
    for x in (6.15, 16.8): F.win(x, 1.1, 3.5, 4.2, frame=fr, panes=(3, 1), sill=None, curtain=False)
    for x in (7.6, 15.28): F.box('plaster', x - .32, x + .32, 0, .34, 3.05, 9.2, W, 'b'); face(F, x, 8.05, .8, 'helmet', W, .3); F.box('plaster', x - .42, x + .42, 0, .46, 9.2, 9.4, W, ''); woman(F, x, .22, 9.4, 2.35, W, 1 if x < 10 else -1); console(F, x, 6.0, .4, .5, W, .6); urn(F, x, .5, 6.0, .7, W)
    for x in (9.7, 13.2): F.box('plaster', x - .28, x + .28, 0, .3, 3.05, 8.9, W, 'b'); face(F, x, 8.0, .75, 'woman', W, .26); F.box('plaster', x - .36, x + .36, 0, .42, 8.9, 9.08, W, ''); urn(F, x, .2, 9.08, 1.7, W)
    for x, e in ((6.72, -1), (15.98, 1)):
        x = 6.72 if e < 0 else 16.0; F.box('stone', x - .62, x + .62, 0, 1.9, 2.2, 3.35, FOOT, 'b'); F.box('stone', x - .68, x + .68, 0, 1.96, 3.35, 3.5, dim(FOOT, 1.12), 'b'); sphinx(F, x, 1.05, 3.5, 1.65, 0xf6f2e6); p = F.P(x, 1.0, 0); S.solid(p[0] + O_[0], p[1] + O_[1], math.degrees(math.atan2(F.d[1], F.d[0])), .68, 1.0, 3.6)
    courses(F, 3.45, 11.9, .7, C, 4.2, 19.0, .05, .1); courses(F, 3.45, 9.083, .7, C, 0, 4.2, .05, .1); courses(F, 3.45, 9.083, .7, C, 19.0, L, .05, .1); F.string(4.2, 19.0, 9.75, W, .16, .1); F.plinth(.55, FOOT, .1)
    F.pipe(.25, 3.0, 20.9, 0x8d9390); F.done(); backing(F, 20.0, .3); F.lantern(9.05, 5.7)




# ---------------------------------------------------------------- 2
def h2():
    C, W, FOOT = 0xced5bb, 0xe9e8d3, 0xb4b7a8; L = 22.69; top = [(0, 23.0), (.9, 23.0), *arch(1.0, 4.0, 23.0, .32, 6), (4.6, 23.05), *arch(5.6, 8.4, 23.15, .4, 6), (9.0, 23.15), (13.8, 23.15), *arch(14.3, 17.2, 23.15, .4, 6), (18.2, 23.05), *arch(18.9, 21.8, 23.0, .32, 6), (L, 23.0)]
    F = front(S, T, (721.4, -824.3), (742.0, -814.8), top, C, seed=5); G = near(F); fr = 0x6b4b3c
    for m in (2.57, 11.3, 20.15):
        for y0, y1, h in ((17.9, 19.8, 1), (14.15, 16.1, 1), (10.4, 12.4, m != 11.3)):
            for d in (-.5, .5): F.win(m + d, .58, y0, y1, (1, 3), 'round' if h else None, .29, frame=fr, sill=None, curtain=False, case=.08, cc=W)
            pillar = near(F); pillar.box('plaster', m - .1, m + .1, 0, .16, y0, y1 - .25, W, ''); face(F, m, y1 - .28, .5, 'woman', W, .06); leaves(F, m, y1 + .42, 1.8, .55, W)
        w = 1.3
        for y in (16.95, 13.3, 9.45): balcony(F, m - w, m + w, y, .8 if m != 11.3 else .5, W, rail='stone' if m == 11.3 else 'iron', brackets=(m - w + .25, m + w - .25), h=.85, bh=.8, head=None); [urn(F, m + d * (w - .08), .74 if m != 11.3 else .42, y, 1.15, W, 6) for d in (-1, 1)]
    for m in (6.55, 15.6):
        B = oriel(F, m, 4.5, 9.75, 18.05, 1.05, C, 'poly'); q = B.mid; h = q.L / 2
        for y0, y1 in ((15.0, 17.15), (10.85, 13.05)): q.win(h, 2.35, y0, y1, (4, 3), frame=fr, trans=.72, sill=None, curtain=False, case=.1, cc=W)
        for e in (0, 2):
            for y0, y1 in ((15.0, 17.15), (10.85, 13.05)): B.f[e].win(B.f[e].L / 2, .5, y0, y1, (1, 3), frame=fr, sill=None, curtain=False)
        for y in (13.75, 17.55): B.ring(y, .32, .16, W)
        for i in range(9): x = h - 1.1 + i * .275; near(q).box('plaster', x - .06, x + .06, 0, .1, 14.2, 14.85, W, '')
        q.box('plaster', h - 1.3, h + 1.3, 0, .12, 14.85, 14.98, W, ''); q.box('plaster', h - 1.3, h + 1.3, 0, .12, 14.08, 14.2, W, ''); leaves(q, h, 10.35, 2.3, .6, W)
        for i in range(12): x = .1 + (q.L - .2) * i / 11; near(q).box('plaster', x - .08, x + .08, 0, .1, 9.45, 9.75 + .08 * (i % 2), W, 't')
        for e in (0, q.L): face(q, e, 12.6, .85, 'woman', W, .0); drop(q, e, 12.6, 10.4, .3, W); face(q, e, 16.5, .9, 'helmet', W, .0)
        B.done(foot=0, top=.22, cp=.18); slab(F, grown(B.P, .05), 9.55, 9.76, W)
        for x in (m - 1.95, m, m + 1.95): console(F, x, 9.6, 2.5, 1.0, W, .36)
        balcony(F, m - 2.1, m + 2.1, 18.3, .95, W, h=.85, t=.05); [urn(F, m + d * 2.1, .9, 18.3, 1.2, W, 6) for d in (-1, 1)]
        F.win(m, 1.1, 18.4, 19.95, (2, 3), frame=fr, sill=None, case=.1, cc=W); [F.win(m + d * 1.05, .42, 18.4, 19.95, (1, 3), frame=fr, sill=None, curtain=False, case=.07, cc=W) for d in (-1, 1)]; garland(F, m - 1.4, m + 1.4, 20.55, .35, W, .1, 8); face(F, m, 20.1, .7, 'medusa', W, .05)
    for x in (4.55, 9.35, 13.0, 18.1): pilaster(F, x, .8, 6.0, 21.2, W, .16, 2, None, drops=0, cap=.6); face(F, x, 19.4, 1.0, 'helmet', W, .14); drop(_o(F, .16), x, 19.3, 17.6, .4, W); face(F, x, 12.6, .9, 'woman', W, .14); drop(_o(F, .16), x, 12.6, 11.3, .4, W); face(F, x, 9.0, .9, 'lion', W, .16)
    for x in (.45, 22.25): pilaster(F, x, .7, 3.4, 21.2, W, .12, 1, 'helmet', 1.0, 1.6); drop(_o(F, .12), x, 12.4, 10.4, .4, W)
    F.mould(0, L, 21.15, [(0, 0), (.1, .02), (.16, .3), (.5, .9), (1.02, 1.18), (1.1, 1.24), (1.1, 1.55), (1.2, 1.62), (1.2, 1.78), (0, 1.95)], W); F.string(0, L, 20.75, W, .2, .1); n = 34
    for i in range(n): x = L * (i + .5) / n; G.box('plaster', x - .07, x + .07, 0, .2, 21.2, 21.5, W, 't')
    for x in (3.7, 5.6, 8.5, 14.2, 17.0, 21.6, 1.35): knob(F, x, -.1, 23.05, .7, W)
    for x in (.6, 4.65, 9.62, 13.18, 18.13, 22.2): pylon(F, x, .85, .6, 22.9, 24.1, W, .12, .55, 'helmet', 1.15, 1)
    F.box('plaster', 10.15, 12.6, -.35, .15, 23.1, 23.8, W, 'b'); leaves(_o(F, .15), 11.4, 23.45, 2.2, .6, W)
    # the ground floor
    for x in (2.5, 5.95, 16.25, 19.9): F.win(x, 1.1, 6.3, 8.7, frame=fr, trans=.7, sill=0xc9c9b6, case=.12, cc=W); leaves(F, x, 5.6, 1.3, .8, W); F.win(x, .95, 3.35, 4.7, frame=fr, panes=(2, 1), sill=None, curtain=False); face(F, x, 4.75, .55, 'medusa', W, .03)
    for x in (7.9, 14.25): F.door(x, 1.25, 3.0, 5.95, None, col=0x7c352a, kind='panel', case=.1, cc=W); F.win(x, 1.15, 6.35, 8.7, frame=fr, trans=.7, sill=None, case=.1, cc=W); F.string(x - .8, x + .8, 6.02, W, .22, .16)
    F.cut(11.1, 2.6, 2.95, 5.6, None, 0, 1.4, reveal=dim(C, .9)); F.pane(F.o[-1], 9.8, 12.4, 2.95, 5.6, 1.4, 0x4f4a48, 'wood'); gate(F, 11.1, 2.6, 2.95, 5.5, 1.3, 0x5b3a30); o = F.cut(11.1, 2.6, 6.2, 8.7, None, 0, .25); F.glaze(o, .25, lit=True, curtain=False); F.bars(o, .25, .19, fr, [(10.45, .06), (11.1, .09), (11.75, .06)], [(8.0, .08)], .08); F.mould(9.65, 12.55, 5.62, [(0, 0), (.14, .05), (.2, .3), (.2, .45), (0, .5)], W)
    F.zone(0, 3.6, FOOT); courses(F, 3.5, 8.8, .42, C, 3.95, 5.1, .2, .1); courses(F, 3.5, 8.8, .42, C, 8.85, 9.75, .2, .1); courses(F, 3.5, 8.8, .42, C, 12.45, 13.4, .2, .1); courses(F, 3.5, 8.8, .42, C, 17.4, 18.6, .2, .1); F.string(0, L, 9.05, W, .2, .1); F.plinth(.5, FOOT, .08); F.pipe(22.5, 3.0, 20.9, 0x8d9390); F.done(); backing(F, 21.6, .35)


# ---------------------------------------------------------------- 4
def h4():
    C, W, FOOT, B = 0xf0d4ac, 0xfceed8, 0xb3bab8, 0xe4c7a2; L = 22.94
    A = arch(7.2, 15.9, 22.25, .85, 10); top = [(0, 22.2), (1.5, 22.2), (1.5, 22.3), (3.55, 22.3), (3.55, 22.35), (6.7, 22.35), (7.2, 22.35), *A[1:-1], (15.9, 22.35), (19.9, 22.35), (19.9, 22.3), (22.0, 22.3), (22.0, 22.2), (L, 22.2)]
    F = front(S, T, (700.3, -833.3), (721.4, -824.3), top, C, seed=9); G = near(F); fr = 0xf4efe4
    for m in (2.3, 21.0):
        for y0, y1, b in ((17.05, 19.55, 17.0), (13.25, 15.7, 13.15), (9.2, 11.95, 9.05), (6.2, 8.2, 0)):
            F.win(m, .98, y0, y1, frame=fr, trans=.72, sill=None if b else 0xd8c9b6, case=.1, cc=W)
            if b: balcony(F, m - 1.05, m + 1.05, b, .95, W, brackets=(m - .8, m + .8), h=.85, bh=.95)
        leaves(F, m, 20.1, 1.6, .7, W); ring(F, m, 19.85, .85, .14, W, .1, 7, sy=.6, a0=0, a1=math.pi); leaves(F, m, 21.7, 1.7, .6, W); F.string(m - 1.1, m + 1.1, 21.15, W, .16, .12)
        for y in (12.35, 8.4): leaves(F, m, y, 1.0, .5, W)
        F.box('plaster', m - 1.0, m + 1.0, -.5, .16, 22.25, 23.3, W, 'b'); F.mould(m - 1.08, m + 1.08, 23.15, [(.16, 0), (.26, .05), (.28, .16), (.2, .22), (-.5, .24)], W); panel(_o(F, .16), m - .9, m + .9, 22.35, 23.1, W, None, .05, .06, 'leaves'); lion_walks(F, m, -.15, 23.38, 1.35, 0xfaf3e6, turn=-90 if m < 9 else 90)
    for m in (5.67, 17.45):
        for y0, y1 in ((17.1, 19.35), (13.4, 15.55), (9.75, 11.85), (6.15, 8.15)): F.win(m, .95, y0, y1, frame=fr, trans=.7, sill=0xd8c9b6, case=.07, cc=W); leaves(F, m, y1 + .45, .95, .6, W); face(F, m, y1 + .12, .5, 'woman', W, .02)
        F.string(m - 2.05, m + 1.3 if m < 9 else m + 2.35, 20.45, W, .2, .12)
        s0, s1 = (3.6, 6.65) if m < 9 else (16.5, 19.85)
        for i in range(6): x = s0 + (s1 - s0) * (i + .5) / 6; medallion(G, x, 21.95, .19, W, n=8); G.quad('plaster', [(x - .22, .05, 21.45), (x + .22, .05, 21.45), (x, .05, 21.0)], W, F.dirs()[0])
        G.box('plaster', s0, s1, 0, .07, 21.5, 21.62, W, ''); G.box('plaster', s0, s1, 0, .07, 20.85, 20.97, W, '')
    # the middle: the arched canopy, the Medusas, the pylons
    c = 11.55; X = [7.3 + 8.5 * i / 10 for i in range(11)]; Y = [21.05 + .9 * (1 - ((x - c) / 4.25) ** 2) for x in X]; iron = 0x5d6670
    for (a, ya), (b, yb) in zip(zip(X, Y), zip(X[1:], Y[1:])): F.quad('metal', [(a, .02, ya + .12), (b, .02, yb + .12), (b, .95, yb), (a, .95, ya)], iron, (F.n[0] * .2, F.n[1] * .2, 1)); F.quad('metal', [(a, .02, ya + .06), (b, .02, yb + .06), (b, .95, yb - .04), (a, .95, ya - .04)], dim(iron, .9), (0, 0, -1)); F.quad('metal', [(a, .95, ya - .1), (b, .95, yb - .1), (b, .95, yb + .02), (a, .95, ya + .02)], iron, F.dirs()[0])
    for i in range(1, 10): G.k.bar('metal', G.P(X[i], .02, Y[i] - .7), G.P(X[i], .85, Y[i] - .04), .04, .06, iron)
    for x in X[1:-1]: G.box('plaster', x - .28, x + .28, 0, .04, 22.05 + .3 * (1 - abs(x - c) / 4.3), 22.3 + .45 * (1 - abs(x - c) / 4.3), W, '')
    F.box('plaster', 10.15, 12.95, -.45, .22, 22.0, 23.5, W, 'b'); F.mould(10.05, 13.05, 23.4, [(.22, 0), (.32, .06), (.32, .16), (.2, .2), (-.5, .22)], W); [face(F, x, 22.2, 1.1, 'medusa', W, .2) for x in (10.72, 11.55, 12.38)]
    F.box('plaster', 10.55, 12.55, -.3, .1, 23.6, 24.15, W, 'b'); F.box('plaster', 10.5, 11.2, -.32, .12, 24.15, 24.55, W, 'b'); F.box('plaster', 11.9, 12.6, -.32, .12, 24.15, 24.55, W, 'b'); F.box('plaster', 11.2, 11.9, -.32, .12, 24.15, 24.32, W, 'b')
    for x, e in ((9.95, -1), (13.15, 1)):
        F.box('plaster', x - .24, x + .24, -.3, .2, 22.6, 24.25, W, 'b'); F.box('plaster', x - .34, x + .34, -.36, .28, 24.2, 24.38, W, ''); console(F, x + e * .3, 23.4, .5, .2, W, .3); p = F.P(x, -.05, 0)
        for i in range(7): a = 2 * math.pi * i / 7; k.bar('plaster', (p[0] + .16 * math.cos(a), p[1] + .16 * math.sin(a), 24.35), (p[0] + .42 * math.cos(a), p[1] + .42 * math.sin(a), 24.95), .1, .05, W)
        k.lathe('plaster', p[0], p[1], [(.26, 24.35), (.3, 24.65), (.12, 24.85), (0, 24.9)], W, 7)
    for x in (7.0, 16.1): F.box('plaster', x - .33, x + .33, -.3, .2, 20.6, 22.4, W, 'b'); rosette(F, x, 22.55, [(.42, 0), (.42, .15), (.1, .24), (0, .2)], W, 9, o=.02); rosette(F, x, 22.55, [(0, -.25), (.42, -.2), (.42, 0)], W, 9)
    for x in (8.5, 11.55, 14.6):
        odd(F, keyhole(x, 18.7, .74, .68, 17.2), bars=((x - .8, 18.55, x + .8, 18.55), (x, 17.2, x, 18.55), (x - .3, 18.55, x - .3, 19.6), (x + .3, 18.55, x + .3, 19.6), (x, 18.55, x, 19.6), (x - .8, 18.95, x + .8, 18.95)), frame=fr); ring(F, x, 18.75, .94, .17, W, .12, 14, a0=-.9, a1=math.pi + .9); ring(F, x, 18.85, 1.42, .16, W, .1, 14, a0=-.5, a1=math.pi + .5)
        for i in range(9): a = math.pi * (i + .5) / 9 * 1.24 - .37; gem(G, x + 1.1 * math.cos(a), 18.78 + 1.1 * math.sin(a), .3, .3, W, .12)
        F.sill(x - .55, x + .55, 17.18, 0xd8c9b6, .14, .1); face(F, x, 19.72, .55, 'woman', W, .1)
    G.box('plaster', 7.35, 15.8, 0, .06, 16.5, 16.62, W, ''); [G.box('plaster', 7.4 + 8.3 * i / 40, 7.5 + 8.3 * i / 40, 0, .05, 16.36, 16.5, W, 't') for i in range(41)]
    E = ellipse(c, 14.45, 3.42, 1.22, 26).intersection(rect(0, 13.65, L, 17)); M_ = E.intersection(rect(10.15, 13, 12.95, 17)); LQ, RQ = E.intersection(rect(0, 13, 9.6, 17)), E.intersection(rect(13.5, 13, L, 17))
    odd(F, M_, .22, [(10.85, 13.6, 10.85, 15.8), (12.25, 13.6, 12.25, 15.8), (c, 13.6, c, 15.2), (10.1, 15.15, 13, 15.15), *[(10.85 + .28 * i, 15.15, 10.85 + .28 * i, 15.8) for i in range(1, 5)]], fr)
    for Q, s0 in ((LQ, 8.1), (RQ, 13.5)): odd(F, Q, .22, [*[(s0 + .5 * i, 13.5, s0 + .5 * i, 15.9) for i in range(4)], (s0 - .3, 14.45, s0 + 1.9, 14.45), (s0 - .3, 15.0, s0 + 1.9, 15.0)], fr)
    plate(F, 'plaster', ellipse(c, 14.45, 3.6, 1.4, 26).difference(ellipse(c, 14.45, 3.44, 1.24, 26)).intersection(rect(0, 14.0, L, 17)).difference(join(rect(9.6, 13, 10.15, 17), rect(12.95, 13, 13.5, 17))), 0, .07, W, fine=G)
    for x in (9.87, 13.22): F.box('plaster', x - .2, x + .2, 0, .24, 13.0, 16.4, W, ''); drop(_o(F, .24), x, 16.2, 14.3, .4, W)
    balcony(F, 9.55, 13.45, 17.0, 1.0, W, brackets=(9.87, 13.22), h=.8, bh=.8, bow=.15); balcony(F, 7.35, 15.75, 13.0, .95, W, brackets=(7.55, 9.87, 13.22, 15.55), h=.95, bh=1.7)
    for x in (7.5, 15.6): drop(F, x, 16.3, 13.6, .4, W)
    for x in (8.3, 11.52, 14.72): T_ = rect(x - .68, 11.25, x + .68, 11.9).union(rect(x - .3, 9.8, x + .3, 11.25)); odd(F, T_, .18, [*[(x - .68 + .27 * i, 11.25, x - .68 + .27 * i, 11.9) for i in range(1, 5)], (x - .7, 11.55, x + .7, 11.55), (x - .7, 11.25, x + .7, 11.25)], fr); F.box('plaster', x - .8, x + .8, 0, .09, 11.95, 12.05, W, ''); leaves(F, x, 12.35, 1.2, .5, W)
    courses(F, 10.05, 10.75, .175, W, 7.3, 15.8, .04, .06, .1)
    # the portal
    P_ = Polygon([(7.75, 8.55), *arch(7.75, 15.3, 9.3, .4, 8), (15.3, 8.55)]); plate(F, 'plaster', P_, 0, .22, C); plate(F, 'plaster', Polygon([*arch(7.6, 15.45, 9.32, .42, 8), *arch(7.6, 15.45, 9.44, .44, 8)[::-1]]), 0, .4, W); H = _o(F, .22); face(H, c, 8.65, .8, 'woman', W, .0)
    for e in (-1, 1): curl(H, [(c + e * .35, 9.0), (c + e * 1.1, 9.2), (c + e * 1.9, 9.05), (c + e * 2.7, 9.15)], W, .06, 2); curl(H, [(c + e * .4, 8.8), (c + e * .9, 8.7), (c + e * 1.3, 8.9), (c + e * 1.0, 8.98)], W, .05, 2)
    for x, e in ((7.35, -1), (15.75, 1)): medallion(F, x, 9.05, .28, W, n=10, p=.14); [G.quad('plaster', [(x + e * .0, .05, 9.7), (x + .62 * math.cos(a - .1), .16, 9.7 + .62 * math.sin(a - .1)), (x + .62 * math.cos(a + .1), .16, 9.7 + .62 * math.sin(a + .1))], W, F.dirs()[0]) for a in [math.pi * (i + .5) / 6 for i in range(6)]]
    F.mould(6.85, 16.25, 8.05, [(0, 0), (.3, .02), (.32, .2), (.46, .28), (.46, .42), (0, .52)], B)
    for x, e in ((7.35, -1), (15.75, 1)):
        F.box('plaster', x - .52, x + .52, 0, .26, 3.0, 8.05, B, 'b'); H = _o(F, .26); face(H, x + e * -.12, 7.0, .8, 'woman', W, .0, turn=-e * 30)
        for i in range(8): a = math.pi / 2 + e * (-.15 - i * .28); near(H).quad('plaster', [(x, .02, 7.2), (x + .95 * math.cos(-a) * 1.0, .07, 7.2 - .2 - 1.0 * abs(math.sin(a)) * (.5 + i / 9)), (x + .95 * math.cos(-a - .1), .07, 7.2 - .3 - 1.0 * abs(math.sin(a + .1)) * (.5 + i / 9))], W, F.dirs()[0])
    for x in (9.6, 13.3): F.box('plaster', x - .36, x + .36, 0, .26, 3.0, 8.05, B, 'b'); drop(_o(F, .26), x, 7.9, 6.6, .5, W); face(F, x, 7.55, .55, 'medusa', W, .22)
    for x in (8.5, 14.4): F.door(x, 1.2, 3.0, 6.05, None, col=0x6e4130, kind='panel', leaves=1, light=0, case=0); F.win(x, 1.1, 6.35, 7.95, (4, 5), frame=fr, sill=None, curtain=False)
    F.cut(11.45, 2.6, 3.0, 6.05, None, 0, 1.4, reveal=dim(C, .9)); F.pane(F.o[-1], 10.15, 12.75, 3.0, 6.05, 1.4, 0x57504a, 'wood'); gate(F, 11.45, 2.6, 3.0, 5.2, .9, 0x4e5c58); o = F.cut(11.45, 2.6, 6.35, 7.95, None, 0, .22); F.glaze(o, .22, lit=True, curtain=False); F.bars(o, .22, .16, fr, [(10.15 + .29 * i, .05) for i in range(1, 9)], [(6.75, .05), (7.15, .05), (7.55, .05)], .07); F.box('plaster', 7.8, 15.2, 0, .2, 6.08, 6.3, B, '')
    odd(F, disc(20.8, 4.35, .42, 12), .2, frame=0xd8cdbb); ring(F, 20.8, 4.35, .72, .26, W, .1, 12)
    for x in (5.6, 17.4): F.win(x, .8, 3.7, 4.4, (2, 1), frame=fr, sill=None, curtain=False)
    courses(F, 3.5, 5.75, .56, C, 0, 6.8, .08, .09); courses(F, 3.5, 5.75, .56, C, 16.3, L, .08, .09); F.string(0, 6.8, 5.8, W, .26, .16); F.string(16.3, L, 5.8, W, .26, .16)
    for a, b in ((4.05, 5.05), (6.25, 6.8), (16.3, 16.85), (18.0, 19.0)): courses(F, 6.3, 7.95, .165, W, a, b, .05, .06)
    F.plinth(.5, FOOT, .1); F.string(0, 7.2, 22.12, W, .2, .12); F.string(15.9, L, 22.12, W, .2, .12); F.done(); backing(F, 20.6, .3)


TWO = [(733, -849.9), (753.8, -840.6), (742, -814.8), (721.4, -824.3), (700.3, -833.3), (712.2, -859.2)]; ONE = [(753.8, -840.6), (761, -837.3), (774.8, -831.2), (762.9, -805.2), (742, -814.8)]
h2a(); h2(); h4()
print('body', body(S, T, ONE, [((742.1, -814.6), (762.9, -805.2))], 0xe4dcc8, down=20.3), body(S, T, TWO, [((721.4, -824.3), (742.0, -814.8)), ((700.3, -833.3), (721.4, -824.3))], 0xdfd8c0, down=22.0))
if __name__ == '__main__':
    gone(S, M, ONE); gone(S, M, TWO); print('main', sum(len(q.p) - 2 for q in k.f), 'fine', sum(len(q.p) - 2 for q in f.f), 'triangles', flush=True)
    if 'draft' not in sys.argv: shaded(k, f, 16); lighter(k, f)
    S.save(dict(main=k, fine=f))
