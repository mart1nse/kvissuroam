"""Inside the Vanemuine concert house (Vanemuise 6, 1970): off the terrace by any of its three glass doors into the foyer, by one of two doors into the great hall,
down the aisle beside the seats, up a ramp onto the stage, past the piano and back up the other aisle (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks
in every city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan"). Its outside is landmarks.py's kh_block, its
terrace, ramp and steps are src/world/kontserdimaja.js's and stay as they were.
Known: the three doors and the terrace (street photographs), the block over them and the brick box of the hall behind it (the survey: 20 by 40 m, 17 m high); from the
house's own page (vanemuine.concert.ee): a hall of 400 m2, 11 m high, for up to 900. No floor plan was found. Guessed: that hall and foyer lie level with the terrace, the
seats, the stage's size and its two ramps, the balcony, cloakroom, café and lamps.
Run: /tmp/bv/bin/python tools/tartu/blender/vanemuinehall.py (then landmarks.py --file kontserdimaja, if its doors changed)"""
from inside import *

DS, DV = (0.770, -0.637), (0.637, 0.770); AT = lambda s, v: (1485.0 + DS[0] * s + DV[0] * v, 3237.5 + DS[1] * s + DV[1] * v)      # (kontserdimaja.js's own frame)
FL, CE, HEAD, HI = 20.0, 23.7, 22.86, 31.0
U1, VB, H0, H1, VE = 37.0, -13.8, 9.7, 30.3, -41.2                      # (the foyer's end by the yard and its back, the hall's sides and its end)
OUT = [(0.3, 0), (U1, 0), (U1, VB), (H1, VB), (H1, VE), (H0, VE), (H0, VB), (0.3, VB)]
begin('vanemuinehall', AT(41, 5.6), AT(0, 5.6), OUT, FL, CE, HEAD, 28.0); H.banked = True
DOORS = ((25.1, 4.5, 'the west door'), (14.2, 5.3, 'the middle door'), (5.5, 3.5, 'the east door'))
for u, w, n in DOORS: door(n, (u, 0), w, 0.4, g=FL)
GATES, GW = (12.5, 27.5), 4.6; A0, A1 = 10.0, 30.0; S0, S1 = 15.0, 25.0   # (the doors from the foyer into the hall; its inner sides; the seats' block)
STAGE, RISE, RAMP, LIP = 0.85, 5.0, -34.6, -33.2; HB = -40.9; V0 = VB - 0.5
TERRA, WALNUT, PLASTER, SLAT, PLUSH, BRASS, INK, COAL = 0xb3a79c, 0x8a6249, 0xe6dfd4, 0xb98a62, 0x9c4f5f, 0xc9a557, 0x3a3336, 0x3f3f47
k = kit('in')

# ---------------------------------------------------------------- floors and ceilings
FOYER, HALL_ = box(0.3, VB, U1, 0), box(H0, VE, H1, VB)
hall(FOYER, 'lit slabs', lambda i, j: (TERRA, dim(TERRA, 0.94), 0xa99b90)[(i * 2 + j) % 3], PLASTER, size=1.125, csize=2.25)
up = lambda v: FL + STAGE * (RAMP + RISE - v) / RISE
wood = lambda i, j: dim(0x8e6242, 0.9 + 0.16 * ((i * 5 + j * 3) % 4) / 3)
aisles = [box(H0, RAMP, S0, RAMP + RISE), box(S1, RAMP, H1, RAMP + RISE)]
with level(FL + STAGE, HI):
    hall(box(H0, VE, H1, RAMP).union(box(S0, RAMP, S1, LIP)), 'lit boards', lambda i, j: dim(0xa87a52, 0.92 + 0.12 * ((i * 5 + j * 3) % 4) / 3), None, size=1.6, cy=HI)
with level(FL, HI):
    for q in aisles: hall(q, 'lit boards', 0x8f5560, None, size=1.6, plane=lambda u, v: up(v), cy=HI)
    hall(HALL_.difference(unary_union(aisles + [box(H0, VE, H1, RAMP), box(S0, RAMP, S1, LIP)])), 'lit boards', wood, None, size=1.6, cy=HI)
H.sunk = [(q, FL) for q in aisles]
H.base = [([(0.3, VB), (U1, VB), (U1, 0), (0.3, 0)], FL, CE)]


def clad(l, holes, y0, y1, low, high, at=2.4, part='lit boards', size=1.7):
    gone = unary_union(holes) if holes else Polygon()
    plate(k, l, rect(0, l.L, y0, min(y1, FL + at)).difference(gone), part, low, size)
    if y1 > FL + at: plate(k, l, rect(0, l.L, FL + at, y1).difference(gone), 'lit render', high, size)


def words(l, s, y, text, h, col=BRASS, o=0.05): letters(k, l, s, y, text, h, col, o, 'lit render')


# ---------------------------------------------------------------- the foyer
f = Line((0.6, -0.3), (U1 - 0.3, -0.3), (0, -1)); b = Line((0.6, VB + 0.02), (U1 - 0.3, VB + 0.02), (0, 1)); e = Line((0.6, VB), (0.6, -0.3), (1, 0)); w_ = Line((U1 - 0.3, VB), (U1 - 0.3, -0.3), (-1, 0))
hf = [rect(f.at(u, 0) - w / 2, f.at(u, 0) + w / 2, FL - 0.1, HEAD) for u, w, _ in DOORS]
clad(f, hf, FL, CE, 0x6f6a70, PLASTER, 2.95, 'lit slabs')
for u, w, n in DOORS:
    s = f.at(u, 0); edge(k, f, head(s, w, FL - 0.05, HEAD, 0, None), 0.0, 0.02, 'lit metal', COAL)
    out = front(u, 0)
    for i in range(3): out.sheet(kit('far'), 'lit render', out.at(u, 0) - w / 2, out.at(u, 0) + w / 2, FL + (HEAD - FL) * i / 3, FL + (HEAD - FL) * (i + 1) / 3, (0x6a5348, 0xa8896a, 0xe0c39c)[i], -0.3)
    for g in (-1, 1):                                                   # (its glass leaves, folded back into the foyer)
        x = u + g * (w / 2 - 0.03); m = Line((x, -0.32), (x, -1.5), (-g, 0)); m.sheet(kit('near'), 'clear', 0, m.L, FL + 0.05, HEAD - 0.06, 0x5a6f74, -0.02)
        for a, c, y0, y1 in ((0, 0.07, FL, HEAD - 0.04), (m.L - 0.07, m.L, FL, HEAD - 0.04), (0.07, m.L - 0.07, FL + 0.02, FL + 0.16), (0.07, m.L - 0.07, HEAD - 0.12, HEAD - 0.04)): m.block(k, 'lit metal', a, c, -0.05, 0.0, y0, y1, COAL)
        m.block(k, 'lit metal', m.L - 0.2, m.L - 0.16, 0, 0.06, FL + 0.8, FL + 1.6, BRASS, 'i')
    k.box('lit cloth', u - w / 2 + 0.2, u + w / 2 - 0.2, -3.0, -0.35, FL, FL + 0.012, 0x55525c, 'b')
hb = [rect(b.at(u, 0) - GW / 2, b.at(u, 0) + GW / 2, FL - 0.1, HEAD + 0.1) for u in GATES]
clad(b, hb, FL, CE, WALNUT, WALNUT, 3.0)
for s in np.arange(0.25, b.L, 0.5):                                     # (slats all along the wall to the hall)
    if not any(g.bounds[0] - 0.1 < s < g.bounds[2] + 0.1 for g in hb): b.block(k, 'lit wood', s - 0.06, s + 0.06, 0, 0.07, FL, CE, dim(SLAT, 0.94 + 0.12 * rnd.random()), 'itb')
for u in GATES:
    s = b.at(u, 0); edge(k, b, head(s, GW, FL - 0.05, HEAD + 0.1, 0, None), -0.55, 0.1, 'lit wood', SLAT)
    for g in (-1, 1):
        x = u + g * (GW / 2 - 0.02); m = Line((x, V0 - 0.02), (x, V0 - 2.2), (-g, 0)); m.block(k, 'lit wood', 0, m.L, -0.06, 0.0, FL + 0.02, HEAD, 0x6b4738, 'b'); m.block(k, 'lit metal', m.L - 0.2, m.L - 0.15, 0, 0.07, FL + 0.8, FL + 1.7, BRASS, 'i')
    words(b, s, HEAD + 0.27, 'KONTSERDISAAL', 0.26, BRASS, 0.09)
words(b, b.at(20, 0), FL + 2.55, 'VANEMUISE KONTSERDIMAJA', 0.34, BRASS, 0.09)
for i, (u, c, t) in enumerate(((17.0, 0x3f7fa6, 'SÜMFOONIA'), (18.5, 0xc65a6a, 'ORKESTER'), (20.0, 0xd9a24a, 'KOOR'), (21.5, 0x6a5aa0, 'KLAVER'), (23.0, 0x4f8f7c, 'KAMMER'))):       # (posters in lit frames)
    s = b.at(u, 0); b.block(k, 'lit metal', s - 0.56, s + 0.56, 0.05, 0.12, FL + 0.75, FL + 2.3, COAL, 'i')
    for j in range(4): b.sheet(k, 'lit render', s - 0.5, s + 0.5, FL + 0.8 + 0.36 * j, FL + 0.8 + 0.36 * (j + 1), mixed(c, 0xffe9d2, 0.1 + 0.18 * j), 0.125)
    k.face('lit render', [b.P(s + (0.22 + 0.1 * (i % 2)) * math.cos(q), 0.13, FL + 1.65 + (0.22 + 0.1 * (i % 2)) * math.sin(q)) for q in (math.pi * j / 6 for j in range(12))], mixed(c, 0x2b2530, 0.45), b.N); words(b, s, FL + 0.93, t, 0.13, 0xfff4e4, 0.135)
# the park's end: glass from side to side; the yard's end: the cloakroom
WP = [pane(k, e, s, 2.35, FL + 0.12, CE - 0.35, 0, None, 0.25, 'lit metal', COAL, 2, 9, DUSK, 3.2, COAL) for s in (1.6, 4.2, 6.8, 9.4, 12.0)]
clad(e, WP, FL, CE, 0x5b5d64, PLASTER, 3.4, 'lit slabs')
clad(w_, [], FL, CE, WALNUT, WALNUT, 3.0); words(w_, w_.L / 2, FL + 2.85, 'GARDEROOB', 0.32, BRASS, 0.06)
r = random.Random(4); c = Line((U1 - 3.4, -11.8), (U1 - 3.4, -4.4), (-1, 0)); counter(k, c, 0, c.L, WALNUT, 0xefe8dc, solid=True)
for u in (U1 - 1.7, U1 - 0.75):
    k.box('lit metal', u - 0.02, u + 0.02, -12.6, -3.8, FL + 1.76, FL + 1.8, BRASS, ''); [k.box('lit metal', u - 0.02, u + 0.02, v - 0.02, v + 0.02, FL, FL + 1.76, BRASS, 'tb') for v in (-12.6, -8.2, -3.8)]
    for i in range(34):
        v = -12.5 + 0.255 * i
        if r.random() < 0.72: k.box('lit cloth', u - 0.2, u + 0.2, v, v + 0.19, FL + 0.65 + 0.25 * r.random(), FL + 1.72, CLOTH[r.randrange(len(CLOTH))], 'b')
post(U1 - 1.2, -8.2, 0.9, 4.5, FL + 1.8)
# the café by the park's glass
c = Line((1.6, -12.9), (7.6, -12.9), (0, 1)); counter(k, c, 0, c.L, WALNUT, 0xefe8dc, solid=True); words(b, b.at(4.6, 0), FL + 2.55, 'KOHVIK', 0.3, BRASS, 0.09)
for i in range(3): c.block(k, 'lit metal', 0.7 + 1.1 * i, 1.5 + 1.1 * i, -0.2, 0.2, FL + 1.06, FL + 1.42, (0xc9cdd0, 0xf0d9ac, 0xe8b9a0)[i], 'b')
for i in range(16): k.lathe('lit render', 5.6 + 0.1 * (i % 8) * 1.6, -13.0 + 0.16 * (i // 8), [(0.03, FL + 1.06), (0.035, FL + 1.2)], (0xf6efe4, 0xd9a24a, 0xc97a7a)[i % 3], 5)
for u, v, q in ((1.75, -10.4, 0xc98a92), (1.75, -7.6, 0x8fa6b8), (4.2, -10.2, 0xd6b06a)): cafe(k, u, v, q, 3)
# round pillars in the terrace's own rhythm, round lamps as on the soffit outside
for u in (6.2, 19.7, 33.2): column(k, u, -7.0, 0.33, 0xe2ddd6)
for i in range(8):
    for v in (-2.6, -11.2) if i % 2 else (-2.6, -6.9, -11.2):
        u = 3.95 + 4.5 * i
        if u > U1 - 1: continue
        k.face('lit metal', [(u + 0.55 * math.cos(q), v + 0.55 * math.sin(q), CE - 0.012) for q in (math.pi * j / 7 for j in range(14))], COAL, (0, 0, -1)); k.face('lamp', [(u + 0.4 * math.cos(q), v + 0.4 * math.sin(q), CE - 0.02) for q in (math.pi * j / 6 for j in range(12))], 0xfff0d6, (0, 0, -1), True); H.lamps.append((u, v, CE - 0.25, 4.2))
bench(k, 20.0, VB + 0.75, (1, 0), 3.2, SLAT); post(20.0, VB + 0.75, 1.7, 0.3, FL + 0.8)
for u, v in ((9.7, -1.0), (19.7, -1.0), (31.6, -1.0), (31.9, VB + 0.8), (9.3, VB + 0.8)): plant(k, u, v, 1.6)

# ---------------------------------------------------------------- the great hall
back = Line((A0, V0), (A1, V0), (0, -1)); end_ = Line((A0, HB), (A1, HB), (0, 1)); west, east = Line((A1, HB), (A1, V0), (-1, 0)), Line((A0, HB), (A0, V0), (1, 0))
hs = [rect(back.at(u, 0) - GW / 2, back.at(u, 0) + GW / 2, FL - 0.1, HEAD + 0.1) for u in GATES]
clad(back, hs, FL, HI, WALNUT, PLASTER, 4.2, size=2.0)
for l in (west, east):
    plate(k, l, rect(0, l.L, FL, FL + 3.6), 'lit boards', WALNUT, 2.0)
    n = 10
    for i in range(n):                                                  # (over the boards white panels that stand out like a folded screen, light along their edges)
        a, d = l.L * i / n, l.L * (i + 1) / n; m = (a + d) / 2 + 0.55; o = 0.42
        for s0, o0, s1, o1, q in ((a, 0.05, m, o, 1.0), (m, o, d, 0.05, 0.9)):
            for y0, y1 in ((FL + 3.6, FL + 6.0), (FL + 6.0, FL + 8.4), (FL + 8.4, HI)): k.face('lit render', [l.P(s0, o0, y0), l.P(s1, o1, y0), l.P(s1, o1, y1), l.P(s0, o0, y1)], dim(PLASTER, q), (l.n[0] * (s1 - s0) - l.d[0] * (o1 - o0), l.n[1] * (s1 - s0) - l.d[1] * (o1 - o0), 0))
        k.face('lit wood', [l.P(a, -0.02, FL + 3.6), l.P(a, 0.05, FL + 3.6), l.P(m, o, FL + 3.6), l.P(d, 0.05, FL + 3.6), l.P(d, -0.02, FL + 3.6)], SLAT, (0, 0, -1))
        l.block(k, 'lamp', m - 0.03, m + 0.03, o - 0.02, o + 0.02, FL + 4.0, HI - 0.8, 0xffe2b4, 'itb', True); H.lamps += [(*l.p(m, o + 0.45), y, 3.4) for y in (FL + 5.0, FL + 8.6)]
    for s in np.arange(0.4, l.L, 0.8): l.block(k, 'lit wood', s - 0.05, s + 0.05, 0, 0.06, FL, FL + 3.55, dim(SLAT, 0.92 + 0.14 * rnd.random()), 'itb')
# the wall behind the stage: tall boards that lean to one another, a gilt line between
n = 10
for i in range(n):
    a, d = end_.L * i / n, end_.L * (i + 1) / n
    for y0, y1 in ((FL + STAGE, FL + 3.4), (FL + 3.4, FL + 6.0), (FL + 6.0, FL + 8.6)): o = 0.3 * (y1 - FL) / 8.6; k.face('lit boards', [end_.P(a + 0.05, 0.3 * (y0 - FL) / 8.6, y0), end_.P(d - 0.05, 0.3 * (y0 - FL) / 8.6, y0), end_.P(d - 0.05, o, y1), end_.P(a + 0.05, o, y1)], dim(SLAT, (1.0, 0.92, 1.06)[i % 3]), end_.N)
    end_.block(k, 'lit metal', a - 0.03, a + 0.03, 0, 0.36, FL + STAGE, FL + 8.7, BRASS, 'itb')
plate(k, end_, rect(0, end_.L, FL + 8.6, HI), 'lit render', PLASTER, 2.0); end_.block(k, 'lit wood', 0, end_.L, 0, 0.4, FL + 8.6, FL + 8.8, WALNUT, 'i')
# the ceiling: dark, with white shells hung under it, turned a little to the seats
tiles(k, 'lit render', box(A0, HB, A1, V0), HI, 2.5, 0x8c8078, -1)
for j in range(7):
    v = -17.6 - 3.6 * j
    for i in range(3):
        u = A0 + 20 * (i + 0.5) / 3; P = lambda a, c: (u + a * 2.95, v + c * 1.4, HI - 0.75 - 0.35 * c * (1 if v > -30 else 1.6) - 0.28 * (a * a - 0.3))
        for a in np.linspace(-1, 0.5, 4):
            for c in (-1, 0): k.face('lit render', [P(a, c), P(a + 0.5, c), P(a + 0.5, c + 1), P(a, c + 1)], PLASTER, (0, 0, -1))
        for g in (-1, 1): k.face('lit wood', [P(-1, g), P(1, g), (P(1, g)[0], P(1, g)[1], P(1, g)[2] + 0.12), (P(-1, g)[0], P(-1, g)[1], P(-1, g)[2] + 0.12)], SLAT, (0, g, 0))
    for i in range(4):
        u = A0 + 20 * (i + 0.5) / 4; w = v - 1.8; k.bar('lit metal', (u, w, HI - 1.55), (u, w, HI), 0.03, 0.03, INK, 'az'); k.lathe('lamp', u, w, [(0.02, HI - 1.95), (0.19, HI - 1.87), (0.22, HI - 1.7), (0.14, HI - 1.55), (0.03, HI - 1.5)], 0xffeccb, 9); H.lamps.append((u, w, HI - 2.2, 7.5))
# the balcony over the doors
BY, BV = FL + 4.6, V0 - 4.4
tiles(k, 'lit render', box(A0, BV, A1, V0), BY - 0.35, 2.2, PLASTER, -1); spots(k, box(A0, BV, A1, V0), 2.2, 2.2, 0.13, BY - 0.36); tiles(k, 'lit boards', box(A0, BV, A1, V0), BY, 2.2, WALNUT, 1)
l = Line((A0, BV), (A1, BV), (0, -1)); plate(k, l, rect(0, l.L, BY - 0.35, BY + 1.0), 'lit wood', SLAT, 1.8, 0.0, False, 1.4); l.block(k, 'lamp', 0, l.L, 0, 0.05, BY + 0.28, BY + 0.36, 0xffe2b4, 'iaz', True); l.block(k, 'lit wood', 0, l.L, -0.1, 0.08, BY + 1.0, BY + 1.07, WALNUT)
H.lamps += [(u, BV - 0.6, BY + 0.3, 1.6) for u in (12, 16, 20, 24, 28)]


def chairs(v, u0, u1, y, skip=(), low=False):
    """A row of folding seats, red plush on beech."""
    m = round((u1 - u0) / 0.555)
    for i in range(m):
        a = u0 + (u1 - u0) * i / m; c_ = dim(PLUSH, 0.93 + 0.14 * rnd.random())
        k.box('lit cloth', a + 0.03, a + 0.52, v + 0.17, v + 0.25, y + 0.42, y + 0.95, c_, 'b')
        if not low: k.box('lit cloth', a + 0.03, a + 0.52, v - 0.25, v + 0.17, y + 0.36, y + 0.47, c_, 'b')
for i in range(13): chairs(-16.6 - 0.96 * i, S0 + 0.1, S1 - 0.1, FL)
for i in range(3): chairs(V0 - 0.7 - 1.1 * i, A0 + 0.3, A1 - 0.3, BY + 0.45 - 0.2 * i, low=True)
post((S0 + S1) / 2, -22.4, 5.0, 6.2, FL + 1.0)

# ---------------------------------------------------------------- the stage
Y = FL + STAGE
for l, a, d in ((Line((S0, LIP), (S1, LIP), (0, 1)), S0, S1),): inner(k, l, 0, l.L, FL, Y, 'lit wood', WALNUT, 1.6, ()); both(l.a, l.b, l.n, Y + 0.05); l.block(k, 'lamp', 0.3, l.L - 0.3, 0, 0.03, Y - 0.12, Y - 0.07, 0xffe2b4, 'iaz', True); H.lamps += [(u, LIP + 0.5, Y - 0.3, 1.0) for u in (17, 20, 23)]
for u, g in ((S0, -1), (S1, 1)):                                        # (the ramps' inner sides: a kerb along them, seen from the seats as the stage's own wood)
    for i in range(5): v0, v1 = RAMP + RISE - i, RAMP + RISE - i - 1; k.face('lit wood', [(u, v0, FL), (u, v1, FL), (u, v1, up(v1) + 0.16), (u, v0, up(v0) + 0.16)], WALNUT, (-g, 0, 0)); k.face('lit wood', [(u, v0, up(v0)), (u, v1, up(v1)), (u, v1, up(v1) + 0.16), (u, v0, up(v0) + 0.16)], SLAT, (g, 0, 0))
    both((u, RAMP + RISE), (u, LIP), (1, 0), Y + 0.5)


def prism(P, y0, y1, col, part='lit wood', top=None):
    for l in sides(P): inner(k, l, 0, l.L, y0, y1, part, col, 9, ())
    tiles(k, part, Polygon(P), y1, 9, top or col, 1); tiles(k, part, Polygon(P), y0, 9, col, -1)


def piano(u, v):
    """A concert grand, its lid up, its stool before it."""
    curve = [(-0.78, 0.0), (0.78, 0.0), (0.78, 1.05), (0.7, 1.45), (0.42, 1.75), (0.2, 2.1), (0.05, 2.5), (-0.25, 2.72), (-0.58, 2.66), (-0.78, 2.4)]; T = lambda a, c: (u + c, v + a)       # (its keys to smaller u, the lid open to the seats)
    P = [T(a, c) for a, c in curve]; prism(P, Y + 0.66, Y + 1.0, 0x26242a, top=0xb98a4e); lid = [(u + c, v + a, Y + 1.03 + (0.78 - a) * 0.72) for a, c in curve]
    for i in range(1, len(lid) - 1): [k.face('lit wood', [lid[0], lid[i], lid[i + 1]], 0x2c2a31, (0, g * 0.72, g)) for g in (-1, 1)]
    k.box('lit wood', u - 0.3, u + 0.02, v - 0.78, v + 0.78, Y + 0.6, Y + 0.72, 0x26242a); k.box('lit render', u - 0.27, u - 0.1, v - 0.68, v + 0.68, Y + 0.72, Y + 0.745, 0xfaf6ec, 'b')
    for i in range(36):
        if i % 7 not in (2, 6): q = v - 0.66 + 0.0373 * i; k.box('lit render', u - 0.19, u - 0.1, q, q + 0.018, Y + 0.745, Y + 0.76, INK, 'b')
    for a, c in ((-0.6, 0.35), (0.6, 0.35), (-0.35, 2.3)): k.box('lit wood', *(u + c - 0.06, u + c + 0.06), v + a - 0.06, v + a + 0.06, Y, Y + 0.66, 0x26242a, 'tb')
    k.bar('lit metal', (u + 1.0, v + 0.7, Y + 1.0), (u + 1.0, v + 0.05, Y + 1.52), 0.03, 0.03, BRASS); k.box('lit cloth', u - 0.95, u - 0.6, v - 0.38, v + 0.38, Y + 0.42, Y + 0.52, INK); [k.box('lit metal', u - 0.8, u - 0.75, v + z, v + z + 0.05, Y, Y + 0.42, STEEL, 'tb') for z in (-0.3, 0.25)]
    post(u + 0.95, v, 1.9, 0.85, Y + 1.3)


piano(18.9, -34.15)
c = Line((A0 + 0.4, HB + 0.7), (A1 - 0.4, HB + 0.7), (0, 1))            # (the orchestra's chairs and stands along the back, the drums and the basses at the ends)
for i in range(18):
    s = 3.4 + 0.72 * i; q = c.p(s); chair(k, *q, (1, 0) if c.r else (-1, 0), INK, Y)
    if i % 2 == 0: x = c.p(s + 0.36, 0.42); k.bar('lit metal', (*x, Y), (*x, Y + 1.0), 0.03, 0.03, INK, 'az'); c.block(k, 'lit metal', s + 0.1, s + 0.62, 0.42, 0.45, Y + 0.95, Y + 1.25, INK)
for i in range(3): x = c.p(0.75 + 0.95 * i, 0.05); k.lathe('lit metal', *x, [(0.1, Y + 0.1), (0.3, Y + 0.25), (0.42, Y + 0.55), (0.44, Y + 0.78)], 0xc07a4a, 12, cap=False); k.lathe('lit render', *x, [(0.44, Y + 0.78), (0.42, Y + 0.8), (0.0, Y + 0.81)], 0xf3ead8, 12, cap=False)
for i in range(3):
    s = c.L - 0.5 - 0.95 * i; x = c.p(s, -0.1); [c.block(k, 'lit wood', s - w / 2, s + w / 2, -0.2, 0.05, Y + y0, Y + y1, (0x9a5a36, 0xa8683e, 0x8a4e30)[i]) for w, y0, y1 in ((0.66, 0.2, 0.62), (0.46, 0.62, 0.85), (0.56, 0.85, 1.2))]; k.bar('lit wood', (*x, Y + 1.2), (*x, Y + 1.95), 0.06, 0.06, INK)
post(20.0, HB + 0.55, 10.0, 0.62, Y + 1.0)
H.lamps += [(u, v, HI - 2.6, 6.0) for u in (13, 17.7, 22.3, 27) for v in (-35.0, -38.4)]

# ---------------------------------------------------------------- what a car meets between foyer and hall
x = 0.3
for a, d in [(u - GW / 2, u + GW / 2) for u in GATES] + [(U1, U1)]:
    if a > H0 and x < H0 or a < H1 or a == U1:
        both((x, VB), (a, VB), (0, 1), 28.0)
    if d > a: wall((a, VB), (d, VB), (0, 1), 28.0, HEAD + 0.12); wall((a, V0), (d, V0), (0, -1), 28.0, HEAD + 0.12); wall((a, VB), (a, V0), (1, 0), 28.0); wall((d, VB), (d, V0), (-1, 0), 28.0)
    x = d
inner_ = [(A0, V0), (GATES[0] - GW / 2, V0), (GATES[0] + GW / 2, V0), (GATES[1] - GW / 2, V0), (GATES[1] + GW / 2, V0), (A1, V0)]
for a, d in zip(inner_[::2], inner_[1::2]): wall(a, d, (0, -1), 28.0)
finish(ground=19.6)
