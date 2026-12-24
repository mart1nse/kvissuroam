"""Elizabetes iela 10b, 10a and 33 (Mikhail Eisenstein, 1901 to 1903): 10b with the blue glazed brick, the peacock and the two giant faces at the sky, its narrow lilac-white neighbour
10a with the great round window, and the long front of 33 over the street with its row of men and women under a white colonnade. Measured on street photographs drawn square on to
their walls and the city's 3D model; the ornament is jugend.py's.

    nice -n 10 /tmp/bv/bin/python tools/riga/blender/elizabetes.py
"""
import sys

from riga import *                                                 # noqa: F401,F403
from jugend import *                                               # noqa: F401,F403
from flatwork import gone, lighter
import parts

parts.hold(0.25)
O_ = (762.0, -684.0); S = Site('elizabetes', O_, 3.9); k, f = Kit(3.9, 3), Kit(3.9, 5); T = S.turn(k, O_, 0, f); _o = outer
FR = 0x4b5a62


# ---------------------------------------------------------------- 10b
def h10b():
    C, W, G1, BL = 0xeeece4, 0xfaf7ee, 0xd3d3ce, 0x7fb4e6; L = 30.36; c = 15.15; P = (1.6, 4.1, 6.7, 9.3, 11.95, 18.35, 20.95, 23.45, 26.0, 28.6); AX = (2.9, 5.45, 8.05, 10.65, 19.6, 22.15, 24.7, 27.3)
    basket = lambda w, h, y, n=14: [(c - w * math.copysign(abs(math.cos(math.pi * i / n)) ** .62, math.cos(math.pi * i / n)), y + h * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    arc = basket(2.12, 1.0, 25.25); top = [(0, 23.45), (12.3, 23.45), (12.3, 25.0), (13.03, 25.0), *arc, (17.27, 25.0), (18.0, 25.0), (18.0, 23.45), (L, 23.45)]
    F = front(S, T, (780.0, -656.3), (757.7, -676.9), top, C, seed=1); near_ = near(F)
    for x in AX:
        F.win(x, 1.1, 18.6, 20.45, (2, 3), frame=FR, sill=None, trans=.7, case=.1, cc=W); F.win(x, 1.1, 14.5, 16.85, (2, 3), frame=FR, sill=W, trans=.66); F.win(x, 1.05, 10.45, 12.95, (2, 3), frame=FR, sill=None, trans=.7)
        if x in (10.65, 19.6): F.door(x, 1.15, 3.9, 6.3, None, col=0x6a4636, kind='glass', leaves=2, frame=0x6a4636, depth=.4); F.win(x, 1.1, 7.9, 8.85, (2, 1), frame=FR, sill=None); face(F, x, 6.5, 1.25, 'medusa', W, .12, main=True); F.mould(x - .95, x + .95, 6.35, [(0, 0), (.2, .06), (.26, .18), (0, .26)], W); ring(F, x, 8.85, 1.0, .2, W, .14, 9, a0=.5, a1=math.pi - .5); face(F, x, 8.95, .7, 'woman', W, .1)
        else: F.win(x, 1.1, 6.8, 8.95, (2, 3), frame=FR, sill=None, trans=.7); F.win(x, 1.45, 4.1, 5.45, (2, 2), frame=0x3f474c, sill=None, curtain=False); face(F, x, 9.0, .7, 'lion', W, .08)
        U = Polygon([(x - 1.0, 17.05), (x - 1.0, 14.6), *[(x - 1.0 * math.cos(math.pi * i / 10), 14.6 - 1.05 * math.sin(math.pi * i / 10)) for i in range(1, 10)], (x + 1.0, 14.6), (x + 1.0, 17.05)]); plate(F, 'brick', U.difference(rect(x - .56, 14.42, x + .56, 16.9)), 0, .025, BL); ring(F, x, 14.0, .4, .12, W, .09, 10); face(F, x, 13.72, .55, 'woman', W, .06); F.mould(x - .7, x + .7, 16.95, [(0, 0), (.1, .04), (.16, .14), (0, .22)], W)
        [near_.box('plaster', x + e * .45 - .06, x + e * .45 + .06, 0, .08, 13.4, 13.75, W, '') for e in (-1, 1)]
    for a, b in ((0.95, 11.95), (18.35, L - .95)): F.zone(18.5, 20.75, BL, 'brick', a, b)
    for i, x in enumerate(P):
        F.box('plaster', x - .21, x + .21, 0, .2, 20.0, 21.95, W, 'b'); face(_o(F, .2), x, 20.75, .85, 'helmet' if i % 2 else 'woman', W); F.box('plaster', x - .14, x + .14, 0, .14, 19.2, 20.0, W, 'b'); drop(_o(F, .14), x, 20.6, 19.3, .24, W); F.box('plaster', x - .2, x + .2, 0, .1, 13.2, 17.3, W, 'b'); face(_o(F, .1), x, 16.6, .75, 'woman', W, .02); drop(_o(F, .1), x, 16.5, 14.6, .35, W); ring(_o(F, .1), x, 17.3, .24, .08, W, .05, 8); F.box('plaster', x - .3, x + .3, -.35, .32, 23.4, 24.0, W, ''); F.mould(x - .36, x + .36, 23.95, [(-.4, 0), (.38, .04), (.38, .14), (-.4, .2)], W); knob(F, x, 0, 24.1, .42, W)
    for a, b in ((0, 13.2), (17.1, L)): F.mould(a, b, 17.55, [(0, 0), (.16, .05), (.28, .3), (.4, .36), (.4, .5), (.2, .62), (.2, .9), (0, .95)], W, ends=False); F.string(a, b, 9.95, W, .3, .22); F.string(a, b, 13.1, W, .2, .12); F.string(a, b, 6.45, G1, .22, .16)
    for a, b in ((0, 12.9), (17.4, L)): F.mould(a, b, 21.95, [(0, 0), (.3, .06), (.62, .25), (.72, .4), (.72, .55), (0, .75)], W, ends=False); n = int((b - a) / .42); [near_.box('plaster', a + (b - a) * (i + .5) / n - .12, a + (b - a) * (i + .5) / n + .12, 0, .3, 21.45, 21.95, W, 't') for i in range(n)]; F.string(a, b, 23.3, W, .2, .14); [leaves(F, x, 22.98, 1.6, .45, W) for x in AX if a < x < b]
    # the ends: pylons with great heads
    for x, e in ((.5, -1), (L - .5, 1)): pilaster(F, x, .9, 10.2, 22.0, W, .16, 1, 'woman', 1.2, 2.2); F.box('plaster', x - .5, x + .5, -.4, .5, 23.4, 25.2, W, ''); face(F, x, 23.6, 1.5, 'helmet', W, .5, main=True); courses(F, 4.2, 9.8, .47, W, x - .5, x + .5, .24, .14)
    # the two broad piers by the bay, masks at their feet
    for x in (12.72, 17.58):
        pilaster(F, x, 1.2, 10.0, 21.9, W, .2, 2, 'medusa', 1.35, 2.6); face(F, x, 8.35, 1.5, 'scream', W, .2, main=True); face(F, x, 21.2, .8, 'woman', W, .2); F.box('plaster', x - .6, x + .6, 0, .2, 4.0, 8.3, G1, 'b'); courses(_o(F, .2), 4.2, 8.2, .47, W, x - .6, x + .6, .12, .14); ring(_o(F, .2), x, 14.6, .45, .13, W, .08, 10); leaves(_o(F, .2), x, 12.2, 1.0, 1.0, W)
    # the bay: three sides from the arch to the balcony under the gable
    B = oriel(F, c, 3.5, 9.7, 18.3, 1.25, C, 'poly'); q = B.mid
    for q_, w in ((B.f[0], .6), (q, 1.05), (B.f[2], .6)): [q_.win(q_.L / 2, w, y0, y1, (2 if w > 1 else 1, 3), frame=FR, sill=None, trans=.68, curtain=False) for y0, y1 in ((15.1, 17.4), (10.7, 13.4))]; courses(q_, 10.4, 13.3, .3, G1, p=.07, joint=.1, dark=.8); face(q_, q_.L / 2, 14.1, .85, 'woman' if q_ is q else 'lion', W); [drop(q_, x, 17.6, 15.2, .28, W) for x in (.12, q_.L - .12)]; [ring(near(q_), x, 17.5, .22, .08, W, .06, 8) for x in (.14, q_.L - .14)]
    B.ring(9.85, .3, .1, W); B.ring(13.5, .25, .12, W); B.ring(17.7, .3, .2, W); B.ring(18.0, .35, .42, W); B.done(foot=0, top=0); round_(F, c, 0, [(.9, 8.9), (1.35, 9.2), (1.6, 9.45), (1.85, 9.85)], W, 0, 180, 6)
    slab(F, grown(path(c - 1.75, c + 1.75, 1.25, 'poly'), .45), 18.3, 18.5, W); railing(F, grown(path(c - 1.75, c + 1.75, 1.25, 'poly'), .3), 18.5, .8, W)
    F.cut(c, 2.9, 18.45, 20.55, 'round', 1.1, .5, reveal=W); o_ = F.o[-1]; F.pane(o_, c - 1.45, c + 1.45, 18.45, 20.55, .5, 0x6f7f8d, 'glass'); [F.box('plaster', x - .15, x + .15, -.5, -.2, 18.45, 20.5, W, '') for x in (c - .62, c + .62)]; F.box('paint', c - 1.4, c + 1.4, -.5, -.42, 19.7, 19.78, FR, ''); [F.box('paint', c + x - .03, c + x + .03, -.5, -.42, 18.5, 20.4, FR, '') for x in (-1.05, 0, 1.05)]
    ring(F, c, 19.45, 1.82, .37, W, .16, 16, a0=0, a1=math.pi); [near_.box('plaster', c + e * 1.63 - .18, c + e * 1.63 + .18, 0, .15, 18.55 + i * .3, 18.55 + i * .3 + .2, W, '') for e in (-1, 1) for i in range(4)]
    for i in range(9): a = math.pi * (i + .5) / 9; near_.quad('plaster', [(c + r_ * math.cos(a + g), .175, 19.45 + r_ * math.sin(a + g)) for r_, g in ((1.42, -.07), (1.85, -.07), (1.85, .07), (1.42, .07))], dim(W, .78), F.dirs()[0])
    # the gable: a blue field with three rings, a shell between two giant heads that look away, blue again under the flat arch, a mask with a crown of leaves on top
    fan = arch(c - 2.12, c + 2.12, 23.2, .42, 10); plate(F, 'brick', Polygon([(13.35, 20.6), (13.35, 21.9), (13.6, 22.1), (13.6, 22.72), (13.05, 22.8), *[(x, y - .02) for x, y in fan], (17.25, 22.8), (16.7, 22.72), (16.7, 22.1), (16.95, 21.9), (16.95, 20.6), (c + 1.5, 20.6), (c, 21.3), (c - 1.5, 20.6)]).difference(disc(c, 19.45, 1.84, 20)), 0, .03, BL)
    for (a, ya), (b, yb) in zip(fan, fan[1:]): F.slope('plaster', a, ya, b, yb, .42, .16, W, 0); F.slope('plaster', a, ya - .14, b, yb - .14, .22, .12, dim(W, .82), 0)
    for x, y, r in ((c, 22.95, .46), (c - 1.02, 21.75, .3), (c + 1.02, 21.75, .3)): ring(F, x, y, r, .13, W, .13, 12, sy=.8 if x == c else 1); [near_.box('plaster', x - a, x + a, 0, .1, y - b, y + b, W, '') for a, b in ((r * 1.45, .05), (.05, r * (.7 if x == c else 1.3)))]
    garland(F, c - .75, c, 21.45, .12, W, .05, 4); garland(F, c, c + .75, 21.45, .12, W, .05, 4); face(F, c, 21.1, .55, 'woman', W, .1)
    n = 28; H = lambda r_, i: (c - 1.98 * r_ * math.cos(math.pi * i / n), .05 + .34 * r_ ** 2 - (.055 * r_ if i % 2 else 0), (23.62 + 1.42 * r_ * math.sin(math.pi * i / n) if 0 < i < n else 23.56) - .3 * (r_ * math.cos(math.pi * i / n)) ** 2)
    for r0, r1 in ((.12, .55), (.55, 1.0)):
        for i in range(n): m_ = math.pi * (i + .5) / n; F.quad('plaster', [H(r0, i), H(r0, i + 1), H(r1, i + 1), H(r1, i)], dim(W, .82 if i % 2 else .96), (F.n[0] + F.d[0] * (.5 if i % 2 else -.5) * math.sin(m_), F.n[1] + F.d[1] * (.5 if i % 2 else -.5) * math.sin(m_), -.35 * math.sin(m_)))
    rim = [H(1.0, i) for i in range(0, n + 1, 2)]; [F.slope('plaster', a[0], a[2], b[0], b[2], .46, .15, W, 0) for a, b in zip(rim, rim[1:])]; [gem(near_, c - 1.8 * math.cos(math.pi * i / 14), 23.6 + 1.3 * math.sin(math.pi * i / 14) - .25 * math.cos(math.pi * i / 14) ** 2, .17, .17, W, .12, 'plaster', .34) for i in range(1, 14)]
    for e in (-1, 1): curl(F, [(c + e * .04, 23.75), (c + e * .12, 24.2), (c + e * .5, 24.42), (c + e * .74, 24.2), (c + e * .6, 23.98), (c + e * .42, 24.1)], W, .16, 3, .2)     # the peacock's breast and feathers
    curl(F, [(c, 23.7), (c - .05, 24.1), (c + .06, 24.4), (c - .06, 24.6)], W, .11, 2, .24)
    plate(F, 'brick', Polygon([*basket(1.85, .84, 25.25)]).union(rect(c - 1.85, 24.3, c + 1.85, 25.26)).difference(Polygon([(x, y) for x, _, y in rim] + [(c, 23)]).buffer(.05)), 0, .03, BL)
    for (a, ya), (b, yb) in zip(arc, arc[1:]): F.slope('plaster', a, ya, b, yb, .3, .26, W, -.5)
    for e in (-1, 1): gem(F, c + e * .3, 26.75, .42, .75, W, .2, 'plaster', .2); gem(F, c + e * .5, 26.35, .4, .5, W, .16, 'plaster', .2); curl(F, [(c + e * .45, 25.45), (c + e * .75, 25.3), (c + e * .95, 25.5), (c + e * .8, 25.7)], W, .14, 2, .15)
    gem(F, c, 27.0, .5, .85, W, .22, 'plaster', .22); face(F, c, 25.3, 1.35, 'woman', W, .16, main=True); fill(F, 'plaster', Polygon([(c - .7, 26.2), (c - .3, 27.0), (c, 27.4), (c + .3, 27.0), (c + .7, 26.2)]), .18, W, 0)
    for e, x in ((-1, 12.42), (1, 17.88)):
        F.box('plaster', x - .42, x + .42, -.5, .55, 22.4, 22.95, W, ''); colossus(F, x, .1, 22.95, 2.75, W, turn=e * 58)
    # the arch to the yard, the balcony
    F.cut(c, 3.0, 3.8, 8.05, 'round', 1.45, 1.0, reveal=G1); F.pane(F.o[-1], c - 1.5, c + 1.5, 3.8, 8.05, 1.0, 0x3b4349, 'wood'); gate(F, c, 2.9, 3.9, 7.0, .85, 0x2f3538); ring(F, c, 6.6, 1.95, .45, W, .2, 14, a0=0, a1=math.pi); face(F, c, 8.2, .9, 'horned', W, .2)
    balcony(F, 21.1, 26.4, 9.95, .85, W, brackets=(21.4, 23.45, 26.1), h=.8, bh=1.0)
    # the grooved foot, the bands of the first floor
    courses(F, 3.9, 9.9, .47, G1, 0, L, .13, .13, .1, dark=.82); courses(F, 10.3, 13.0, .3, G1, .95, L - .95, .08, .1, .1, dark=.8)
    F.zone(3.0, 3.95, 0x9fa2a0); F.pipe(.1, 4, 21.5, 0xc4c6c2); F.done(); backing(F, 23.3, .6); fill(F, 'plaster', Polygon([(11.95, 23.4), *[p for p in top if p[1] > 24], (18.35, 23.4)]), -.6, C, 0, (-F.n[0], -F.n[1], 0))


# ---------------------------------------------------------------- 10a
def h10a():
    C, W, G1 = 0xefebe6, 0xfbf8f2, 0xd2cfcc; L = 12.63; top = [(0, 24.35), (.9, 24.5), *arch(1.0, 2.9, 24.5, .35, 6), (3.0, 24.4), (3.85, 24.2), *[p for a in (4.2, 6.55, 8.7, 10.6) for p in arch(a, a + 1.5, 24.15, .3, 5)], (L, 24.2)]
    F = front(S, T, (757.7, -676.9), (748.4, -685.4), top, C, seed=2); G = near(F)
    for y0, y1 in ((8.8, 10.9), (12.5, 14.7), (16.2, 18.2)):
        F.win(2.0, 1.4, y0, y1, (4, 3), frame=FR, sill=W, trans=.64, case=.1, cc=W); face(F, 2.0, y1 + .25, .8, 'medusa', W, .05)
        for x in (4.7, 6.9, 9.1, 11.3): F.win(x, .95, y0 - .1 if y0 < 10 else y0 + .1, y1 - .1 if y0 < 10 else y1, (2, 3), frame=FR, sill=W, trans=.64, case=.12, cc=W); leaves(F, x, y1 + .5, 1.2, .5, W); near(F).mould(x - .65, x + .65, y1 + .15, [(0, 0), (.1, .04), (.16, .12), (0, .2)], W)
    for x in (1.6, 2.45): F.win(x, .6, 20.0, 21.9, (1, 3), frame=FR, sill=W, trans=.6)
    for x in (4.7, 11.25): F.win(x, .95, 19.95, 21.85, (2, 3), 'round', .46, frame=FR, sill=W, case=.16, cc=W)
    A = ellipse(7.95, 20.55, 1.65, 1.35, 20).intersection(rect(6, 20.0, 10, 22.2)); odd(F, A, .35, [(7.3, 19.9, 7.3, 22), (8.6, 19.9, 8.6, 22), (6.3, 21.15, 9.6, 21.15)], W); plate(F, 'plaster', A.buffer(.2).difference(A), 0, .1, W); face(F, 7.95, 21.95, 1.1, 'medusa', W, .12, main=True)
    balcony(F, 7.2, 8.7, 19.45, .75, W, bow='half', h=.75); balcony(F, .75, 3.3, 15.95, .85, W, brackets=(1.0, 3.05), h=.85, bh=1.0); balcony(F, 5.75, 10.5, 12.0, .85, W, brackets=(5.95, 8.1, 10.3), h=.85, bh=1.4)
    for x in (5.8, 8.0, 10.2): F.box('plaster', x - .14, x + .14, 0, .08, 12.9, 18.9, W, ''); face(F, x, 17.8, .8, 'woman', W, .08); ring(F, x, 16.35, .2, .08, W, .1, 8); [drop(F, x, 17.7, 16.7, .2, W)]
    for x in (.28, 3.6): pilaster(F, x, .45, 8.7, 23.2, W, .1, 1, 'woman', .85, 1.6); face(F, x, 21.8, .7, 'helmet', W, .1); ring(F, x, 21.05, .22, .08, W, .12, 8)
    for x in (1.0, 3.0): face(F, x, 11.5, .7, 'lion', W, .05); drop(F, x, 11.5, 10.6, .3, W)
    for x in (5.75, 10.25): face(F, x, 21.6, .8, 'woman', W, .05)
    panel(F, 1.2, 2.8, 18.5, 19.6, W, W, .05); F.mould(3.9, L, 18.95, [(0, 0), (.14, .04), (.26, .22), (.34, .28), (.34, .42), (0, .5)], W, ends=False); F.string(0, L, 8.2, W, .3, .24); F.string(0, L, 22.3, W, .14, .08); F.mould(0, L, 22.5, [(0, 0), (.12, .1), (.3, .55), (.95, 1.1), (1.0, 1.2), (1.0, 1.4), (0, 1.55)], C); F.box('plaster', 0, 3.9, 0, 1.12, 23.6, 24.0, W, '')
    for x in (.12, 1.8, 3.45): urn(F, x, -.25, 24.3, 1.25, W)
    for x in (4.05, 5.3, 6.15, 7.5, 8.35, 9.7, 10.5, 11.95): knob(F, x, -.2, 24.15, .75, W)
    F.cut(2.1, 2.45, 3.8, 7.05, None, 0, 2.2, reveal=0xb9b4b6); F.pane(F.o[-1], .88, 3.33, 3.8, 7.05, 2.2, 0x4a4a4e, 'plaster'); gate(F, 2.1, 2.4, 3.9, 7.0, 1.6, 0x2f3538); F.win(8.1, 3.1, 4.5, 7.15, (3, 1), frame=0x3a3f42, sill=0xb9b4b6, curtain=False)
    for x in (5.05, 11.15): F.door(x, 1.0, 3.95, 7.1, None, col=0x3f3a38, kind='glass', leaves=1, light=.25, frame=0x3f3a38, depth=.35)
    courses(F, 3.95, 8.1, .3, G1, 0, L, .08, .1, .12, dark=.8); F.done(); backing(F, 24.0, .5)


# ---------------------------------------------------------------- 33
def h33():
    C, W, FOOT = 0xe4c79e, 0xfcf2de, 0xc8ab84; L = 38.86; c = 19.4; AX = (6.6, 9.3, 12.0, 15.8, 19.4, 23.1, 26.9, 29.6, 32.3); EN = (2.4, L - 2.45); ST = (13.75, 17.6, 21.25, 25.1)
    F = front(S, T, (744.6, -717.0), (773.3, -690.8), 26.3, C, seed=3); G = near(F)
    for x in AX + EN:
        F.win(x, 1.1, 10.6, 13.0, (2, 3), frame=FR, sill=W, trans=.7, case=.12, cc=W); F.win(x, 1.25, 14.75, 17.1, (2, 3), 'round', .6, frame=FR, sill=None, case=.18, cc=W); face(F, x, 13.25, .85, 'lion' if x in EN else 'woman', W, .06); face(F, x, 17.15, .75, 'medusa', W, .08); F.win(x, 1.0, 24.4, 25.4, (2, 2), frame=FR, sill=None, curtain=False, case=.08, cc=W)
        if x in EN: [F.win(x + e * .52, .62, 19.0, 21.3, (1, 3), 'round', .3, frame=FR, sill=None, case=.1, cc=W) for e in (-1, 1)]; ring(F, x, 21.0, 1.15, .22, W, .14, 10, a0=0, a1=math.pi); face(F, x, 21.4, .75, 'woman', W, .06)
        else: F.win(x, 1.1, 19.1, 21.0, (2, 3), frame=FR, sill=W, trans=.68, case=.14, cc=W); F.mould(x - .75, x + .75, 21.15, [(0, 0), (.1, .04), (.18, .14), (0, .24)], W); leaves(F, x, 21.7, 1.3, .4, W)
        if x != c: F.win(x, 1.25, 7.7, 8.55, (2, 1), 'round', .55, frame=FR, sill=None, curtain=False); ring(F, x, 8.0, .95, .3, W, .1, 9, a0=0, a1=math.pi); face(F, x, 8.75, .9, 'lion', W, .1)
    for a, b in ((5.0, 7.4), (10.6, 12.9), (14.5, 16.7), (22.0, 24.3), (26.0, 28.2), (35.1, 37.3)): F.win((a + b) / 2, b - a, 4.35, 6.3, (2, 1), frame=0x3f4346, sill=FOOT, curtain=False)
    F.win(2.4, 1.6, 4.35, 6.3, (2, 1), frame=0x3f4346, sill=FOOT, curtain=False)
    for x in (29.6, 32.4): F.door(x, 1.0, 3.75, 6.3, None, col=0x57453a, kind='glass', leaves=2, frame=0x57453a, depth=.3)
    F.door(c, 1.5, 3.8, 7.1, None, col=0x5d4638, kind='panel', leaves=2, light=.25, frame=0x5d4638, depth=.45)
    courses(F, 3.9, 7.4, .55, C, 0, L, .07, .07, .09, dark=.86); courses(F, 7.7, 9.6, .5, C, 0, L, .06, .07, .1, dark=.86); courses(F, 10.5, 13.9, .42, C, 0, L, .05, .07, .1, dark=.84); courses(F, 18.4, 21.8, .4, C, 4.7, L - 4.7, .03, .05, .12, dark=.9)
    # the portal under its bow, the horned head
    for e in (-1, 1): F.box('plaster', c + e * 1.12 - .24, c + e * 1.12 + .24, 0, .32, 3.8, 7.5, W, 'b'); face(F, c + e * 1.12, 6.4, .8, 'woman', W, .32)
    F.mould(c - 1.5, c + 1.5, 7.45, [(0, 0), (.4, .06), (.5, .2), (.6, .3), (.6, .42), (0, .5)], W); plate(F, 'plaster', Polygon([(c - 1.5, 7.9), *arch(c - 1.5, c + 1.5, 7.95, 1.1, 8), (c + 1.5, 7.9)]), 0, .3, W); ring(F, c, 7.6, 1.72, .22, W, .5, 12, a0=.3, a1=math.pi - .3, sy=.95); face(F, c, 8.1, 1.6, 'horned', W, .3, main=True)
    # the men and women, the white columns over them
    for i, x in enumerate(ST):
        console(F, x, 10.35, .9, .4, W, .8); (half_man(F, x, .3, 10.4, 3.7, W), face(F, x, 12.85, .55, 'woman', W, .62)) if i in (1, 2) else woman(F, x, .32, 10.4, 3.3, W, 0); F.box('plaster', x - .5, x + .5, 0, .12, 10.4, 14.0, W, 'b'); F.box('plaster', x - .5, x + .5, 0, .75, 13.75, 14.15, W, '')
        p = F.P(x, .5, 0); k.lathe('plaster', p[0], p[1], [(.5, 14.6), (.5, 14.9), (.38, 15.05), (.4, 17.5), (.32, 20.9), (.4, 21.05), (.52, 21.6), (.52, 21.9)], W, 10); F.box('plaster', x - .55, x + .55, 0, 1.0, 21.75, 22.1, W, ''); face(F, x, 20.9, .8, 'woman', W, .85)
    for x in (4.7, 34.15, .45, L - .45): pilaster(F, x, .8, 14.7, 21.9, W, .16, 1, 'woman', 1.0, 1.8); console(F, x, 14.1, 1.9, .5, W, .6, head='lion'); medallion(F, x, 9.1, .5, W, n=10, p=.1)
    for x in (8.0, 10.65, 28.25, 30.95): pilaster(F, x, .4, 14.7, 21.9, W, .1, 1, 'helmet', .7, 1.2); console(F, x, 14.1, 1.4, .4, W, .4, head='woman')
    # the balconies
    balcony(F, 6.5, 10.6, 9.95, 1.0, W, brackets=(6.9, 8.0, 10.2), h=.9, bh=1.1); balcony(F, c - 1.5, c + 1.5, 9.95, .9, W, h=.9); balcony(F, 28.1, 31.9, 9.95, 1.0, W, brackets=(28.5, 30.9, 31.5), h=.9, bh=1.1); F.string(0, L, 9.75, W, .32, .24); F.string(0, L, 7.45, W, .2, .1)
    F.mould(0, L, 14.05, [(0, 0), (.2, .05), (.36, .25), (.5, .32), (.5, .46), (0, .6)], W, ends=False); balcony(F, 5.1, 33.8, 14.5, .95, W, bow=0, h=.85, t=.25)
    for x in EN: balcony(F, x - 1.25, x + 1.25, 14.55, .9, W, bow=.3, h=.85); balcony(F, x - 1.1, x + 1.1, 18.75, .8, W, bow=.35, h=.8, brackets=(x - .7, x + .7), bh=.7)
    balcony(F, 28.4, 30.8, 18.7, .8, W, bow=.3, h=.8); balcony(F, 8.1, 10.5, 18.7, .8, W, bow=.3, h=.8); F.string(0, L, 18.15, W, .2, .12)
    eave(F, 0, L, 22.05, W, .95, 1.75, every=.72, bw=.2, bh=.8); F.mould(0, L, 25.7, [(0, 0), (.1, .04), (.3, .4), (.42, .46), (.42, .62), (0, .75)], W); n = 60; [G.box('plaster', L * (i + .5) / n - .1, L * (i + .5) / n + .1, 0, .24, 25.75, 26.0, W, 't') for i in range(n)]
    for x in (.6, 4.6, 34.2, L - .6): urn(F, x, -.3, 26.3, 1.3, W)
    N = F.dirs()[0]
    for m, w, h in ((c, 5.4, 2.6), (2.45, 3.2, 1.7), (L - 2.45, 3.2, 1.7)):
        Z = Polygon([(m - w / 2, 26.25), (m - w / 2, 26.25 + h * .3), *[(m - w * .36 * math.cos(math.pi * i / 8), 26.25 + h * .42 + h * .5 * math.sin(math.pi * i / 8)) for i in range(9)], (m + w / 2, 26.25 + h * .3), (m + w / 2, 26.25)]); fill(F, 'plaster', Z, 0, C); fill(F, 'plaster', Z, -.6, C, 0, (-N[0], -N[1], 0)); rim(F, 'plaster', Z, -.6, 0, W); face(F, m, 26.4, h * .68, 'medusa', W, .04, main=True); ring(F, m, 26.25 + h * .42, w * .36, .14, W, .1, 10, a0=0, a1=math.pi, sy=h * .5 / (w * .36)); [curl(F, [(m + e * w * .48, 26.3), (m + e * w * .7, 26.35), (m + e * w * .62, 26.8), (m + e * w * .5, 26.95)], W, .1, 2, .2) for e in (-1, 1)]
    F.plinth(.5, FOOT, .1); F.pipe(4.0, 3.9, 21.9, 0xd3c8b4); F.pipe(L - 4.0, 3.9, 21.9, 0xd3c8b4); F.done(); backing(F, 25.9, .5)


H10B = [(780.5, -656.0), (757.7, -677.3), (736, -650), (756, -630), (770, -645)]; H10A = [(757.7, -677.2), (748.4, -685.7), (738.5, -676), (748.5, -667)]; H33 = [(744.3, -717.0), (773.6, -690.5), (791.9, -711.4), (770, -735), (762, -733)]
B10, A10, N33 = [((780.0, -656.3), (757.7, -676.9))], [((757.7, -676.9), (748.4, -685.4))], [((744.6, -717.0), (773.3, -690.8))]
h10b(); h10a(); h33(); TIN_ = 0x8f979b
print('body', body(S, T, H10B, B10, 0xe4e2da, TIN_, down=under(B10, 22.9, .5), near_=2.2), body(S, T, H10A, A10, 0xdfd9dc, TIN_, down=under(A10, 23.8, .5), near_=2.2), body(S, T, H33, N33, 0xdcc09a, TIN_, down=under(N33, 25.6, .5), near_=2.2))
if __name__ == '__main__':
    gone(S, M, H10B); gone(S, M, H10A); gone(S, M, H33); print('main', sum(len(q.p) - 2 for q in k.f), 'fine', sum(len(q.p) - 2 for q in f.f), 'triangles', flush=True)
    if 'draft' not in sys.argv: shaded(k, f, 14); lighter(k, f)
    S.save(dict(main=k, fine=f))
