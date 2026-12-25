"""Alberta iela 12, on the corner of Strelnieku iela (Konstantins Peksens with Eizens Laube, 1903; the Art Nouveau museum's house): cream plaster over grey, the scrolled gables on both
streets, the half-timbered attics, the round corner with its flaring stone balconies and the red spire with a lantern over all. Measured on street photographs drawn square on to
its walls and the city's 3D model (whose steps in and out along both streets are kept); the ornament is jugend.py's.

    nice -n 10 /tmp/bv/bin/python tools/riga/blender/alberta3.py
"""
import sys

from riga import *                                                 # noqa: F401,F403
from jugend import *                                               # noqa: F401,F403
from jugend import _bar, _norm
from flatwork import gone, lighter
import parts

parts.hold(0.18)
O_ = (602.0, -890.0); S = Site('alberta3', O_, 2.5); k, f = Kit(2.5, 3), Kit(2.5, 5); T = S.turn(k, O_, 0, f); _o = outer
C, W, GR, FOOT, TILE, TI = 0xf0da93, 0xfbeec0, 0xb4b6b4, 0x8d9092, 0xb0573f, 0x5f6d6e; FR = 0x4f6a70
ROWS = ((5.2, 7.6), (10.0, 12.3), (14.5, 16.9), (19.2, 21.5))


def hood(F, x, w, y, big=False):                                    # the little roof over a window, some with leaves on it
    F.mould(x - w / 2 - .22, x + w / 2 + .22, y, [(0, 0), (.1, .04), (.2, .14), (.2, .2), (0, .3)], W)
    if big: leaves(F, x, y + .75, w * 1.05, .8, W); F.mould(x - w / 2 - .5, x + w / 2 + .5, y + .1, [(0, 0), (.2, .06), (.34, .2), (.34, .28), (0, .4)], W)


def axis(F, x, w=1.15, rows=(0, 1, 2, 3), n=2, big=()):              # a row of windows up the wall
    for i in rows:
        y0, y1 = ROWS[i]; o = dict(frame=FR, trans=.68, sill=W if i else 0x9a9c98, curtain=i > 0); g = (n if w < 2 else 6, 3)
        if i == 3: F.win(x, w, y0, y1, g, 'flat' if False else 'round', .32, **{**o, 'trans': None}); ring(F, x, y1 - .5, .1, .02, W) if False else None; prism(F, x - w / 2 - .12, x + w / 2 + .12, [(0, y1 + .06), (.14, y1 + .12), (.16, y1 + .24), (0, y1 + .34)], W)
        elif i == 0: F.win(x, w, y0, y1, g, case=.0, **o); [F.box('plaster', a, b, 0, .07, c, d, W, '') for a, b, c, d in ((x - w / 2 - .45, x + w / 2 + .45, y1, y1 + .42), (x - w / 2 - .45, x - w / 2, y1 - .9, y1), (x + w / 2, x + w / 2 + .45, y1 - .9, y1))]
        else: F.win(x, w, y0, y1, g, **o); hood(F, x, w, y1 + .12, i in big)


def low(F, s0, s1, y=9.8, holes=(), door=None):                                 # the grey plaster in its courses, the dark foot with its small windows
    courses(F, 4.3, y, .62, GR, s0, s1, .05, .05, .06, dark=.9); F.zone(1.5, 4.1, FOOT, None, s0, s1); [F.mould(a, b, 4.05, [(0, 0), (.1, .0), (.1, .12), (0, .22)], dim(FOOT, 1.1), ends=False) for a, b in ([(s0, s1)] if door is None else [(s0, door[0]), (door[1], s1)])]
    for x in holes: F.win(x, .95, 2.85, 3.3, (3, 1), 'round', .2, frame=0x5a5f60, sill=None, curtain=False)


def attic(F, s0, s1, wins, y0=24.05, y1=27.05):                     # the half-timbered storey under its dark eaves
    F.zone(y0, y1 + .3, 0xf5e8c2, 'plaster', s0, s1); b = lambda a, c, p, q, o=.09: F.box('wood', a, c, 0, o, p, q, TI, '')
    b(s0, s1, y0, y0 + .16); b(s0, s1, y1 - .16, y1 + .02); b(s0, s1, y0 + .6, y0 + .7, .07); E = [s0 + .08, *[v for x in wins for v in (x - .72, x + .72)], s1 - .08]
    for x in wins: F.win(x, 1.2, y0 + .28, y1 - .28, (2, 3), frame=TI, sill=None, curtain=False); [b(x + e * .7 - .08, x + e * .7 + .08, y0, y1) for e in (-1, 1)]
    for a, c in zip(E[::2], E[1::2]):
        if c - a < .5: continue
        m = (a + c) / 2; h = (c - a) / 2 - .06
        for e in (-1, 1): curl(F, [(m + e * h, y0 + .1), (m + e * h * .85, y0 + 1.1), (m + e * h * .3, y0 + 1.7), (m + e * h * .1, y1 - .1)], TI, .06, 2, .13) if h > .4 else None
        if h > .7: b(m - .06, m + .06, y0, y1)
    n = max(2, int((s1 - s0) / .8))
    for i in range(n + 1): x = s0 + .1 + (s1 - s0 - .2) * i / n; near(F).box('wood', x - .07, x + .07, 0, .75, y1 + .02, y1 + .2, TI, '')
    F.quad('pantiles', [(s0, .9, y1 + .12), (s1, .9, y1 + .12), (s1, -4.6, y1 + 1.9), (s0, -4.6, y1 + 1.9)], TILE, (F.n[0] * .32, F.n[1] * .32, 1)); [F.quad('plaster', [(x, -.3, y0 - 1), (x, -4.6, y0 - 1), (x, -4.6, y1 + 1.86), (x, -.3, y1 + .5)], 0xe9dbb4, (F.d[0] * g, F.d[1] * g, 0)) for x, g in ((s0, -1), (s1, 1))]; F.quad('plaster', [(s0, -4.6, y0 - 1), (s1, -4.6, y0 - 1), (s1, -4.6, y1 + 1.88), (s0, -4.6, y1 + 1.88)], 0xe9dbb4, (-F.n[0], -F.n[1], 0)); F.box('wood', s0, s1, .82, .92, y1 + .0, y1 + .16, TI, 't'); F.quad('wood', [(s0, .9, y1 + .1), (s0, 0, y1 + .3), (s1, 0, y1 + .3), (s1, .9, y1 + .1)], TI, (0, 0, -1))


def frieze(F, s0, s1, y=22.35):                                      # the band of leaves under the cornice
    F.mould(s0, s1, y - .1, [(0, 0), (.07, .03), (.07, .1), (0, .12)], W, ends=False); near(F).box('plaster', s0, s1, 0, .03, y, y + .75, W, ''); n = max(2, int((s1 - s0) / 1.0))
    for i in range(n): leaves(F, s0 + (s1 - s0) * (i + .5) / n, y + .38, (s1 - s0) / n * .92, .6, W)
    F.mould(s0, s1, y + .75, [(0, 0), (.1, .03), (.2, .25), (.55, .5), (.55, .72), (.7, .85), (.7, 1.0), (0, 1.1)], W, ends=False)


def cap(F, m, w, y, d=.9):                                           # the slab on a gable, its roll and its figure
    F.mould(m - w / 2, m + w / 2, y, [(-.1, 0), (.18, .1), (.3, .32), (.42, .4), (.42, .58), (-d, .66)], W); fill(F, 'plaster', Polygon([(m - w / 2, y), (m + w / 2, y), (m + w / 2, y + .58), (m - w / 2, y + .58)]), -d, W, 0, (-F.n[0], -F.n[1], 0))
    leaves(_o(F, .1), m, y + .95, w * .8, .7, W); finial(F, m, -.2, y + .62, 1.5, W, 'helmet')


def gable(F, s0, s1, m, top, y=24.0, back=6.0):
    """A scrolled gable over the front from s0 to s1: its outline is mirrored about m; top: the height of its slab."""
    h = (s1 - s0) / 2; k_ = (top - y) / 7.2; P = [(h, 0), (h * .98, .9), (h * .9, 1.9), (h * .76, 2.75), (h * .60, 3.35), (h * .60, 3.9), (h * .42, 4.5), (h * .29, 5.4), (h * .25, 6.3), (h * .25, 7.2)]
    G = [(m - a, y + b * k_) for a, b in P]; Z = [*G, *[(2 * m - a, b) for a, b in reversed(G)]]; N = F.dirs()[0]
    for (a, ya), (b, yb) in zip(Z, Z[1:]):                          # its thickness, and the white band that runs along its edge
        if abs(yb - ya) + abs(b - a) < .02: continue
        F.slope('plaster', a, ya, b, yb, .16, .16, W, -.6)
    for e in (-1, 1): curl(F, [(m + e * h * 1.0, y + .3 * k_), (m + e * h * .9, y + .2 * k_), (m + e * h * .78, y + .7 * k_), (m + e * h * .86, y + 1.2 * k_), (m + e * h * .95, y + .8 * k_)], W, .12, 2, .22); curl(F, [(m + e * h * .62, y + 3.4 * k_), (m + e * h * .5, y + 3.1 * k_), (m + e * h * .42, y + 3.7 * k_), (m + e * h * .52, y + 4.0 * k_)], W, .1, 2, .2); leaves(F, m + e * h * .74, y + 1.9 * k_, h * .34, 1.0 * k_, W); F.mould(m + e * (h + .02) - (.9 if e > 0 else .5), m + e * (h + .02) + (.5 if e > 0 else .9), y - .75, [(0, 0), (.14, .05), (.5, .5), (.62, .6), (.62, .78), (0, .9)], W); urn(F, m + e * h * .98, -.1, y + .25, .9, W)
    return Z


# ---------------------------------------------------------------- Alberta iela
def street():
    F = front(S, T, (588.96, -884.58), (593.05, -882.8), 22.2, C, seed=1); low(F, 0, F.L); F.string(0, F.L, 9.75, W, .2, .1); frieze(F, 0, F.L, 20.8); F.pipe(F.L - .3, 2.5, 20.6, 0xb9bdba); F.done(ends=''); backing(F, 21.6, .4)
    # the broad gable with the hanging bay
    a, b = (593.0, -881.4), (602.45, -877.15); L = math.dist(a, b); m = L / 2; Z = [(0, 23.9), (.35, 24.3), (2.1, 26.6), (3.0, 28.2), (3.6, 29.1), (L - 3.6, 29.1), (L - 3.0, 28.2), (L - 2.1, 26.6), (L - .35, 24.3), (L, 23.9)]
    F = front(S, T, a, b, Z, C, seed=2)
    axis(F, 1.95, 1.2, big=()); axis(F, 6.85, 2.5, big=(2,)); low(F, 0, L, 11.6, (1.9, 6.9)); F.zone(9.9, 11.7, GR); panel(F, 5.4, 8.3, 12.95, 14.1, W, W, .06); [face(F, x, 17.5, 1.0, 'woman', W, .03) for x in (4.3, 9.4)]
    for (s0, y0), (s1, y1) in zip(Z, Z[1:]): F.slope('plaster', s0, y0, s1, y1, .2, .4, W, -.5)
    for e in (-1, 1): leaves(F, m + e * 3.2, 25.4, 1.7, 1.9, W); F.mould(m + e * (m - .55) - .75, m + e * (m - .55) + .75, 23.2, [(0, 0), (.14, .05), (.5, .5), (.62, .6), (.62, .78), (0, .9)], W); leaves(F, m + e * (m - .55), 22.8, 1.1, .6, W)
    gableroof(F, -.1, m + .02, 23.7, 3.7, 29.3, 8, TILE, .3, 'pantiles'); F.quad('pantiles', [(m, .3, 29.3), (L - 3.7, .3, 29.3), (L - 3.7, -8, 29.3), (m, -8, 29.3)], TILE, (0, 0, 1)); F.quad('pantiles', [(L - 3.7, .3, 29.3), (L + .1, .3, 23.7), (L + .1, -8, 23.7), (L - 3.7, -8, 29.3)], TILE, (F.d[0], F.d[1], .68))
    B = oriel(F, m - .5, 3.2, 24.2, 27.4, .95, C, 'poly'); [B.f[i].win(B.f[i].L / 2, min(1.1, B.f[i].L - .3), 24.75, 26.9, (2, 3), frame=FR, sill=W, curtain=False, trans=.7) for i in (0, 1, 2)]; B.ring(24.0, .25, .14, W); B.done(foot=1.6, top=0, corbel=(1.0, .8, .45, .1)); P = grown(path(m - 2.1, m + 1.1, .95), .22); [F.quad('pantiles', [(*p, 27.35), (*q, 27.35), (m - .5, 0, 29.0)], TILE, (*_norm(F, p, q)[:2], .8)) for p, q in zip(P, P[1:])]; slab(F, P, 27.22, 27.36, TI, 'wood')
    F.pipe(L - .25, 2.5, 23.2, 0xb9bdba); F.done(); backing(F, 28, .5)
    # the middle with its balconies and its half-timbered attic
    a, b = (602.9, -878.4), (610.4, -874.9); F = front(S, T, a, b, 27.2, C, seed=3); L = F.L
    for x in (1.1, 4.1, 7.0): axis(F, x)
    for y in (9.95, 14.4, 19.1): balcony(F, 5.85, 8.2, y, 1.05, W, bow=.3, brackets=(6.3, 7.7), h=.95, bh=.6, t=.4)
    low(F, 0, L, holes=(1.1, 4.1, 7.0)); F.string(0, L, 9.75, W, .16, .08); frieze(F, 0, L, 22.4); attic(F, 0, L, (1.1, 4.1, 7.0)); F.done(ends=''); backing(F, 27, .3)
    # the scrolled gable over the arch
    a, b = (610.1, -873.6), (615.5, -871.2); L = math.dist(a, b); m = L / 2; q = type('q', (), {}); F = front(S, T, a, b, 24.0, C, seed=4)
    Z = gable(F, 0, L, m, 31.0); F.top = Z; [F.win(m + e * 1.0, 1.05, 24.6, 26.5, (2, 3), frame=FR, sill=W, curtain=False, trans=.7) for e in (-1, 1)]; [prism(F, m + e * 1.0 - .7, m + e * 1.0 + .7, [(0, 26.6), (.14, 26.66), (.14, 26.8), (0, 26.9)], W) for e in (-1, 1)]; F.win(m, .42, 28.35, 29.05, (1, 1), 'round', .2, frame=FR, sill=None, curtain=False, case=.14, cc=W); leaves(F, m, 29.75, 1.1, .7, W); leaves(F, m, 27.6, 1.8, .8, W); cap(F, m, 2.5, 31.0); drop(F, m, 24.0, 22.4, .7, W)
    for e in (-1, 1): axis(F, m + e * 1.15, 1.15, (1, 2, 3))
    F.mould(m - 2.1, m + 2.1, 12.95, [(0, 0), (.24, .08), (.42, .28), (.42, .36), (0, .5)], W); leaves(F, m, 13.95, 3.2, 1.1, W)
    F.cut(m, 3.0, 2.3, 7.45, 'round', 1.5, 1.6, reveal=C); F.pane(F.o[-1], m - 1.5, m + 1.5, 2.3, 7.45, 1.6, C, 'plaster'); H = _o(F, -1.55); plate(H, 'wood', arched(m, 1.5, 2.4, 5.9, 6.65, 8), 0, .06, 0x6a4a35); plate(H, 'glass', arched(m, 1.1, 4.4, 5.8, 6.4, 8), .06, .08, 0x46566a); F.zone(9.9, 11.7, GR); courses(F, 4.3, 9.6, .62, GR, 0, L, .05, .05, .06, dark=.9); F.zone(1.5, 4.1, FOOT)
    ring(F, m, 5.95, 1.9, .42, W, .22, 12, a0=0, a1=math.pi); F.box('stone', m - .22, m + .22, 0, .4, 7.55, 8.9, W, ''); [leaves(F, m + e * 1.9, 8.3, .9, .9, W) for e in (-1, 1)]
    for e in (-1, 1): p = F.P(m + e * 1.72, .16, 0); k.lathe('stone', p[0], p[1], [(.5, 2.3), (.5, 2.75), (.38, 2.95), (.34, 4.9), (.46, 5.1), (.5, 5.3)], W, 10); F.box('stone', m + e * 1.72 - .55, m + e * 1.72 + .55, 0, .62, 5.3, 5.62, W, ''); g = near(F); g.box('stone', m + e * 1.72 - .5, m + e * 1.72 + .5, 0, .56, 5.05, 5.3, W, '')
    gableroof(F, 0, L, 24.6, m, 28.6, 7, TILE, -.4, 'pantiles'); F.done(); fill(F, 'plaster', Polygon(Z), -.6, C, 0, (-F.n[0], -F.n[1], 0)); backing(F, 24.0, .4)
    # the end by number 10
    F = front(S, T, (615.9, -872.4), (621.8, -869.8), 23.5, C, seed=5); L = F.L; [axis(F, x) for x in (1.0, 4.35)]; low(F, 0, L, holes=(1.0, 4.4)); F.string(0, L, 9.75, W, .16, .08); frieze(F, 0, L, 22.4); F.pipe(L - .15, 2.5, 22.4, 0xb9bdba)
    F.quad('pantiles', [(0, .5, 23.5), (L, .5, 23.5), (L, -4.4, 27.9), (0, -4.4, 27.9)], TILE, (F.n[0] * .9, F.n[1] * .9, 1))
    for x, w in ((.9, 1.3), (4.2, 1.8)): F.box('wood', x - w / 2, x + w / 2, -2.2, -.35, 23.4, 25.7, 0xf5e8c2, 't'); F.box('wood', x - w / 2 - .02, x + w / 2 + .02, -.36, -.3, 23.45, 25.7, TI, 't'); F.box('glass', x - w / 2 + .15, x + w / 2 - .15, -.31, -.28, 23.8, 25.5, 0x46566a, ''); F.quad('pantiles', [(x - w / 2 - .5, .15, 25.65), (x + w / 2 + .5, .15, 25.65), (x + w / 2 + .5, -3.0, 26.9), (x - w / 2 - .5, -3.0, 26.9)], TILE, (F.n[0] * .4, F.n[1] * .4, 1)); F.quad('wood', [(x - w / 2 - .5, .15, 25.6), (x - w / 2 - .5, -.4, 25.75), (x + w / 2 + .5, -.4, 25.75), (x + w / 2 + .5, .15, 25.6)], TI, (0, 0, -1))
    F.done(ends='r'); backing(F, 22.6, .4)


# ---------------------------------------------------------------- Strelnieku iela, from its north end to the corner
def side():
    F = front(S, T, (614.4, -911.9), (610.85, -908.75), 24.3, C, seed=6); L = F.L; [axis(F, x, .95) for x in (1.3, 2.75)]; low(F, 0, L, holes=(2.0,)); F.string(0, L, 9.75, W, .16, .08); hood(F, 2.0, 2.4, 17.05, True); frieze(F, 0, L, 22.4)
    F.quad('pantiles', [(0, .55, 23.45), (L, .55, 23.45), (L, -4.4, 27.9), (0, -4.4, 27.9)], TILE, (F.n[0] * .9, F.n[1] * .9, 1)); F.box('wood', .9, 3.2, -2.4, -.3, 23.4, 25.8, TI, 't'); [F.box('glass', x - .4, x + .4, -.31, -.26, 23.9, 25.5, 0x46566a, '') for x in (1.45, 2.6)]; F.quad('pantiles', [(.6, .1, 25.75), (3.5, .1, 25.75), (3.5, -3.2, 27.0), (.6, -3.2, 27.0)], TILE, (F.n[0] * .4, F.n[1] * .4, 1)); F.done(ends='l'); backing(F, 22.6, .4)
    # the bay with the pointed roof, the way through under the stair's slanting band
    F = front(S, T, (610.6, -909.4), (605.05, -904.45), 27.2, C, seed=7); L = F.L; B = oriel(F, 1.55, 2.9, 4.2, 27.3, .8, C, 'poly'); q = B.mid
    for i, (y0, y1) in enumerate(((5.2, 7.6), (10.0, 12.6), (14.6, 17.2), (19.3, 21.8), (24.6, 26.6))): q.win(q.L / 2, 1.25, y0, y1, (2, 3), frame=FR, sill=W, trans=.68, curtain=i > 0); prism(near(q), .05, q.L - .05, [(0, y1 + .1), (.12, y1 + .16), (.12, y1 + .3), (0, y1 + .36)], W); [B.f[e].win(B.f[e].L / 2, .5, y0, y1, (1, 3), frame=FR, sill=None, curtain=False) for e in (0, 2) if i == 4]
    [q_.zone(1, 13.2, GR) for q_ in B.f]; [courses(q_, 4.6, 13.0, .62, GR, p=.04, joint=.05, dark=.8) for q_ in B.f]; B.ring(13.2, .3, .1, W); B.ring(22.4, .75, .06, W); B.ring(23.2, .4, .4, W); B.ring(23.6, .3, .62, W); B.done(foot=.9, top=0, corbel=(1.0, .8, .5)); P = grown([(0.0, -1.7), *path(.1, 3.0, .8), (3.1, -1.7)], .35); mid = (1.55, -.35)
    P = P + [P[0]]; slab(F, P, 27.2, 27.4, TI, 'wood', m=mid); [F.quad('pantiles', [(*a, 27.35), (*b, 27.35), (*mid, 31.2)], TILE, (*_norm(F, a, b)[:2], .55)) for a, b in zip(P, P[1:])]; knob(F, 1.55, -.35, 31.1, .7, 0x6d7a7c)
    axis(F, 5.1, 1.15, (1, 2, 3)); F.win(4.75, .8, 7.35, 8.3, (2, 2), frame=FR, sill=None, curtain=False); F.cut(4.95, 3.0, 2.2, 5.7, 'round', .5, 2.4, reveal=0xd9cfae); F.pane(F.o[-1], 3.45, 6.45, 2.2, 5.7, 2.4, 0x4b4a46, 'plaster'); plate(F, 'plaster', arched(4.95, 3.9, 4.9, 5.6, 6.35, 8).difference(arched(4.95, 3.02, 2, 5.2, 5.72, 8)), 0, .1, W)
    F.slope('plaster', 3.1, 13.2, 4.35, 11.7, .34, .1, W); F.slope('plaster', 5.85, 10.0, L, 8.4, .34, .1, W); F.zone(9.4, 11.8, GR, None, 3.1, 4.3); low(F, 3.2, L, 9.5, (), (3.21, 6.5)); F.zone(1.5, 4.1, FOOT, None, 0, 3.2); F.zone(4.1, 4.4, GR, None, 0, 3.2); frieze(F, 3.2, L, 22.4); attic(F, 3.2, L, (5.0,)); F.done(); backing(F, 27, .3)
    # three axes under the attic
    F = front(S, T, (605.4, -903.9), (599.7, -898.8), 27.2, C, seed=8); L = F.L; axis(F, 1.9, 1.2, (1, 2, 3)); axis(F, 1.9, 2.1, (0,)); axis(F, 5.6, 2.7, (0, 1, 2, 3), big=(2,)); low(F, 0, L, holes=(1.6, 5.6)); F.string(0, L, 9.75, W, .16, .08); frieze(F, 0, L, 22.4); attic(F, 0, L, (1.3, 4.0, 6.7)); F.done(ends=''); backing(F, 27, .3)
    # the great gable: the portal, the hanging loggia, three rows of windows in the scrolls
    a, b = (599.0, -899.9), (591.3, -893.1); L = math.dist(a, b); m = L / 2; F = front(S, T, a, b, 24.3, C, seed=9); Z = gable(F, 0, L, m, 32.2, 24.3); F.top = Z
    for e in (-1, 1): axis(F, m + e * 3.1, 1.25, (1, 2, 3)); F.win(m + e * 3.1, .95, 5.0, 7.5, (2, 3), 'round', .45, frame=FR, sill=W, case=.32, cc=W); F.win(m + e * 2.55, 1.1, 24.7, 26.7, (2, 3), frame=FR, sill=W, trans=.7, curtain=False); prism(F, m + e * 2.55 - .7, m + e * 2.55 + .7, [(0, 26.8), (.14, 26.86), (.14, 27.0), (0, 27.1)], W); [drop(F, m + e * x, y + 1.6, y, .7, W) for x, y in ((1.35, 22.2), (1.3, 27.3))]; hood(F, m + e * 3.1, 1.6, 13.0, False)
    F.win(m, 1.15, 19.75, 21.7, (2, 3), 'round', .3, frame=FR, sill=None, curtain=False); F.win(m, 1.1, 24.7, 26.7, (2, 3), frame=FR, sill=W, trans=.7, curtain=False); F.win(m, 1.1, 28.1, 29.9, (2, 3), frame=FR, sill=W, trans=.7, curtain=False); [prism(F, m - .7, m + .7, [(0, y), (.14, y + .06), (.14, y + .2), (0, y + .3)], W) for y in (26.8, 30.0)]; leaves(F, m, 31.1, 1.6, .9, W); cap(F, m, 3.0, 32.2)
    B = oriel(F, m, 3.4, 14.3, 19.0, .85, C, 'poly'); B.mid.win(B.mid.L / 2, 1.3, 15.1, 17.7, (2, 3), frame=FR, sill=None, trans=.7); hood(B.mid, B.mid.L / 2, 1.3, 17.8); [leaves(q_, q_.L / 2, 14.75, q_.L * .8, .6, W) for q_ in B.f]; B.ring(14.15, .2, .1, W); B.ring(15.0, .14, .08, W); B.ring(18.9, .4, .4, W); B.done(foot=0, top=.7); slab(F, path(m - 1.7, m + 1.7, .85), 14.0, 14.3, W)
    F.win(m, 1.3, 9.9, 12.4, (2, 3), 'round', .6, frame=FR, sill=W); fill(_o(F, .85), 'plaster', rect(m - 1.7, 12.0, m + 1.7, 14.05).difference(arched(m, 2.7, 11.5, 12.3, 13.65, 10)), 0, W); [F.box('plaster', m + e * 1.52 - .17, m + e * 1.52 + .17, 0, .85, 12.0, 14.0, W, '') for e in (-1, 1)]; [console(F, m + e * 1.52, 12.0, 1.0, .7, W, .34) for e in (-1, 1)]
    F.cut(m, 2.8, 2.4, 6.75, 'round', 1.4, .9, reveal=C); F.pane(F.o[-1], m - 1.4, m + 1.4, 2.4, 6.75, .9, C, 'plaster'); H = _o(F, -.85); plate(H, 'wood', arched(m, 1.7, 2.4, 5.4, 6.25, 8), 0, .06, 0x6a4a35); [plate(H, 'glass', arched(m + e * .4, .5, 4.2, 5.3, 5.55, 6), .06, .08, 0x46566a) for e in (-1, 1)]; low(F, 0, L, 11.6, (m - 3.1, m + 3.1), (m - 2.5, m + 2.5)); F.zone(9.9, 11.7, GR, None, 0, m - 1.3); F.zone(9.9, 11.7, GR, None, m + 1.3, L)
    ring(F, m, 5.4, 1.95, .5, W, .3, 12, a0=0, a1=math.pi); F.box('stone', m - .24, m + .24, 0, .5, 7.05, 8.3, W, '')
    for e in (-1, 1):
        for d in (1.5, 2.05): p = F.P(m + e * d, .3, 0); k.lathe('stone', p[0], p[1], [(.3, 2.3), (.3, 2.7), (.22, 2.85), (.2, 4.5), (.3, 4.75), (.32, 4.9)], W, 8)
        F.box('stone', m + e * 1.78 - .62, m + e * 1.78 + .62, 0, .66, 4.9, 5.2, W, '')
    F.box('stone', m - 1.6, m + 1.6, 0, .9, 2.2, 2.42, 0xb9b5aa, 'b'); gableroof(F, 0, L, 24.4, m, 30.6, 9, TILE, -.4, 'pantiles'); F.pipe(.2, 2.5, 23.4, 0xb9bdba); F.done(); fill(F, 'plaster', Polygon(Z), -.6, C, 0, (-F.n[0], -F.n[1], 0)); backing(F, 24.3, .4)
    F = front(S, T, (592.1, -892.2), (588.23, -888.68), 22.2, C, seed=10); low(F, 0, F.L); F.string(0, F.L, 9.75, W, .2, .1); frieze(F, 0, F.L, 20.8); F.pipe(.3, 2.5, 20.6, 0xb9bdba); F.done(ends=''); backing(F, 21.6, .4)


# ---------------------------------------------------------------- the corner and the spire
def corner():
    """A round grey bay at the ground with an iron balcony on it, over it the cut corner with two flaring stone balconies, a little turret on the cornice, and the spire behind."""
    from hel import Leaf
    a, b = (588.23, -888.68), (588.96, -884.58); F = front(S, T, a, b, 22.2, C, seed=20); L = F.L; m = L / 2; NW = F.dirs()[0]
    def loc(x, z): q = T.P(*S.uv((x, z))); d = (q[0] - F.a[0], q[1] - F.a[1]); return d[0] * F.d[0] + d[1] * F.d[1], d[0] * F.n[0] + d[1] * F.n[1]
    unit = lambda p, q: tuple((q[i] - p[i]) / math.dist(p, q) for i in (0, 1)); C0, C1 = (0.0, -F.proud), (L, -F.proud); D0, D1 = unit(C0, loc(592.1, -892.2)), unit(C1, loc(593.05, -882.8))       # both streets' walls, away from the corner
    N0, N1 = (D0[1], -D0[0]), (-D1[1], D1[0]); N0, N1 = [n if n[0] * g > 0 else (-n[0], -n[1]) for n, g in ((N0, -1), (N1, 1))]; on = lambda c, d, t, n=(0, 0), g=0.0: (c[0] + d[0] * t + n[0] * g, c[1] + d[1] * t + n[1] * g)
    def mitre(g):                                                   # an outline g before the wall: square to the streets' ends, mitred at both edges
        q = []
        for c, n in ((C0, N0), (C1, N1)): h = (n[0], n[1] + 1); l = math.hypot(*h); h = (h[0] / l, h[1] / l); r = g / (h[1]); q.append((c[0] + h[0] * r, c[1] + h[1] * r))
        return [on(C0, D0, 0, N0, g), q[0], q[1], on(C1, D1, 0, N1, g)]
    K0, K1 = on(C0, D0, 0, N0, F.proud), on(C1, D1, 0, N1, F.proud); C0, C1 = mitre(F.proud)[1:3]          # (the walls stand a hand before the map's lines: where they meet)
    def loft(rows, col, part='plaster'):                             # between outlines [(points, y)...]
        for (P, y0), (Q, y1) in zip(rows, rows[1:]):
            for p, q, r, s in zip(P, P[1:], Q[1:], Q):
                n = _norm(F, p, q) if math.dist(p, q) > .02 else _norm(F, s, r); run = math.hypot((r[0] + s[0] - p[0] - q[0]) / 2, (r[1] + s[1] - p[1] - q[1]) / 2) * (1 if (r[1] + s[1]) > (p[1] + q[1]) else -1); F.quad(part, [(*p, y0), (*q, y0), (*r, y1), (*s, y1)], col, (n[0] * (y1 - y0), n[1] * (y1 - y0), -run))
    def leaf(p, q, y0, y1, seed=0): l = Leaf(F.k, F.P(*p, 0)[:2], F.P(*q, 0)[:2], y1, y0, W, part='plaster', proud=0.0, foot=1.0, seed=seed); l.kf = getattr(F, 'kf', None); return l
    def parapet(P, y, h, balls=()):                                  # a stone parapet with a field of leaves in each stretch
        for i, (p, q) in enumerate(zip(P, P[1:])):
            n = _norm(F, p, q); _bar(F, p, q, y, y + h, .14, dim(W, .95), n); l = leaf(p, q, y, y + h, i); w = max(1, round(l.L / 1.25)); [l.box('plaster', 0, l.L, 0, .07, c, d, W, '') for c, d in ((y, y + .13), (y + h - .13, y + h))]
            for j in range(w): leaves(l, l.L * (j + .5) / w, y + h / 2, l.L / w * .9, h * .62, W, j)
            [near(l).box('plaster', l.L * j / w - .06, l.L * j / w + .06, 0, .06, y + .13, y + h - .13, W, '') for j in range(1, w)]
        for s, o in balls: F.box('plaster', s - .15, s + .15, o - .2, o + .1, y, y + h + .06, W, 't'); p = F.P(s, o - .05, 0); F.k.lathe('plaster', p[0], p[1], [(.13, y + h + .06), (.07, y + h + .16), (.2, y + h + .34), (.14, y + h + .52), (0, y + h + .58)], W, 7)
    # the ground floor's bay
    c = (588.38, -886.62); R = 2.6; D = tower(S, T, c, R, 277, 64, 7, 1.8, 8.75, GR, seed=20)
    for i, q in enumerate(D.f):
        q.zone(1.5, 4.1, FOOT)
        if i in (1, 3, 5): q.win(q.L / 2, 1.12, 5.0, 7.95, (2, 1), frame=0x4a5355, sill=0x5f7078, case=.0, curtain=False); [q.box('plaster', a_, b_, 0, .05, y0, y1, W, '') for a_, b_, y0, y1 in ((0, q.L, 7.95, 8.5), (0, q.L / 2 - .56, 7.0, 7.95), (q.L / 2 + .56, q.L, 7.0, 7.95))]; q.win(q.L / 2, .7, 2.9, 3.4, (3, 1), 'round', .2, frame=0x5a5f60, sill=None, curtain=False); courses(q, 4.3, 5.0, .62, GR, p=.04, joint=.05, dark=.8)
        else: courses(q, 4.3, 8.0, .62, GR, p=.04, joint=.05, dark=.8); q.box('plaster', 0, q.L, 0, .05, 7.95, 8.5, W, '')
    D.ring(4.05, .2, .1, dim(FOOT, 1.1)); D.ring(8.5, .3, .2, W); D.done(); D.turned([(R + .26, 8.8), (R + .2, 9.0), (R - .1, 9.35), (R - .3, 9.45)], 0x6d7d88, 'metal'); D.turned([(R - .3, 9.45), (0, 9.46)], 0x8b9094, 'concrete'); railing(D.F, D.path(R - .28), 9.45, 1.0, W, 'iron')
    # the cut corner's wall
    F.win(m, 1.35, 9.6, 12.2, (2, 3), 'round', .38, frame=FR, sill=None, curtain=False, case=.12, cc=W); F.win(m, 1.35, 14.05, 16.3, (2, 3), frame=FR, sill=None, curtain=False, trans=.7, case=.1, cc=W); F.win(m, 1.35, 18.45, 20.25, (2, 3), 'round', .28, frame=FR, sill=None, curtain=False, case=.12, cc=W); F.done(ends=''); backing(F, 21.6, .4); loft([([K0, C0, (0, 0)], 8.6), ([K0, C0, (0, 0)], 22.0)], C); loft([([(L, 0), C1, K1], 8.6), ([(L, 0), C1, K1], 22.0)], C)
    # its two balconies: out over both edges, on brackets that sweep out from the wall under each edge, a cove between them
    for y in (13.95, 18.3):
        out, side = 1.15, 1.25; edge = lambda g: [on(C0, D0, side + g * .3), (-.52 - g * .7, out + g), (L + .52 + g * .7, out + g), on(C1, D1, side + g * .3)]
        loft([(edge(-.16), y - .3), (edge(0), y - .16), (edge(.1), y - .1), (edge(.1), y)], W); slab(F, edge(.1), y - .02, y, dim(W, .93), under=False, m=(m, 0)); slab(F, edge(-.16), y - .3, y - .29, dim(W, .94), m=(m, 0)); parapet(edge(-.06), y, .8, edge(-.1)[1:3])
        n = 7; cv = lambda u: .1 + .9 * u ** 1.9; mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); G = [(cv(i / n), y - 2.6 + 2.31 * i / n) for i in range(n + 1)]; E = edge(-.2)
        for c_, d_, e_, z_, g in ((C0, D0, E[1], E[0], 1), (C1, D1, E[2], E[3], -1)):
            I0, I1 = (c_[0] + g * .5, 0.0), (e_[0] + g * .95, e_[1]); O0, O1 = on(c_, d_, .42), mix(e_, z_, .55); rows = [([mix(I0, I1, t), mix(c_, e_, t), mix(O0, O1, t)][::g], yy) for t, yy in G]; loft(rows, W)
            for (t0, y0), (t1, y1) in zip(G, G[1:]): p, q = mix(I0, I1, t0), mix(I0, I1, t1); F.quad('plaster', [(p[0], 0, y0), (*p, y0), (*q, y1), (q[0], 0, y1)], dim(W, .95), (F.d[0] * g, F.d[1] * g, 0)); p, q = mix(O0, O1, t0), mix(O0, O1, t1); r_ = on(c_, d_, .42 + (p[0] - O0[0]) * d_[0] + (p[1] - O0[1]) * d_[1]), on(c_, d_, .42 + (q[0] - O0[0]) * d_[0] + (q[1] - O0[1]) * d_[1]); w_ = _norm(F, (0, 0), (d_[1], -d_[0])); F.quad('plaster', [(*r_[0], y0), (*p, y0), (*q, y1), (*r_[1], y1)], dim(W, .95), (F.d[0] * d_[0] + F.n[0] * d_[1], F.d[1] * d_[0] + F.n[1] * d_[1], 0))
            for i in range(1, n): t, yy = G[i]; p = mix(mix(I0, I1, t), mix(c_, e_, t), .5); rosette(outer(F, p[1] + .02), p[0], yy, [(.13, 0), (.09, .06), (0, .09)], W, 6)        # the flowers that climb on them
        A = rect(.3, y - 1.5, L - .3, y - .28).difference(arched(m, L - 1.5, y - 2, y - 1.15, y - .62, 10)); fill(_o(F, .42), 'plaster', A, 0, W); fill(_o(F, .42), 'plaster', A, -.05, dim(W, .85), 0, (-NW[0], -NW[1], 0)); H = [(.42, y - .62), (.55, y - .5), (.8, y - .36), (1.0, y - .29)]
        for (o0, y0), (o1, y1) in zip(H, H[1:]): F.quad('plaster', [(.3, o0, y0), (L - .3, o0, y0), (L - .3, o1, y1), (.3, o1, y1)], W, (NW[0] * (y1 - y0), NW[1] * (y1 - y0), o0 - o1))
        G_ = arch(m - L / 2 + .75, m + L / 2 - .75, y - 1.15, .53, 10); [F.quad('plaster', [(p[0], 0, p[1]), (p[0], .42, p[1]), (q[0], .42, q[1]), (q[0], 0, q[1])], dim(W, .92), (0, 0, -1)) for p, q in zip(G_, G_[1:])]; [leaves(outer(F, .43), m + e * (L / 2 - .62), y - .95, .5, .8, W) for e in (-1, 1)]
    for g, x in ((1, .3), (-1, L - .3)): leaves(F, x, 20.35, .5, .8, W); drop(F, x, 19.9, 18.9, .34, W)
    # the cornice round both edges, the turret's foot swelling out of it, the parapet with its balls
    y = 20.8; F.mould(0, L, y - .1, [(0, 0), (.07, .03), (.07, .1), (0, .12)], W, ends=False); near(F).box('plaster', 0, L, 0, .03, y, y + .75, W, ''); [leaves(F, x, y + .38, .95, .6, W) for x in (.55, L - .55)]
    loft([(mitre(g), y + .75 + h) for g, h in ((0, 0), (.1, .03), (.2, .25), (.55, .5), (.55, .72), (.7, .85), (.7, 1.0), (.0, 1.1))], W); ends = [on(C0, D0, 2.9, N0, -.05), *mitre(-.05)[1:3], on(C1, D1, 2.3, N1, -.05)]; parapet([ends[0], ends[1]], 22.6, .85); parapet([ends[1], (m - 1.05, -.05)], 22.6, .85); parapet([(m + 1.05, -.05), ends[2]], 22.6, .85); parapet([ends[2], ends[3]], 22.6, .85, [(ends[1][0] + .05, -.1), (ends[2][0] - .05, -.1)])
    c_ = S.uv((593.85, -887.1)); c_ = T.P(*c_); rim = [on(C0, D0, 4.6, N0, -.3), *[(p[0], p[1] - .1) for p in mitre(-.1)[1:3]], on(C1, D1, 4.0, N1, -.3)]; Z = [tuple(p[i] + (q[i] - p[i]) * j / 5 for i in (0, 1)) for p, q in zip(rim, rim[1:]) for j in range(5)] + [rim[-1]]; W_ = [F.P(*p, 0)[:2] for p in Z]          # the roof between them and the spire's skirt
    for p, q in zip(W_, W_[1:]):
        p1, q1 = [(c_[0] + (e[0] - c_[0]) * 2.55 / math.dist(e, c_), c_[1] + (e[1] - c_[1]) * 2.55 / math.dist(e, c_)) for e in (p, q)]; w = (p[0] + q[0] - 2 * c_[0], p[1] + q[1] - 2 * c_[1]); l = math.hypot(*w); k.face('metal', [(*p, 22.3), (*q, 22.3), (*q1, 24.85), (*p1, 24.85)], TILE, (w[0] / l * .7, w[1] / l * .7, 1))
    t_ = (588.86, -886.68); V = tower(S, T, t_, 1.0, 270, -90, 12, 21.9, 24.1, C, seed=40)
    for i in range(12):
        q = V.f[i]; n = q.dirs()[0]
        if n[0] * NW[0] + n[1] * NW[1] > .9 or abs(n[0] * NW[0] + n[1] * NW[1] - .26) < .13: q.win(q.L / 2, .4, 22.75, 23.75, (1, 2), 'round', .18, frame=FR, sill=W, curtain=False)
    V.turned([(.08, 19.95), (.2, 20.1), (.42, 20.3), (.62, 20.7), (.8, 21.0), (1.0, 21.45), (1.42, 21.95), (1.5, 22.2), (1.5, 22.6), (1.35, 22.66), (1.0, 22.68)], W, full=True); V.ring(23.95, .22, .12, W); V.done(); V.turned([(.95, 24.14), (1.3, 24.1), (1.26, 24.22), (.86, 25.1), (.42, 26.4), (.0, 27.9)], TILE, 'metal', full=True); V.turned([(.05, 27.7), (.14, 27.95), (.03, 28.15), (.12, 28.4), (.0, 28.6)], 0x6d7a7c, 'metal', full=True, n=5)
    # a half-timbered dormer beside the parapet on either street
    for (p, q), s, w in ((((592.1, -892.2), a), 1.35, 1.7), ((b, (593.05, -882.8)), 3.35, 1.5)):
        G = front(S, T, p, q, 22.0, C, seed=50); G.box('wood', s - w / 2, s + w / 2, -2.8, -.3, 21.9, 24.2, 0xf5e8c2, 't'); G.box('wood', s - w / 2 - .02, s + w / 2 + .02, -.32, -.26, 22.0, 24.2, TI, 't'); G.box('glass', s - w / 2 + .14, s + w / 2 - .14, -.27, -.23, 22.75, 24.0, 0x46566a, ''); [near(G).box('wood', x - .04, x + .04, -.24, -.2, 22.7, 24.0, TI, '') for x in (s - w / 6, s + w / 6)]
        for e in (-1, 1): G.quad('wood', [(s + e * w / 2, -.3, 23.9), (s + e * w / 2, .3, 24.2), (s + e * w / 2, -.3, 23.2)], TI, (G.d[0] * e, G.d[1] * e, 0)); G.box('wood', s + e * (w / 2 + .02) - .03, s + e * (w / 2 + .02) + .03, -2.0, -.3, 22.9, 23.05, TI, '')
        P = [(s - w / 2 - .5, .35, 24.15), (s + w / 2 + .5, .35, 24.15), (s + w / 2 + .3, -3.4, 25.7), (s - w / 2 - .3, -3.4, 25.7)]; G.quad('metal', P, TILE, (G.n[0] * .4, G.n[1] * .4, 1)); G.quad('wood', [(x, o, y_ - .07) for x, o, y_ in P], dim(TI, .8), (0, 0, -1)); G.box('wood', s - w / 2 - .5, s + w / 2 + .5, .33, .38, 24.02, 24.18, TI, 'tb')
    # the spire: a red shaft that grows out of the roof, a dark band, the lantern under its eaves, a swelling cap drawn to a point
    p = S.uv((593.85, -887.1)); q = T.P(*p); red = lambda prof, col=TILE, part='metal', n=8: k.lathe(part, q[0], q[1], prof, col, n); DK = 0x55686a
    red([(3.3, 23.7), (2.7, 24.6), (2.1, 25.7), (1.66, 27.0), (1.38, 28.6), (1.18, 30.2), (1.08, 31.3)]); red([(1.12, 31.3), (1.12, 31.42), (1.05, 31.45), (1.0, 32.45), (1.1, 32.5), (1.14, 32.62), (1.0, 32.66)], 0x95513f); red([(.8, 32.6), (.8, 34.4)], 0x3a4650, 'glass'); red([(.98, 34.05), (1.0, 34.3), (1.12, 34.5), (1.5, 34.85), (1.62, 34.92), (1.6, 35.1), (1.3, 35.16)], DK, 'wood')
    red([(1.36, 35.14), (1.4, 35.35), (1.28, 35.9), (1.02, 36.4), (.9, 36.5), (.62, 36.9), (.36, 37.8), (.12, 39.0), (0, 39.3)]); red([(.04, 39.1), (.12, 39.35), (.03, 39.5), (.0, 40.3)], DK, 'metal', 5)
    for i in range(8):
        t = math.pi * 2 * i / 8; n_ = (math.cos(t), math.sin(t)); k.bar('wood', (q[0] + n_[0] * .93, q[1] + n_[1] * .93, 32.6), (q[0] + n_[0] * .93, q[1] + n_[1] * .93, 34.2), .2, .2, DK); t += math.pi / 8; n_ = (math.cos(t), math.sin(t)); u_ = (-n_[1], n_[0])
        for e in (-1, 1): k.face('wood', [(q[0] + n_[0] * .9 + u_[0] * x, q[1] + n_[1] * .9 + u_[1] * x, yy) for x, yy in ((e * .36, 33.5), (e * .02, 34.05), (e * .36, 34.2))], DK, (*n_, 0))
        k.face('wood', [(q[0] + n_[0] * .92 + u_[0] * x, q[1] + n_[1] * .92 + u_[1] * x, yy) for x, yy in ((-.36, 32.62), (.36, 32.62), (.36, 32.95), (-.36, 32.95))], DK, (*n_, 0))


H12 = [(588.0, -883.5), (593.0, -881.0), (602.4, -876.8), (610.1, -873.3), (615.3, -871.0), (622.2, -869.5), (636, -899), (620, -912), (614, -912.5), (599, -900.5), (591, -893.5), (585.0, -888.0)]
FA = [((589.6, -884.3), (593.05, -882.8)), ((593.0, -881.4), (602.45, -877.15)), ((602.9, -878.4), (610.4, -874.9)), ((610.1, -873.6), (615.5, -871.2)), ((615.9, -872.4), (621.8, -869.8))]; FS = [((614.4, -911.9), (610.85, -908.75)), ((610.6, -909.4), (605.05, -904.45)), ((605.4, -903.9), (599.7, -898.8)), ((599.0, -899.9), (591.3, -893.1)), ((592.1, -892.2), (588.75, -889.15))]
CO = [((588.23, -888.68), (588.96, -884.58))]
street(); side(); corner(); lim = under(FA + FS + CO, 22.9, .8)
print('body', body(S, T, H12, FA + FS + CO, 0xead698, TILE, close=False, keep=lambda c, n: math.hypot(c[0] - 588.3, c[2] + 886.6) > 3.2 and math.hypot(c[0] - 593.85, c[2] + 887.1) > 2.45, down=lim))
if __name__ == '__main__':
    gone(S, M, H12); print('main', sum(len(q.p) - 2 for q in k.f), 'fine', sum(len(q.p) - 2 for q in f.f), 'triangles', flush=True)
    if 'draft' not in sys.argv: shaded(k, f, 14); lighter(k, f)
    S.save(dict(main=k, fine=f))
