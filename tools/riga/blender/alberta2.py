"""Alberta iela 8 and 6 (Mikhail Eisenstein, 1903): the white house with strips of sky-blue glazed brick, its round bay, the lion in the sun over it and the round cellar windows;
and its neighbour, which has stood behind scaffolding in every photograph found, so that its axes, its storeys, its cornice on brackets and the helmets over it are measured through the
netting, and the rest is put together in the manner of the houses beside it. The ornament is jugend.py's.

    nice -n 10 /tmp/bv/bin/python tools/riga/blender/alberta2.py
"""
import sys

from riga import *                                                 # noqa: F401,F403
from jugend import *                                               # noqa: F401,F403
from flatwork import gone, lighter
import parts

parts.hold(0.25)
O_ = (681.0, -850.0); S = Site('alberta2', O_, 2.8); k, f = Kit(2.8, 3), Kit(2.8, 5); T = S.turn(k, O_, 0, f); _o = outer


# ---------------------------------------------------------------- 8
def h8():
    C, W, BL, FOOT = 0xf4f3ea, 0xfffdf4, 0x68a8dc, 0xc6cac8; L = 21.34; fr = 0x5a463e; X = lambda x: 10.67 + (x - 9.7) * .96; Y = lambda y: 4.7 + (y - 4.7) * .96
    c = 10.67; a, b = X(7.75), X(11.55); g0, g1 = X(8.2), X(11.15)
    top = [(0, Y(23.45)), (g0, Y(23.45)), (g0, Y(24.1)), (X(9.1), Y(24.6)), *arch(X(9.15), X(10.2), Y(24.95), .35, 5), (X(10.3), Y(24.6)), (g1, Y(24.1)), (g1, Y(23.45)), (L, Y(23.45))]
    F = front(S, T, (660.0, -852.1), (679.4, -843.2), top, C, seed=4); G = near(F); A = [X(x) for x in (.55, 3.5, 6.5, 13.1, 16.1, 19.2)]; P = [X(x) for x in (1.8, 4.9, 14.6, 17.6)]
    for i, x in enumerate(A):
        for y0, y1 in ((18.0, 20.3), (14.0, 16.35)): F.win(x, 1.1, Y(y0), Y(y1), frame=fr, trans=.68, sill=0xd5d5cc)
        F.win(x, 1.1, Y(9.9), Y(12.25), frame=fr, trans=.66, sill=0xd5d5cc); F.win(x, 1.12, Y(6.1), Y(8.4), frame=fr, trans=.66, sill=0xd5d5cc)
        for e in (-1, 1): F.box('brick', *sorted((x + e * .56, x + e * .9)), 0, .02, Y(12.3), Y(20.9), BL, 'tb')
        F.box('brick', x - .56, x + .56, 0, .02, Y(20.55), Y(20.9), BL, 'lrb'); F.box('plaster', x - .56, x + .56, 0, .05, Y(20.3), Y(20.55), W, '')
        panel(F, x - .54, x + .54, Y(16.5), Y(17.85), W, W, .07, .06, 'leaves'); face(F, x, Y(16.75), .85, 'woman', W, .06); panel(F, x - .54, x + .54, Y(12.35), Y(13.9), W, W, .07, .06, 'leaves'); face(F, x, Y(12.75), .95, 'medusa' if i % 2 else 'woman', W, .06)
        F.box('plaster', x - 1.05, x + 1.05, 0, .1, Y(5.95), Y(6.1), W, ''); F.string(x - 1.05, x + 1.05, Y(8.75), W, .14, .1); courses(F, Y(6.1), Y(8.6), .2, C, x - 1.05, x + 1.05, .05, .07, .1); panel(F, x - 1.05, x + 1.05, Y(5.3), Y(5.95), W, None, .05, .05, 'leaves')
    for x in (A[0], A[1], A[4], A[5]): odd(F, disc(x - .1, Y(4.0), .52, 12), .22, frame=0x7f8a90); ring(F, x - .1, Y(4.0), .68, .14, W, .06, 12); ring(F, x, Y(4.7), 1.15, .1, W, .06, 8, a0=.5, a1=math.pi - .5)
    for x in (A[2], A[3]): F.door(x, 1.25, 2.75, Y(5.4), None, col=0x7d4c33, kind='panel', leaves=2, light=.22, frame=0x7d4c33, case=.1, cc=W)
    for x in P + [a, b, X(20.75)]:
        big = x in (a, b); y1 = Y(21.9)
        if not big: F.box('plaster', x - .36, x + .36, 0, .1, Y(9.2), y1, W, '')
        else: F.box('plaster', x - .36, x + .36, 0, .22, 3.0, Y(23.5), W, 'b')
        q = .22 if big else .1; face(F, x, Y(20.1), 1.0, 'lion' if not big else 'woman', W, q); face(F, x, Y(10.55), 1.15, 'woman', W, q); drop(_o(F, q), x, Y(10.5), Y(8.0), .42, W); medallion(_o(F, q), x, Y(18.25), .2, W, n=8); curl(_o(F, q), [(x - .22, Y(18.1)), (x, Y(17.85)), (x + .22, Y(18.1))], W, .04, 2); gem(_o(near(F), q), x, Y(16.55), .55, .16, W); drop(_o(F, q), x, Y(14.0), Y(12.4), .3, W); F.box('plaster', x - .44, x + .44, 0, q + .1, Y(21.0), Y(21.2), W, '')
    for s0, s1 in ((0, a - .36), (b + .36, L)):
        F.string(s0, s1, Y(20.95), W, .12, .1); F.mould(s0, s1, Y(21.05), [(0, 0), (.05, .02), (.1, .5), (.5, .92), (.5, 1.12), (.62, 1.2), (.62, 1.34), (0, 1.42)], W); n = round((s1 - s0) / .5)
        for i in range(n): x = s0 + (s1 - s0) * (i + .5) / n; prism(G, x - .1, x + .1, [(.03, Y(21.25)), (.2, Y(21.3)), (.42, Y(21.7)), (.42, Y(21.95)), (.03, Y(21.95))], W)
        F.string(s0, s1, Y(23.3), W, .16, .1); F.string(s0, s1, Y(9.0), W, .16, .12); courses(F, Y(9.95), Y(12.0), .28, C, s0, s1, .06, .09, .1)
    for x in (A[0], A[1], A[2], A[3], A[4], A[5]): leaves(F, x, Y(22.95), 1.9, .5, W)
    for x in P: face(F, x, Y(22.6), .75, 'medusa', W, .05)
    # the middle: the round bay, the arch and its balcony, the lion in the sun
    F.box('brick', g0, g1, 0, .02, Y(21.0), Y(22.6), BL, 'tb'); R = Y(22.75); rosette(F, c, R, [(1.42, .02), (1.42, .1), (1.25, .1)], W, 14); rosette(F, c, R, [(1.25, .06), (.3, .16)], C, 14)
    for i in range(12): t = 2 * math.pi * (i + .5) / 12; gem(_o(G, .08), c + .92 * math.cos(t), R + .92 * math.sin(t), .36, .36, W, .12)
    face(F, c, R - .75, 1.55, 'lion', W, .14, main=True); face(F, c, Y(21.0), .85, 'medusa', W, .06); face(F, c, Y(23.85), 1.05, 'woman', W, .06, main=True); [curl(F, [(c + e * .3, Y(24.0)), (c + e * .9, Y(24.25)), (c + e * 1.2, Y(23.9)), (c + e * .9, Y(23.75))], W, .06, 2) for e in (-1, 1)]
    for x in (a, b): pylon(F, x, .75, 1.25, Y(23.4), Y(24.9), W, .24, .6, None)
    for x in (.45, L - .45): pylon(F, x, .75, 1.15, Y(23.4), Y(24.4), W, .14, .5, None)
    o = F.cut(c, 2.3, Y(18.5), Y(20.1), 'round', 1.1, .3); F.glaze(o, .3, curtain=False); F.bars(o, .3, .24, fr, [(c - .6, .08), (c, .05), (c + .6, .08)], [(Y(19.55), .08)], .08); F.casing(o, .22, W, .12)
    B = oriel(F, c, X(11.25) - X(8.1), Y(9.3), Y(18.35), 1.35, C, 'half', 7); m = B.mid
    for i in (1, 3, 5):
        q = B.f[i]; [q.win(q.L / 2, q.L * .94, Y(y0), Y(y1), (2, 3) if i == 3 else (1, 3), frame=fr, trans=.68, sill=None, curtain=False) for y0, y1 in ((14.8, 17.35), (10.4, 12.9))]; panel(q, .03, q.L - .03, Y(13.7), Y(14.6), W, None, .05, .05, 'leaves')
    for i in (0, 2, 4, 6): face(B.f[i], B.f[i].L / 2, Y(17.0), .55, 'woman', W); drop(B.f[i], B.f[i].L / 2, Y(16.9), Y(15.6), .3, W)
    for y in (17.7, 9.35): B.ring(Y(y), .25, .12, W)
    B.done(foot=1.05, top=.16, corbel=(1.0, .9, .72, .4), cp=.14); face(F, c, Y(8.15), .75, 'woman', W, .5); balcony(F, X(8.1) - .05, X(11.25) + .05, Y(18.52), 1.42, W, h=.85, bow='half', t=.04, gap=.2)
    for d in (-1, 0, 1): F.win(c + d * .98, .74 if d else .84, Y(6.35), Y(8.0) if not d else Y(7.75), (2, 2), 'round' if not d else None, .3, frame=fr, sill=None, curtain=False, case=.08, cc=W)
    F.cut(c, 2.7, 2.7, Y(5.8), None, 0, .5, reveal=C); F.pane(F.o[-1], c - 1.35, c + 1.35, 2.7, Y(5.8), .5, 0x5d666c, 'boards'); gate(F, c, 2.6, 2.7, Y(5.7), .42, 0x3f474d); F.mould(g0 - .1, g1 + .1, Y(5.82), [(0, 0), (.2, .04), (.24, .25), (.24, .36), (0, .42)], W)
    for i in (1, 4): balcony(F, A[i] - 1.25, A[i] + 1.25, Y(9.35), .85, W, brackets=(A[i] - .8, A[i] + .8), bow=.25, h=.95, bh=.6, gap=.15)
    F.zone(0, 3.35, FOOT); F.string(0, L, 3.3, W, .1, .06); F.pipe(L - .12, 2.8, Y(20.8), 0xb9bdbb); F.done(); backing(F, 21.6, .3)


# ---------------------------------------------------------------- 6
def h6():
    C, W, FOOT = 0xeccd99, 0xfbefd4, 0xc3b8a4; L = 23.1; fr = 0x6b5040; c = L / 2; A = (2.4, 5.2, 8.0, 15.1, 17.9, 20.7)
    top = [(0, 22.75), (4.0, 22.75), (4.0, 22.9), (9.45, 22.9), (9.45, 23.3), *arch(9.6, L - 9.6, 23.3, .75, 8), (L - 9.45, 23.3), (L - 9.45, 22.9), (L - 4.0, 22.9), (L - 4.0, 22.75), (L, 22.75)]
    F = front(S, T, (679.4, -843.2), (700.3, -833.3), top, C, seed=6); G = near(F)
    for i, x in enumerate(A):
        F.win(x, 1.05, 17.75, 19.55, frame=fr, trans=.68, sill=0xd8cfbb, case=.12, cc=W, hood=None); F.win(x, 1.05, 13.9, 15.9, frame=fr, trans=.68, sill=0xd8cfbb, case=.12, cc=W); F.win(x, 1.05, 9.8, 11.75, frame=fr, trans=.68, sill=0xd8cfbb, case=.12, cc=W); F.win(x, 1.05, 6.4, 8.35, frame=fr, trans=.68, sill=0xd8cfbb)
        F.win(x, .95, 3.5, 4.5, frame=fr, panes=(2, 1), sill=None, curtain=False); panel(F, x - .62, x + .62, 16.35, 17.5, W, None, .06, .06, 'woman'); panel(F, x - .62, x + .62, 12.45, 13.65, W, None, .06, .06, 'leaves'); face(F, x, 11.85, .6, 'medusa', W, .05); garland(F, x - .7, x + .7, 20.15, .3, W, .08); face(F, x, 8.5, .65, 'lion', W, .06)
    for x in (3.8, 6.6, L - 6.6, L - 3.8): pilaster(F, x, .62, 9.5, 20.3, W, .12, 2, 'woman', .85, 1.8)
    for x in (.55, L - .55): pilaster(F, x, .8, 3.6, 20.3, W, .14, 2, 'helmet', .95, 1.8)
    # the middle bay
    B = oriel(F, c, 3.6, 9.55, 18.05, .95, C, 'poly'); q = B.mid; h = q.L / 2
    for y0, y1 in ((14.1, 16.4), (10.3, 12.6)):
        q.win(h, 1.75, y0, y1, (3, 3), frame=fr, trans=.68, sill=None, curtain=False, case=.12, cc=W); [B.f[e].win(B.f[e].L / 2, .5, y0, y1, (1, 3), frame=fr, sill=None, curtain=False) for e in (0, 2)]
    for y in (13.0, 17.6): B.ring(y, .28, .14, W)
    panel(q, h - 1.0, h + 1.0, 16.6, 17.5, W, None, .05, .05, 'medusa'); [face(q, e, 12.0, .8, 'woman', W) or drop(q, e, 12.0, 10.3, .3, W) for e in (0, q.L)]
    B.done(foot=0, top=.2, cp=.15); [console(F, c + d * 1.45, 9.55, 1.6, .85, W, .34, head=None) for d in (-1, 1)]; balcony(F, c - 1.7, c + 1.7, 18.3, .9, W, h=.85, t=.04)
    F.win(c, 1.1, 18.35, 20.0, (2, 3), 'round', .5, frame=fr, sill=None, case=.14, cc=W); [F.win(c + d * 1.15, .5, 18.35, 19.7, (1, 3), frame=fr, sill=None, curtain=False, case=.08, cc=W) for d in (-1, 1)]
    for x in (c - 2.3, c + 2.3): pilaster(F, x, .7, 8.8, 20.3, W, .18, 2, 'helmet', 1.0, 2.0)
    eave(F, 0, L, 20.45, W, .75, 1.35, every=1.05, bw=.24, bh=.85); F.string(0, L, 9.15, W, .2, .14); F.string(0, L, 5.75, W, .2, .14)
    for x in (.55, c - 2.3, c + 2.3, L - .55): pylon(F, x, .9, .62, 22.4, 23.6, W, .15, .55, 'helmet', 1.1, 1)
    leaves(F, c, 22.75, 3.0, .8, W); face(F, c, 22.4, 1.2, 'medusa', W, .08, main=True); [knob(F, x, -.1, 22.85, .65, W) for x in (4.0, 6.6, L - 6.6, L - 4.0)]
    # the way in
    F.cut(c, 2.6, 2.9, 5.6, None, 0, 1.4, reveal=dim(C, .9)); F.pane(F.o[-1], c - 1.3, c + 1.3, 2.9, 5.6, 1.4, 0x57504a, 'wood'); gate(F, c, 2.6, 2.9, 5.4, 1.2, 0x4e5650); o = F.cut(c, 2.6, 6.1, 7.95, 'seg', .5, .25); F.glaze(o, .25, lit=True, curtain=False); F.bars(o, .25, .19, fr, [(c - .65, .06), (c, .08), (c + .65, .06)], [(7.2, .08)], .08); F.casing(o, .2, W, .1)
    for x in (c - 1.75, c + 1.75): F.box('plaster', x - .3, x + .3, 0, .4, 2.9, 7.9, W, 'b'); face(F, x, 6.9, .9, 'scream', W, .36); drop(_o(F, .4), x, 6.7, 5.0, .4, W)
    courses(F, 3.9, 5.7, .6, C, 0, L, .06, .09); courses(F, 5.98, 8.9, .42, C, 0, c - 2.7, .05, .07); courses(F, 5.98, 8.9, .42, C, c + 2.7, L, .05, .07); F.plinth(.7, FOOT, .1); F.pipe(.12, 2.9, 20.4, 0xb9b2a5); F.done(); backing(F, 21.4, .35)


EIGHT = [(672.2, -878.5), (691.6, -868.9), (679.4, -843.2), (660.0, -852.1)]; SIX = [(691.6, -868.9), (712.2, -859.2), (700.3, -833.3), (679.4, -843.2)]
h8(); h6(); print('body', body(S, T, EIGHT, [((660.0, -852.1), (679.4, -843.2))], 0xe9e8df, down=21.9), body(S, T, SIX, [((679.4, -843.2), (700.3, -833.3))], 0xe6cda0, down=21.8))
if __name__ == '__main__':
    gone(S, M, EIGHT); gone(S, M, SIX); print('main', sum(len(q.p) - 2 for q in k.f), 'fine', sum(len(q.p) - 2 for q in f.f), 'triangles', flush=True)
    if 'draft' not in sys.argv: shaded(k, f, 16); lighter(k, f)
    S.save(dict(main=k, fine=f))
