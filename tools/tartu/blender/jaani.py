"""St John's church in Tartu (Jaani kirik), brick Gothic of the 14th century: the square tower with its spire of dark sheet, the nave with a row of round-headed windows over
its aisles, the long choir, the yellow Baroque chapel at the tower's foot, and the terracotta people that the church is known for, in the west gable and under the friezes.
Its plan, eaves, ridges and roofs are the Land Board's laser flight of 2024 (tower 13 by 12 m, eaves 39.8, tip 61.5; nave's eaves 22.7, ridge 30); its windows, buttresses,
niches and ledges were read off photographs from the street and from the air.

    /tmp/bv/bin/python tools/tartu/blender/jaani.py
"""
import math

from tartu import GOLD, IRON, M, Kit, Site, dim, mixed
import parts
from brickwork import COCK, brickwork
from gothic import GLAZE, blind, bow, disc, ledge, opening

parts.hold(0.8)
O = (1270.0, 2570.0)
S = Site('jaani', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, -16.3, f); q, plain = t.small(), S.turn(k, O, 0, f).small()       # u from the tower to the choir, v to the garden (south)
B, BP, PALE, ROOF, CORN, ORANGE, TERRA, YEL, WH = 0xa85f4b, 0xb96f56, 0xdcd4c6, 0x4b525c, 0xb9b2a6, 0xc4764a, 0xc98465, 0xe6d6a0, 0xf1ece2
FOOT = 2.8
WAY, NORTH = 3.4, 3.2                                                              # how wide its two doorways stand open (jaanihall.py has the same)
W_ = brickwork(S, t, B, BP, FOOT, 22.7); wall, eaves, slope = W_.wall, W_.eaves, W_.slope
P = lambda u, v: (t.P(u, v)[0] + O[0], t.P(u, v)[1] + O[1])


def soffit(E, W, y, col=None):
    """The underside of an eave, between its edge E and the wall's line W."""
    for (a, b), (c, d) in zip(zip(E, E[1:]), zip(W, W[1:])): t.face('wood', [(*a, y), (*b, y), (*d, y), (*c, y)], col or 0x6d5a55, (0, 0, -1))


def verge(p, e):
    """The edge of a roof over a gable."""
    t.bar('concrete', p, e, 0.14, 0.2, dim(ROOF, 0.92), '')


def pale(F, s0, s1, y, h=0.5): F.box('plaster', s0, s1, 0, 0.035, y, y + h, PALE, 'b')
def patch(F, s, y, w=1.3, h=0.55): F.box('brick', s - w / 2, s + w / 2, 0, 0.02, y, y + h, ORANGE, '')


def bust(F, s, y, h=0.62, o=0.0, i=0):
    """One of the terracotta people: head, shoulders and folded robe, half out of the wall."""
    p = F.P(s, o, 0); T = 0.96 + 0.05 * (i % 3); r = h * 0.3; K = F.kf or F.k
    K.lathe('stone', p[0], p[1], [(r * 0.75, y), (r * 0.92, y + h * 0.3), (r, y + h * 0.48), (r * 0.42, y + h * 0.6), (r * 0.3, y + h * 0.65), (r * 0.48, y + h * 0.74), (r * 0.5, y + h * 0.86), (r * 0.3, y + h * 0.97), (0.01, y + h)], dim(TERRA, T), 7)


def heads(F, s0, s1, y, every=0.7):
    """The row of small faces that looks out from under a frieze's arches."""
    n = round((s1 - s0) / every)
    for i in range(n): bust(F, s0 + (s1 - s0) * (i + 0.63) / n, y - 1.5, 0.46, 0.0, i)


# ---------------------------------------------------------------- the tower
U0, U1, V0, V1, TOP = -20.0, -7.0, -6.0, 6.0, 39.4


def belfry(F, c, square=True):
    """What the upper storeys of three sides have: two deep pointed openings under a pale band, a small square one, mends in orange brick."""
    for x in (c - 1.0, c + 1.0):
        opening(F, x, 0.95, 33.4, 37.2, 0.62, orders=1, order=0.14, deep=0.32, fill='louvres', sill=0x4a5a52); d = -0.6; N = F.dirs()[0]
        F.quad('metal', [(x - 0.46, d, 33.9), (x + 0.46, d, 33.9), (x + 0.46, d, 34.7), (x - 0.46, d, 34.7)], 0x9fb0be, N)
    pale(F, 0.6, F.L - 0.6, 38.3, 0.45)
    for i in range(6): x = 1.8 + (F.L - 3.6) * i / 5; (F.kf or F.k); F.box('metal', x - 0.03, x + 0.03, 0, 0.1, 38.15, 39.0, IRON, '')
    if square: opening(F, c + 1.0, 0.8, 31.3, 32.3, 0.14, kind='round', orders=1, order=0.12, deep=0.25, fill='louvres', sill=0x4a5a52)
    for x, y in ((2.3, 34.0), (2.8, 30.2), (F.L - 2.3, 32.6), (F.L - 2.6, 29.3)): patch(F, x, y)


def tower():
    sides = [((U0, V1), (U1, V1)), ((U1, V0), (U0, V0)), ((U1, V1), (U1, V0)), ((U0, V0), (U0, V1))]
    # the garden's side: the pale niche, the slanting ledges, four lancets under three roundels
    F = wall(*sides[0], top=TOP); belfry(F, 7.0)
    blind(F, 7.0, 2.1, 24.3, 30.0, 1.7, 0.16, PALE); F.casing(F.o[-1], 0.2, dim(B, 0.9), 0.02, 'brick'); pale(F, 2.0, 5.8, 25.0); pale(F, 8.2, 11.6, 25.0)
    ledge(F, 0, 8.0, 23.7, 0.2, 0.5); ledge(F, 0, 8.0, 22.4, 0.32, 0.5); ledge(F, 8.0, F.L, 22.0, 0.2, 0.4, 0x4a5a52)
    eaves(F, 22.25, 'arches', 0.9, 7.2, gut=False, steps=False); heads(F, 0.9, 7.2, 22.25); eaves(F, 21.85, 'arches', 8.0, 13.0, gut=False, steps=False); heads(F, 8.0, 13.0, 21.85)
    lancets(F, 4.15, 4, 0.76, 0.22); pale(F, 2.0, 6.2, 15.7, 0.65); ledge(F, 0, F.L, 14.3, 0.26, 0.4, 0x55685f); eaves(F, 14.1, 'arches', 0.5, 8.0, gut=False, steps=False); pale(F, 2.0, 9.0, 10.4, 0.4); F.done(ends='')
    # the street's side towards the north: the same tower without the mends of the south
    F = wall(*sides[1], top=TOP); belfry(F, 6.4); pale(F, 2.0, F.L - 2, 25.0); ledge(F, 0, F.L, 22.4, 0.3, 0.5); eaves(F, 22.25, 'arches', 0.6, F.L - 0.6, gut=False, steps=False); heads(F, 0.6, F.L - 0.6, 22.25)
    lancets(F, 9.2, 4); pale(F, 6.4, 12.2, 15.7, 0.65); ledge(F, 0, F.L, 14.3, 0.26, 0.4, 0x55685f); eaves(F, 14.1, 'arches', 5.4, F.L - 0.5, gut=False, steps=False); F.done(ends='')
    # over the nave's roof
    F = wall(*sides[2], top=TOP, y0=16.0); belfry(F, 6.0); F.done(ends='')
    west(*sides[3])
    # the eaves: a stepped cornice, painted
    for a, b in sides:
        F = t.front(a, b, 39.95, TOP, CORN, part='plaster', proud=0.0); F.mould(0, F.L, TOP - 0.15, [(0, 0), (0.12, 0.04), (0.12, 0.18), (0.3, 0.3), (0.3, 0.44), (0.52, 0.56), (0.52, 0.7), (0, 0.7)], CORN, 'plaster', True)
    spire()


def lancets(F, c, n, w=0.92, gap=0.3, y0=17.0, y1=20.1):
    """Slim blind lancets side by side, pale rounds over every two."""
    for i in range(n): x = c + (i - (n - 1) / 2) * (w + gap); blind(F, x, w, y0, y1, 0.75, 0.13, PALE); F.casing(F.o[-1], 0.11, dim(B, 0.88), 0.015, 'brick')
    for i in range(n - 1): disc(F, c + (i - (n - 2) / 2) * (w + gap), y1 + w * 0.46, w / 2, PALE, 0.02, 12, dim(B, 0.88))
    ledge(F, c - n * (w + gap) / 2, c + n * (w + gap) / 2, y0 - 0.35, 0.2, 0.3)


def west(a, b):
    """The front with the great doorway: a gable of fifteen terracotta people over five orders of brick, rows of slim niches over it."""
    F = wall(a, b, top=TOP); c = F.L / 2; N = F.dirs()[0]
    for i, x in enumerate((-4.1, -1.4, 1.4, 4.1)):                               # (four tall niches as deep as the wall's outer brick, louvres high up in the middle ones)
        hi = 37.2 if abs(x) < 2 else 36.2; opening(F, c + x, 0.85, 26.6, hi, 0.7, orders=2, order=0.24, deep=0.16, fill='louvres' if abs(x) < 2 else 'brick', tone=dim(B, 0.86), sill=0x4a5a52, step=2.6)
        if abs(x) < 2: F.quad('brick', [(c + x - 0.43, -0.44, 26.6), (c + x + 0.43, -0.44, 26.6), (c + x + 0.43, -0.44, 32.8), (c + x - 0.43, -0.44, 32.8)], dim(B, 0.86), N)
    pale(F, 0.6, F.L - 0.6, 38.3, 0.45); pale(F, 1.0, F.L - 1.0, 24.9); ledge(F, 0, F.L, 22.4, 0.3, 0.5); eaves(F, 22.25, 'arches', 0.4, F.L - 0.4, gut=False, steps=False); heads(F, 0.4, F.L - 0.4, 22.25)
    n = 9; g = (F.L - 2.2) / n
    for i in range(n): x = 1.1 + g * (i + 0.5); blind(F, x, g - 0.42, 16.6, 20.5, 0.55, 0.16, PALE if 19 else B); F.quad('brick', [(x - g / 2 + 0.21, -0.12, 16.6), (x + g / 2 - 0.21, -0.12, 16.6), (x + g / 2 - 0.21, -0.12, 19.3), (x - g / 2 + 0.21, -0.12, 19.3)], dim(B, 0.92), N)
    ledge(F, 0, F.L, 14.3, 0.26, 0.4, 0x55685f); eaves(F, 14.1, 'arches', 0.3, 2.3, gut=False, steps=False); eaves(F, 14.1, 'arches', F.L - 2.3, F.L - 0.3, gut=False, steps=False)
    pale(F, 0.8, F.L - 0.8, 15.6, 0.45)
    # the porch: 1.7 m before the wall, its gable steep, the doorway stepping in through it
    out, h, y0, yk, top = 1.7, 4.0, FOOT, 8.6, 15.4; G = t.front(F_(F, c - h, out), F_(F, c + h, out), [(0, yk), (h, top), (2 * h, yk)], y0, B, part='brick', proud=0.0, yg=lambda s: 4.15, foot=0.9)
    # (open, and wider than in life, 2.1 m: a car drives in here, jaanihall.py; the tower's own wall behind the porch is cut out over the whole doorway)
    A = opening(G, h, WAY, 4.15, 8.3, 2.2, orders=5, order=0.26, deep=0.27, fill=None, sill=None, step=1.3, n=4); F.cut(c, WAY, 4.15, 8.3, 'point', 2.2, 0.12)
    for i in range(6):                                                           # (a slim round shaft in every step)
        for g_ in (-1, 1): x = h + g_ * (WAY / 2 + 0.26 * i + 0.02); p = G.P(x, -0.27 * (5 - i) - 0.02, 0); (G.kf or k).lathe('brick', p[0], p[1], [(0.075, 4.2), (0.075, 7.0), (0.11, 7.05), (0.11, 7.2)], BP, 6)
    G.box('stone', h - WAY / 2 - 0.3, h + WAY / 2 + 0.3, -1.75, 0.4, 3.6, 4.16, 0xb9aea2, 'b')
    rows = ((9.85, 7, 0.64), (11.2, 5, 0.64), (12.5, 3, 0.64)); m = 0
    for y, n, w in rows:
        for i in range(n):
            x = h + (i - (n - 1) / 2) * w
            o = G.cut(x, 0.46, y, y + 1.08, 'point', 0.3, 0.22); G.pane(o, o['s0'], o['s1'], y, y + 1.08, 0.22, dim(B, 0.7), 'brick'); G.casing(o, 0.07, BP, 0.03, 'brick'); p = G.P(x, -0.06, 0); W_.statue(m, *p[:2], y + 0.02, 0.98, G.n, dim(TERRA, 0.98 + 0.05 * (m % 3)), 'stone', 120, to=plain); m += 1
        G.box('brick', h - n * w / 2, h + n * w / 2, 0, 0.09, y - 0.2, y - 0.06, BP, 'b')
    G.done(ends='')
    for g_ in (-1, 1):                                                           # (its roof of green tiles, the brick under it, its sides)
        a0, r0 = c + g_ * (h + 0.35), c; e = lambda x, o, y: (x, o, y); n_ = (F.d[0] * g_, F.d[1] * g_, 0.6)
        F.quad('pantiles', [(a0, 0, yk - 0.6), (a0, out + 0.28, yk - 0.6), (r0, out + 0.28, top + 0.2), (r0, 0, top + 0.2)], GLAZE, n_); F.quad('pantiles', [(a0, out + 0.28, yk - 0.9), (a0, out + 0.28, yk - 0.6), (r0, out + 0.28, top + 0.2), (r0, out + 0.28, top - 0.1)], dim(GLAZE, 0.86), N)
        F.quad('brick', [(c + g_ * h, 0, FOOT), (c + g_ * h, out, FOOT), (c + g_ * h, out, yk), (c + g_ * h, 0, yk)], B, (F.d[0] * g_, F.d[1] * g_, 0))
        F.box('stone', c + g_ * h - 0.3, c + g_ * h + 0.3, out - 0.3, out + 0.12, FOOT, 5.4, 0xb9aea2, 'b')
    F.done(ends='')


def F_(F, s, o):
    """A place on a front in the church's own frame."""
    a = math.radians(16.3); x, z = F.P(s, o, 0)[0], F.P(s, o, 0)[1]; return (x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a))


def spire():
    """The square eaves flare out, eight sides rise from them steep and plain; seams of sheet, a gilt ball and the cock."""
    c = ((U0 + U1) / 2, 0.0); hx, hz = 7.15, 6.65; T = t.turn(c, 0); r, y1, y2 = 4.75, 43.0, 61.6; ya = 39.95; R_ = r / math.cos(math.pi / 8); V = [math.radians(22.5 + 45 * i) for i in range(9)]; fine = T.small()
    E = [(R_ * math.cos(a), R_ * math.sin(a)) for a in V]; C = [(hx, hz), (-hx, hz), (-hx, -hz), (hx, -hz)]
    seam = lambda a, b, w=0.05: fine.bar('concrete', a, b, w, 0.07, dim(ROOF, 1.12), 'az')
    for i, (p, e, n) in enumerate((((-1, 0, 1), 0, (0, 1)), ((0, 0, 0), 0, (0, 0)))[:0]): pass
    for i in range(4):                                                            # (corner i lies between the faces 2i and 2i + 1 of the eight: one triangle; the four sides slope between)
        a, b = E[2 * i], E[2 * i + 1]; m = C[i]; T.face('concrete', [(*m, ya), (*a, y1), (*b, y1)], dim(ROOF, 1.05), (m[0], m[1], 9)); seam((*m, ya), (*a, y1), 0.09); seam((*m, ya), (*b, y1), 0.09)
        m2 = C[(i + 1) % 4]; b2 = E[(2 * i + 2) % 8]; mid = ((m[0] + m2[0]) / 2, (m[1] + m2[1]) / 2); T.face('concrete', [(*m, ya), (*m2, ya), (*b2, y1), (*b, y1)], dim(ROOF, 0.97 + 0.04 * (i % 2)), (mid[0], mid[1], 7))
        for j in range(1, 14):
            g = j / 14; p = (m[0] + (m2[0] - m[0]) * g, m[1] + (m2[1] - m[1]) * g); x = (b[0] + (b2[0] - b[0]) * g, b[1] + (b2[1] - b[1]) * g); seam((*p, ya), (*x, y1))
        T.face('concrete', [(*m, ya), (*m2, ya), (*m2, ya - 0.16), (*m, ya - 0.16)], dim(ROOF, 0.8), (mid[0], mid[1], 0)); inn = lambda p_: (p_[0] * 0.92, p_[1] * 0.92); T.face('plaster', [(*m, ya - 0.16), (*m2, ya - 0.16), (*inn(m2), ya - 0.12), (*inn(m), ya - 0.12)], dim(CORN, 0.8), (0, 0, -1))
    L = [(r, y1), (3.5, 47.4), (2.35, 52.4), (1.15, 57.4), (0.14, y2)]
    for i in range(8):
        a, b = V[i], V[i + 1]; m = (a + b) / 2
        for (r0, h0), (r1, h1) in zip(L, L[1:]):
            q0, q1 = r0 / math.cos(math.pi / 8), r1 / math.cos(math.pi / 8); T.face('concrete', [(q0 * math.cos(a), q0 * math.sin(a), h0), (q0 * math.cos(b), q0 * math.sin(b), h0), (q1 * math.cos(b), q1 * math.sin(b), h1), (q1 * math.cos(a), q1 * math.sin(a), h1)], dim(ROOF, 0.95 + 0.07 * (i % 2)), (math.cos(m), math.sin(m), 0.25))
            for e in ((0.0, 0.33, 0.67) if r0 > 2 else (0.0,)): x0 = [(1 - e) * math.cos(a) + e * math.cos(b), (1 - e) * math.sin(a) + e * math.sin(b)]; seam((q0 * x0[0], q0 * x0[1], h0), (q1 * x0[0], q1 * x0[1], h1), 0.1 if e == 0 else 0.05)
    T.lathe('metal', 0, 0, [(0.16, y2 - 0.3), (0.12, y2 + 0.5), (0.07, y2 + 0.6), (0.07, 64.6)], ROOF, 6); T.lathe('paint', 0, 0, [(0.05, 62.1), (0.3, 62.25), (0.42, 62.55), (0.3, 62.85), (0.05, 63.0)], GOLD, 10); W_.cutout(c, 20, [(x * 0.62, 63.2 + y * 0.72) for x, y in COCK], 0.06, GOLD)
    for g in (-1, 1): T.box('metal', -0.5, 0.5, g * 5.55 - 0.3, g * 5.55 + 0.3, 41.2, 41.9, 0xb8bcb8, 'b')              # (the small hatches low in the skirt)


# ---------------------------------------------------------------- the nave and its aisles
BUT = [21.2, 15.6, 10.1, 4.5, -1.2, -7.0]                                        # its buttresses, west of the choir


def nave():
    a0, a1 = -7.0, 21.7
    for g in (1, -1):
        F = wall((a0, 6.0), (a1, 6.0), 22.7, y0=15.0) if g > 0 else wall((a1, -6.0), (a0, -6.0), 22.7, y0=15.0); s = (lambda u: u - a0) if g > 0 else (lambda u: a1 - u)
        for u0, u1 in zip(BUT, BUT[1:]):
            opening(F, s((u0 + u1) / 2), 1.75, 18.2, 20.75, 0.87, 'round', 2, 0.24, 0.16, 3, bars=0.6)
        for u in BUT[1:-1]: W_.buttress(F, s(u), 0.75, 0.5, 21.2, cap=0x4a5a52, foot=15.0)
        eaves(F, 22.7, 'arches'); F.done(ends='')
        for u in BUT[2:5:2]: F.pipe(s(u) + 0.6, 18.0, 22.4, 0x4a4543, 0.07)
    y, r, e = 22.72, 30.05, 6.45
    slope((a0, e), (a1, e), None, None, (a0, 0.0), (a1, 0.0), y, None, r, ROOF, 0.75); slope((a1, -e), (a0, -e), None, None, (a1, 0.0), (a0, 0.0), y, None, r, dim(ROOF, 0.97), 0.75); t.bar('concrete', (a0, 0, r), (a1, 0, r), 0.4, 0.14, dim(ROOF, 1.1), 'az')
    for g in (1, -1): soffit([(a0, g * e), (a1, g * e)], [(a0, g * 6.0), (a1, g * 6.0)], y - 0.05)
    for g in (1, -1):
        for u in (1.4, 12.4): dormer(u, g * 4.75, 0 if g > 0 else 180, 24.3)
    # the gable over the choir's roof, the small stone lantern on its top
    F = wall((21.7, 6.4), (21.7, -6.4), [(0, 22.7), (6.4, 30.7), (12.8, 22.7)], 15.0); F.copings(0x4a5a52, 0.14, 0.14, -0.7, 'concrete'); o = opening(F, 6.4, 0.5, 28.0, 29.1, 0.3, orders=1, order=0.14, deep=0.2, fill='louvres', sill=None); F.done(ends='lr')
    t.box('concrete', 20.9, 21.9, -0.5, 0.5, 30.2, 31.7, 0x5b5f63, 'b'); t.box('concrete', 20.75, 22.05, -0.65, 0.65, 31.7, 31.85, 0x4b5055, 'b'); t.lathe('concrete', 21.4, 0, [(0.85, 31.85), (0.1, 32.5)], ROOF, 4); q.lathe('paint', 21.4, 0, [(0.03, 32.4), (0.03, 32.7), (0.22, 32.85), (0.22, 33.05), (0.03, 33.2), (0.03, 34.9)], GOLD, 7); q.box('metal', 20.8, 21.9, -0.025, 0.025, 34.1, 34.6, 0x2f3338, ''); q.box('metal', 21.1, 21.7, -0.03, 0.03, 33.6, 33.72, 0x2f3338, '')


def dormer(u, v, deg, y):
    """A small three-cornered hatch in a roof."""
    T = t.turn((u, v), deg); T.face('wood', [(-0.75, 0.55, y - 0.35), (0.75, 0.55, y - 0.35), (0, 0.55, y + 0.95)], 0x8d5648, (0, 1, 0)); T.face('wood', [(-0.42, 0.57, y - 0.2), (0.42, 0.57, y - 0.2), (0, 0.57, y + 0.5)], 0x45363a, (0, 1, 0))
    for g in (-1, 1): T.face('concrete', [(g * 0.95, 0.75, y - 0.45), (g * 0.95, 0.15, y - 0.45), (0, -1.0, y + 1.15), (0, 0.75, y + 1.15)], ROOF, (g, 0, 0.75))


def aisle(g):
    """One of the two aisles, g 1 the garden's, -1 the street's: tall pointed windows between buttresses, its roof leaning on the nave, higher by the tower."""
    ve, w0, w1 = 10.2 * g, -13.5 if g > 0 else -14.3, 22.3; F = wall((w0, ve), (w1, ve), 15.8) if g > 0 else wall((w1, ve), (w0, ve), 15.8); s = (lambda u: u - w0) if g > 0 else (lambda u: w1 - u)
    X = [((a + b) / 2) for a, b in zip(BUT, BUT[1:])] + [-10.6]
    for i, u in enumerate(X):
        if g > 0 and -1.0 < u < 22: continue                                           # (the later rooms stand before these)
        if g < 0 and i == 2:                                                       # (over the north door the window is short)
            opening(F, s(u), 1.75, 10.9, 13.6, 1.3, orders=2, lights=3); a, b = BUT[i + 1] + 0.42, BUT[i] - 0.42; G = wall((b, ve - 1.0), (a, ve - 1.0), 9.3); h = G.L / 2
            opening(G, h, NORTH, 4.15, 7.6, 1.6, orders=2, order=0.24, deep=0.28, fill=None, sill=None, n=4); F.cut(s(u), NORTH, 4.15, 7.6, 'point', 1.6, 0.05); G.box('stone', h - 1.9, h + 1.9, -1.05, 0.5, 3.4, 4.16, 0xb9aea2, 'b'); eaves(G, 9.3, None, gut=False); G.plinth(0.55, 0xb9aea2, 0.07, 'stone'); G.done(ends='')
            slope((b, ve - 1.4), (a, ve - 1.4), None, None, (b, ve), (a, ve), 9.3, None, 10.3, ROOF, 0.75); continue
        opening(F, s(u), 1.75, 7.7, 13.6, 1.5, orders=2, lights=3)
    for u in BUT + [w0 + 0.43]:
        if g > 0 and -0.5 < u < 22: continue
        W_.buttress(F, s(u), 0.85, 1.15, 13.4, cap=0x4a5a52)
    ledge(F, 0, F.L, 6.9, 0.16, 0.24, 0x55685f); eaves(F, 15.8, 'arches', gut=True); F.plinth(0.55, 0xb9aea2, 0.07, 'stone'); F.done(ends='')
    if g > 0: F.pipe(s(-7.8), 4.6, 15.5, 0x4a4543, 0.07)
    else:
        for u in (-1.9, 14.8): F.pipe(s(u), 4.4, 15.5, 0x4a4543, 0.07)
    e = g * 10.65; r = g * 6.0; A, C = ((-7.0, e), (w1, e)), ((-7.0, r), (w1, r)); D, E_ = ((w0 - 0.2, e), (-7.0, e)), ((w0 - 0.2, r), (-7.0, r))
    if g < 0: A, C, D, E_ = A[::-1], C[::-1], D[::-1], E_[::-1]
    slope(*A, None, None, *C, 15.75, None, 17.75, ROOF, 0.75); slope(*D, None, None, *E_, 15.75, None, 20.4, ROOF, 0.75)
    verge((w0 - 0.2, e, 15.7), (w0 - 0.2, r, 20.35)); soffit([(w0 - 0.2, e), (w1, e)], [(w0 - 0.2, ve), (w1, ve)], 15.72); x = -7.0; t.face('brick', [(x, e, 15.7), (x, r, 20.4), (x, r, 17.6)], B, (1, 0, 0))
    # its ends: to the west a leaning wall with two niches, to the east one that steps up over the roof, a tall window in a pale frame under it
    F = wall((w0, r), (w0, ve), [(0, 20.3), (4.2, 15.8)], FOOT) if g > 0 else wall((w0, ve), (w0, r), [(0, 15.8), (4.2, 20.3)], FOOT); m = 2.4 if g > 0 else 1.8
    opening(F, m, 0.9, 10.4 if g > 0 else 7.4, 14.6, 0.75, orders=1, lights=2)
    for x_, h in ((1.0, 17.6), (2.1, 16.4)): blind(F, x_ if g > 0 else 4.2 - x_, 0.6, 15.2, h, 0.4, 0.14, dim(B, 0.86), part='brick')
    F.done(ends='')
    F = wall((w1, ve), (w1, r), [(0, 16.2), (1.4, 16.2), (1.41, 17.3), (2.8, 17.3), (2.81, 18.5), (4.2, 18.5)], FOOT) if g > 0 else wall((w1, r), (w1, ve), [(0, 18.5), (1.39, 18.5), (1.4, 17.3), (2.79, 17.3), (2.8, 16.2), (4.2, 16.2)], FOOT)
    opening(F, 2.1, 1.5, 7.9 if g > 0 else 11.8, 13.6, 1.2, orders=2, order=0.2, lights=3, pale=PALE); ledge(F, 0, F.L, 14.9, 0.3, 0.5); ledge(F, 0, F.L, 7.2, 0.2, 0.3); eaves(F, 14.8, 'arches', gut=False, steps=False); F.done(ends='lr'); T = F.top
    for (a, ya), (b, yb) in zip(T[::2], T[1::2]): p0, p1 = F.P(a, 0, 0), F.P(b, 0, 0); F.quad('concrete', [(a, 0.08, ya), (b, 0.08, ya), (b, -0.6, ya), (a, -0.6, ya)], 0x4a5a52, (0, 0, 1))
    B_ = -0.6
    for i, (a, ya) in enumerate(T[:-1]):
        b, yb = T[i + 1]
        if b - a > 0.1: F.quad('brick', [(a, B_, ya), (b, B_, ya), (b, B_, 15), (a, B_, 15)], B, (-F.n[0], -F.n[1], 0))
        else: lo, hi = sorted((ya, yb)); F.quad('brick', [(a, 0, lo), (a, B_, lo), (a, B_, hi), (a, 0, hi)], B, (F.d[0] * (1 if yb < ya else -1), F.d[1] * (1 if yb < ya else -1), 0))


# ---------------------------------------------------------------- the choir
def choir():
    e, C = 19.0, [(21.7, 6.5), (33.4, 6.5), (37.0, 3.1), (37.0, -2.8), (33.4, -6.2), (21.7, -6.2)]; DK = 0x55685f
    for i, (a, b) in enumerate(zip(C, C[1:])):
        F = wall(a, b, e); long_ = i in (0, 4); X = [3.0, 6.3, 9.6] if i == 0 else [2.1, 5.4, 8.7] if i == 4 else [F.L / 2]
        for x in X: opening(F, x, 1.45, 8.3 if i != 4 or x < 4 else 12.6, 16.3, 1.35, orders=2, order=0.22 if long_ else 0.26, lights=2 if long_ else 3, sill=DK)
        for x in ([4.65, 7.95] if i == 0 else [3.75, 7.05] if i == 4 else []): W_.buttress(F, x, 0.8, 0.95, 15.4, 17.6, 0.55, 0x4a5a52)
        ledge(F, 0, F.L, 7.3, 0.2, 0.34, DK); eaves(F, e, 'arches', gut=True); F.plinth(0.55, 0xb9aea2, 0.07, 'stone')
        if i == 0: F.pipe(1.0, 4.2, 18.7, 0x3d3a3b, 0.08); F.pipe(F.L - 0.4, 4.2, 18.7, 0x3d3a3b, 0.08)
        F.done(ends='')
    for i in range(1, 5):                                                             # (the buttresses at the corners of the apse stand out along the corner's own middle)
        (a, b, c) = (C[i - 1], C[i], C[i + 1]) if i < 5 else None; d0 = (b[0] - a[0], b[1] - a[1]); d1 = (c[0] - b[0], c[1] - b[1]); l0, l1 = math.hypot(*d0), math.hypot(*d1)
        n = (-(d0[1] / l0 + d1[1] / l1), (d0[0] / l0 + d1[0] / l1)); l = math.hypot(*n); n = (n[0] / l, n[1] / l); T = t.turn(b, math.degrees(math.atan2(n[1], n[0])) - 90); w = 0.42
        for y0, y1, o0, o1 in ((FOOT, 7.6, 1.45, 1.15), (7.6, 14.6, 1.15, 0.7), (14.6, 17.6, 0.7, 0.05)):
            h = (o0 - o1) * 0.8; T.box('brick', -w, w, -0.5, o0, y0, y1 - h, B, 'bnt'); T.face('concrete', [(-w - 0.05, o0 + 0.05, y1 - h), (w + 0.05, o0 + 0.05, y1 - h), (w + 0.05, o1, y1), (-w - 0.05, o1, y1)], 0x4a5a52, (0, 1, 1.2))
            for g in (-1, 1): T.face('brick', [(g * w, o0, y1 - h), (g * w, -0.5, y1 - h), (g * w, -0.5, y1), (g * w, o1, y1)], B, (g, 0, 0))
        T.box('stone', -w - 0.06, w + 0.06, 0, 1.52, FOOT, 4.5, 0xb9aea2, 'b')
    y, r, o = 19.0, 26.75, 0.42; r0, r1 = (21.8, 0.15), (30.7, 0.15); E = [(21.8, 6.95), (33.6, 6.95), (37.45, 3.3), (37.45, -3.0), (33.6, -6.65), (21.8, -6.65)]
    slope(E[0], E[1], None, None, r0, r1, y, None, r, ROOF, 0.75); slope(E[4], E[5], None, None, r1, r0, y, None, r, dim(ROOF, 0.96), 0.75)
    for i in (1, 2, 3): slope(E[i], E[i + 1], None, None, r1, r1, y, None, r, dim(ROOF, 1.03 - 0.03 * i), 0.8)
    soffit(E, C, y - 0.06); t.bar('concrete', (*r0, r), (*r1, r), 0.36, 0.14, dim(ROOF, 1.1), 'az'); q.lathe('paint', *r1, [(0.05, r), (0.05, r + 0.6), (0.24, r + 0.75), (0.24, r + 0.95), (0.03, r + 1.1), (0.03, r + 2.6)], GOLD, 7)
    for a, b, c_, d in ((-0.42, 0.42, 1.9, 2.06), (-0.08, 0.08, 1.45, 2.6)): q.box('metal', r1[0] + a, r1[0] + b, r1[1] - 0.03, r1[1] + 0.03, r + c_, r + d, 0x2f3338, '')
    dormer(34.6, 0.1, -90, 21.9)
    # the low room on the street's side
    F = wall((29.0, -10.9), (22.4, -10.9), 9.4); opening(F, 2.0, 0.8, 6.0, 8.0, 0.5, orders=1, order=0.16, lights=2); opening(F, 4.8, 0.8, 6.0, 8.0, 0.5, orders=1, order=0.16, lights=2); eaves(F, 9.4, None, gut=True); F.plinth(0.55, 0xb9aea2, 0.07, 'stone'); F.done(ends='')
    F = wall((29.0, -6.2), (29.0, -10.9), [(0, 11.3), (4.7, 9.4)], FOOT); F.door(2.4, 1.0, 4.2, 6.5, 'seg', 0.2, 0x6f4636, 1, kind='plank', depth=0.3); F.plinth(0.55, 0xb9aea2, 0.07, 'stone'); F.done(ends=''); slope((29.3, -11.3), (22.3, -11.3), None, None, (29.3, -6.2), (22.3, -6.2), 9.35, None, 11.4, ROOF, 0.75); verge((29.3, -11.3, 9.3), (29.3, -6.2, 11.35))


# ---------------------------------------------------------------- what was added on the garden's side
def chapel():
    """The Baroque chapel at the tower's foot: yellow plaster, white pilasters under capitals, a bellied roof."""
    u0, u1, v1, y1 = -20.6, -14.4, 11.4, 8.3
    for a, b in (((u0, v1), (u1, v1)), ((u0, 5.9), (u0, v1)), ((u1, v1), (u1, 9.9))):
        F = t.front(a, b, y1, FOOT, YEL, part='plaster', proud=0.0, yg=lambda s: 4.15, foot=0.9); L = F.L
        if L > 3:
            for x0, x1 in ((0.08, 0.72), (L - 0.72, L - 0.08)): F.pilaster(x0, x1, 4.6, y1 - 0.05, WH, 0.1); F.box('plaster', x0 - 0.06, x1 + 0.06, 0, 0.16, y1 - 0.75, y1 - 0.62, WH, ''); [F.box('plaster', x0 + 0.05 + 0.2 * j, x0 + 0.17 + 0.2 * j, 0.1, 0.17, y1 - 0.6, y1 - 0.2, WH, 'b') for j in range(3)]
            if L > 6: F.win(L / 2 + 0.1, 1.15, 5.2, 7.0, (2, 4), case=0.24, cc=WH, frame=0x5a3d36, sill=0xcfc9bd)
            else: o = F.cut(L / 2, 0.8, 5.0, 7.3, None, 0, 0.12); F.pane(o, o['s0'], o['s1'], 5.0, 7.3, 0.12, dim(YEL, 0.96), 'plaster'); F.casing(o, 0.16, WH, 0.05)
        F.box('plaster', 0, L, 0, 0.07, FOOT, 4.75, 0xd8cfc0, 'b'); F.mould(0, L, y1, [(0, 0), (0.12, 0), (0.12, 0.22), (0.18, 0.3), (0.18, 0.62), (0.34, 0.74), (0.46, 0.86), (0.46, 0.98), (0, 1.0)], WH, 'plaster', True); F.done(ends='')
    ya = y1 + 1.0; c = lambda e: [(u0 - 0.5 + e, 5.9), (u0 - 0.5 + e, v1 + 0.5 - e), (u1 + 0.4 - e, v1 + 0.5 - e), (u1 + 0.4 - e, 9.0)]; Z = [(0.0, ya), (0.5, ya + 0.38), (1.4, ya + 0.72), (2.7, ya + 0.95)]
    for (e0, a), (e1, b) in zip(Z, Z[1:]):
        A, C = c(e0), c(e1)
        for (p, p1), (r, r1), n in zip(zip(A, A[1:]), zip(C, C[1:]), ((-1, 0), (0, 1), (1, 0))): d = (b - a); t.face('concrete', [(*p, a), (*p1, a), (*r1, b), (*r, b)], dim(ROOF, 1.02), (n[0] * d, n[1] * d, e1 - e0))
    A = c(2.7); t.face('concrete', [(A[1][0], 5.9, ya + 1.02), (*A[1], ya + 0.95), (*A[2], ya + 0.95), (A[2][0], 5.9, ya + 1.02)], ROOF, (0, 0, 1))
    F = t.front((u0, v1), (u1, v1), y1, FOOT, YEL, proud=0.0); F.pipe(1.0, 4.2, ya, 0x4a4543, 0.07, 0.3)


def rooms():
    """The sacristy under its long roof, the gabled wing with the tall window and the chimney, the low stair house beside it."""
    a, b = -0.9, 9.9; F = wall((a, 17.4), (b, 17.4), 10.7)
    for x in (2.0, 5.3, 8.6): opening(F, x, 1.0, 5.6, 8.2, 0.55, 'round', 2, 0.18, 0.14, 2, bars=0.5)
    eaves(F, 10.7, 'arches', gut=True); F.plinth(0.7, 0xb9aea2, 0.07, 'stone'); F.done(ends='')
    F = wall((a, 10.2), (a, 17.4), [(0, 14.3), (7.2, 10.7)], FOOT); opening(F, 3.6, 1.2, 6.2, 9.4, 0.9, orders=2, order=0.2, lights=2); F.plinth(0.7, 0xb9aea2, 0.07, 'stone'); F.done(ends=''); slope((a - 0.3, 17.85), (b, 17.85), None, None, (a - 0.3, 10.2), (b, 10.2), 10.62, None, 14.4, ROOF, 0.75); verge((a - 0.3, 17.85, 10.57), (a - 0.3, 10.2, 14.35))
    # the porch before it
    t.box('brick', 1.0, 4.9, 17.4, 18.5, FOOT, 8.0, B, 'bnt'); F = wall((1.0, 18.5), (4.9, 18.5), 8.0); F.door(1.95, 1.3, 4.05, 6.7, 'seg', 0.3, 0x6f4636, 2, kind='plank', depth=0.3); F.plinth(0.5, 0xb9aea2, 0.07, 'stone'); F.done(ends=''); slope((0.75, 18.85), (5.15, 18.85), None, None, (0.75, 17.4), (5.15, 17.4), 7.95, None, 9.1, ROOF, 0.75); verge((0.75, 18.85, 7.9), (0.75, 17.4, 9.05)); verge((5.15, 18.85, 7.9), (5.15, 17.4, 9.05))
    # the wing
    c, u0, u1, v1, e, r = 13.35, 9.8, 16.9, 18.0, 16.6, 19.6; F = wall((u0, v1), (u1, v1), [(0, e), (c - u0, r + 0.35), (u1 - u0, e)], FOOT); opening(F, c - u0, 2.2, 8.6, 15.6, 1.9, orders=3, order=0.22, deep=0.16, lights=4); opening(F, c - u0, 1.4, 4.9, 6.9, 0.35, 'round', 1, 0.16, 0.2, 2, bars=0.5, sill=0xb9aea2); ledge(F, 0, F.L, 7.7, 0.18, 0.3, 0x55685f); F.copings(0x4a5a52, 0.14, 0.14, -0.4, 'concrete'); F.plinth(0.7, 0xb9aea2, 0.07, 'stone'); F.done(ends='')
    for x, p, y0 in ((u0, -1, 10.0), (u1, 1, FOOT)):
        F = wall((x, 10.0), (x, v1), e, y0=y0) if p < 0 else wall((x, v1), (x, 10.0), e, y0=y0); opening(F, 3.2 if p > 0 else 5.0, 1.7, 13.1, 15.4, 0.75, orders=1, order=0.2, lights=4, bars=0.5); eaves(F, e, None, gut=True); F.done(ends='')
    slope((u1 + 0.4, v1), (u1 + 0.4, 6.2), None, None, (c, v1), (c, 6.2), e - 0.1, None, r, ROOF, 0.75); slope((u0 - 0.4, 6.2), (u0 - 0.4, v1), None, None, (c, 6.2), (c, v1), e - 0.1, None, r, dim(ROOF, 0.97), 0.75); t.bar('concrete', (c, 6.2, r), (c, v1, r), 0.36, 0.14, dim(ROOF, 1.1), 'az')
    t.box('brick', u1 - 0.1, u1 + 0.75, v1 - 1.1, v1 + 0.15, 9.0, 20.3, B, 'b'); t.box('brick', u1 - 0.2, u1 + 0.85, v1 - 1.2, v1 + 0.25, 20.0, 20.3, dim(B, 0.92), ''); t.box('brick', u1 - 0.1, u1 + 0.75, v1 - 1.1, v1 + 0.15, 20.3, 20.6, dim(B, 0.8), 'b')
    # the stair house: its roof falls to the east with two hatches
    x1, v2 = 23.4, 18.3; F = wall((x1, v2), (x1, 10.6), 7.75); [opening(F, x, 1.2, 5.0, 6.7, 0.16, 'round', 1, 0.14, 0.16, 3, bars=0.5, sill=0xb9aea2) for x in (1.8,)]; F.door(4.9, 1.05, 4.0, 6.3, 'seg', 0.2, 0x9c6238, 1, kind='plank', depth=0.28); opening(F, 6.8, 0.5, 5.0, 6.7, 0.1, 'round', 1, 0.12, 0.16, 1, bars=0.5, sill=0xb9aea2); eaves(F, 7.75, None, gut=True); F.plinth(0.7, 0xb9aea2, 0.07, 'stone'); F.done(ends='')
    F = wall((u1, v2), (x1, v2), [(0, 12.3), (x1 - u1, 7.75)], FOOT); opening(F, 2.2, 1.2, 5.0, 7.2, 0.5, orders=1, order=0.16, lights=2, bars=0.5); F.plinth(0.7, 0xb9aea2, 0.07, 'stone'); F.done(ends=''); F = wall((x1, 10.6), (u1, 10.6), [(0, 7.75), (x1 - u1, 12.3)], FOOT); F.done(ends='')
    slope((x1 + 0.4, v2 + 0.3), (x1 + 0.4, 10.3), None, None, (u1, v2 + 0.3), (u1, 10.3), 7.6, None, 12.4, ROOF, 0.75); verge((x1 + 0.4, v2 + 0.3, 7.55), (u1, v2 + 0.3, 12.35)); verge((x1 + 0.4, 10.3, 7.55), (u1, 10.3, 12.35))
    for v in (12.6, 16.2): dormer(20.9, v, -90, 9.7)


def yard():
    """The low wall of field stones along the street under its slabs, the iron lantern at the chapel."""
    L, top = [(-30.4, -10.0), (-28.86, -3.5), (-27.0, 3.5), (-26.6, 5.0), (-24.8, 12.0), (-23.0, 19.0), (-21.6, 24.6)], 6.08
    for a, b in zip(L, L[1:]):
        if a == L[1]: continue                                                        # (open before the great doorway, for the cars that drive in: a way of setts goes down to it from the street)
        d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d); T = t.turn(a, math.degrees(math.atan2(d[1], d[0]))); y0 = 3.4
        for g in (-1, 1): T.face('rubble', [(0, g * 0.25, y0), (l, g * 0.25, y0), (l, g * 0.25, top), (0, g * 0.25, top)], 0xa9998a, (0, g, 0))
        n = max(1, round(l / 1.1))
        for i in range(n): x0, x1 = l * i / n + 0.015, l * (i + 1) / n - 0.015; T.box('concrete', x0, x1, -0.36, 0.36, top, top + 0.1, dim(0xbdb6ab, 0.96 + 0.05 * (i % 2)), '')
        S.wall(P(*a), P(*b), top=6.15, half=0.3, both=True)
    u0, u1, y0, y1 = -27.9, -22.4, 5.36, 4.15; Q = [(-28.9, -3.5), (u1, -3.5), (u1, 3.5), (-27.0, 3.5)]; at = lambda u: y1 + (y0 - y1) * min(1.0, max(0.0, (u1 - u) / (u1 - u0)))
    S.slab([P(u0, -3.5), P(u1, -3.5), P(u1, 3.5), P(u0, 3.5)], [(*P(u0, -3.5), y0), (*P(u1, -3.5), y1), (*P(u1, 3.5), y1)])
    for i in range(5): a, b = u0 + (u1 - u0) * i / 5, u0 + (u1 - u0) * (i + 1) / 5; t.face('setts', [(a, -3.5, at(a)), (b, -3.5, at(b)), (b, 3.5, at(b)), (a, 3.5, at(a))], 0xb3aaa0, (0, 0, 1))
    gate = [P(-31.5, -4.2), P(-21, -4.2), P(-21, 4.2), P(-30, 4.2)]; S.clear(*gate); S.ground('setts', *gate)            # (nor any shrub in the way in)
    for g in (-1, 1): t.face('rubble', [(u0, g * 3.5, 3.4), (u1, g * 3.5, 3.4), (u1, g * 3.5, y1), (u0, g * 3.5, y0)], 0xa9998a, (0, g, 0)); t.bar('concrete', (u0, g * 3.5, y0 + 0.02), (u1, g * 3.5, y1 + 0.02), 0.22, 0.16, 0xbdb6ab)
    for p in (L[0], L[1], L[2], L[-1]): t.box('rubble', p[0] - 0.42, p[0] + 0.42, p[1] - 0.42, p[1] + 0.42, 3.4, 6.1, 0xa9998a, 'b')
    F = wall((-14.3, 10.2), (-7, 10.2), 8.0); s, y = 1.2, 8.2; K = f
    F.k = K; F.box('paint', s - 0.03, s + 0.03, 0, 0.95, y, y + 0.06, 0x2c2d32, ''); F.box('paint', s - 0.03, s + 0.03, 0, 0.05, y - 0.7, y + 0.2, 0x2c2d32, ''); K.tube('paint', [F.P(s, 0.03, y - 0.6), F.P(s, 0.45, y - 0.45), F.P(s, 0.85, y)], 0.022, 0x2c2d32, 5); p = F.P(s, 0.95, 0)
    K.lathe('lamp', p[0], p[1], [(0.12, y + 0.12), (0.24, y + 0.75)], 0xffdca2, 6, cap=False); K.lathe('paint', p[0], p[1], [(0.03, y), (0.14, y + 0.12)], 0x2c2d32, 6, cap=False); K.lathe('paint', p[0], p[1], [(0.3, y + 0.75), (0.16, y + 0.92), (0.05, y + 1.0), (0.03, y + 1.15)], 0x2c2d32, 6)


tower(); nave(); aisle(1); aisle(-1); choir(); chapel(); rooms(); yard()
if __name__ == '__main__':
    S.house(370, 1280, 2568, hide=True, r=60)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k])
    S.save(dict(main=k, fine=f))
