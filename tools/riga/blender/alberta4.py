"""The south side of Alberta iela to its corner: number 11 (Eizens Laube, 1908, National Romantic: the steep gable between two round turrets, rubble stone below), number 13
(Mikhail Eisenstein, 1904: the screaming masks, the two turrets with crowns, the round corner with a balcony a storey and its dome). Measured on
street photographs drawn square on to their walls and the city's 3D model; the ornament is jugend.py's.

    nice -n 10 /tmp/bv/bin/python tools/riga/blender/alberta4.py
"""
import sys

from riga import *                                                 # noqa: F401,F403
from jugend import *                                               # noqa: F401,F403
from flatwork import gone, lancet, lighter
import parts

parts.hold(0.42)
O_ = (577.0, -852.0); S = Site('alberta4', O_, 2.4); k, f = Kit(2.4, 3), Kit(2.4, 5); T = S.turn(k, O_, 0, f); _o = outer
LV = (0x9d2235, 0x9d2235, 0xf6f3ee, 0x9d2235, 0x9d2235); TIN_ = 0x8f979b


# ---------------------------------------------------------------- 11
def h11():
    C, D, R, WD, W = 0xb39c80, 0x9a866f, 0x9b958a, 0x75675a, 0xf2eee2; L = 30.44; m = 16.0
    G_ = [(12.0, 24.0), (12.55, 24.5), (13.1, 25.4), (m, 31.5), (18.95, 25.4), (19.6, 24.5), (20.3, 24.0)]
    F = front(S, T, (627.5, -844.6), (599.7, -857.0), [(0, 24.0), *G_, (L, 24.0)], C, seed=11); G = near(F); fr = W; F.zone(1.5, 5.0, R, 'rubble')
    for x in (2.55, 12.0, 20.35, 29.2):
        w = 1.75 if x < 3 or x > 28 else 1.15
        for y0, y1 in ((17.25, 19.2), (13.3, 15.25), (9.45, 11.45)):
            odd(F, Polygon([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1 - .5), (x + w / 2 - .22, y1), (x - w / 2 + .22, y1), (x - w / 2, y1 - .5)]), .2, [(x - w / 6, y0, x - w / 6, y1), (x + w / 6, y0, x + w / 6, y1), (x - w, y1 - .62, x + w, y1 - .62), (x - w, y1 - .3, x + w, y1 - .3)], fr); F.box('stone', x - w / 2 - .25, x + w / 2 + .25, 0, .14, y0 - .14, y0, D, '')
        F.win(x, min(w, 1.7), 21.3, 22.75, (3, 2), 'round', min(w, 1.7) / 2 - .05, frame=fr, sill=None, case=.1, cc=D); F.box('wood', x - 1.6 if w > 1.5 else x - 1.0, x + 1.6 if w > 1.5 else x + 1.0, 0, .3, 20.95, 21.15, WD, '')
    # the two wooden bays under their bowed balconies
    for x in (7.5, 24.9):
        B = oriel(F, x, 3.1, 13.3, 20.6, .95, 0x9c8b76, 'poly', part='boards'); q = B.mid
        for y0, y1 in ((14.3, 16.25), (18.6, 20.45)): q.win(q.L / 2, q.L - .25, y0, y1, (3, 2), frame=fr, trans=.72, sill=None, curtain=False); [B.f[e].win(B.f[e].L / 2, .72, y0, y1, (1, 2), frame=fr, trans=.72, sill=None, curtain=False) for e in (0, 2)]
        for L_ in B.f: leaves(L_, L_.L / 2, 17.4, L_.L * .85, 1.2, 0xc0b09a); [near(L_).box('wood', .02, L_.L - .02, 0, .05, y, y + .1, WD, '') for y in (14.1, 16.4, 18.3)]
        B.done(foot=.8, top=0, corbel=(1.0, .86, .7, .5)); P = path(x - 2.85, x + 2.85, 1.45, .75, 8); slab(F, P, 20.6, 20.75, WD, 'wood'); P1 = grown(P, .12)
        for a, b in zip(P, P[1:]): F.quad('metal', [(*a, 20.75), (*b, 20.75), (*b, 21.7), (*a, 21.7)], 0xa9b3b4, _norm(F, a, b))
        slab(F, P1, 21.62, 21.72, 0x8f979b, 'metal'); F.win(x, 2.3, 21.75, 23.2, (4, 2), frame=fr, sill=None)
        for d in (-1.15, 1.15): odd(F, Polygon([(x + d - .6, 9.75), (x + d + .6, 9.75), *[(x + d + .6 * math.cos(math.pi * i / 8) ** 1, 9.75 + 2.1 * math.sin(math.pi * i / 8) ** .8) for i in range(1, 8)]]), .2, [(x + d - .2, 9.7, x + d - .2, 12), (x + d + .2, 9.7, x + d + .2, 12), (x + d - 1, 10.5, x + d + 1, 10.5)], fr); F.box('stone', x + d - .8, x + d + .8, 0, .12, 9.6, 9.74, D, '')
        F.box('plaster', x - 2.6, x + 2.6, 0, .1, 8.15, 8.35, D, ''); [F.win(x + d, 1.15, 5.65, 7.65, (3, 2), frame=fr, sill=None, trans=.7) for d in (-1.0, 1.0)]
        for d in (-2.1, 0, 2.1): p = F.P(x + d, .12, 0); k.lathe('stone', p[0], p[1], [(.46, 5.3), (.46, 5.55), (.36, 5.7), (.4, 7.3), (.5, 7.6), (.5, 7.95)], R, 10)
        F.box('stone', x - 2.65, x + 2.65, 0, .5, 7.92, 8.16, R, ''); F.box('stone', x - 2.65, x + 2.65, 0, .5, 5.1, 5.32, R, '')
        # its gabled dormer
        H = twin(F, k); [H.quad('boards', [(x - 1.75, -.6, 23.9), (x + 1.75, -.6, 23.9), (x, -.6, 26.4)], 0xab9780, F.dirs()[0])]; odd_ = near(F); odd_.box('glass', x - .4, x + .4, -.6, -.57, 24.3, 25.1, 0x4a5a6c, ''); gableroof(F, x - 2.1, x + 2.1, 23.75, x, 26.65, 4.5, over=-.2); [F.slope('wood', a, ya, b, yb, .2, -.15, WD, -.35) for a, ya, b, yb in ((x - 2.05, 23.65, x, 26.5), (x, 26.5, x + 2.05, 23.65))]
    # eaves with their rafters' ends
    for s0, s1 in ((-.1, 12.1), (20.2, L + .1)):
        F.mould(s0, s1, 23.45, [(0, 0), (.62, .18), (.72, .2), (.72, .42), (0, .72)], WD, 'wood'); F.quad('metal', [(s0, .74, 23.88), (s1, .74, 23.88), (s1, -.4, 24.5), (s0, -.4, 24.5)], TIN_, (F.n[0] * .4, F.n[1] * .4, 1)); n = int((s1 - s0) / .5)
        for i in range(n): x = s0 + (s1 - s0) * (i + .5) / n; G.box('wood', x - .07, x + .07, 0, .6, 23.4, 23.58, dim(WD, .85), 't')
    # the gable: its bargeboards, the turrets, the loggia between them
    for (a, ya), (b, yb) in zip(G_, G_[1:]): F.slope('wood', a, ya - .1, b, yb - .1, .32, .75, WD); F.quad('metal', [(a, .8, ya + .24), (b, .8, yb + .24), (b, -9, yb + .24), (a, -9, ya + .24)], TIN_, (F.d[0] * (-1 if b <= m else 1) * abs(yb - ya), F.d[1] * (-1 if b <= m else 1) * abs(yb - ya), abs(b - a)))
    plate(F, 'boards', Polygon([(14.55, 28.35), (15.4, 28.9), (16.6, 28.9), (17.45, 28.35), (m, 31.2)]), 0, .55, 0xab9780); knob(F, m, .35, 31.45, .8, WD); F.win(m, .5, 24.0, 24.8, (1, 2), frame=fr, sill=None, curtain=False); [F.box('plaster', x - .16, x + .16, 0, .05, 25.2, 28.4, D, '') for x in (m,)]
    for x in (13.95, 18.35):
        B = oriel(F, x, 2.45, 12.75, 25.1, 1.25, C, 'half', 6)
        for i in (1, 2, 3, 4):
            q = B.f[i]
            for y0, y1, w in ((13.8, 15.15, .5), (17.8, 19.2, .5), (22.0, 23.3, .34)): q.win(q.L / 2, w, y0, y1, (1, 2), None if y0 < 20 else 'round', .15, frame=fr, sill=None, curtain=False, bar=.05)
        for y in (13.45, 15.2, 17.45, 19.25): B.ring(y, .16, .06, D)
        B.ring(21.4, .2, .1, WD)
        for q in B.f: courses(q, 13.6, 15.2, .2, D, p=.03, joint=.04, gap=.03); courses(q, 17.6, 19.25, .2, D, p=.03, joint=.04, gap=.03)
        B.done(foot=0, top=0); round_(F, x, 0, [(.75, 10.75), (.75, 11.0), (.88, 11.02), (.88, 11.3), (1.0, 11.32), (1.0, 11.62), (1.12, 11.64), (1.12, 11.95), (1.24, 11.97), (1.24, 12.3), (1.36, 12.32), (1.36, 12.75)], D, n=8, smooth=False); round_(F, x, 0, [(1.42, 25.0), (1.42, 25.15), (.9, 25.75), (0, 26.6)], TIN_, n=8, part='metal'); F.win(x, .7, 9.4, 10.6, (2, 2), frame=fr, sill=D)
    for y0, y1 in ((18.0, 19.75), (14.2, 16.1), (10.9, 12.6)): F.win(16.15, 1.4, y0, y1, (4, 3), frame=fr, trans=.68, sill=D, depth=.35)
    F.cut(16.15, 1.75, 20.3, 22.9, None, 0, 1.3, reveal=dim(D, .85)); F.pane(F.o[-1], 15.27, 17.03, 20.3, 22.9, 1.3, 0x4b423c, 'wood'); F.quad('pantiles', [(14.9, 1.0, 23.0), (17.4, 1.0, 23.0), (17.4, .0, 23.75), (14.9, .0, 23.75)], 0x7d837f, (F.n[0], F.n[1], 1.3)); F.box('wood', 14.9, 17.4, 0, 1.0, 22.85, 23.0, WD, 't'); balcony(F, 15.25, 17.05, 20.35, .3, D, h=.8, t=.2)
    # the ground floor: windows in pointed stone, the way through, the door under its little bay
    for x in (2.55, 19.9, 29.0): F.win(x, 1.9, 5.5, 7.6, (4, 3), 'round', .9, frame=fr, trans=.6, sill=None, depth=.25); plate(F, 'rubble', lancet(x, 4.0, 4.95, 5.6, 8.65).difference(arched(x, 1.95, 4.9, 6.75, 7.65)).intersection(rect(.02, 4, L - .02, 9)), 0, .16, R)
    F.cut(12.4, 2.9, 2.2, 6.9, 'round', 1.42, 1.5, reveal=dim(D, .8)); F.pane(F.o[-1], 10.95, 13.85, 2.2, 6.9, 1.5, 0x4d433c, 'boards'); gate(F, 12.4, 2.8, 2.3, 5.4, 1.3, 0x3c4442); plate(F, 'rubble', lancet(12.4, 4.0, 2.0, 6.9, 8.85).difference(arched(12.4, 2.95, 1.9, 5.5, 6.95)), 0, .2, R); plate(F, 'stone', Polygon([(11.0, 7.5), (12.4, 8.6), (13.8, 7.5), (13.4, 7.15), (12.4, 7.35), (11.4, 7.15)]), .18, .26, D); curl(_o(F, .26), [(12.4, 7.6), (12.9, 7.9), (13.2, 7.6), (12.9, 7.45)], C, .04, 2, both=12.4)
    F.door(16.45, 1.45, 2.4, 6.0, 'point', .75, col=0x6a4636, kind='panel', leaves=2, light=.22, frame=0x6a4636, depth=.45); plate(F, 'stone', Polygon([(15.2, 2.0), (15.2, 6.0), (16.45, 7.2), (17.7, 6.0), (17.7, 2.0)]).difference(lancet(16.45, 1.5, 1.9, 5.25, 6.05)), 0, .2, D)
    B = oriel(F, 16.45, 2.1, 7.3, 9.3, .8, C, 'box'); B.mid.win(B.mid.L / 2, 1.5, 7.6, 9.1, (4, 3), frame=fr, sill=None, curtain=False); [B.f[e].win(B.f[e].L / 2, .4, 7.6, 9.1, (1, 3), frame=fr, sill=None, curtain=False) for e in (0, 2)]; B.done(foot=.45, top=0)
    P = [(15.2, 0), (15.2, 1.0), (17.7, 1.0), (17.7, 0)]; [F.quad('metal', [(*a, 9.25), (*b, 9.25), (16.45, .0, 10.8)], TIN_, (*_norm(F, a, b)[:2], .7)) for a, b in zip(P, P[1:])]; slab(F, P, 9.15, 9.26, WD, 'wood')
    for x in (2.4, 6.3, 8.2, 19.9, 23.8, 29.4): F.win(x, .9, 2.8, 3.9, (2, 2), frame=fr, sill=None, curtain=False)
    F.string(0, 10.9, 5.0, R, .16, .1, 'stone'); F.string(17.8, L, 5.0, R, .16, .1, 'stone'); [F.pipe(x, 2.5, 23.7, 0xa9aba6) for x in (10.15, 22.2)]; F.done(); backing(F, 23.9, .4)


from jugend import _norm                                           # noqa: E402


# ---------------------------------------------------------------- 13
C13, W13, P13, B13 = 0xf3e6c8, 0xfcf4df, 0xdcbba6, 0xb09d8c; FR = 0x4f6a70


def storey(F, x, balc=(), third=17.3):                              # one axis of windows, all five storeys
    F.win(x, 1.1, 17.35, 19.4, frame=FR, trans=.7, sill=0xe2d6bd, case=.12, cc=W13); F.win(x, 1.1, 13.35, 15.6, frame=FR, trans=.7, sill=0xe2d6bd, case=.12, cc=W13); F.win(x, 1.1, 9.25, 11.65, frame=FR, trans=.7, sill=None); F.win(x, 1.15, 5.4, 7.75, (2, 3), 'round', .56, frame=FR, sill=0xe2d6bd, case=.14, cc=W13)
    face(F, x, 7.75, .6, 'woman', W13, .1); face(F, x, 11.8, .6, 'lion', W13, .06); F.win(x, 1.0, 2.75, 3.75, (2, 1), frame=0x5a4a42, sill=None, curtain=False); leaves(F, x, 16.7, 1.5, .5, W13); F.mould(x - .8, x + .8, 16.05, [(0, 0), (.14, .08), (.2, .2), (0, .3)], W13)
    for d in (-.36, .36): F.win(x + d, .46, 22.05, 23.45, (1, 2), 'round', .22, frame=FR, sill=None, curtain=False, case=.08, cc=W13)
    for y, w, out, bh in balc: balcony(F, x - w / 2, x + w / 2, y, out, W13, brackets=(x - w / 2 + .3, x + w / 2 - .3), h=.85, bh=bh)


def bands(F, s0, s1):                                               # what runs along both streets
    courses(F, 4.75, 8.55, .54, C13, s0, s1, .09, .08, .12, groove=P13); courses(F, 9.0, 12.5, .5, C13, s0, s1, .05, .09, .08, groove=P13); F.string(s0, s1, 8.6, W13, .34, .2); F.string(s0, s1, 12.65, W13, .42, .26); F.zone(1.5, 4.0, B13, None, s0, s1); F.mould(s0, s1, 3.95, [(0, 0), (.14, .05), (.14, .35), (.26, .42), (.26, .62), (0, .75)], dim(B13, 1.06)); courses(F, 2.0, 3.9, .95, B13, s0, s1, .06, .06, .06)
    eave(F, s0, s1, 20.2, W13, .8, 1.5, every=.78, bw=.2, bh=.7, ends=False); F.string(s0, s1, 21.85, W13, .16, .1); F.mould(s0, s1, 24.05, [(0, 0), (.08, .02), (.14, .3), (.5, .55), (.5, .8), (.62, .92), (.62, 1.08), (0, 1.2)], W13, ends=False); n = round((s1 - s0) / .55); G = near(F)
    for i in range(n): x = s0 + (s1 - s0) * (i + .5) / n; G.box('plaster', x - .1, x + .1, 0, .36, 24.15, 24.5, W13, 't')


def pillar13(F, x, w=.7):
    pilaster(F, x, w, 13.2, 20.2, W13, .16, 2, None, drops=0, cap=.8); leaves(_o(F, .24), x, 19.8, w, .7, W13); F.box('plaster', x - w * .62, x + w * .62, 0, .3, 13.1, 14.3, W13, ''); face(F, x, 22.5, .9, 'woman', W13, .05)


def turret13(F, x):                                                  # the screaming mask, the figure, the corbel, the drum and its crown
    face(F, x, 15.9, 2.0, 'scream', W13, .1, main=True); drop(F, x, 15.9, 13.8, .7, W13); F.box('plaster', x - .5, x + .5, 0, .12, 13.2, 20.0, C13, ''); woman(F, x, .22, 18.25, 2.3, W13, 1 if x < 16 else -1)
    round_(F, x, .1, [(.5, 20.3), (.75, 20.9), (.8, 21.5), (1.1, 22.0), (1.55, 22.5), (1.6, 22.9), (1.35, 23.1)], W13, 0, 180, 10); Q = [(x + 1.3 * math.cos(math.pi * (1 - i / 8)), .1 + 1.3 * math.sin(math.pi * i / 8)) for i in range(9)]
    from hel import Leaf
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        q = Leaf(F.k, F.P(*a, 0)[:2], F.P(*b, 0)[:2], 26.6, 23.1, C13, proud=0.0, foot=1.0, seed=i); q.kf = F.kf
        if i % 2: q.win(q.L / 2, .34, 23.7, 25.3, (1, 2), 'round', .16, frame=FR, sill=None, curtain=False)
        q.done(cap=False)
    round_(F, x, .1, [(1.3, 26.4), (1.55, 26.6), (1.6, 26.85), (1.45, 27.0), (1.0, 27.4), (.3, 28.6), (0, 29.6)], W13, 0, 360, 12); round_(F, x, .1, [(1.3, 24.9), (1.3, 26.5)], C13, 180, 360, 6)
    p = F.P(x, .1, 0)
    for i in range(6): a = 2 * math.pi * i / 6 + .3; T.k.lathe('metal', p[0] + 1.25 * math.cos(a), p[1] + 1.25 * math.sin(a), [(.2, 27.0), (.22, 27.5), (0, 28.6)], 0x9fb3ac, 4, cap=False)


def dormer13(F, x, y=25.2):                                         # the splayed dormer over the cornice
    q = [(x - .75, y), (x + .75, y), (x + 1.05, y + 2.4), (x - 1.05, y + 2.4)]; N = F.dirs()[0]; A = arched(x, .7, y + .1, y + 1.0, y + 1.35, 6); fill(F, 'plaster', Polygon(q).difference(A), -.1, W13); fill(F, 'glass', A, -.2, 0x46566a); fill(F, 'plaster', Polygon(q), -1.4, W13, 0, (-N[0], -N[1], 0)); rim(F, 'plaster', Polygon(q), -1.4, -.1, W13)
    F.box('plaster', x - 1.2, x + 1.2, -1.45, .06, y + 2.4, y + 2.6, W13, ''); finial(F, x, -.6, y + 2.8, .9, W13, 'woman'); [curl(F, [(x + e * .95, y + .1), (x + e * 1.5, y + .15), (x + e * 1.35, y + .55), (x + e * .95, y + .8)], W13, .08, 2) for e in (-1, 1)]


def h13():
    L = 31.95; F = front(S, T, (599.9, -857.4), (570.8, -870.6), 25.2, C13, seed=13); c = 16.0; G = near(F)
    for x in (2.9, 6.1, 9.3, 22.7, 25.8, 28.9): storey(F, x, ((13.05, 3.7, .9, 1.4), (8.75, 3.7, .9, 1.4), (17.05, 1.95, .8, .8)) if x in (6.1, 25.8) else ())
    for x in (.75, 4.5, 7.7, 24.25, 27.4, 30.6): pillar13(F, x, .72)
    for x in (.8, 10.75, 21.35, 30.9): F.box('plaster', x - .55, x + .55, 0, .14, 4.7, 12.6, C13, 'b'); courses(_o(F, .14), 4.8, 12.5, .52, W13, x - .55, x + .55, .06, .08); face(F, x, 11.0, 1.15, 'horned', W13, .2); leaves(_o(F, .2), x, 8.2, .9, .5, W13)
    for x in (10.75, 21.35): turret13(F, x)
    # the middle: three arches a storey between columns that stand on women
    for x in (12.75, 16.0, 19.35):
        F.win(x, 1.3, 17.45, 19.95, (2, 3), 'round', .62, frame=FR, sill=None, case=.16, cc=W13); F.win(x, 1.3, 13.4, 15.75, frame=FR, trans=.7, sill=None, case=.12, cc=W13); F.win(x, 1.1, 9.25, 11.7, frame=FR, trans=.7, sill=None); face(F, x, 19.95, .6, 'medusa', W13, .06); face(F, x, 11.85, .55, 'lion', W13, .06)
        balcony(F, x - 1.2, x + 1.2, 17.4, .85, W13, brackets=(x - .8, x + .8), h=.85, bh=.8); balcony(F, x - 1.2, x + 1.2, 13.3, .95, W13, brackets=(x - 1.0, x + 1.0), h=.85, bh=1.5); [F.win(x + d, .46, 22.4, 23.7, (1, 2), 'round', .22, frame=FR, sill=None, curtain=False, case=.08, cc=W13) for d in (-.5, .5)]
        if x != c: F.win(x, 1.15, 5.4, 7.75, (2, 3), 'round', .56, frame=FR, sill=0xe2d6bd, case=.14, cc=W13); face(F, x, 7.75, .6, 'woman', W13, .1); F.win(x, 1.0, 2.6, 3.8, (2, 1), frame=0x5a4a42, sill=None, curtain=False)
    balcony(F, c - 1.2, c + 1.2, 9.1, .8, W13, h=.85, t=.2)
    for x in (14.35, 17.7):
        p = F.P(x, .42, 0); a = math.degrees(math.atan2(F.d[1], F.d[0])); k.lathe('plaster', p[0], p[1], [(.42, 14.95), (.42, 15.1), (.33, 15.25), (.34, 17.5), (.27, 20.4), (.34, 20.55), (.46, 21.1), (.46, 21.4)], W13, 12); F.box('plaster', x - .55, x + .55, 0, .95, 13.1, 14.95, W13, ''); woman(F, x, .22, 10.35, 2.4, W13, 0); F.box('plaster', x - .5, x + .5, 0, .2, 9.0, 12.6, C13, ''); console(F, x, 10.35, 1.2, .45, W13, .5)
    # the gable with its ring
    N = F.dirs()[0]; Z = Polygon([(12.9, 25.1), *smooth([(12.95, 25.6), (13.3, 26.4), (13.5, 26.9), (13.75, 27.2)], 2), (13.75, 29.2), (14.9, 29.2), (14.9, 31.0), (17.1, 31.0), (17.1, 29.2), (18.25, 29.2), *smooth([(18.25, 27.2), (18.5, 26.9), (18.7, 26.4), (19.05, 25.6)], 2), (19.1, 25.1)]); fill(F, 'plaster', Z, -.05, C13); fill(F, 'plaster', Z, -.7, C13, 0, (-N[0], -N[1], 0)); rim(F, 'plaster', Z, -.7, -.05, W13)
    medallion(F, c, 26.75, 1.12, W13, n=16, p=.14); face(F, c, 26.15, 1.2, 'woman', W13, .02, main=True); F.mould(13.55, 18.45, 29.05, [(-.05, 0), (.2, .1), (.3, .2), (.3, .34), (-.7, .4)], W13); F.mould(14.75, 17.25, 30.9, [(-.05, 0), (.2, .1), (.26, .24), (-.7, .3)], W13); face(F, c, 29.45, 1.3, 'medusa', W13, -.03); finial(F, c, -.35, 31.35, 1.25, W13, 'helmet'); [urn(F, c + e * 2.1, -.35, 29.45, .7, W13) for e in (-1, 1)]; leaves(F, c, 28.5, 3.4, .8, W13)
    for x in (14.35, 17.65): pilaster(F, x, .5, 27.2, 29.05, W13, .06, 1, 'woman', .7, 0)
    for x in (12.2, 19.8): urn(F, x, -.3, 25.2, 1.4, W13)
    dormer13(F, 6.1); dormer13(F, 25.4); [urn(F, x, -.3, 25.2, 1.0, W13) for x in (1.0, 4.3, 7.9, 23.6, 27.3)]
    # the portal
    F.door(c, 1.6, 2.35, 6.65, None, col=0x6d4630, kind='panel', leaves=2, light=.24, frame=0x6d4630, depth=.5); F.box('plaster', 14.2, 15.15, 0, .5, 2.0, 7.6, C13, 'b'); F.box('plaster', 16.85, 17.8, 0, .5, 2.0, 7.6, C13, 'b'); F.mould(13.95, 18.05, 7.45, [(0, 0), (.6, .05), (.62, .2), (.8, .3), (.8, .42), (0, .5)], W13)
    plate(F, 'plaster', Polygon([(14.2, 7.9), *arch(14.2, 17.8, 8.1, .4, 7), (17.8, 7.9)]), 0, .7, W13); face(_o(F, .7), c, 7.95, .5, 'medusa', W13); [face(F, x, 6.4, .85, 'woman', W13, .48) for x in (14.67, 17.33)]; [drop(_o(F, .5), x, 6.4, 4.4, .4, W13) for x in (14.67, 17.33)]; [flag(F, x, 5.2, LV, .5) for x in (14.4, 17.6)]
    bands(F, 0, L); F.pipe(.15, 2.4, 20.1, 0xb9b3a2); F.done(ends='l'); backing(F, 24.6, .4)
    # round the corner
    D = tower(S, T, (568.9, -868.5), 2.85, -48, -166, 5, 1.8, 25.2, C13, seed=3)
    for i, q in enumerate(D.f):
        h = q.L / 2
        for y0, y1 in ((17.35, 19.4), (13.35, 15.6), (9.25, 11.65)): q.win(h, .86, y0, y1, frame=FR, trans=.7, sill=None, curtain=False)
        q.win(h, .86, 5.4, 7.75, (2, 3), 'round', .42, frame=FR, sill=None, curtain=False); [q.win(h + d, .3, 22.05, 23.45, (1, 2), 'round', .15, frame=FR, sill=None, curtain=False) for d in (-.25, .25)]; face(q, 0, 7.6, .7, 'woman', W13); face(q, 0, 11.7, .7, 'lion', W13); face(q, 0, 19.2, .8, 'woman', W13)
        if i == 2: q.door(h, .95, 2.3, 3.95, None, col=0x6d4630, kind='glass', leaves=1, frame=0x6d4630); q.zone(1.5, 4.0, B13)
        else: q.zone(1.5, 4.0, B13)
        courses(q, 4.75, 8.3, .54, C13, p=.05, groove=P13)
    for y in (17.2, 13.1, 8.95): D.balcony(y, .95, W13, h=.85); [console(q, 0, y - .2, 1.1, .75, W13, .26) for q in D.f]
    D.ring(3.95, .5, .2, dim(B13, 1.06)); D.ring(20.3, .5, .3, W13); D.ring(20.9, .75, .8, W13); D.ring(24.2, .9, .6, W13); D.done()
    D.turned([(3.1, 25.1), (3.15, 25.4), (2.95, 25.5), (2.95, 26.1), (2.8, 27.0), (2.3, 27.9), (1.5, 28.55), (.7, 28.85), (.7, 29.1), (0, 29.3)], W13, full=True); Q = D.F
    for a in range(-150, 181, 45): r_ = 2.72; x, o = D.s + r_ * math.sin(math.radians(a)), D.o + r_ * math.cos(math.radians(a)); p = Q.P(x, o, 27.05); n_ = ((p[0] - Q.P(D.s, D.o, 0)[0]) / r_, (p[1] - Q.P(D.s, D.o, 0)[1]) / r_); t = (-n_[1], n_[0]); [k.face('plaster' if r > .4 else 'glass', [(p[0] + n_[0] * (.12 + .02 * (r < .4)) + t[0] * r * math.cos(b), p[1] + n_[1] * (.12 + .02 * (r < .4)) + t[1] * r * math.cos(b), 26.75 + r * math.sin(b)) for b in (0, math.pi / 4 * e, math.pi / 4 * (e + 1))], W13 if r > .4 else 0x46566a, (*n_, .1)) for r in (.55, .33) for e in range(1, 7)]
    # the side on Strelnieku iela
    F = front(S, T, (566.0, -869.2), (548.5, -854.6), 25.2, C13, seed=14)
    for x in (1.9, 5.0, 8.1, 14.3, 17.4, 20.5): storey(F, x, ((13.05, 3.4, .9, 1.4), (8.75, 3.4, .9, 1.4), (17.05, 1.95, .8, .8)) if x in (5.0, 17.4) else ())
    storey(F, 11.2, ((17.05, 1.95, .8, .8), (13.05, 2.2, .85, 1.2))); [pillar13(F, x, .66) for x in (3.45, 6.55, 9.65, 12.75, 15.85, 18.95)]; bands(F, 0, F.L); dormer13(F, 5.0); dormer13(F, 17.4)
    Z = Polygon([(8.9, 25.1), (9.2, 26.6), (9.9, 27.2), (9.9, 28.3), (12.5, 28.3), (12.5, 27.2), (13.2, 26.6), (13.5, 25.1)]); N = F.dirs()[0]; fill(F, 'plaster', Z, -.05, C13); fill(F, 'plaster', Z, -.7, C13, 0, (-N[0], -N[1], 0)); rim(F, 'plaster', Z, -.7, -.05, W13); medallion(F, 11.2, 26.7, .8, W13, n=12); F.mould(9.7, 12.7, 28.2, [(-.05, 0), (.24, .12), (.24, .26), (-.7, .32)], W13); finial(F, 11.2, -.35, 28.6, 1.1, W13, 'helmet')
    F.done(ends='r'); backing(F, 24.6, .4)


H11 = [(627.5, -844.6), (599.7, -857.0), (593, -842), (578.6, -805.1), (589, -800), (598, -803), (607.8, -799), (613, -812), (620, -826)]; H13 = [(600.5, -857.4), (570.8, -871.5), (565, -869.5), (547.8, -854.6), (556, -845), (567, -833), (576, -830), (590, -838)]
A11, A13, S13 = ((627.5, -844.6), (599.7, -857.0)), ((599.9, -857.4), (570.8, -870.6)), ((566.0, -869.2), (548.5, -854.6))
h11(); h13()
print('body', body(S, T, H11, [A11], 0xc3b49c, TIN_, down=under([A11], 23.9, .8), near_=2.2), body(S, T, H13, [A13, S13, ((570.8, -870.6), (566.0, -869.2))], 0xe9dcc2, TIN_, down=under([A13, S13], 24.5, .45), near_=3.0))
if __name__ == '__main__':
    gone(S, M, H11); gone(S, M, H13); print('main', sum(len(q.p) - 2 for q in k.f), 'fine', sum(len(q.p) - 2 for q in f.f), 'triangles', flush=True)
    if 'draft' not in sys.argv: shaded(k, f, 14); lighter(k, f)
    S.save(dict(main=k, fine=f))
